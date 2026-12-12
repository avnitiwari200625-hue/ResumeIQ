import tempfile
import unittest
from pathlib import Path

import pandas as pd

from modules.export_csv import FILES, export_for_powerbi
from modules.pdf_parser import ResumeParseError
from modules.pipeline import analyze_resume_text
from modules.report_generator import build_report_dataframe, generate_pdf_report, report_csv_bytes

SAMPLES = Path(__file__).resolve().parent.parent / "sample_data" / "resumes_txt"


def run(name, field):
    return analyze_resume_text((SAMPLES / name).read_text(encoding="utf-8"), field)


class TestPipeline(unittest.TestCase):
    def test_strong_resume_beats_weak_resume(self):
        strong = run("sample_a_data_science.txt", "Data Science")
        weak = run("sample_c_weak_resume.txt", "Data Science")
        self.assertGreater(strong["quality"]["score"], 85)
        self.assertLess(weak["quality"]["score"], 50)
        self.assertGreater(strong["career"]["coverage_pct"], weak["career"]["coverage_pct"])

    def test_known_values_for_sample_a(self):
        a = run("sample_a_data_science.txt", "Data Science")
        self.assertEqual(a["contact"]["name"], "Aarav Mehta")
        self.assertTrue(all(a["section_status"].values()))
        self.assertIn("Pandas", [s["skill"] for s in a["skills"]])
        self.assertEqual(a["career"]["core_missing"], ["Data Cleaning", "EDA"])

    def test_missing_certifications_detected(self):
        b = run("sample_b_web_developer.txt", "Web Development")
        self.assertFalse(b["section_status"]["Certifications"])
        self.assertTrue(b["quality"]["weak_phrases"])

    def test_empty_text_raises(self):
        with self.assertRaises(ResumeParseError):
            analyze_resume_text("   \n  ", "Data Science")

    def test_text_without_structure_gives_warnings_not_crash(self):
        result = analyze_resume_text("I like cooking and long walks on the beach every day.", "Data Science")
        self.assertTrue(result["warnings"])


class TestReports(unittest.TestCase):
    def setUp(self):
        self.analysis = run("sample_a_data_science.txt", "Data Science")

    def test_csv_report(self):
        data = report_csv_bytes(self.analysis)
        df = pd.read_csv(pd.io.common.BytesIO(data))
        self.assertEqual(list(df.columns), ["Section", "Item", "Value"])
        self.assertIn("Quality score", set(df["Section"]))

    def test_personal_details_can_be_excluded(self):
        df = build_report_dataframe(self.analysis, include_personal=False)
        self.assertNotIn("Contact", set(df["Section"]))

    def test_pdf_report_is_a_pdf(self):
        pdf = generate_pdf_report(self.analysis)
        self.assertTrue(pdf.startswith(b"%PDF"))
        self.assertGreater(len(pdf), 2000)

    def test_pdf_report_for_weak_resume(self):
        pdf = generate_pdf_report(run("sample_c_weak_resume.txt", "Python Development"))
        self.assertTrue(pdf.startswith(b"%PDF"))


class TestExports(unittest.TestCase):
    def test_exports_are_anonymous_and_linked(self):
        analysis = run("sample_a_data_science.txt", "Data Science")
        with tempfile.TemporaryDirectory() as tmp:
            aid1 = export_for_powerbi(analysis, tmp)
            aid2 = export_for_powerbi(run("sample_c_weak_resume.txt", "Data Science"), tmp)
            self.assertNotEqual(aid1, aid2)
            for filename in FILES.values():
                text = (Path(tmp) / filename).read_text(encoding="utf-8").lower()
                for private in ("aarav", "mehta", "example.com", "90000"):
                    self.assertNotIn(private, text, f"{private} leaked into {filename}")
            analyses = pd.read_csv(Path(tmp) / FILES["analyses"])
            self.assertEqual(list(analyses["resume_label"]), ["Resume 1", "Resume 2"])
            self.assertEqual(len(pd.read_csv(Path(tmp) / FILES["sections"])), 10)   # 5 sections x 2
            skills = pd.read_csv(Path(tmp) / FILES["skills"])
            self.assertEqual(set(skills["analysis_id"]), {aid1, aid2})


if __name__ == "__main__":
    unittest.main()
