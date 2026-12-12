import unittest

from modules.text_preprocessing import clean_text, preprocess, tokenize


class TestPreprocessing(unittest.TestCase):
    def test_tokenize_keeps_special_skill_tokens(self):
        tokens = tokenize("C++, C# and Node.js developer. Python.")
        for expected in ("c++", "c#", "node.js", "python"):
            self.assertIn(expected, tokens)

    def test_preprocess_removes_stop_words_and_numbers(self):
        tokens = preprocess("I built the model in 2024 using Python and 95 samples")
        self.assertIn("built", tokens)
        self.assertNotIn("the", tokens)
        self.assertNotIn("2024", tokens)

    def test_clean_text_normalises_bullets(self):
        raw = "Projects\n\u2022 Built a model\n\u2022\nTrained a classifier\n"
        cleaned = clean_text(raw)
        self.assertIn("- Built a model", cleaned)
        self.assertIn("- Trained a classifier", cleaned)

    def test_clean_text_merges_wrapped_bullet(self):
        raw = "\u2022 Built a pipeline that cleans\nraw data from many sources"
        self.assertEqual(clean_text(raw), "- Built a pipeline that cleans raw data from many sources")

    def test_symbol_font_and_control_char_bullets(self):
        for glyph in ("\uf0b7", "\x7f", "\u25aa"):
            cleaned = clean_text(f"Projects\n{glyph} Built a model\n{glyph} Trained a classifier")
            self.assertEqual(cleaned, "Projects\n- Built a model\n- Trained a classifier", repr(glyph))

    def test_clean_text_empty(self):
        self.assertEqual(clean_text(""), "")


if __name__ == "__main__":
    unittest.main()
