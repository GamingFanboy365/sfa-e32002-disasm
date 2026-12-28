"""Tests for tools/rebuild_2001.py without a disc. Run from the repository root:

    python3 -m unittest tests.test_rebuild
"""
import struct
import subprocess
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS))
import rebuild_2001 as r  # noqa: E402

spaceworld = r.load(TOOLS / "rebuild/spaceworld.py")


class Rebuild(unittest.TestCase):
    def test_tiers_name_features_that_exist(self):
        for tier, (_, features) in r.TIERS.items():
            self.assertTrue(features, tier)
            self.assertLessEqual(set(features), set(r.FEATURES), tier)

    def test_spaceworld_stands_alone(self):
        run = subprocess.run([sys.executable, str(TOOLS / "rebuild_2001.py"), "a", "b", "--tier", "spaceworld2001", "--with", "hud"],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("cannot be combined", run.stderr)

    def test_added_program_fits(self):
        code = (TOOLS / "rebuild/payload_sw.bin").read_bytes()
        self.assertLessEqual(spaceworld.LOAD + len(code), spaceworld.ASSETS)
        magic, *entries = struct.unpack_from(">10I", code)
        self.assertEqual(magic, spaceworld.MAGIC)
        for entry in entries:
            self.assertTrue(spaceworld.LOAD <= entry < spaceworld.LOAD + len(code), hex(entry))

    def test_lines_fit_the_window(self):
        places = {c: (0, 0, 0, 10) for c in "abcdefgh"}
        self.assertEqual(spaceworld.wrapped(["abc def gh", "a"], places, 70), "abc def\ngh\na")


if __name__ == "__main__":
    unittest.main()
