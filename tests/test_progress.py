"""Tests of the progress tracker.

    python3 -m unittest tests.test_progress
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import progress  # noqa: E402


class Layouts(unittest.TestCase):
    def test_raw_bytes_are_not_known(self):
        self.assertEqual(progress.layout_bytes("s16 x; pad pad02[2]; raw raw04[0x4]; f32 m[3][4]; ptr next"), (60, 56))

    def test_a_bad_field_stops_it(self):
        with self.assertRaises(SystemExit):
            progress.layout_bytes("s16 x; what y")


class Directives(unittest.TestCase):
    def test_plain_numbers_are_not_typed(self):
        self.assertEqual(progress.directive_size("\t.4byte 0x00000001, 0x2"), (8, False))
        self.assertEqual(progress.directive_size("\t.4byte lbl_80300000"), (4, True))

    def test_filler(self):
        self.assertTrue(progress.is_filler({".4byte 0xABABABAB", ".byte 0xAB"}))
        self.assertFalse(progress.is_filler({".4byte 0xABABABAC"}))


class Unread(unittest.TestCase):
    def test_every_row_has_content_and_evidence(self):
        for version in progress.VERSIONS:
            self.assertTrue(all(size > 0 for size in progress.unread_data(version).values()))


if __name__ == "__main__":
    unittest.main()
