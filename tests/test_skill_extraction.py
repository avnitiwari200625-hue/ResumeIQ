import unittest

from modules.career_analysis import load_career_skills
from modules.skill_extraction import category_counts, extract_skills, load_skill_dictionary


def names(text):
    return {s["skill"] for s in extract_skills(text)}


class TestSkillExtraction(unittest.TestCase):
    def test_java_is_not_found_inside_javascript(self):
        self.assertEqual(names("Experienced in JavaScript"), {"JavaScript"})

    def test_sql_is_not_found_inside_mysql(self):
        self.assertEqual(names("MySQL database"), {"MySQL"})

    def test_aliases_are_counted_once(self):
        skills = extract_skills("React.js and ReactJS and React")
        self.assertEqual(len(skills), 1)
        self.assertEqual(skills[0]["mentions"], 3)

    def test_special_characters(self):
        self.assertEqual(names("C++, C# and CI/CD pipelines"), {"C++", "C#", "CI/CD"})

    def test_case_insensitive(self):
        self.assertIn("Python", names("PYTHON programming"))

    def test_no_skills(self):
        self.assertEqual(extract_skills("I enjoy cooking and football"), [])

    def test_each_skill_in_exactly_one_category(self):
        seen = set()
        for skills in load_skill_dictionary().values():
            for skill in skills:
                self.assertNotIn(skill, seen)
                seen.add(skill)

    def test_career_fields_only_use_dictionary_skills(self):
        known = {s for group in load_skill_dictionary().values() for s in group}
        for field, groups in load_career_skills().items():
            for skill in groups["core"] + groups["good_to_have"]:
                self.assertIn(skill, known, f"{skill} in {field} is not in the skill dictionary")

    def test_category_counts_lists_every_category(self):
        counts = category_counts(extract_skills("Python and MySQL"))
        self.assertEqual(set(counts), set(load_skill_dictionary()))
        self.assertEqual(counts["Databases"], 1)


if __name__ == "__main__":
    unittest.main()
