"""Module 1a - PDF text extraction with PyMuPDF.

Responsibility: turn the bytes of an uploaded PDF into plain text, and fail
with a clear, human-readable error when that is not possible.
"""
from dataclasses import dataclass

MAX_FILE_SIZE_MB = 5
# A real resume has far more than this many characters. If a PDF has less,
# it almost certainly has no text layer (a scanned image).
MIN_TEXT_CHARS = 150


class ResumeParseError(Exception):
    """Base class for every problem we can explain to the user."""


class InvalidPDFError(ResumeParseError):
    """The file is empty, too large, not a PDF, or corrupted."""


class EncryptedPDFError(ResumeParseError):
    """The PDF is password protected."""


class ScannedPDFError(ResumeParseError):
    """The PDF has (almost) no extractable text, e.g. a scanned image."""


@dataclass
class ParsedPDF:
    text: str
    page_count: int


def validate_pdf_bytes(file_bytes: bytes) -> None:
    """Cheap checks done BEFORE we hand the file to PyMuPDF."""
    if not file_bytes:
        raise InvalidPDFError("The uploaded file is empty.")
    if len(file_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise InvalidPDFError(f"The file is larger than {MAX_FILE_SIZE_MB} MB.")
    # Every real PDF starts with the signature "%PDF" (within the first KB).
    if b"%PDF" not in file_bytes[:1024]:
        raise InvalidPDFError("This file does not look like a PDF. Please upload a .pdf resume.")


def extract_text_from_pdf(file_bytes: bytes) -> ParsedPDF:
    """Extract the text of every page and return it with the page count."""
    validate_pdf_bytes(file_bytes)

    try:
        import pymupdf as fitz          # current import name of PyMuPDF
    except ImportError:
        try:
            import fitz                 # older PyMuPDF versions
        except ImportError as exc:  # pragma: no cover - depends on the environment
            raise ResumeParseError("PyMuPDF is not installed. Run: pip install pymupdf") from exc

    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise InvalidPDFError("The PDF could not be opened. The file may be corrupted.") from exc

    with doc:
        if doc.needs_pass:
            raise EncryptedPDFError("This PDF is password protected. Please upload an unlocked copy.")
        page_count = doc.page_count
        pages = [page.get_text("text") for page in doc]

    text = "\n".join(pages).strip()
    if len("".join(text.split())) < MIN_TEXT_CHARS:
        raise ScannedPDFError(
            "Almost no text could be read from this PDF. It is probably a scanned image. "
            "Please upload a PDF exported from Word/Google Docs (text-based), "
            "because ResumeIQ does not use OCR."
        )
    return ParsedPDF(text=text, page_count=page_count)
