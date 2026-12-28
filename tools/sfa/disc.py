"""GameCube disc image, or a folder with the files extracted from one."""
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DISC_MAGIC = 0xC2339F3D


class Disc:
    """Reads files by path. `source` is a .iso/.gcm image or the folder of an earlier extraction."""

    def __init__(self, source):
        self.source = Path(source)
        self.files = {}         # path -> (offset, size); offset is None for a folder
        self.dirs = []
        self.system = {}
        if self.source.is_dir():
            base = self.source / "files" if (self.source / "files").is_dir() else self.source
            self.base = base
            for p in sorted(base.rglob("*")):
                name = p.relative_to(base).as_posix()
                if p.is_dir():
                    self.dirs.append(name)
                else:
                    self.files[name] = (None, p.stat().st_size)
            if base != self.source:
                self.system = {f"sys/{p.name}": (None, p.stat().st_size) for p in (self.source / "sys").glob("*") if p.is_file()}
            return
        with self.source.open("rb") as f:
            header = f.read(0x440)
            if len(header) < 0x440 or struct.unpack_from(">I", header, 0x1C)[0] != DISC_MAGIC:
                raise ValueError(f"{source}: not a plain GameCube disc image (.iso or .gcm)")
            dol, fst, fst_size = struct.unpack_from(">3I", header, 0x420)
            f.seek(fst)
            self._read_fst(f.read(fst_size))
            f.seek(0x2440 + 0x14)
            loader, trailer = struct.unpack(">2I", f.read(8))
            f.seek(dol)
            h = struct.unpack(">64I", f.read(256))
            dol_size = max(h[i] + h[36 + i] for i in range(18))
        self.system = {"sys/boot.bin": (0, 0x440), "sys/bi2.bin": (0x440, 0x2000),
                       "sys/apploader.img": (0x2440, 0x20 + loader + trailer),
                       "sys/main.dol": (dol, dol_size), "sys/fst.bin": (fst, fst_size)}

    def _read_fst(self, fst):
        count = struct.unpack_from(">I", fst, 8)[0]
        names = fst[count * 12:]
        stack = [(count, "")]
        for i in range(1, count):
            while i >= stack[-1][0]:
                stack.pop()
            kind_name, a, b = struct.unpack_from(">3I", fst, i * 12)
            start = kind_name & 0xFFFFFF
            path = stack[-1][1] + names[start:names.index(b"\0", start)].decode("latin-1")
            if kind_name >> 24:
                self.dirs.append(path)
                stack.append((b, path + "/"))
            else:
                self.files[path] = (a, b)

    def read(self, path, start=0, size=None):
        offset, total = self.files[path] if path in self.files else self.system[path]
        size = total - start if size is None else min(size, total - start)
        if offset is None:
            with ((self.source if path in self.system else self.base) / path).open("rb") as f:
                f.seek(start)
                return f.read(size)
        with self.source.open("rb") as f:
            f.seek(offset + start)
            return f.read(size)

    def __contains__(self, path):
        return path in self.files


def find_disc(source=None):
    """The disc named on the command line, or the first image in orig/GSAJ01_E3/."""
    if source:
        return Disc(source)
    for pattern in ("*.iso", "*.gcm", "*.ISO", "*.GCM"):
        for p in sorted((ROOT / "orig" / "GSAJ01_E3").glob(pattern)):
            return Disc(p)
    if (ROOT / "orig" / "GSAJ01_E3" / "files").is_dir():
        return Disc(ROOT / "orig" / "GSAJ01_E3")
    raise SystemExit("No disc image found. Put one in orig/GSAJ01_E3/ or give --disc PATH (.iso, .gcm or an extracted folder).")
