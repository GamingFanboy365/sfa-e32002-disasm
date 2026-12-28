"""Tests of the film converters with made-up data; no disc image is needed.

    python3 -m unittest tests.test_video
"""
import struct
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from sfa import disc, video  # noqa: E402


def chunks(data, start, end):
    """The RIFF chunks between two offsets, with lists opened up."""
    out = []
    while start < end:
        name, size = struct.unpack_from("<4sI", data, start)
        if name in (b"RIFF", b"LIST"):
            out += chunks(data, start + 12, start + 8 + size)
        else:
            out.append((name, start, data[start + 8:start + 8 + size]))
        start += 8 + size + (size & 1)
    return out


def check_index(test, data):
    """The RIFF size fits the file and every index entry leads to its chunk."""
    test.assertEqual(struct.unpack_from("<I", data, 4)[0] + 8, len(data))
    movi = data.index(b"movi")
    index = [body for name, _, body in chunks(data, 0, len(data)) if name == b"idx1"][0]
    for name, _, offset, size in struct.iter_unpack("<4s3I", index):
        test.assertEqual(struct.unpack_from("<4sI", data, movi + offset), (name, size))
    return len(index) // 16


# a picture header without contents: a quantization table of no use, then the start of the compressed data
JPEG_HEAD = b"\xff\xdb\0\4\1\2" + b"\xff\xda\0\3\0"


def thp(frames=3, cut=0):
    picture = b"\xff\xd8" + JPEG_HEAD + b"ab\xffcd" + b"\xff\xd9\0\0\0"
    # one frame of ADPCM: factor pair 0 is 1.0 and 0, shift 0, so each sample adds its number to the one before
    factors = struct.pack(">16h", 2048, *[0] * 15)
    sound = struct.pack(">2I", 8, 14) + factors * 2 + struct.pack(">4h", 100, 0, -100, 0) + b"\0" + b"\x1f" * 7 + b"\0" + b"\x11" * 7
    frame = 16 + len(picture) + len(sound)
    head = struct.pack(">4s3If7I", b"THP\0", 0x10000, frame, len(sound), 29.97, frames, frame, frames * frame, 48, 0, 88, 0)
    head += struct.pack(">I", 2) + b"\0\1" + b"\xff" * 14 + struct.pack(">5I", 640, 480, 2, 32000, frames * 14)
    data = head + (struct.pack(">4I", frame, frame, len(picture), len(sound)) + picture + sound) * frames
    return data[:len(data) - cut]


class Pieces:
    """Writes the pieces of an HVQM4 picture."""

    def __init__(self):
        self.done = []

    def add(self, bits=""):
        bits += "0" * (-len(bits) % 8)
        self.done.append(struct.pack(">I", len(bits) // 8) + bytes(int(bits[k:k + 8], 2) for k in range(0, len(bits), 8)))

    def join(self, number, head):
        offsets, p = [], 0
        for piece in self.done:
            offsets.append(p)
            p += len(piece)
        return struct.pack(">I4B", number, 1, 9, 0, 0) + head + struct.pack(f">{len(offsets)}I", *offsets) + b"".join(self.done)


def leaf(value):
    return "0" + format(value & 255, "08b")


def i_picture(number=0):
    """320 x 240, all flat; the first Y mean is 127 + 2 * 20, every other block is the average of its neighbours."""
    p = Pieces()
    p.add(leaf(8))                                          # all blocks are flat
    p.add("1" + leaf(255) + leaf(254))                      # zero runs of 255 (0) and 254 (1)
    p.add()
    p.add()
    # Y: +20, then zeros in runs of a zero and 254 more; the last runs take more than they need, which is harmless
    zeros, bits, runs = 4799, "", ""
    while zeros > 255:
        bits, runs, zeros = bits + "0", runs + "1", zeros - 255
    p.add("1" + leaf(0) + leaf(20) + "1" + bits + "0" * zeros)
    p.add()
    p.add()
    for _ in range(2):
        p.add("0" * 8)
        p.add()
        p.add()
    p.add(runs + "1")
    p.add("1" * 5)
    p.add("1" * 5)
    return p.join(number, struct.pack(">2H", 0, 0))


def p_picture(number=1):
    """Every square comes from 2 pixels further left in the picture before, but the first column stays."""
    p = Pieces()
    for _ in range(13):
        p.add()
    moves = {0: "0", -4: "10", 4: "11"}
    # each move is stored as the change from the last one, in half pixels: 0 for the first square of a row, then -4
    first = moves[0] + moves[-4] + moves[0] * 38
    other = moves[4] + moves[-4] + moves[0] * 38
    p.add("1" + leaf(0) + "1" + leaf(-4) + leaf(4) + first + other * 29)
    p.add("0" * 1200)
    p.add("1" + leaf(255) + leaf(180) + "01" + "0000" + "1")        # way 1 for 4 * 255 + 180 squares
    p.add("1" + "0000" + "1")                                       # all of them only moved
    return p.join(number, b"\0" * 4)


def still_picture(number=1):
    """A P picture without moves: the first Y mean is 127 - 2 * 55, and no other block changes it, not even at the start of a row."""
    p = Pieces()
    p.add(leaf(8))
    for _ in range(3):
        p.add()
    p.add("1" + leaf(0) + leaf(-55) + "1" + "0" * 4799)
    p.add()
    p.add()
    for _ in range(2):
        p.add("0" * 1200)
        p.add()
        p.add()
    p.add()
    p.add()
    p.add("1" + leaf(255) + leaf(180) + "00" + "0000" + "1")        # way 0 for 4 * 255 + 180 squares
    p.add()
    return p.join(number, b"\0" * 4)


def hvqm(groups):
    body, before = b"", 0
    for pictures in groups:
        data = b"".join(struct.pack(">2HI", 1, kind, len(d)) + d for kind, d in pictures)
        body += struct.pack(">5I", before, len(data), len(pictures), 0, 0x1000000) + data
        before = len(data) + 20
    head = b"HVQM4 1.3".ljust(16, b"\0") + struct.pack(">9I2H4B", 0x44, len(body), len(groups), sum(map(len, groups)), 0, 33367, 0, 0, 0,
                                                      320, 240, 2, 2, 0x12, 0)
    return head.ljust(0x44, b"\0") + body


class Films(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.disc, self.out = Path(folder.name) / "disc", Path(folder.name) / "out"
        self.disc.mkdir()

    def run_jobs(self, name, data):
        (self.disc / name).write_bytes(data)
        source = disc.Disc(self.disc)
        jobs = list(video.jobs(source))
        results = [job.func(source, self.out, *job.args) for job in jobs]
        return (self.out / results[0].outputs[0]).read_bytes(), results

    def test_thp(self):
        data, results = self.run_jobs("a.thp", thp())
        self.assertEqual((results[0].state, results[0].note), ("converted", ""))
        self.assertEqual(check_index(self, data), 6)
        parts = chunks(data, 0, len(data))
        pictures = [body for name, _, body in parts if name == b"00dc"]
        self.assertEqual(pictures, [b"\xff\xd8" + video.JFIF + JPEG_HEAD + b"ab\xff\0cd\xff\xd9"] * 3)
        sound = struct.unpack("<28h", [body for name, _, body in parts if name == b"01wb"][0])
        self.assertEqual(sound[::2], (101, 100) * 7)                    # +1, -1, ...
        self.assertEqual(sound[1::2], tuple(range(-99, -85)))
        header = [body for name, _, body in parts if name == b"strh"][0]
        self.assertEqual(struct.unpack_from("<2I", header, 20), (1001, 30000))
        self.assertEqual(struct.unpack_from("<I", header, 32)[0], 3)

    def test_thp_cut(self):
        data, results = self.run_jobs("a.thp", thp(cut=20))
        self.assertIn("stopped at frame 2 of 3", results[0].note)
        self.assertEqual(check_index(self, data), 4)
        with self.assertRaises(ValueError):
            self.run_jobs("a.thp", b"THP\0" + b"\0" * 100)

    def test_adpcm(self):
        self.assertEqual(video.adpcm_channel(b"\x0f\x78" + b"\0" * 6, 3, (0,) * 16, 0, 0), [32767, -32768, 0])
        self.assertEqual(video.adpcm_channel(b"\x10" + b"\0" * 7, 2, (0, 0, 4096, -2048) + (0,) * 12, 20, 10), [30, 40])

    def test_rate(self):
        self.assertEqual(video.frame_rate(1000000 / 33367), Fraction(30000, 1001))
        self.assertEqual(video.frame_rate(25.0), 25)

    def test_smooth(self):
        self.assertEqual(video.smooth_block(100, 100, 100, 100, 100), b"\x64" * 16)
        slope = video.smooth_block(100, 100, 100, 60, 140)              # falls to the left only
        self.assertEqual([slope[k:k + 4] for k in (0, 12)], [slope[:4]] * 2)
        self.assertEqual(sorted(slope[:4]), list(slope[:4]))
        self.assertEqual(sum(slope) / 16, 100)

    def test_hvqm(self):
        decoder = video.HvqmDecoder(320, 240)
        decoder.i_picture(i_picture())
        y, u, v = decoder.planes
        self.assertEqual((len(y), len(u), len(v)), (76800, 19200, 19200))
        self.assertEqual((y[0], y[3], set(u), set(v)), (167, 167, {127}, {127}))
        self.assertEqual(y[4 * 320], 167)
        decoder.p_picture(p_picture())
        moved = decoder.planes[0]
        for row in (0, 100, 239):
            old, new = y[row * 320:row * 320 + 320], moved[row * 320:row * 320 + 320]
            self.assertEqual(new, old[:8] + old[6:318])

    def test_hvqm_still(self):
        decoder = video.HvqmDecoder(320, 240)
        decoder.i_picture(i_picture())
        decoder.p_picture(still_picture())
        self.assertEqual([set(p) for p in decoder.planes], [{17}, {127}, {127}])

    def test_hvqm_film(self):
        group = [(0x10, i_picture(0)), (0x20, p_picture(1))]
        count = video.HVQM_GROUPS_PER_JOB
        data, results = self.run_jobs("b c.h4m", hvqm([group] * (count + 1)))
        self.assertEqual([r.note for r in results], ["", ""])
        self.assertEqual(check_index(self, data), 2 * count + 2)
        pictures = [body for name, _, body in chunks(data, 0, len(data)) if name == b"00db"]
        self.assertEqual(pictures[0], pictures[-2])
        self.assertEqual(pictures[1], pictures[-1])
        self.assertNotEqual(pictures[0], pictures[1])

    def test_hvqm_broken(self):
        good = [(0x10, i_picture(0)), (0x20, p_picture(1))]
        data, results = self.run_jobs("b.h4m", hvqm([good, [good[0], (0x30, b"\0" * 80)]]))
        self.assertIn("group 1: picture 1", results[0].note)
        pictures = [body for name, _, body in chunks(data, 0, len(data)) if name == b"00db"]
        self.assertEqual(pictures[2], pictures[3])
        for bad in (b"HVQM4 1.5" + b"\0" * 80, b"junk"):
            with self.assertRaises(ValueError):
                self.run_jobs("b.h4m", bad)


if __name__ == "__main__":
    unittest.main()
