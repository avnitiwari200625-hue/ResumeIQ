import unittest

from modules.resume_evaluation import MAX_POINTS, count_measurable_lines, evaluate_resume, find_weak_phrases
from modules.resume_structure import detect_sections, extract_contact_info, section_status
from modules.text_preprocessing import clean_text


def evaluate(text):
    text = clean_text(text)
    sections = detect_sections(text)
    return evaluate_resume(text, sections, extract_contact_info(text), section_status(sections))


class TestEvaluation(unittest.TestCase):
    def test_max_points_add_up_to_100(self):
        self.assertEqual(sum(MAX_POINTS.values()), 100)

    def test_measurable_detection(self):
        lines = ["Improved accuracy from 62% to 78%", "Processed 50k+ rows", "Built a website", "Studied in 2024"]
        self.assertEqual(count_measurable_lines(lines), 2)

    def test_weak_phrases(self):
        hits = find_weak_phrases("- Responsible for testing\n- Built an API")
        self.assertEqual([h["phrase"] for h in hits], ["responsible for"])

    def test_empty_like_resume_scores_low_and_never_crashes(self):
        result = evaluate("just a few random words here")
        self.assertLess(result["score"], 15)
        self.assertEqual(result["rating"], "Needs work")
        self.assertTrue(result["suggestions"])

    def test_score_is_sum_of_criteria_and_bounded(self):
        result = evaluate("Name Here\nname@example.com\nSkills\nPython\nProjects\n- Built x\n- Built y\n- Built z\n- Built w")
        self.assertAlmostEqual(result["score"], sum(c["points"] for c in result["criteria"]), places=1)
        self.assertTrue(0 <= result["score"] <= 100)

    def test_repetition_penalty(self):
        text = "Projects\n" + "\n".join(f"- Worked on task number {i} for the team" for i in range(5))
        repetition = next(c for c in evaluate(text)["criteria"] if c["criterion"] == "Repetitive wording")
        self.assertEqual(repetition["points"], 4)   # 10 - 2*(5-2)

    def test_disclaimer_present(self):
        self.assertIn("not an official", evaluate("hello")["disclaimer"])


if __name__ == "__main__":
    unittest.main()
