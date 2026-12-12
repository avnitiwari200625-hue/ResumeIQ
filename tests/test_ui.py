import unittest

from modules import ui

EVIL = '<script>alert(1)</script> "quoted" $5 & $6'


class TestUI(unittest.TestCase):
    def test_untrusted_text_is_escaped_everywhere(self):
        outputs = [
            ui.chips([EVIL]), ui.stat_card(EVIL, EVIL, EVIL), ui.kv_table([(EVIL, EVIL)]),
            ui.bar_list([(EVIL, 3)]), ui.donut({EVIL: 2}), ui.numbered_tips([EVIL]),
            ui.criterion_row(EVIL, 3, 10, EVIL), ui.progress(EVIL, 50), ui.user_card(EVIL, EVIL),
            ui.card(EVIL, ui.chips([EVIL]), EVIL), ui.empty_state(EVIL, EVIL), ui.steps([(EVIL, EVIL)]),
        ]
        for out in outputs:
            self.assertNotIn("<script", out)
            self.assertNotIn("$", out)          # '$' would start LaTeX in Streamlit markdown

    def test_components_are_single_line(self):
        for out in (ui.hero("a", "b", "c"), ui.banner("t", "s"), ui.score_ring(70, "Good"),
                    ui.donut({"a": 1, "b": 2}), ui.login_brand_panel(), ui.steps([("a", "b")]),
                    ui.grid([ui.stat_card("l", 1)], 3), ui.user_card("Ann", "a@b.com")):
            self.assertNotIn("\n", out)

    def test_score_ring_colour_follows_rating(self):
        self.assertIn("#16A34A", ui.score_ring(90, "Strong"))
        self.assertIn("#DC2626", ui.score_ring(20, "Needs work"))

    def test_numbers_are_clamped(self):
        self.assertIn("width:100.0%", ui.progress("x", 250))
        self.assertIn("width:0.0%", ui.progress("x", -5))
        self.assertIn("width:0.0%", ui.progress("x", "not a number"))

    def test_empty_inputs_do_not_crash(self):
        self.assertIn("No data", ui.bar_list([]))
        self.assertIn("Nothing to show", ui.donut({"a": 0}))
        self.assertIn("None", ui.chips([]))
        self.assertIn("Nothing detected", ui.chip_groups({"A": []}))

    def test_bar_widths_scale_to_largest(self):
        out = ui.bar_list([("a", 10), ("b", 5)])
        self.assertIn("width:100.0%", out)
        self.assertIn("width:50.0%", out)

    def test_only_https_profile_pictures(self):
        self.assertIsNone(ui.safe_image_url("http://x.com/a.png"))
        self.assertIsNone(ui.safe_image_url('https://x.com/a.png" onerror="x'))
        self.assertIsNone(ui.safe_image_url("javascript:alert(1)"))
        self.assertEqual(ui.safe_image_url("https://lh3.googleusercontent.com/a"), "https://lh3.googleusercontent.com/a")
        self.assertIn("riq-avatar", ui.user_card("Ann", "", "http://bad"))     # falls back to the initial
        self.assertNotIn("<img", ui.user_card("Ann", "", "http://bad"))


if __name__ == "__main__":
    unittest.main()
