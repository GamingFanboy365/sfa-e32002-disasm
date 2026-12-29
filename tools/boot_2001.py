#!/usr/bin/env python3
"""Make a disc image that starts the unused 2001 program of the E3 2002 kiosk disc, with its level select.

    python3 tools/boot_2001.py game.iso                    writes build/program_2001.iso
    python3 tools/boot_2001.py game.iso --menu             starts in the menu of the developers instead
    python3 tools/boot_2001.py game.iso --out other.iso

game.iso is your own plain image of the disc (.iso or .gcm); it is not changed. The new image is for an emulator, about 1 GB large and
only for you: do not pass it on. What is original, what is converted and what is ours is in docs/program_2001.md.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parent / "rebuild"))
import emu  # noqa: E402
import label  # noqa: E402
from rebuild_2001 import Bank  # noqa: E402
from sfa.disc import Disc  # noqa: E402
from sfa.program2001 import WORLD_MAP, build  # noqa: E402

BLOCK = 0x8000


def write(source, target, dol, files, added=()):
    """A copy of the image with the changed files behind the old ones; all entries of the file table are set at once."""
    emu.copy_image(source, target)
    with open(target, "r+b") as image:
        image.seek(emu.FST_FIELD)
        table_at, size = struct.unpack(">2I", image.read(8))
        image.seek(table_at)
        table = bytearray(image.read(size))
        index = {path: 12 * k for k, path in entries(table)}

        def append(data):
            end = image.seek(0, os.SEEK_END)
            start = -(-end // BLOCK) * BLOCK
            image.write(bytes(start - end) + data + bytes(-len(data) % BLOCK))
            return start

        for path, data in sorted(files.items()):
            struct.pack_into(">2I", table, index[path] + 4, append(data), len(data))
        start = append(dol)
        image.seek(table_at)
        image.write(table)
        image.seek(emu.DOL_OFFSET_FIELD)
        image.write(struct.pack(">I", start))
        for path, data in added:
            emu.put_file(image, path, data)
        label.set_length(image)


def entries(table):
    """(number, path) of every file in the file table"""
    count = struct.unpack_from(">I", table, 8)[0]
    folders = [("", count)]
    for k in range(1, count):
        while k >= folders[-1][1]:
            folders.pop()
        word, _, last = struct.unpack_from(">3I", table, 12 * k)
        at = 12 * count + (word & 0xFFFFFF)
        path = folders[-1][0] + table[at:table.index(b"\0", at)].decode("latin1")
        if word >> 24:
            folders.append((path + "/", last))
        else:
            yield k, path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="your image of the disc")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "build" / "program_2001.iso")
    parser.add_argument("--menu", action="store_true", help="start in the menu of the developers")
    options = parser.parse_args()
    with open(options.source, "rb") as image:
        if image.read(6) != b"GSAJ01":
            sys.exit(f"{options.source} is not a plain image of the kiosk disc (GSAJ01)")
    disc = Disc(options.source)
    print("Converting the data ...", flush=True)
    dol, files = build(disc.read, list(disc.files), None if options.menu else WORLD_MAP)
    options.out.parent.mkdir(parents=True, exist_ok=True)
    banner = label.banner(Bank(disc), "Star Fox Adventures 2001", "Star Fox Adventures: unused program of 2001",
                          "The older program of the E3 2002 demo disc,\nwith converted data.")
    write(options.source, options.out, dol, files, [("opening.bnr", banner)])
    print(f"{options.out}: starts the 2001 program, with {len(files)} converted files")


if __name__ == "__main__":
    main()
