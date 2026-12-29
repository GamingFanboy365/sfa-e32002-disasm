#!/usr/bin/env python3
"""Dinosaur Planet on the GameCube: a reconstruction that runs on the program of the E3 2002 kiosk disc.

    python3 tools/dinosaur_planet_gc.py disc.iso build/dinosaur_planet.iso
    python3 tools/dinosaur_planet_gc.py disc.iso build/dinosaur_planet.iso --rom dinosaur_planet.z64

disc.iso is your own plain image of the disc. With --rom, your own Nintendo 64 ROM of December 2000, the script adds what the disc no
longer has: Sabre, the pictures and objects of Willow Grove, and the item texts. No game data is in this repository; the new image is
only for you. What works and what does not is in docs/dinosaur_planet_gc.md.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

sys.path.insert(1, str(Path(__file__).resolve().parent / "rebuild"))
import dinosaurplanet  # noqa: E402
import emu  # noqa: E402
import label  # noqa: E402
from rebuild_2001 import Dol, check, repair  # noqa: E402
from sfa.disc import Disc  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="your image of the kiosk disc")
    parser.add_argument("target", help="the image to write")
    parser.add_argument("--rom", type=Path, help="your ROM of Dinosaur Planet (.z64 or .v64)")
    options = parser.parse_args()
    check(options.source)
    disc = Disc(options.source)
    rom = options.rom.read_bytes() if options.rom else None
    print("Converting; this takes about half a minute ...", flush=True)
    files = dinosaurplanet.files(disc, rom)
    dol = Dol(disc.read("sys/main.dol"))
    repair(dol)
    start = {"folder": 1, "map": dinosaurplanet.GROVE, "point": 0, "player": 0, "mode": 1, "camera": -3 & 0xFFFF}
    for address, name, old in emu.START_MAP:  # Willow Grove behind the title, instead of the front end of 2002
        dol.patch(address, old & 0xFFFF0000 | start[name], old)
    for address, data in dinosaurplanet.patches(disc, rom).items():
        if address == "add":
            dol.add(*data)
        else:
            dol.write(address, data)
    emu.copy_image(options.source, options.target)
    with open(options.target, "r+b") as image:
        for path, data in files.items():
            emu.put_file(image, path, data)
        start = -(-image.seek(0, os.SEEK_END) // 0x8000) * 0x8000
        image.seek(start)
        image.write(dol.data + bytes(-len(dol.data) % 0x8000))
        image.seek(emu.DOL_OFFSET_FIELD)
        image.write(struct.pack(">I", start))
        label.set_length(image)
    print(f"{options.target}: {len(files)} new files, {'with' if rom else 'without'} a ROM")


if __name__ == "__main__":
    main()
