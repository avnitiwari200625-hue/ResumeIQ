import unittest
from pathlib import Path

from modules.pdf_parser import InvalidPDFError, ScannedPDFError, extract_text_from_pdf, validate_pdf_bytes

try:
    import pymupdf  # noqa: F401
    HAS_PYMUPDF = True
except ImportError:
    try:
        import fitz  # noqa: F401
        HAS_PYMUPDF = True
    except ImportError:
        HAS_PYMUPDF = False

SAMPLES = Path(__file__).resolve().parent.parent / "sample_data"


class TestValidation(unittest.TestCase):
    def test_empty_file(self):
        with self.assertRaises(InvalidPDFError):
            validate_pdf_bytes(b"")

    def test_not_a_pdf(self):
        with self.assertRaises(InvalidPDFError):
            validate_pdf_bytes(b"hello world, I am a text file")

    def test_too_large(self):
        with self.assertRaises(InvalidPDFError):
            validate_pdf_bytes(b"%PDF" + b"0" * (6 * 1024 * 1024))


@unittest.skipUnless(HAS_PYMUPDF, "PyMuPDF is not installed")
class TestRealPDFs(unittest.TestCase):
    def test_text_pdf(self):
        parsed = extract_text_from_pdf((SAMPLES / "sample_a_data_science.pdf").read_bytes())
        self.assertIn("Aarav Mehta", parsed.text)
        self.assertGreaterEqual(parsed.page_count, 1)

    def test_scanned_pdf_is_rejected_gracefully(self):
        with self.assertRaises(ScannedPDFError):
            extract_text_from_pdf((SAMPLES / "sample_scanned_no_text.pdf").read_bytes())

    def test_corrupted_pdf(self):
        with self.assertRaises(InvalidPDFError):
            extract_text_from_pdf(b"%PDF-1.4 this is not really a pdf")


if __name__ == "__main__":
    unittest.main()
