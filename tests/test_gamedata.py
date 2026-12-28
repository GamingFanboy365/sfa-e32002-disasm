"""Tests for tools/sfa/gamedata.py with made-up data. Run from the repository root:

    python3 -m unittest tests.test_gamedata
"""
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from sfa import gamedata as g  # noqa: E402
from sfa.job import EMPTY  # noqa: E402


class FakeDisc:
    def __init__(self, **files):
        self.data = {k.replace("__", "."): v for k, v in files.items()}
        self.files = {k: (0, len(v)) for k, v in self.data.items()}

    def read(self, path, start=0, size=None):
        return self.data[path][start:None if size is None else start + size]


def event(kind, delay, param):
    return struct.pack(">2BH", kind, delay, param & 0xFFFF)


def key(value, mode, channel, frame):
    return struct.pack(">f2Bh", value, mode, channel, frame)


EVENTS = event(0xFF, 0, 99) + event(2, 5, 0x3004) + event(0xB, 0, 1) + struct.pack(">I", 30 << 16 | 2 << 6 | 1)
KEYS = key(1.5, 4 << 2 | 1, 11, 10) + key(0.1, 2, 3, 20)
BODY = EVENTS + KEYS


class Curves(unittest.TestCase):
    def check(self, curve):
        length, animation, block = curve["events"]
        self.assertEqual((length["event"], length["param"]), ("length", 99))
        self.assertEqual((animation["event"], animation["delay"], animation["animation"], animation["blend"]), ("animation", 5, 4, 3))
        self.assertEqual(block["words"], [{"do": "jump_if", "arg": 2, "value": 30}])
        self.assertEqual(curve["channels"], {"z": [[10, 1.5, "linear", 4]], "opacity": [[20, 0.1, "step", 0]]})

    def test_new_format(self):
        stub = bytes(4) + bytes.fromhex("FF00FFC4")
        data = stub + b"SEQB" + struct.pack(">2H", len(BODY), 4) + BODY
        tab = struct.pack(">5I", 0, 1 << 31 | 8, len(data), g.END, g.END)
        curves, bad = g.read_curves(tab, data)
        self.assertEqual((list(curves), bad), ([1], []))
        self.check(curves[1])

    def test_wrong_size_is_reported(self):
        data = b"SEQB" + struct.pack(">2H", 0x7084, 4) + BODY
        curves, bad = g.read_curves(struct.pack(">3I", 1 << 31, len(data), g.END), data)
        self.assertEqual(curves[0]["size_field"], 0x7084)
        self.assertEqual(len(bad), 1)

    def test_old_format(self):
        tab = struct.pack(">2HI", 0, 0, 0) + struct.pack(">2HI", len(BODY), 4, 0) + b"\xFF" * 8
        curves, bad = g.read_curves(tab, BODY)
        self.assertEqual((list(curves), bad), ([1], []))
        self.check(curves[1])

    def test_sequences(self):
        data = struct.pack(">I2H", 0, 0x2000, 0xFFFF) + struct.pack(">I2H", 0, 0x4000, 7) + struct.pack(">I2H", 0, 0, 0xFFFE)
        rows = g.read_sequences(struct.pack(">3H", 0, 2, 3), data, {7: "Tree"})
        self.assertEqual([[a["name"] for a in r["actors"]] for r in rows], [["(the object that starts it)", "Tree"], ["(camera)"]])
        self.assertTrue(rows[0]["actors"][1]["use_existing_object"])
        self.assertEqual(g.curve_owners(rows, [40, 50]), {40: (0, 0, "(the object that starts it)"), 41: (0, 1, "Tree"), 50: (1, 0, "(camera)")})


class Grids(unittest.TestCase):
    def grid(self):
        """One layer (number 5) with group 0 (cells 0-3) and one in the second half."""
        mask = bytearray(32)
        mask[0], mask[16] = 1, 2
        groups = bytes([1, 0, 0, 0]) + bytes([0, 0, 0, 0xC0])
        at = 0x2C
        head = struct.pack(">I3i7I", 0, 5, 0, 6, 0, at + 32, at + 32, at + 40, 0, at, at)
        return head + mask + groups + bytes([0, 1 << 4, 0])

    def test_voxels(self):
        d = g.read_voxels(self.grid())
        self.assertEqual((d["low"], d["high"]), (5, 6))
        self.assertEqual(d["layers"][5], {0: "1" + "." * 63, 35: "." * 7 + "3" + "." * 56})

    def test_containers(self):
        grid = self.grid()
        stored = struct.pack("<IB", len(grid), 8) + grid
        packer = zlib.compressobj(wbits=-15)
        packed = struct.pack("<IB", len(grid), 9) + packer.compress(grid) + packer.flush()
        self.assertEqual(g.rare_block(packed), grid)
        padded = stored + bytes(-len(stored) % 16)
        empty = struct.pack(">2I", g.END, g.END)
        self.assertEqual([b for _, b in g.voxel_blocks(empty, padded + packed + bytes(16))], [grid, grid])
        tab = struct.pack(">4I", 0, 0, len(padded), g.END)
        self.assertEqual(list(g.voxel_blocks(tab, padded)), [(1, grid)])
        with self.assertRaises(ValueError):
            g.rare_block(struct.pack("<IB", 5, 7) + b"abcde")


class Tables(unittest.TestCase):
    def test_state_machine(self):
        d = struct.pack(">4H", 2, 2, 1, 1) + struct.pack(">3H", 0, 1, 0) + bytes(2) + struct.pack(">f", 2.5) + struct.pack(">3I", 1, 2, 3)
        r = g.read_state_machine(d)
        self.assertEqual((r["states"], r["floats"], r["program"], r["list_program"]), ([0, 1], [2.5], ["00000001", "00000002"], ["00000003"]))

    def test_n64_text(self):
        text = struct.pack(">2H", 0, 7) + b"Hello\0You\0"
        tab = struct.pack(">2HI", 1, 2, 0) + bytes([0, 2]) + struct.pack(">2H", 0, len(text)) + struct.pack(">2H", 0, 0)
        self.assertEqual(g.read_n64_text(tab, text), [{"language": "English", "texts": [{"text": 1, "strings": ["Hello", "You"], "codes": [0, 7]}]}])

    def test_japanese_has_an_extra_byte(self):
        raw = "日本語".encode("cp932")
        stored = b"".join(b"\x81" + bytes([v]) if v >= 0xA0 else bytes([v]) for v in raw)
        self.assertEqual(g.decode_text(stored, "Japanese"), "日本語")

    def test_definition_lists(self):
        d = bytearray(0x80)
        d[0x58:0x5D] = b"Crate"
        struct.pack_into(">I", d, 0x20, 0x70)
        struct.pack_into(">hHhh", d, 0x70, 12, 4, 6, -1)
        self.assertEqual(g.definition_lists([0, 0x80], bytes(d), 0x20), [(0, "Crate", 12, 4, 6)])
        self.assertEqual(g.read_animation_events(struct.pack(">3H", 3 << 9 | 256, 1, 0xFFFF)), [{"event": 3, "time": 0.5}, {"event": 0, "time": 0.002}])

    def test_fonts(self):
        f = bytearray(b"\xFF" * 0x8C0)
        f[:0x28] = b"Font".ljust(0x20, b"\0") + struct.pack(">4h", 0, 16, 6, 32)
        f[0x40:0x42] = struct.pack(">H", 99)
        f[0xC0:] = bytes(0x800)
        f[0xC0 + 8 * 65:0xC8 + 8 * 65] = bytes(range(1, 9))
        font, = g.read_fonts(struct.pack(">I", 1) + bytes(f))
        self.assertEqual((font["name"], font["line_height"], font["pictures"], list(font["glyphs"])), ("Font", 16, [99], ["41"]))

    def test_modules(self):
        def module(size):
            head = struct.pack(">3I2H", 0x24, 0x30, g.END, 1, 0) + struct.pack(">5I", 0, 8, 0, 16, 0)
            return (head + b"\x27" * size).ljust((len(head) + size + 15) & ~15, b"\x27")
        found = g.split_modules(module(28) + module(60))
        self.assertEqual([(f[0], f[-1]) for f in found], [(0, 0x40), (0x40, 0xA0)])

    def test_floats_are_short_and_exact(self):
        self.assertEqual(g.f32(struct.unpack(">f", struct.pack(">f", 0.1))[0]), 0.1)
        self.assertEqual(g.f32(float("nan")), "nan")

    def test_broken_table(self):
        with self.assertRaises(ValueError):
            g.cut([0, 8], b"1234")


class Pictures(unittest.TestCase):
    def test_formats(self):
        self.assertEqual(g.n64_pixels(1, 1, 1, bytes.fromhex("F801") + bytes(6)), bytes([255, 0, 0, 255]))
        self.assertEqual(g.n64_pixels(5, 1, 1, b"\xF0" + bytes(7)), bytes([255, 255, 255, 0]))
        self.assertEqual(g.n64_pixels(2, 1, 2, b"\x10" + bytes(7) + b"\x20" + bytes(7), flip=True)[::4], b"\x20\x10")
        with self.assertRaises(ValueError):
            g.n64_pixels(2, 64, 64, bytes(10))


class Jobs(unittest.TestCase):
    def test_every_file_has_a_job(self):
        disc = FakeDisc(BIN=b"", trexboss=b"\x1A", FRONT__bin=b"\xFF\xFF", AMAP__BIN__changed=bytes.fromhex("3A5338D3"),
                        MODELIND__bin=bytes(4), thefront=struct.pack(">2I", 1 << 28, 1 << 28 | 32) + b"\x1A", out=b"line\r\n",
                        DB_PALETTES=bytes(32))
        disc.files["a/MODELIND.bin"], disc.data["a/MODELIND.bin"] = (0, 4), bytes(4)
        jobs = list(g.jobs(disc))
        self.assertEqual({s for j in jobs for s in j.sources}, set(disc.files))
        with tempfile.TemporaryDirectory() as out:
            results = {j.sources[0]: j.func(disc, Path(out), *j.args) for j in jobs}
            for r in results.values():
                self.assertTrue(all((Path(out) / o).is_file() for o in r.outputs))
            self.assertEqual({k for k, r in results.items() if r.state == EMPTY}, {"BIN", "trexboss", "FRONT.bin"})
            self.assertEqual(json.loads((Path(out) / "data/changed.json").read_text())["AMAP.BIN.changed"][:10], "2001-01-03")

    def test_joined_tables_and_ready_made_save(self):
        joined = struct.pack(">947H", *range(947)) + b"\x05" + struct.pack(">1160I", *range(1160)) + b"\x1A"
        game = bytearray(0x1800)
        game[13:15], game[0x2F7] = bytes((12, 16)), 1
        struct.pack_into(">3f2b", game, 0x16E4, 1.5, -2, 3, 4, -1)
        game[0x13D4 + 2] = 0b100
        with tempfile.TemporaryDirectory() as out:
            disc = FakeDisc(dfpbot=joined, SAVEGAME__bin=bytes(game))
            g.damaged_copy(disc, Path(out), "dfpbot")
            g.ready_made_save(disc, Path(out), "SAVEGAME.bin")
            sequences, grids = json.loads((Path(out) / "data/dfpbot.json").read_text())
            self.assertEqual((sequences["size"], sequences["cut_at_1A"], sequences["values"][-1], sequences["rest"]), (1895, True, "03b2", "05"))
            self.assertEqual((grids["table"], grids["cut_at_1A"], grids["values"][-1]), ("VOXMAP", False, "00000487"))
            made = json.loads((Path(out) / "data/SAVEGAME.json").read_text())
            self.assertEqual(made["sabre"]["health"], 12)
            self.assertEqual(made["sabre"]["highest_health"], 16)
            self.assertEqual((made["sabre"]["position"], made["sabre"]["layer"], made["character"]), ([1.5, -2.0, 3.0], -1, 1))
            self.assertEqual(made["bits_set_in_flag_bank"]["1"], [18])

    def test_empty_means_empty(self):
        with self.assertRaises(ValueError):
            g.nothing(FakeDisc(BIN=b"text"), None, "BIN", "")


if __name__ == "__main__":
    unittest.main()
