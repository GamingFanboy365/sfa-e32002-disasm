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
        for name, builder in (("payload_sw.bin", spaceworld), ("payload_2001.bin", r)):
            code = (TOOLS / "rebuild" / name).read_bytes()
            self.assertLessEqual(builder.LOAD + len(code), builder.ASSETS)
            magic, *entries = struct.unpack_from(">10I", code)  # both have nine entries or more
            self.assertEqual(magic, builder.MAGIC)
            for entry in entries:
                self.assertTrue(builder.LOAD <= entry < builder.LOAD + len(code), hex(entry))

    def test_added_pictures_get_different_numbers(self):
        land = r.load(TOOLS / "rebuild/land.py")
        def table(*used):
            return struct.pack(">9I", *(0x81000000 if i in used else 0x01000000 for i in range(8)), 0xFFFFFFFF)
        class Disc:
            files = {"a/TEX1.tab": 0, "b/TEX1.tab": 0}
            read = staticmethod({"a/TEX1.tab": table(6), "a/TEX1.bin": b"", "b/TEX1.tab": table(5)}.get)
        bank = land.Bank(Disc, "a")
        self.assertEqual(list(bank.free_numbers(Disc.files)), [4, 3, 2])
        self.assertEqual(list(bank.free_numbers(Disc.files, {"b/TEX1.tab": table(4, 5)})), [3, 2])

    def test_messages(self):
        strings = [b"one\0", b"\xffold words\0", b"three\0"]
        raw = b"".join(strings)
        raw += bytes(-len(raw) & 3)
        data = struct.pack(">I2H", 0, 2, len(raw)) + struct.pack(">2H4BI", 7, 2, 1, 0, 0, 0, 0) + struct.pack(">2H4BI", 9, 1, 1, 0, 0, 0, 0)
        data += struct.pack(">4I", 3, 0, 4, 15) + raw + struct.pack(">I", 0) + b"pictures"
        messages = r.load(TOOLS / "rebuild/messages.py").Messages(data)
        messages.reword(7, b"old words", b"the older words")
        self.assertTrue(messages.replace(9, [b"new"]))
        self.assertRaises(ValueError, messages.reword, 9, b"old words", b"")
        self.assertEqual([t[2] for t in messages.texts], [[b"one\0", b"\xffthe older words\0"], [b"new\0"]])
        self.assertTrue(messages.bytes().endswith(b"pictures"))

    def test_objects_are_added_in_front(self):
        """The program looks for objects without a group only up to the first group."""
        land = r.load(TOOLS / "rebuild/land.py")
        def entry(uid):
            return bytes([0, 1, 6]) + bytes(17) + struct.pack(">I", uid)
        packed = land.zlb(entry(5))
        header = bytearray(0x20)
        struct.pack_into(">H", header, 8, 24)
        struct.pack_into(">H", header, 0x1C, 1)
        part = struct.pack(">4I", land.MAPS_MAGIC, 24, 8, len(packed)) + bytes(16) + packed
        part += bytes(-len(part) & 15)
        tab = [0, 32, 32, 32, 32, 32, 32, 32 + len(part)]
        files = {"MAPS.bin": bytes(header) + part, "MAPS.tab": struct.pack(">8I", *tab)}
        if land.placements(None, 0, files["MAPS.bin"], tab)[0][:24] != entry(5):
            self.fail("the made-up map is wrong")
        new = land.add_object(None, 0, entry(6), files)
        objects = land.placements(None, 0, new["MAPS.bin"], land.words(new["MAPS.tab"]))[0]
        self.assertEqual(objects[:48], entry(6) + entry(5))
        self.assertEqual(struct.unpack_from(">H", new["MAPS.bin"], 8)[0], 48)
        self.assertEqual(struct.unpack_from(">H", new["MAPS.bin"], 0x1C)[0], 2)

    def test_lines_fit_the_window(self):
        places = {c: (0, 0, 0, 10) for c in "abcdefgh"}
        self.assertEqual(spaceworld.wrapped(["abc def gh", "a"], places, 70), "abc def\ngh\na")


if __name__ == "__main__":
    unittest.main()
