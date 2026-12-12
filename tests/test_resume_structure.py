import unittest

from modules.resume_structure import detect_sections, extract_contact_info, section_status

SAMPLE = """Jane Example
jane.example@example.com | +91 98765 43210 | github.com/jane
EDUCATION
B.Tech Computer Science 2022 - 2026
Technical Skills: Python, SQL
PROJECTS
- Built a chatbot
Internships
- Worked at a startup
"""


class TestStructure(unittest.TestCase):
    def test_contact(self):
        info = extract_contact_info(SAMPLE)
        self.assertEqual(info["name"], "Jane Example")
        self.assertEqual(info["email"], "jane.example@example.com")
        self.assertEqual(info["phone"], "+91 98765 43210")
        self.assertEqual(info["github"], "github.com/jane")
        self.assertIsNone(info["linkedin"])

    def test_year_ranges_are_not_phone_numbers(self):
        self.assertIsNone(extract_contact_info("B.Tech 2022 - 2026 2027 2028")["phone"])

    def test_sections_including_inline_header_and_aliases(self):
        sections = detect_sections(SAMPLE)
        self.assertEqual(set(sections), {"Education", "Skills", "Projects", "Experience"})
        self.assertIn("Python, SQL", sections["Skills"])

    def test_section_status(self):
        status = section_status(detect_sections(SAMPLE))
        self.assertTrue(status["Experience"])
        self.assertFalse(status["Certifications"])

    def test_section_header_is_not_a_name(self):
        self.assertIsNone(extract_contact_info("Technical Skills\nPython")["name"])

    def test_missing_everything(self):
        info = extract_contact_info("just some words")
        self.assertTrue(all(v is None for v in info.values()))


if __name__ == "__main__":
    unittest.main()
