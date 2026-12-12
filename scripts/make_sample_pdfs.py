"""Create sample PDF resumes (and one image-only PDF) from the .txt files.

Run from the project root:  python scripts/make_sample_pdfs.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sample_data" / "resumes_txt"
OUT = ROOT / "sample_data"
HEADERS = {"Summary", "Education", "Skills", "Technical Skills", "Projects", "Experience",
           "Internships", "Certifications"}


def build_pdf(txt_path: Path, pdf_path: Path) -> None:
    styles = getSampleStyleSheet()
    name_style = ParagraphStyle("name", parent=styles["Title"], fontSize=20, alignment=0)
    head_style = ParagraphStyle("head", parent=styles["Heading2"], fontSize=12, spaceBefore=8)
    body = ParagraphStyle("body", parent=styles["Normal"], fontSize=10, leading=13)
    bullet = ParagraphStyle("bullet", parent=body, leftIndent=14, bulletIndent=2)

    lines = txt_path.read_text(encoding="utf-8").splitlines()
    story = [Paragraph(escape(lines[0]), name_style)]
    for line in lines[1:]:
        if not line.strip():
            story.append(Spacer(1, 3))
        elif line.strip() in HEADERS:
            story.append(Paragraph(escape(line.strip()), head_style))
        elif line.startswith("- "):
            story.append(Paragraph(escape(line[2:]), bullet, bulletText="\u2022"))
        else:
            story.append(Paragraph(escape(line), body))
    SimpleDocTemplate(str(pdf_path), pagesize=A4, title="Sample resume").build(story)


def build_image_only_pdf(pdf_path: Path) -> None:
    """A page with only drawn shapes and NO text layer, like a scanned page."""
    c = canvas.Canvas(str(pdf_path), pagesize=A4)
    for y in range(700, 200, -40):
        c.line(60, y, 520, y)
    c.save()


if __name__ == "__main__":
    for txt in sorted(SRC.glob("*.txt")):
        build_pdf(txt, OUT / (txt.stem + ".pdf"))
        print("created", txt.stem + ".pdf")
    build_image_only_pdf(OUT / "sample_scanned_no_text.pdf")
    print("created sample_scanned_no_text.pdf")
