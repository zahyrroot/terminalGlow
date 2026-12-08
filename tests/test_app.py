import importlib.util
import unittest
from pathlib import Path

APP = Path(__file__).parents[1] / "terminalglow" / "app.py"
spec = importlib.util.spec_from_file_location("terminalglow_app", APP)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class TerminalGlowTests(unittest.TestCase):
    def test_name_is_uppercased(self):
        self.assertEqual(mod.clean_name("Mehdi"), "MEHDI")

    def test_name_is_sanitized(self):
        self.assertEqual(mod.clean_name("Ali!@#"), "ALI")

    def test_logo_is_nine_lines(self):
        lines = mod.logo_lines("MEHDI")
        self.assertEqual(len(lines), 9)
        self.assertTrue(any("█" in line for line in lines))

    def test_all_glyphs_have_seven_rows(self):
        self.assertTrue(all(len(glyph) == 7 for glyph in mod.FONT.values()))

    def test_block_replacement_does_not_duplicate(self):
        first = mod.replace_block("profile", "BEGIN", "END", "BEGIN\\nvalue\\nEND")
        second = mod.replace_block(first, "BEGIN", "END", "BEGIN\\nnew\\nEND")
        self.assertEqual(second.count("BEGIN"), 1)
        self.assertIn("new", second)
        self.assertNotIn("value", second)

    def test_system_metrics_do_not_crash(self):
        self.assertIsInstance(mod.uptime(), str)
        self.assertIsInstance(mod.local_ip(), str)

if __name__ == "__main__":
    unittest.main()
