import unittest

from modules.keyword_analysis import extract_entities, keyword_frequency, repeated_terms, tfidf_keywords

TEXT = """Skills
Python, Pandas, SQL
Projects
- Built a churn model using Python and Pandas
- Built a dashboard using SQL
- Built a report and built a forecast
- Built a pipeline
"""


class TestKeywords(unittest.TestCase):
    def test_frequency_ignores_headings(self):
        df = keyword_frequency(TEXT)
        self.assertNotIn("projects", set(df["keyword"]))
        self.assertEqual(df.iloc[0]["keyword"], "built")

    def test_tfidf_columns_and_order(self):
        df = tfidf_keywords(TEXT)
        self.assertEqual(list(df.columns), ["keyword", "tfidf_score", "frequency"])
        self.assertTrue(df["tfidf_score"].is_monotonic_decreasing)

    def test_tfidf_needs_two_lines(self):
        self.assertEqual(len(tfidf_keywords("only one line")), 0)

    def test_repeated_terms_ignore_skills(self):
        words = set(repeated_terms(TEXT, min_count=3)["word"])
        self.assertIn("built", words)
        self.assertNotIn("python", words)

    def test_exclude_terms(self):
        df = keyword_frequency("Aarav Mehta\n- Built things for Aarav", exclude_terms=["aarav"])
        self.assertNotIn("aarav", set(df["keyword"]))

    def test_entities_none_or_dict(self):
        result = extract_entities("Worked at Google in London in 2024")
        self.assertTrue(result is None or isinstance(result, dict))


if __name__ == "__main__":
    unittest.main()
