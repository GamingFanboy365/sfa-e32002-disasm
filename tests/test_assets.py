"""Tests of the asset readers with made-up data; no disc image is needed.

    python3 -m unittest tests.test_assets
"""
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from sfa import audio, blocks, disc, gametext, objects, tables, textures  # noqa: E402


def zlb(data):
    packed = zlib.compress(data)
    return b"ZLB\0" + struct.pack(">3I", 1, len(data), len(packed)) + packed


class Blocks(unittest.TestCase):
    def test_zlb(self):
        block = zlb(b"hello" * 9)
        self.assertEqual(blocks.unpack(b"??" + block, 2), (b"hello" * 9, len(block)))

    def test_lzo(self):
        # four literals, a match of 8 bytes at distance 4, end mark
        stream = bytes([17 + 4]) + b"abcd" + bytes([32 + 6, 3 << 2, 0]) + b"\x11\0\0"
        self.assertEqual(blocks.lzo1x(stream), b"abcd" * 3)
        block = b"LZOn" + struct.pack(">3I", 0x2FF171, 12, len(stream)) + stream
        self.assertEqual(blocks.unpack(block)[0], b"abcd" * 3)

    def test_lzo_rejects_bad_distance(self):
        with self.assertRaises(ValueError):
            blocks.lzo1x(bytes([17 + 4]) + b"abcd" + bytes([32 + 6, 9 << 2, 0]) + b"\x11\0\0")

    def test_facefeed(self):
        inner = zlb(b"map" * 20)
        head = struct.pack(">6I", 0xFACEFEED, 60, 8, len(inner), 0x18, 0x24)
        self.assertEqual(blocks.unpack(head + b"\x11" * 4 + b"\x22" * 4 + inner)[0], b"map" * 20)

    def test_other_data(self):
        self.assertEqual(blocks.unpack(b"nothing here at all"), (None, 0))


class Textures(unittest.TestCase):
    def test_rgb5a3(self):
        tile = struct.pack(">16H", 0xFFFF, 0x7F00, 0x0F00, *[0x8000] * 13)
        rgba = textures.decode(5, 4, 4, tile)
        self.assertEqual(rgba[:12], bytes((255, 255, 255, 255, 255, 0, 0, 255, 255, 0, 0, 0)))

    def test_i4_tiles_and_crop(self):
        tiles = b"\xF0" + bytes(31) + b"\x0F" + bytes(31)
        rgba = textures.decode(0, 10, 2, tiles)
        self.assertEqual(len(rgba), 10 * 2 * 4)
        self.assertEqual([rgba[4 * x] for x in range(10)], [255, 0, 0, 0, 0, 0, 0, 0, 0, 255])

    def test_cmpr(self):
        block = struct.pack(">HHI", 0xF800, 0x001F, 0x1B000000)     # red, blue, two mixes in the first row
        rgba = textures.decode(14, 8, 8, block * 4)
        self.assertEqual(rgba[:16], bytes((255, 0, 0, 255, 0, 0, 255, 255, 170, 0, 85, 255, 85, 0, 170, 255)))

    def test_png(self):
        image = textures.png(2, 1, bytes(range(8)))
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
        at = image.index(b"IDAT")
        size = struct.unpack(">I", image[at - 4:at])[0]
        self.assertEqual(zlib.decompress(image[at + 4:at + 4 + size]), b"\0" + bytes(range(8)))


class Text(unittest.TestCase):
    def test_file(self):
        # the argument of the size character has zero bytes, which must not end the string
        strings = "A".encode() + "\uF8F4".encode() + b"\0\x64" + b"B\0"
        data = struct.pack(">I", 1) + struct.pack(">I2H4b4B", 0x41, 3, 5, 0, 1, 0, 0, 7, 8, 0, 0)
        data += struct.pack(">2H", 1, len(strings)) + struct.pack(">2H4BI", 42, 1, 0, 0, 0, 0, 0)
        data += struct.pack(">2I", 1, 0) + strings
        data += struct.pack(">I", 4) + b"\xEE" * 4 + struct.pack(">4H", 2, 4, 8, 8) + bytes(32) + bytes(8)
        t = gametext.parse(data)
        self.assertEqual(t["end"], len(data))
        self.assertEqual(t["texts"][0]["id"], 42)
        self.assertEqual(gametext.plain(t["texts"][0]["phrases"][0]), "AB")
        self.assertEqual(len(t["textures"]), 1)


class Tables(unittest.TestCase):
    def test_placements(self):
        one = struct.pack(">hB5x3fI", 5, 7, 1.0, 2.0, 3.0, 99) + b"\1\2\3\4"
        two = struct.pack(">hB5x3fI", 6, 6, 0, 0, 0, 100)
        got = objects.read_placements(one + two)
        self.assertEqual([(p["type"], p["uid"]) for p in got], [(5, 99), (6, 100)])
        self.assertEqual(got[0]["params"], "01020304")

    def test_bits(self):
        self.assertEqual(tables.read_bits(struct.pack(">H2B", 17, 0x80 | 3, 0)),
                         [{"bit": 0, "area": 2, "start": 17, "size": 4, "flag": 0, "extra": 0}])

    def test_warp_finds_map(self):
        world = tables.read_world(struct.pack(">6h", 10, -2, 0, 0, -1, -1) + struct.pack(">6h", 0, 0, 0, -1, 0, 0))
        maps = [{"width": 2, "depth": 1, "origin_x": 1, "origin_z": 0}]
        grids = {0: [None, (3, 0, 0)]}
        self.assertEqual(tables.maps_at(10 * 640 + 5, -2 * 640 + 5, 0, world, maps, grids), [0])
        self.assertEqual(tables.maps_at(9 * 640 + 5, -2 * 640 + 5, 0, world, maps, grids), [])
        self.assertEqual(tables.maps_at(10 * 640 + 5, -2 * 640 + 5, 1, world, maps, grids), [])

    def test_block_file_skips_five(self):
        self.assertEqual([tables.block_file(i) for i in (0, 4, 5)], [0, 4, 6])


class Audio(unittest.TestCase):
    def test_wad(self):
        data = struct.pack(">3I", 3, 5, 0) + bytes(20) + b"abc" + bytes(29) + b"defgh"
        self.assertEqual([data[o:o + n] for o, n in audio.read_wad(data)], [b"abc", b"defgh"])
        with self.assertRaises(ValueError):
            audio.read_wad(data[:-1])

    def test_streams(self):
        self.assertEqual(audio.read_streams(struct.pack(">HBB16s", 7, 100, 0, b"CC/queen"))[0]["name"], "CC/queen")
        self.assertEqual(audio.stream_seconds(32 * 48000), 28)

    def test_sound_picks(self):
        record = struct.pack(">H4B2H6H6BH2B", 9, 80, 0, 0, 0, 50, 200, 11, 12, 0, 0, 0, 0, 60, 40, 0, 0, 0, 0, 100, 0, 0)
        got = audio.read_sfx(record)[0]
        self.assertEqual((got["id"], got["sounds"], got["weights"]), (9, [11, 12], [60, 40]))


class Image(unittest.TestCase):
    def test_file_system(self):
        names = b"dir\0a.bin\0b.bin\0"
        fst = struct.pack(">3I", 1 << 24, 0, 4) + struct.pack(">3I", 1 << 24, 0, 3)
        fst += struct.pack(">3I", 4, 0x800, 3) + struct.pack(">3I", 10, 0x804, 2) + names
        image = bytearray(0x2480)
        struct.pack_into(">3I", image, 0x420, 0x500, 0x600, len(fst))
        image[0x1C:0x20] = b"\xC2\x33\x9F\x3D"
        image[0x600:0x600 + len(fst)] = fst
        image[0x800:0x806] = b"onetw!"
        image[0x804:0x806] = b"hi"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "x.iso"
            path.write_bytes(image)
            d = disc.Disc(path)
            self.assertEqual({p: s for p, (_, s) in d.files.items()}, {"dir/a.bin": 3, "b.bin": 2})
            self.assertEqual((d.read("dir/a.bin"), d.read("b.bin")), (b"one", b"hi"))


if __name__ == "__main__":
    unittest.main()
