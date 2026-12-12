import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from modules.auth import auth_is_configured, identity_from_user
from modules.export_csv import export_for_powerbi
from modules.pipeline import analyze_resume_text
from modules.powerbi import build_dashboard_data, build_powerbi_pack, is_valid_powerbi_url, load_tables

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / "powerbi" / "sample_data"
GOOD = {k: "real" for k in ("client_id", "client_secret", "redirect_uri", "cookie_secret", "server_metadata_url")}


class User(dict):
    is_logged_in = True


class TestPowerBI(unittest.TestCase):
    def test_url_validation(self):
        self.assertTrue(is_valid_powerbi_url("https://app.powerbi.com/view?r=abc"))
        for bad in ("http://app.powerbi.com/x", "https://evil.com/?app.powerbi.com", "https://app.powerbi.com.evil.com/x",
                    "javascript:alert(1)", "", None, 42):
            self.assertFalse(is_valid_powerbi_url(bad), bad)

    def test_dashboard_data_from_sample(self):
        data = build_dashboard_data(load_tables(SAMPLE))
        self.assertEqual(data["n_analyses"], 6)
        self.assertEqual(len(data["comparison"]), 6)
        self.assertEqual(sum(data["categories"].values()), data["total_skills"])
        self.assertTrue(all(0 <= v <= 100 for _, v in data["sections"]))

    def test_dashboard_data_is_none_when_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(build_dashboard_data(load_tables(tmp)))

    def test_dashboard_matches_a_single_analysis(self):
        text = (ROOT / "sample_data" / "resumes_txt" / "sample_a_data_science.txt").read_text(encoding="utf-8")
        analysis = analyze_resume_text(text, "Data Science")
        with tempfile.TemporaryDirectory() as tmp:
            export_for_powerbi(analysis, tmp)
            data = build_dashboard_data(load_tables(tmp))
        self.assertEqual(data["avg_quality"], analysis["quality"]["score"])
        self.assertEqual(data["total_skills"], len(analysis["skills"]))

    def test_starter_pack_zip(self):
        pack = build_powerbi_pack(SAMPLE, ROOT / "powerbi" / "POWERBI_SETUP.md")
        names = set(zipfile.ZipFile(io.BytesIO(pack)).namelist())
        self.assertIn("data/analyses.csv", names)
        self.assertIn("POWERBI_SETUP.md", names)
        self.assertEqual(len([n for n in names if n.startswith("data/")]), 6)


class TestAuth(unittest.TestCase):
    def test_configured(self):
        self.assertTrue(auth_is_configured({"auth": GOOD}))

    def test_not_configured(self):
        self.assertFalse(auth_is_configured({}))
        self.assertFalse(auth_is_configured({"auth": {**GOOD, "client_id": ""}}))
        self.assertFalse(auth_is_configured({"auth": {**GOOD, "client_secret": "YOUR_CLIENT_SECRET"}}))
        self.assertFalse(auth_is_configured(None))

    def test_identity(self):
        ident = identity_from_user(User(name="Ann", email="a@b.com", picture="https://x/y"))
        self.assertEqual(ident, {"name": "Ann", "email": "a@b.com", "picture": "https://x/y"})
        self.assertIsNone(identity_from_user(None))
        logged_out = User(name="Ann"); logged_out.is_logged_in = False
        self.assertIsNone(identity_from_user(logged_out))


if __name__ == "__main__":
    unittest.main()
