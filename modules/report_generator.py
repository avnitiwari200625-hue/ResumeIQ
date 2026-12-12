"""Module 6 - downloadable CSV and PDF reports."""
import io
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#1F2937")
ACCENT = colors.HexColor("#0F766E")


def _safe(value) -> str:
    """Escape for ReportLab and drop characters the built-in font cannot draw."""
    text = "" if value is None else str(value)
    return escape(text.encode("latin-1", "replace").decode("latin-1"))


def build_report_dataframe(analysis: dict, include_personal: bool = True) -> pd.DataFrame:
    """Flatten the analysis into a simple Section / Item / Value table."""
    rows = []
    add = lambda section, item, value: rows.append((section, item, value))

    add("Overview", "Career field", analysis["career_field"])
    add("Overview", "Analysed at", analysis["analyzed_at"])
    add("Overview", "Word count", analysis["word_count"])
    if include_personal:
        for key, value in analysis["contact"].items():
            add("Contact", key, value or "not found")
    for section, present in analysis["section_status"].items():
        add("Section completeness", section, "present" if present else "missing")
    for s in analysis["skills"]:
        add("Detected skills", f"{s['skill']} ({s['category']})", s["mentions"])
    career = analysis["career"]
    add("Career coverage", "Overall coverage %", career["coverage_pct"])
    add("Career coverage", "Core coverage %", career["core_coverage_pct"])
    for s in career["core_found"]: add("Career coverage", f"Core - detected", s)
    for s in career["core_missing"]: add("Career coverage", f"Core - not detected", s)
    for s in career["optional_found"]: add("Career coverage", f"Good-to-have - detected", s)
    for s in career["optional_missing"]: add("Career coverage", f"Good-to-have - not detected", s)
    quality = analysis["quality"]
    add("Quality score", "Total (0-100)", quality["score"])
    add("Quality score", "Rating", quality["rating"])
    for c in quality["criteria"]:
        add("Quality score", c["criterion"], f"{c['points']} / {c['max_points']}")
    for row in analysis["tfidf"].itertuples():
        add("Keywords (TF-IDF)", row.keyword, row.tfidf_score)
    for tip in quality["suggestions"]:
        add("Suggestions", "Improvement", tip)
    return pd.DataFrame(rows, columns=["Section", "Item", "Value"])


def report_csv_bytes(analysis: dict, include_personal: bool = True) -> bytes:
    return build_report_dataframe(analysis, include_personal).to_csv(index=False).encode("utf-8")


def _table(data, col_widths=None, header=True):
    table = Table(data, colWidths=col_widths, hAlign="LEFT")
    style = [
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6F2F1")),
                  ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold")]
    table.setStyle(TableStyle(style))
    return table


def generate_pdf_report(analysis: dict, include_personal: bool = True) -> bytes:
    styles = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=styles["Title"], textColor=NAVY, alignment=0, fontSize=22)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=ACCENT, spaceBefore=12)
    body = ParagraphStyle("b", parent=styles["Normal"], textColor=NAVY, fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8, textColor=colors.HexColor("#6B7280"))
    P = lambda text, style=body: Paragraph(_safe(text), style)

    quality, career = analysis["quality"], analysis["career"]
    story = [P("ResumeIQ - Resume Analysis Report", title),
             P(f"Career field: {analysis['career_field']}  |  Generated: {analysis['analyzed_at']}", small),
             Spacer(1, 8)]

    story += [P("Summary", h2), _table([
        ["Quality score", f"{quality['score']} / 100 ({quality['rating']})"],
        ["Skill coverage (weighted)", f"{career['coverage_pct']}%"],
        ["Core skill coverage", f"{career['core_coverage_pct']}%"],
        ["Skills detected", str(len(analysis['skills']))],
        ["Word count", str(analysis["word_count"])],
    ], [6 * cm, 9 * cm], header=False)]

    if include_personal:
        c = analysis["contact"]
        story += [P("Extracted contact information", h2), _table(
            [[label, c[k] or "not found"] for label, k in (("Name", "name"), ("Email", "email"), ("Phone", "phone"),
                                                           ("LinkedIn", "linkedin"), ("GitHub", "github"))],
            [4 * cm, 11 * cm], header=False)]

    story += [P("Section completeness", h2), _table(
        [["Section", "Status"]] + [[s, "present" if p else "missing"] for s, p in analysis["section_status"].items()],
        [6 * cm, 4 * cm])]

    by_cat = {}
    for s in analysis["skills"]:
        by_cat.setdefault(s["category"], []).append(s["skill"])
    story.append(P("Detected skills by category", h2))
    story.append(_table([["Category", "Skills"]] + [[k, P(", ".join(v))] for k, v in by_cat.items()],
                        [5 * cm, 12 * cm]) if by_cat else P("No skills from the dictionary were detected."))

    story += [P(f"Skill coverage for {analysis['career_field']}", h2), _table([
        ["", "Detected", "Not detected"],
        ["Core", P(", ".join(career["core_found"]) or "-"), P(", ".join(career["core_missing"]) or "-")],
        ["Good to have", P(", ".join(career["optional_found"]) or "-"), P(", ".join(career["optional_missing"]) or "-")],
    ], [2.5 * cm, 7.25 * cm, 7.25 * cm]), Spacer(1, 4), P(career["note"], small)]

    story += [P("Quality score breakdown", h2), _table(
        [["Criterion", "Points", "How it is scored"]] +
        [[Paragraph(_safe(c["criterion"]), body), f"{c['points']} / {c['max_points']}",
          Paragraph(_safe(c["explanation"]), body)] for c in quality["criteria"]],
        [4.5 * cm, 2 * cm, 9 * cm]), Spacer(1, 4), P(quality["disclaimer"], small)]

    story.append(P("Improvement suggestions", h2))
    story += [P("- " + tip) for tip in quality["suggestions"]]

    if len(analysis["tfidf"]):
        story += [P("Important keywords (TF-IDF)", h2), _table(
            [["Keyword", "TF-IDF score", "Frequency"]] +
            [[r.keyword, r.tfidf_score, r.frequency] for r in analysis["tfidf"].head(10).itertuples()],
            [7 * cm, 4 * cm, 4 * cm])]

    buffer = io.BytesIO()
    SimpleDocTemplate(buffer, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                      topMargin=2 * cm, bottomMargin=2 * cm, title="ResumeIQ report").build(story)
    return buffer.getvalue()
