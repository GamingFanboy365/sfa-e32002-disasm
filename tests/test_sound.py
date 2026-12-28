"""Tests of the sound converters with made-up data; no disc image is needed.

    python3 -m unittest tests.test_sound
"""
import array
import io
import json
import random
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from sfa import sound  # noqa: E402
from sfa.disc import Disc  # noqa: E402


def signed4(n):
    return n - 16 if n > 7 else n


def clamp16(n):
    return max(-0x8000, min(0x7FFF, n))


def plain_stream(data, side):
    """A second decoder for .adp, one sample at a time and with all limits."""
    out, new, old = [], 0, 0
    for at in range(0, len(data), 32):
        head = data[at + side]
        k1, k2 = ((0, 0), (60, 0), (115, -52), (98, -55))[head >> 4]
        for b in data[at + 4:at + 32]:
            guess = max(-0x200000, min(0x1FFFFF, (new * k1 + old * k2 + 32) >> 6))
            code = signed4(b >> 4 if side else b & 15)
            old, new = new, (((code << 12) >> (head & 15)) << 6) + guess
            out.append(clamp16(new >> 6))
    return out


def stream_block(rng, filters, shifts):
    left, right = (rng.choice(filters) << 4 | rng.choice(shifts) for _ in range(2))
    return bytes((left, right, left, right)) + bytes(rng.randrange(256) for _ in range(28))


def samples(raw):
    out = array.array("h", raw)
    if sys.byteorder == "big":
        out.byteswap()
    return list(out)


class Streams(unittest.TestCase):
    def check(self, data):
        for side in (0, 1):
            low, high = sound.decode_stream(data, side)
            self.assertEqual([lo | hi << 8 for lo, hi in zip(low, high)], [v & 0xFFFF for v in plain_stream(data, side)])

    def test_quiet(self):
        rng = random.Random(1)
        self.check(b"".join(stream_block(rng, (0, 1, 2, 3), range(6, 13)) for _ in range(100)))

    def test_limits(self):
        rng = random.Random(2)
        self.check(b"".join(stream_block(rng, (0, 1, 2, 3), range(0, 6)) for _ in range(100)))
        self.check((b"\x20\x30" * 2 + b"\x77" * 28) * 30 + (b"\x20\x30" * 2 + b"\x88" * 28) * 30)

    def test_wav(self):
        data = b"\x24\x24\x24\x24" + bytes(i % 16 * 17 for i in range(28))
        file, channels = sound.stream_wav(data)
        self.assertEqual(channels, 1)           # both halves of every byte are the same
        with wave.open(io.BytesIO(file)) as w:
            self.assertEqual((w.getnchannels(), w.getframerate(), w.getnframes()), (1, 48000, 28))
            self.assertEqual(samples(w.readframes(28)), plain_stream(data, 0))
        file, channels = sound.stream_wav(data[:-1] + b"\x01")
        self.assertEqual((channels, len(file)), (2, 44 + 28 * 4))

    def test_unknown_filter(self):
        with self.assertRaises(ValueError):
            sound.decode_stream(b"\x40" * 32, 0)


class Samples(unittest.TestCase):
    def test_dsp(self):
        rng = random.Random(3)
        coefs = tuple(rng.randrange(-2048, 2048) for _ in range(16))
        data = b"".join(bytes([rng.randrange(8) << 4 | rng.randrange(12)] + [rng.randrange(256) for _ in range(7)]) for _ in range(90))
        want, new, old = [], 0, 0
        for at in range(0, len(data), 8):
            scale, k = 1 << (data[at] & 15), data[at] >> 4
            for b in data[at + 1:at + 8]:
                for code in (b >> 4, b & 15):
                    v = (signed4(code) * scale * 2048 + 1024 + coefs[2 * k] * new + coefs[2 * k + 1] * old) >> 11
                    old, new = new, clamp16(v)
                    want.append(new)
        self.assertEqual(list(sound.decode_dsp(data, 1255, coefs)), want[:1255])
        self.assertIn(0x7FFF, want)             # the data reaches the limit, so the slow way was tested too

    def test_vadpcm(self):
        rng = random.Random(4)
        book = [tuple(tuple(rng.randrange(-1500, 1500) for _ in range(8)) for _ in range(2)) for _ in range(2)]
        data = b"".join(bytes([rng.randrange(12) << 4 | rng.randrange(2)] + [rng.randrange(256) for _ in range(8)]) for _ in range(20))
        want = [0, 0]
        for at in range(0, len(data), 9):
            first, second = book[data[at] & 15]
            codes = [signed4(n) << (data[at] >> 4) for b in data[at + 1:at + 9] for n in (b >> 4, b & 15)]
            for half in (codes[:8], codes[8:]):
                s, t = want[-2:]
                want += [clamp16((first[i] * s + second[i] * t + sum(second[i - 1 - j] * half[j] for j in range(i)) + half[i] * 2048) >> 11)
                         for i in range(8)]
        self.assertEqual(list(sound.decode_vadpcm(data, book)), want[2:])

    def test_loop_chunk(self):
        file = sound.wav(b"\0\0" * 10, 22050, 1, 48, (2, 9))
        at = file.index(b"smpl")
        fields = struct.unpack_from("<I15I", file, at + 4)
        self.assertEqual((fields[0], fields[3], fields[4], fields[8]), (60, 1_000_000_000 // 22050, 48, 1))
        self.assertEqual(fields[12:14], (2, 8))     # the last sample of the loop is part of it
        self.assertEqual(struct.unpack_from("<I", file, 4)[0], len(file) - 8)

    def test_macros(self):
        macro = struct.pack(">4I", 0x00012310, 0, 0, 0)
        jump = struct.pack(">4I", 0x00050006, 0, 0, 0)
        pool = {"macros": {5: sound.read_macro(macro), 6: sound.read_macro(jump), 7: sound.read_macro(struct.pack(">2I", 0x00070006, 0))},
                "keymaps": {0x4001: [{"object": 6}]}, "layers": {0x8001: [{"object": 0x4001}, {"object": 7}]}}
        self.assertEqual(sound.samples_of(pool, 0x8001), [0x123])
        self.assertEqual(sound.read_id_list(struct.pack(">5H", 0x8002, 5, 9, 0xFFFF, 1), 0), [2, 3, 4, 5, 9])


def read_midi(data):
    """Returns the ticks per quarter note and for each track a list of (tick, event)."""
    kind, count, division = struct.unpack_from(">3H", data, 8)
    p, tracks = 14, []
    for _ in range(count):
        assert data[p:p + 4] == b"MTrk"
        end = p + 8 + struct.unpack_from(">I", data, p + 4)[0]
        p, tick, events = p + 8, 0, []
        while p < end:
            n = 0
            while True:
                n, p = n << 7 | data[p] & 0x7F, p + 1
                if data[p - 1] < 0x80:
                    break
            tick += n
            size = 3 + data[p + 2] if data[p] == 0xFF else 2 if data[p] & 0xE0 == 0xC0 else 3
            events.append((tick, data[p:p + size]))
            p += size
        assert p == end and events[-1][1] == b"\xff\x2f\0"
        tracks.append(events)
    assert p == len(data)
    return division, tracks


def musyx_song():
    """One track on channel 3: a region of two notes and a change of pitch, then a loop back to it."""
    head = 0x58
    regions = head + 256
    region = regions + 24
    region_list = region + 4
    events = struct.pack(">3I", 8, 0, 0)
    events += struct.pack(">H2B", 0, 0x80 | 100, 0x80 | 7)                          # volume 100
    events += struct.pack(">H2BH", 10, 60, 90, 50) + struct.pack(">H2B", 500, 0, 0)   # a note, then only time
    events += struct.pack(">H2BH", 20, 127, 100, 5) + struct.pack(">H2B", 100, 0xFF, 0xFF)
    pitch = region_list + 4 + len(events)
    wheel = bytes((30, 0x7F)) + bytes((0x81, 0, 0x80 | 1, 0)) + b"\x80\0"          # at 30: -1; at 30 + 256: +256
    channels = pitch + len(wheel)
    events = events[:4] + struct.pack(">I", pitch) + events[8:]
    data = struct.pack(">5I", head, region_list, channels, 0, 0x80000078).ljust(head, b"\0")
    data += struct.pack(">I", regions).ljust(256, b"\0")
    data += struct.pack(">I2B2xh2b", 1000, 9, 0xFF, 0, 2, 0) + struct.pack(">I2B2xhH", 1768, 0xFF, 0xFF, -2, 0)
    data += b"\0" * 4 + struct.pack(">I", region_list + 4) + events + wheel
    return data + b"\x03".ljust(64, b"\xff")


class Songs(unittest.TestCase):
    def test_musyx(self):
        file, info = sound.song_midi(musyx_song(), "test", [dict.fromkeys(("program", "volume", "pan", "reverb", "chorus"), 5)] * 16)
        division, (first, track) = read_midi(file)
        self.assertEqual((division, info["notes"], info["channels"], info["loops"], info["tempo"]), (384, 2, [3], True, 120))
        self.assertIn((0, b"\xff\x51\x03" + (500000).to_bytes(3, "big")), first)
        self.assertIn((0, b"\xc3\x05"), first)
        self.assertIn((1000, b"\xc3\x09"), track)
        self.assertIn((1000, b"\xb3\x07\x64"), track)
        self.assertIn((1010, b"\x93\x3e\x5a"), track)           # 60, raised by 2
        self.assertIn((1060, b"\x83\x3e\x40"), track)
        self.assertIn((1530, b"\x93\x7f\x64"), track)           # not above 127
        self.assertEqual([e for e in track if e[1][0] == 0xE3], [(1030, b"\xe3\x7f\x3f"), (1286, b"\xe3\x7f\x41")])
        self.assertIn((1000, b"\xff\x06\x09loopStart"), track)
        self.assertIn((1768, b"\xff\x06\x07loopEnd"), track)

    def test_compact(self):
        notes = b"\x00\x90\x3c\x64\x10" + b"\x20\x3e\x64\x81\x00"
        body = b"\0\xff\x51\x07\xa1\x20" + b"\0\xff\x2e\0\xff" + b"\0\xb0\x07\x64" + notes
        body += b"\xfe" + struct.pack(">HB", len(notes), len(notes))
        # The distance of a loop holds the byte FE as it is.
        body += b"\x05\xff\x2d\xff\xff\0\0\0\xfe" + b"\x07\x40\x50\x08" + b"\0\xff\x2f"
        file, info = sound.compact_midi(struct.pack(">17I", 68, *[0] * 15, 384) + body)
        division, tracks = read_midi(file)
        self.assertEqual((division, info["notes"], len(tracks)), (384, 5, 2))
        starts = [(t, e[1]) for t, e in tracks[1] if e[0] == 0x90]
        self.assertEqual(starts, [(0, 0x3C), (32, 0x3E), (32, 0x3C), (64, 0x3E), (76, 0x40)])
        self.assertIn((32 + 128, b"\x80\x3e\x40"), tracks[1])

    def test_broken(self):
        song = musyx_song()
        for size in range(0, len(song) - 1, 7):
            with self.assertRaises(sound.BROKEN):
                sound.song_midi(song[:size])


class Speech(unittest.TestCase):
    def test_frames(self):
        head = b"\xff\xf3\x30\xc4"              # MPEG 2 layer III, 24 kbit/s, 22050 Hz, mono
        self.assertEqual(sound.mpeg_frame(head, 0), (78, 576, 22050, 1))
        clip = (head + bytes(74)) * 5
        self.assertEqual(sound.read_clip(clip + b"\xff" * 8), (22050, 1, round(5 * 576 / 22050, 3), 8))
        self.assertIsNone(sound.read_clip(b"rubbish")[0])


class WholeJobs(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name) / "disc"
        self.out = Path(self.folder.name) / "out"

    def tearDown(self):
        self.folder.cleanup()

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def run_all(self):
        disc = Disc(self.root)
        results, covered = [], set()
        for j in sound.jobs(disc):
            covered.update(j.sources)
            try:
                results.append(j.func(disc, self.out, *j.args))
            except ValueError as e:
                results.append(str(e))
        return results, covered

    def test_streams(self):
        block = b"\x24\x23\x24\x23" + bytes(range(28))
        self.put("streams/AA/one.adp", block * 3)
        self.put("streams/AA/two.adp", block * 3)
        self.put("streams/three.adp", block)
        self.put("audio/data/Streams.bin", struct.pack(">H2B16s", 7, 100, 0, b"AA/one") + struct.pack(">H2B16s", 8, 100, 0, b"AA/gone"))
        results, covered = self.run_all()
        self.assertEqual(len(covered), 4)
        self.assertTrue((self.out / "streams/three.wav").exists())
        self.assertEqual((self.out / "streams/AA/one.wav").read_bytes(), (self.out / "streams/AA/two.wav").read_bytes())
        names = json.loads((self.out / "streams/streams.json").read_text())
        self.assertEqual([(e["name"], e["in_game_list"], e["file"]) for e in names],
                         [("AA/one", True, "streams/AA/one.wav"), ("AA/gone", True, None), ("AA/two", False, "streams/AA/two.wav"),
                          ("three", False, "streams/three.wav")])
        self.assertEqual(names[2]["same_as"], ["streams/AA/one.wav"])

    def test_rubbish(self):
        """Files with nothing sensible in them give messages, not crashes."""
        rng = random.Random(5)
        for name in ("streams/a.adp", "audio/starfoxs.sdi", "audio/starfoxs.sam", "audio/starfoxs.pro", "audio/starfoxs.poo", "audio/midi.wad",
                     "SFX.tab", "SFX.bin", "MPEG.tab", "MPEG.bin", "AUDIO.tab", "AUDIO.bin", "musyxbin/x.son"):
            self.put(name, bytes(rng.randrange(256) for _ in range(500)))
        results, covered = self.run_all()
        self.assertEqual(len(covered), 13)
        self.assertGreater(sum(isinstance(r, str) for r in results), 4)


if __name__ == "__main__":
    unittest.main()
