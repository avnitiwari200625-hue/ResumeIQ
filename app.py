"""ResumeIQ - Streamlit interface. Run with:  streamlit run app.py"""
import logging
import os
from pathlib import Path

import pandas as pd
import streamlit as st

from modules import ui
from modules.auth import auth_is_configured, identity_from_user
from modules.career_analysis import list_career_fields
from modules.export_csv import export_for_powerbi, load_analyses
from modules.pdf_parser import MAX_FILE_SIZE_MB, ResumeParseError, ScannedPDFError
from modules.pipeline import analyze_pdf
from modules.powerbi import build_dashboard_data, build_powerbi_pack, is_valid_powerbi_url, load_tables
from modules.report_generator import generate_pdf_report, report_csv_bytes

ROOT = Path(__file__).resolve().parent
EXPORT_DIR = os.environ.get("RESUMEIQ_EXPORT_DIR", "exports")
SAMPLE_DIR = ROOT / "powerbi" / "sample_data"
SETUP_DOC = ROOT / "powerbi" / "POWERBI_SETUP.md"
POWERBI_URL = os.environ.get("POWERBI_REPORT_URL", "").strip()
logger = logging.getLogger("resumeiq")
PAGE = {}   # filled in main(); lets pages link to each other

st.set_page_config(page_title="ResumeIQ", page_icon=None, layout="wide")


def md(html: str) -> None:
    st.markdown(html, unsafe_allow_html=True)


def get_analysis():
    analysis = st.session_state.get("analysis")
    if analysis is None:
        md(ui.empty_state("No resume analysed yet", "Upload a PDF resume to see your results here."))
        st.page_link(PAGE["upload"], label="Go to Upload Resume", icon=":material/upload_file:")
    return analysis


# ----------------------------------------------------------------------------- sign-in
AUTH_ON = auth_is_configured(st.secrets)


def get_identity():
    if AUTH_ON:
        identity = identity_from_user(getattr(st, "user", None))
        if identity:
            return identity
    if st.session_state.get("guest"):
        return {"name": "Guest", "email": "Guest session - nothing is saved", "picture": None, "guest": True}
    return None


def leave_guest_mode():
    st.session_state.pop("guest", None)
    st.session_state.pop("analysis", None)


def page_login():
    left, right = st.columns([1.15, 1], gap="large")
    with left:
        md(ui.login_brand_panel())
    with right:
        md('<div class="riq-card-title" style="font-size:1.6rem;margin-top:10px">Welcome to ResumeIQ</div>'
           '<div class="riq-muted" style="margin:6px 0 22px">Sign in to analyse your resume, or continue as a guest.</div>')
        if AUTH_ON:
            st.button("Continue with Google", type="primary", icon=":material/login:", on_click=st.login)
        else:
            st.button("Continue with Google", type="primary", icon=":material/login:", disabled=True)
            st.caption("Google sign-in is not set up on this computer yet. "
                       "Follow docs/GOOGLE_LOGIN_SETUP.md to enable it.")
        md('<div class="riq-muted" style="margin:14px 0">or</div>')
        if st.button("Continue as guest"):
            st.session_state["guest"] = True
            st.rerun()
        md('<div class="riq-muted" style="margin-top:22px">Your resume is analysed in memory and is never stored. '
           'Signing in only identifies you in this app; your Google details are not saved or exported.</div>')


# ----------------------------------------------------------------------------- Home
def page_home():
    md(ui.hero("Resume intelligence", "See how recruiter tools read your resume",
               "Upload a PDF resume and get detected skills, coverage for your target career field, "
               "a transparent quality score and keyword insights, all explained."))
    st.page_link(PAGE["upload"], label="Analyse my resume", icon=":material/arrow_forward:")
    md(ui.feature_cards([
        ("01", "Skill detection", "Finds technical and soft skills with a predefined dictionary and groups them into six categories."),
        ("02", "Career-field coverage", "Compares your skills with Data Science, Machine Learning, Web or Python Development."),
        ("03", "Explainable scoring", "A 100-point score from seven visible rules. It is not an ATS score or a hiring prediction."),
    ]))
    left, right = st.columns(2)
    with left:
        md(ui.card("How it works", ui.steps([
            ("Upload", "A text-based PDF resume and your target career field."),
            ("Analyse", "PyMuPDF reads the text; NLP finds skills, sections and keywords."),
            ("Improve", "Review the score breakdown, suggestions and Power BI analytics."),
        ])))
    with right:
        md(ui.card("Built with", ui.chips(["Python", "Streamlit", "PyMuPDF", "Scikit-learn", "TF-IDF", "spaCy", "Pandas", "Power BI"],
                                           "neutral") +
                   '<div class="riq-muted" style="margin-top:14px">Skills not detected only means they were not '
                   'found in the text. Scanned PDFs are not supported (no OCR).</div>'))


# ----------------------------------------------------------------------------- Upload
def page_upload():
    md(ui.banner("Upload resume", "Choose a text-based PDF and your target career field"))
    left, right = st.columns([3, 2], gap="large")
    with left, st.container(border=True):
        uploaded = st.file_uploader(f"Resume (PDF, up to {MAX_FILE_SIZE_MB} MB)", type=["pdf"])
        field = st.selectbox("Target career field", list_career_fields())
        save_export = st.checkbox("Add anonymised results to the Power BI datasets "
                                  "(no name, contact details or file name are saved)", value=True)
        clicked = st.button("Analyse resume", type="primary", disabled=uploaded is None)
    with right:
        md(ui.card("What you will get", ui.steps([
            ("Skills & sections", "Everything detected, grouped by category."),
            ("Career-field coverage", "Found vs not-detected skills for your field."),
            ("Quality score", "Seven rules, each explained."),
            ("Reports", "CSV and PDF downloads, plus Power BI data."),
        ])))

    if clicked:
        try:
            with st.spinner("Analysing your resume..."):
                analysis = analyze_pdf(uploaded.getvalue(), field)
            if save_export:
                analysis["analysis_id"] = export_for_powerbi(analysis, EXPORT_DIR)
            st.session_state["analysis"] = analysis
            st.success("Analysis complete.")
            md(ui.grid([
                ui.stat_card("Quality score", f"{analysis['quality']['score']}", analysis["quality"]["rating"]),
                ui.stat_card(f"{field} coverage", f"{analysis['career']['coverage_pct']}%", "weighted", "navy"),
                ui.stat_card("Skills detected", len(analysis["skills"]), "from the dictionary", "blue"),
            ], cols=3))
            for warning in analysis["warnings"]:
                st.warning(warning)
            st.page_link(PAGE["analysis"], label="View full analysis", icon=":material/arrow_forward:")
        except ScannedPDFError as err:
            st.warning(str(err))
        except ResumeParseError as err:
            st.error(str(err))
        except Exception:   # never show a stack trace to the user
            logger.exception("Unexpected error while analysing a resume")
            st.error("Something unexpected went wrong while analysing this file. Please try another PDF.")


# ----------------------------------------------------------------------------- Analysis
def page_analysis():
    md(ui.banner("Resume analysis", "Extracted information, skills and career-field coverage"))
    a = get_analysis()
    if a is None:
        return
    career, quality, contact = a["career"], a["quality"], a["contact"]

    left, right = st.columns(2, gap="medium")
    with left:
        md(ui.card("Resume quality", ui.score_ring(quality["score"], quality["rating"]) +
                   '<div class="riq-muted" style="margin-top:12px">Rule-based score. Not an ATS score.</div>'))
    with right:
        md(ui.card("Extracted information", ui.kv_table([
            ("Name", contact["name"]), ("Email", contact["email"]), ("Phone", contact["phone"]),
            ("LinkedIn", contact["linkedin"]), ("GitHub", contact["github"])])))
    md('<div style="height:16px"></div>')
    md(ui.grid([
        ui.stat_card(f"{a['career_field']} coverage", f"{career['coverage_pct']}%", "weighted"),
        ui.stat_card("Core skills", f"{career['core_coverage_pct']}%", "of required skills", "navy"),
        ui.stat_card("Skills detected", len(a["skills"]), "from the dictionary", "blue"),
        ui.stat_card("Sections found", f"{sum(a['section_status'].values())} / {len(a['section_status'])}",
                     "core sections", "amber"),
    ], cols=4))

    groups = {}
    for s in a["skills"]:
        groups.setdefault(s["category"], []).append(s["skill"])
    c1, c2 = st.columns([3, 2], gap="medium")
    with c1:
        md(ui.card("Detected skills", ui.chip_groups(groups), "Grouped by category"))
    with c2:
        md(ui.card("Skill category distribution", ui.donut(a["category_counts"])))
    md('<div style="height:16px"></div>')

    c3, c4 = st.columns(2, gap="medium")
    with c3:
        md(ui.card(f"Skill coverage for {a['career_field']}",
                   ui.progress("Core skills", career["core_coverage_pct"]) +
                   ui.progress("Good-to-have skills", career["optional_coverage_pct"]) +
                   ui.progress("Overall (core counts double)", career["coverage_pct"]) +
                   f'<div class="riq-muted">{ui.esc(career["note"])}</div>'))
    with c4:
        md(ui.card("Section completeness", ui.chips(
            [s for s, ok in a["section_status"].items() if ok], "ok", "None") +
            '<div class="riq-group-title">Missing</div>' +
            ui.chips([s for s, ok in a["section_status"].items() if not ok], "bad", "Nothing missing")))
    md('<div style="height:16px"></div>')
    md(ui.grid([
        ui.card("Relevant skills found", ui.chips(career["core_found"] + career["optional_found"], "ok", "None")),
        ui.card("Not detected in the resume",
                '<div class="riq-group-title">Core</div>' + ui.chips(career["core_missing"], "miss", "None") +
                '<div class="riq-group-title">Good to have</div>' + ui.chips(career["optional_missing"], "miss", "None")),
    ], cols=2))


# ----------------------------------------------------------------------------- NLP
def page_nlp():
    md(ui.banner("NLP insights", "Keywords, repetition and named entities"))
    a = get_analysis()
    if a is None:
        return
    md(ui.card("Content observations", ui.numbered_tips(a["observations"])))
    md('<div style="height:16px"></div>')
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        rows = [(r.keyword, r.tfidf_score) for r in a["tfidf"].head(10).itertuples()]
        md(ui.card("Top keywords (TF-IDF)", ui.bar_list(rows) if rows else
                   '<span class="riq-muted">Not enough text lines for TF-IDF.</span>',
                   "Higher = more distinctive in your resume"))
    with c2:
        rows = [(r.keyword, r.count) for r in a["frequency"].head(10).itertuples()]
        md(ui.card("Most frequent words", ui.bar_list(rows) if rows else '<span class="riq-muted">No data</span>',
                   "Plain counts after removing stop words"))
    md('<div style="height:16px"></div>')
    repeated = [f"{r.word} ({r.count}x)" for r in a["repeated"].itertuples()]
    md(ui.card("Repeated non-skill words", ui.chips(repeated, "bad", "No non-skill word is used 4 or more times."),
               "Over-used words can make a resume feel repetitive"))
    md('<div style="height:16px"></div>')
    if a["entities"] is None:
        body = ('<span class="riq-muted">spaCy or its English model is not installed. Run '
                '<code>python -m spacy download en_core_web_sm</code> to enable this section. '
                'Everything else works without it.</span>')
    else:
        labels = {"ORG": "Organisations", "GPE": "Places", "DATE": "Dates"}
        body = ui.chip_groups({labels.get(k, k): v for k, v in a["entities"].items()}, "neutral") + \
            '<div class="riq-muted" style="margin-top:10px">General-purpose NER can make mistakes on resumes.</div>'
    md(ui.card("Named entities (spaCy NER)", body))
    with st.expander("How do these techniques work?"):
        st.markdown(
            "- **Tokenisation** splits text into words; **stop-word removal** drops words like *the* and *and*.\n"
            "- **TF-IDF** gives a word a higher score when it is frequent in a line but rare across lines. "
            "Here every resume line is treated as one document.\n"
            "- **NER** labels organisations (ORG), places (GPE) and dates (DATE).")


# ----------------------------------------------------------------------------- Quality
def page_quality():
    md(ui.banner("Quality report", "A transparent, rule-based score"))
    a = get_analysis()
    if a is None:
        return
    q = a["quality"]
    left, right = st.columns([2, 3], gap="medium")
    with left:
        md(ui.card("Overall score", ui.score_ring(q["score"], q["rating"]) +
                   f'<div class="riq-muted" style="margin-top:14px">{ui.esc(q["disclaimer"])}</div>'))
    with right:
        md(ui.card("How the score is calculated", "".join(
            ui.criterion_row(c["criterion"], c["points"], c["max_points"], c["explanation"]) for c in q["criteria"])))
    md('<div style="height:16px"></div>')
    md(ui.card("Improvement suggestions", ui.numbered_tips(q["suggestions"])))
    if q["weak_phrases"]:
        md('<div style="height:16px"></div>')
        md(ui.card("Vague phrases found", ui.numbered_tips(
            [f'"{h["phrase"]}" in: {h["line"]}' for h in q["weak_phrases"]])))
    md('<div style="height:16px"></div>')
    with st.container(border=True):
        st.markdown("**Download your report**")
        include_personal = st.checkbox("Include contact details in the report", value=True)
        d1, d2, _ = st.columns([1, 1, 3])
        d1.download_button("CSV report", report_csv_bytes(a, include_personal), file_name="resumeiq_report.csv",
                           mime="text/csv", icon=":material/table:")
        d2.download_button("PDF report", generate_pdf_report(a, include_personal), file_name="resumeiq_report.pdf",
                           mime="application/pdf", icon=":material/picture_as_pdf:")


# ----------------------------------------------------------------------------- Power BI
def dashboard_preview(data) -> None:
    md(ui.grid([
        ui.stat_card("Analyses", data["n_analyses"], "in this dataset"),
        ui.stat_card("Avg quality score", data["avg_quality"], "out of 100", "navy"),
        ui.stat_card("Avg skill coverage", f"{data['avg_coverage']}%", "career-field coverage", "blue"),
        ui.stat_card("Skills detected", data["total_skills"], "total mentions of distinct skills", "amber"),
    ], cols=4))
    core_d, core_m = data["detected_vs_missing"]["Core"]
    opt_d, opt_m = data["detected_vs_missing"]["Good to have"]
    md(ui.grid([
        ui.card("Skill category distribution", ui.donut(dict(data["categories"]))),
        ui.card("Career-field coverage", ui.bar_list(data["field_coverage"], "%", 100), "Average skill coverage"),
        ui.card("Section completeness", ui.bar_list(data["sections"], "%", 100), "Share of resumes with the section"),
        ui.card("Resume quality indicators", ui.bar_list(data["criteria"], "%", 100), "Average points earned per criterion"),
        ui.card("Matching vs not detected skills",
                ui.progress("Core skills detected", 100 * core_d / ((core_d + core_m) or 1), f"{core_d} of {core_d + core_m}") +
                ui.progress("Good-to-have detected", 100 * opt_d / ((opt_d + opt_m) or 1), f"{opt_d} of {opt_d + opt_m}")),
        ui.card("Keyword frequency", ui.bar_list(data["keywords"][:8]), "Top keywords across analyses"),
    ], cols=2))
    rows = data["comparison"][:8]
    md(ui.card("Comparison of analysed resumes",
               '<div class="riq-group-title">Quality score</div>' + ui.bar_list([(l, q) for l, q, _ in rows], "", 100) +
               '<div class="riq-group-title">Skill coverage</div>' + ui.bar_list([(l, c) for l, _, c in rows], "%", 100)))


def page_analytics():
    md(ui.banner("Power BI analytics", "Anonymised analysis data, a live dashboard preview and a Power BI report"))
    has_real = not load_analyses(EXPORT_DIR).empty
    use_sample = st.toggle("Show fictional sample data instead of my analyses", value=not has_real, disabled=not has_real)
    source = SAMPLE_DIR if use_sample else Path(EXPORT_DIR)
    tab_preview, tab_report, tab_data = st.tabs(["Dashboard preview", "Power BI report", "Data & setup"])

    with tab_preview:
        md('<span class="riq-live">Built from the same CSV files Power BI reads</span><div style="height:12px"></div>')
        data = build_dashboard_data(load_tables(source))
        if data is None:
            md(ui.empty_state("No data yet", "Analyse a resume with the Power BI box ticked, or switch to the sample data."))
        else:
            dashboard_preview(data)

    with tab_report:
        url = POWERBI_URL or st.text_input("Paste your Power BI report link",
                                           placeholder="https://app.powerbi.com/view?r=...")
        if is_valid_powerbi_url(url):
            st.link_button("Open in Power BI", url, icon=":material/open_in_new:")
            try:
                from streamlit.components.v1 import iframe
                iframe(url, height=640, scrolling=True)
            except Exception:
                st.info("Your browser or Streamlit version could not embed the report. Use the button above.")
        else:
            if url:
                st.warning("Only https links from app.powerbi.com can be embedded.")
            md(ui.card("Connect your Power BI report", ui.steps([
                ("Build the report", "Load the CSV files in Power BI Desktop and follow powerbi/POWERBI_SETUP.md."),
                ("Publish it", "Home > Publish. For a demo with the fictional sample data you can use "
                               "File > Embed report > Publish to web."),
                ("Paste the link", "Paste the link above, or set the POWERBI_REPORT_URL environment variable."),
            ]), "The report appears here once a link is added"))
            md('<div style="height:10px"></div>')
            st.caption("Only publish dashboards that contain the fictional sample data publicly. "
                       "A public 'Publish to web' link can be opened by anyone who has it.")

    with tab_data:
        md(ui.card("Your data folder", f'<div class="riq-muted">Real analyses are saved here:</div>'
                   f'<div class="riq-chip riq-chip-neutral" style="margin-top:8px">{ui.esc(Path(EXPORT_DIR).resolve())}</div>'
                   '<div class="riq-muted" style="margin-top:10px">Six anonymised CSV files: analyses, skills_detected, '
                   'career_coverage, section_completeness, keywords, quality_breakdown.</div>'))
        md('<div style="height:12px"></div>')
        pack = build_powerbi_pack(source, SETUP_DOC)
        st.download_button("Download Power BI starter pack (.zip)", pack, file_name="resumeiq_powerbi_pack.zip",
                           mime="application/zip", type="primary", icon=":material/download:")
        md('<div style="height:12px"></div>')
        md(ui.card("Open it in Power BI Desktop", ui.steps([
            ("Extract the zip", "It contains a data folder with the CSV files and the setup guide."),
            ("Get data", "Power BI Desktop > Get data > Text/CSV, and select each CSV file."),
            ("Model and visualise", "Create the relationships and DAX measures from POWERBI_SETUP.md."),
        ])))


# ----------------------------------------------------------------------------- Router
def navigate(pages, hidden=False):
    if hidden:
        try:
            return st.navigation(pages, position="hidden")
        except TypeError:   # older Streamlit without position="hidden"
            pass
    return st.navigation(pages)


def main():
    md(f"<style>{ui.css()}</style>")
    identity = get_identity()
    if identity is None:
        PAGE["login"] = st.Page(page_login, title="Sign in", icon=":material/login:", default=True)
        navigate([PAGE["login"]], hidden=True).run()
        return

    PAGE["home"] = st.Page(page_home, title="Home", icon=":material/home:", default=True)
    PAGE["upload"] = st.Page(page_upload, title="Upload Resume", icon=":material/upload_file:")
    PAGE["analysis"] = st.Page(page_analysis, title="Resume Analysis", icon=":material/analytics:")
    PAGE["nlp"] = st.Page(page_nlp, title="NLP Insights", icon=":material/psychology:")
    PAGE["quality"] = st.Page(page_quality, title="Quality Report", icon=":material/verified:")
    PAGE["analytics"] = st.Page(page_analytics, title="Power BI Analytics", icon=":material/bar_chart:")
    current = navigate(list(PAGE.values()))

    with st.sidebar:
        md(ui.user_card(identity["name"], identity["email"], identity.get("picture")))
        if identity.get("guest"):
            st.button("Leave guest mode", on_click=leave_guest_mode, icon=":material/logout:")
        else:
            st.button("Sign out", on_click=st.logout, icon=":material/logout:")
        st.caption("Rule-based analysis. Not an ATS score.")
    current.run()


main()
