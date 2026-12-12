import unittest

from modules.career_analysis import analyze_career_field, list_career_fields


class TestCareerAnalysis(unittest.TestCase):
    def test_four_fields_available(self):
        self.assertEqual(set(list_career_fields()),
                         {"Data Science", "Machine Learning", "Web Development", "Python Development"})

    def test_no_skills_gives_zero(self):
        self.assertEqual(analyze_career_field([], "Data Science")["coverage_pct"], 0.0)

    def test_all_core_skills_gives_full_core_coverage(self):
        from modules.career_analysis import load_career_skills
        core = load_career_skills()["Web Development"]["core"]
        result = analyze_career_field(core, "Web Development")
        self.assertEqual(result["core_coverage_pct"], 100.0)
        self.assertEqual(result["core_missing"], [])

    def test_weighted_coverage_formula(self):
        # Python Development: 8 core + 10 good-to-have. 4 core + 5 optional found:
        # (2*4 + 5) / (2*8 + 10) = 13/26 = 50%
        result = analyze_career_field(
            ["Python", "Django", "Flask", "SQL", "PostgreSQL", "MySQL", "SQLite", "Docker", "MongoDB"],
            "Python Development")
        self.assertEqual(result["coverage_pct"], 50.0)

    def test_unknown_field(self):
        with self.assertRaises(ValueError):
            analyze_career_field([], "Astrology")


if __name__ == "__main__":
    unittest.main()
