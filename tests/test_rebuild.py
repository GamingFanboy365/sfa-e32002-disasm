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

    def test_banner_and_icon(self):
        class Bank:
            pixels = staticmethod(lambda *where: (128, 64, [(10, 200, 30, 255 if y < 40 else 0) for y in range(64) for x in range(128)]))
        class Disc:
            read = staticmethod(lambda path: struct.pack(">1024H", *(0x8000 | i % 300 for i in range(1024))))
        for title, date in r.LABELS.values():
            files = r.label.files(Disc, Bank, title, f"Star Fox Adventures: Dinosaur Planet ({date})", "about")
            data = files["opening.bnr"]
            self.assertEqual((data[:4], len(data)), (b"BNR1", 0x1960))
            self.assertEqual(data[0x1820:0x1840].rstrip(b"\0").decode(), title)
        self.assertEqual(len(files["card/foxicon1.img"]), 0x400)
        self.assertEqual(len(files["card/foxicon.pal"]), 0x200)
        self.assertEqual(set(r.LABELS), set(r.TIERS))
        self.assertRaises(ValueError, r.label.banner, Bank, "x" * 32, "", "")

    def test_header_gives_the_length(self):
        import io
        image = io.BytesIO(bytes(0x434) + struct.pack(">2I", 0x1000, 99) + bytes(0x4000))
        r.label.set_length(image)
        start, length = struct.unpack_from(">2I", image.getvalue(), 0x434)
        self.assertEqual(start + length, len(image.getvalue()))

    def test_hardware_display(self):
        """The test display fits between the program and its data, and rectangles have a colour channel."""
        code = (r.PARTS / "payload_2001.bin").read_bytes()
        self.assertLessEqual(r.LOAD + len(code), r.HWTEST)
        self.assertLessEqual(r.HWTEST + (r.PARTS / "hwtest.bin").stat().st_size, r.ASSETS)
        for name in ("2001", "sw", "dp"):
            source = (r.PARTS / f"payload_{name}.c").read_text()
            self.assertIn("FN(0x80258150, void, u32)(tex == 0);", source)
            self.assertIn("FN(0x80256680, void, u32)(tex != 0);", source)

    def test_repair_of_the_unpacker(self):
        """r7 is set to 0 at the start of the routine that unpacks files, and only if the right program is there."""
        words = [0] * 64
        words[0], words[18], words[36] = 0x100, 0x8004CC40, 0x20
        data = bytearray(struct.pack(">64I", *words) + bytes(0x20))
        struct.pack_into(">I", data, 0x110, 0x39200000)
        dol = r.Dol(data)
        r.repair(dol)
        self.assertEqual(dol.word(0x8004CC50), 0x38E00000)
        self.assertRaises(ValueError, r.repair, dol)
        self.assertIn("repair(dol)", (TOOLS / "dinosaur_planet_gc.py").read_text())

    def test_stop_display_has_two_modes(self):
        quiet, always = r.stop_display(False), r.stop_display(True)
        self.assertEqual(len(quiet), len(always))
        self.assertNotIn(b"HWT1", quiet + always)
        self.assertEqual(sum(a != b for a, b in zip(quiet, always)), 1)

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
