#!/usr/bin/env python3
"""Lists or extracts the files of your own disc image.

    python3 tools/disc.py list [PATTERN...]              offset, size and path
    python3 tools/disc.py extract OUTDIR [PATTERN...]    copy the files (all of them: 837 MB)

PATTERN is a shell pattern such as "warlock/*" or "*.tab". Without --disc, the image in orig/GSAJ01_E3/ is used.
"""
import argparse
import fnmatch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfa.disc import find_disc  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--disc", help="disc image (.iso, .gcm) or extracted folder")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("list")
    p.add_argument("pattern", nargs="*")
    p = sub.add_parser("extract")
    p.add_argument("out", type=Path)
    p.add_argument("pattern", nargs="*")
    args = ap.parse_args()
    disc = find_disc(args.disc)
    wanted = lambda name: not args.pattern or any(fnmatch.fnmatchcase(name, x) for x in args.pattern)  # noqa: E731
    entries = {**disc.system, **{"files/" + k: v for k, v in disc.files.items()}}
    chosen = [(k, v) for k, v in entries.items() if wanted(k) or k.startswith("files/") and wanted(k[6:])]
    if args.command == "list":
        for name, (offset, size) in chosen:
            print(f"{'-' * 8 if offset is None else format(offset, '08X')} {size:>10} {name}")
        print(f"{len(chosen)} files, {sum(v[1] for _, v in chosen)} bytes")
        return
    root = args.out.resolve()
    for name, (_, size) in chosen:
        target = (root / name).resolve()
        if root not in target.parents:
            raise SystemExit(f"unsafe path on the disc: {name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        key = name if name in disc.system else name[6:]
        with target.open("wb") as f:
            for start in range(0, size, 1 << 24):
                f.write(disc.read(key, start, 1 << 24))
    print(f"{len(chosen)} files written to {args.out}")


if __name__ == "__main__":
    main()
