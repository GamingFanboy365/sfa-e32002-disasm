"""Tests of the extractor with a made-up disc folder; no disc image is needed.

    python3 -m unittest tests.test_extract
"""
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import extract  # noqa: E402
from sfa import pictures, usage  # noqa: E402
from sfa.disc import Disc  # noqa: E402
from sfa.job import CONVERTED, Job, Result, save  # noqa: E402


def shout(disc, out, path):
    return Result(CONVERTED, [save(out, f"loud/{path}", disc.read(path).upper())])


def fail(disc, out, path):
    raise ValueError(f"{path} is broken")


class Runner(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "in").mkdir()
        (self.root / "in/a.txt").write_bytes(b"abc")
        (self.root / "out").mkdir()
        self.disc = Disc(self.root / "in")

    def run_jobs(self, jobs):
        return {job.sources[0] + job.kind: result for job, result in extract.run(jobs, self.disc, self.root / "out", 1)}

    def test_a_broken_file_does_not_stop_the_rest(self):
        done = self.run_jobs([Job("x", fail, ("a.txt",), ("a.txt",)), Job("y", shout, ("a.txt",), ("a.txt",))])
        self.assertEqual((done["a.txtx"].state, done["a.txty"].state), (extract.FAILED, CONVERTED))
        self.assertIn("a.txt is broken", done["a.txtx"].note)
        self.assertIn("a.txt is broken", (self.root / "out/errors.txt").read_text())
        self.assertEqual((self.root / "out/loud/a.txt").read_bytes(), b"ABC")

    def test_old_error_list_goes_away(self):
        (self.root / "out/errors.txt").write_text("old")
        self.run_jobs([Job("y", shout, ("a.txt",), ("a.txt",))])
        self.assertFalse((self.root / "out/errors.txt").exists())

    def test_raw_copy(self):
        self.assertEqual(extract.copy_raw(self.disc, self.root / "out", "a.txt").outputs, ["raw/a.txt"])
        self.assertEqual((self.root / "out/raw/a.txt").read_bytes(), b"abc")


class Pictures(unittest.TestCase):
    def test_grey_frame_buffer(self):
        self.assertEqual(pictures.ycbcr_rows(bytes((235, 128, 16, 128))), bytes((255, 255, 255, 255, 0, 0, 0, 255)))

    def test_storyboard(self):
        body = struct.pack(">2H", 8, 1) + sum(v << 3 * i for i, v in enumerate((7, 0, 0, 0, 0, 0, 0, 7))).to_bytes(3, "little")
        pack = zlib.compressobj(wbits=-15)
        entry = len(body).to_bytes(4, "little") + b"\x09" + pack.compress(body) + pack.flush()
        self.assertEqual(pictures.storyboard(entry), (8, 1, b"\xFF\0\0\0\0\0\0\xFF"))


class Usage(unittest.TestCase):
    def test_reasons(self):
        dol = bytearray(0x100 + 0x400)      # one section, which holds the file table
        base = usage.ROOT_TABLE[0]
        struct.pack_into(">I", dol, 0, 0x100)
        struct.pack_into(">I", dol, 0x48, base)
        struct.pack_into(">I", dol, 0x90, 0x400)
        for i in range(usage.ROOT_TABLE[1]):
            struct.pack_into(">I", dol, 0x100 + 4 * i, base + 0x200)
        dol[0x300:0x309] = b"MAPS.bin\0"
        names = ("MAPS.bin", "OLD.bin", "MAPS.bin.changed", "mod3.tab", "warlock/mod3.zlb.bin", "warlock/mod3.lzo.bin", "frontend/TEX0.bin",
                 "streams/A/yes.adp", "streams/A/no.adp")

        class Fake:
            files = dict.fromkeys(names)

            def read(self, path):
                return bytes(dol) if path == "sys/main.dol" else struct.pack(">HBB16s", 1, 0, 0, b"a/YES")
        found = usage.unused_files(Fake())
        self.assertEqual(found, {"OLD.bin": usage.NOT_NAMED, "MAPS.bin.changed": usage.MARKER, "mod3.tab": usage.ROOT_COPY,
                                 "warlock/mod3.lzo.bin": usage.OLD_TERRAIN, "frontend/TEX0.bin": usage.NOT_NAMED,
                                 "streams/A/no.adp": usage.NOT_LISTED})


if __name__ == "__main__":
    unittest.main()
