#!/usr/bin/env python3
"""Rebuild the Star Fox Adventures demos of 2001 from your own disc of the May 2002 demo (StarFox051702).

    python3 tools/rebuild_2001.py kiosk.iso build/e32001.iso
    python3 tools/rebuild_2001.py kiosk.iso build/test.iso --tier e32001 --without hud --with letterbox

The game of 2002 still holds a good part of the build that was shown a year earlier: the level names
and briefings of its mission list (`default.dol`), its pictures and its slanted font (texture banks of
unused folders), its texts (`GAMETEXT.bin`) and the speech of a cutscene (`streams/CRF/cf03*`). This
script takes them from the disc image you give it, puts them back into the shipped game and writes a
new image. It contains no game data. What the disc does not have is drawn by the code below: see docs/reconstruction.md.

Only the disc with the SHA-1 below is accepted. Python 3.8 or later, standard library, the package
`sfa` and `emu.py` of this repository. The small program that is added to main.dol is
`rebuild/payload_2001.c`; its compiled form `payload_2001.bin` lies beside it, so no compiler is needed.

TIERS lists for every version of 2001 the features it switches on. A feature is one function
`feature_NAME(work)`; to add one, write the function and put its name into the tables.
Other parts plug in with --plugin FILE.py: a module with `files(disc)` that returns
{path on the disc: new bytes}, and optionally `patches(disc)` that returns {address in main.dol: bytes}.
"""
import argparse
import hashlib
import importlib.util
import os
import re
import struct
import sys
import zlib
from pathlib import Path

import emu
from sfa import gamedata, textures
from sfa import models as sfa_models
from sfa.disc import Disc

PARTS = Path(__file__).resolve().parent / "rebuild"
sys.path.insert(1, str(PARTS))
import label  # noqa: E402
from messages import Messages  # noqa: E402

SHA1 = "f315f7e80e5bc6d37acfaa3442c4762d3b73719b"
SIZE = 842206057
LIMIT = 1459978240  # bytes on a GameCube disc
EXTRAS = {
    "letterbox": "black bars above and below the picture during a fight, as in the film Nintendo handed out",
    "ytarget": "lock on with Y held, as people who played in 2001 describe it; Y and the L trigger change places",
    "power": "a guess: the generator of the Fortress runs, so that the lift behind the last door of the prison carries Fox out",
    "hwtest": "a test for a real GameCube: the four lines that otherwise come up when the game has stopped are always there, see docs/hardware.md",
    "debug": "numbers of the camera and of the message on the screen",
}

LABELS = {  # what loaders show: a name of at most 31 letters, and the version
    "early2001": ("Star Fox Adventures early 2001", "early 2001"),
    "e32001": ("Star Fox Adventures E3 2001", "E3 2001"),
    "spaceworld2001": ("Star Fox Adventures SW 2001", "Space World 2001"),
}

# ---------------------------------------------------------------------------------- main.dol

HWTEST = 0x803E9000
LOAD, ASSETS = 0x803E4000, 0x803EA000  # the program and its data stand behind the game, at the start of the heap
MAGIC = 0x45323031


class Dol:
    def __init__(self, data):
        self.data = bytearray(data)
        self.words = list(struct.unpack_from(">54I", data))

    def at(self, address):
        for offset, start, size in zip(self.words[:18], self.words[18:36], self.words[36:54]):
            if size and start <= address < start + size:
                return offset + address - start
        raise ValueError(f"0x{address:08X} is not in main.dol")

    def word(self, address):
        return struct.unpack_from(">I", self.data, self.at(address))[0]

    def patch(self, address, new, old):
        """Replace one instruction; `old` must be what stands there."""
        if self.word(address) != old:
            raise ValueError(f"main.dol: 0x{address:08X} holds {self.word(address):08X}, not {old:08X}")
        struct.pack_into(">I", self.data, self.at(address), new)

    def call(self, address, old, new):
        """Send a call of function `old` to function `new`."""
        self.patch(address, branch(address, new), branch(address, old))

    def write(self, address, data):
        at = self.at(address)
        self.at(address + len(data) - 1)
        self.data[at:at + len(data)] = data

    def add(self, address, data):
        slot = next(i for i in range(7, 18) if not self.words[36 + i])
        self.data += bytes(-len(self.data) & 31)
        data += bytes(-len(data) & 31)
        self.words[slot], self.words[18 + slot], self.words[36 + slot] = len(self.data), address, len(data)
        self.data += data
        struct.pack_into(">54I", self.data, 0, *self.words)


def repair(dol):
    """A mistake of 2002: the routine that unpacks files (0x8004CC3C) counts bits in r7 but never sets it to 0. Any function called
    before may leave something there, such as the memcpy that the loader Swiss puts in. `li r9, 0` in its place had no use."""
    dol.patch(0x8004CC50, 0x38E00000, 0x39200000)  # li r7, 0


def branch(source, target, link=1):
    return 0x48000000 | (target - source) & 0x3FFFFFC | link


def raise_heap(dol, end):
    """Let the heap start behind the added data."""
    end = (end + 0x1F) & ~0x1F
    high, low = (end + 0x8000) >> 16, end & 0xFFFF
    for address, old in ((0x8023EBD4, 0x3E80), (0x8023EC0C, 0x1E78)):
        dol.patch(address, 0x3C600000 | high, 0x3C60803E)
        dol.patch(address + 4, 0x38630000 | low, 0x38630000 | old)


# ---------------------------------------------------------------------------------- pictures

def image(fmt, width, height, pixels):
    """The game's texture: a header of 96 bytes, then the pixels."""
    head = bytearray(0x60)
    struct.pack_into(">2H", head, 0x0A, width, height)
    head[0x16], head[0x19], head[0x1A] = fmt, 1, 1
    pixels += bytes(-len(pixels) & 31)
    return bytes(head) + pixels


def encode(width, height, rgba, fmt=5):
    """Pixels (r, g, b, a) row by row to RGB5A3 (5) or, for text, IA4 (2)."""
    out = bytearray()
    tw, th = (4, 4) if fmt == 5 else (8, 4)
    for y in range(0, height, th):
        for x in range(0, width, tw):
            for v in range(y, y + th):
                for u in range(x, x + tw):
                    r, g, b, a = rgba[v * width + u] if u < width and v < height else (0, 0, 0, 0)
                    if fmt == 2:
                        out.append((a + 8) // 17 << 4 | (r + 8) // 17)
                    elif a > 240:
                        out += struct.pack(">H", 0x8000 | r >> 3 << 10 | g >> 3 << 5 | b >> 3)
                    else:
                        out += struct.pack(">H", (a + 18) // 36 << 12 | r >> 4 << 8 | g >> 4 << 4 | b >> 4)
    return image(fmt, width, height, bytes(out))


class Bank:
    """A texture bank of a folder, read when it is needed."""

    def __init__(self, disc):
        self.disc, self.banks = disc, {}

    def raw(self, folder, number, bank="TEX0"):
        path = f"{folder}/{bank}" if folder else bank
        if path not in self.banks:
            frames = textures.read_bank(self.disc.read(path + ".tab"), self.disc.read(path + ".bin"))
            self.banks[path] = {i: f[0][0] for i, f in frames}
        return textures.split(self.banks[path][number])

    def get(self, *where):
        head, pixels = self.raw(*where)
        size = textures.image_size(head["format"], head["width"], head["height"])
        return image(head["format"], head["width"], head["height"], pixels[:size])

    def pixels(self, *where):
        head, pixels = self.raw(*where)
        data = textures.decode(head["format"], head["width"], head["height"], pixels)
        return head["width"], head["height"], [tuple(data[i:i + 4]) for i in range(0, len(data), 4)]


# ---- OWN: simple pictures drawn here, after the films, because the disc does not have them

WHITE, PALE, BLUE, DEEP = (240, 248, 255), (150, 200, 240), (24, 84, 160), (16, 52, 104)


def paint(width, height, colour, samples=3):
    """Average colour(x, y) -> (r, g, b, a) over a few points in every pixel."""
    out = []
    for y in range(height):
        for x in range(width):
            total = [0, 0, 0, 0]
            for i in range(samples * samples):
                r, g, b, a = colour(x + (i % samples + .5) / samples, y + (i // samples + .5) / samples)
                total = [total[0] + r * a, total[1] + g * a, total[2] + b * a, total[3] + a]
            a = total[3]
            out.append(tuple(int(c / a) if a else 0 for c in total[:3]) + (int(a / samples ** 2),))
    return encode(width, height, out)


def edge(points, x, y):
    """Distance to the outline of a polygon, negative inside."""
    best, inside = 1e9, False
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, ((x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2) ** .5)
        if (ay > y) != (by > y) and x < ax + (y - ay) * dx / dy:
            inside = not inside
    return -best if inside else best


def framed(points, rounded=3, line=2.4, fill=(20, 74, 136, 190), glow=1.4):
    """Colour function: a filled shape with a white line and a blue rim."""
    def colour(x, y):
        d = edge(points, x, y) - rounded
        if d > glow:
            return 0, 0, 0, 0
        if d > 0:
            return (*BLUE, 210)
        if d > -line:
            return (*(WHITE if d > -line + .7 else PALE), 255)
        return (*BLUE, 235) if d > -line - 1.4 else fill
    return colour


def rectangle(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def own_pictures():
    tee = [(5, 6), (107, 6), (110, 40), (79, 42), (77, 74), (38, 74), (35, 42), (2, 40)]
    tee = [(x * .94 + 3, y * .94 + 1) for x, y in tee]
    lean = [(20, 5), (81, 5), (68, 56), (6, 56)]
    posts = [(20, 5), (81, 5), (68, 56), (6, 56)]

    def portrait(x, y):
        near = min(((x - px) ** 2 + (y - py) ** 2) ** .5 for px, py in posts)
        if near < 5.2:
            return (*(WHITE if near < 3.8 else BLUE), 255)
        return framed(lean, 1, 3, (18, 70, 110, 200))(x, y)

    def pip(x, y):
        d = ((x - 10) ** 2 + (y - 10) ** 2) ** .5
        if d > 9.6:
            return 0, 0, 0, 0
        light = max(0, 1 - ((x - 7) ** 2 + (y - 6) ** 2) ** .5 / 14)
        return int(30 + 60 * light), int(70 + 90 * light), int(190 + 60 * light), 255 if d < 9 else 200

    def cell(x, y):
        light = 1 - abs(y - 3.5) / 8
        gap = x % 5 < 1
        part = x / 64
        return int((90 * part + 40) * light), int((150 + 70 * part) * light), int(245 * light), 110 if gap else 255

    def ribbon(x, y):
        if edge([(7, 1), (79, 1), (77, 15), (1, 15)], x, y) > 0:
            return 0, 0, 0, 0
        if y > 12.6 or y < 2:
            return (*WHITE, 255)
        return 40 + int(x), 110 + int(x), 190 + int(x * .6), int(235 - x)

    def arrow(points):
        return lambda x, y: (*WHITE, 255) if edge(points, x, y) < 0 else (*DEEP, 0)

    def knob(x, y):
        d = ((x - 8) ** 2 + (y - 8) ** 2) ** .5
        return (*(WHITE if d < 4.6 else BLUE), 255 if d < 6 else 0)

    head = [(5, 4), (18, 9), (70, 9), (83, 4), (75, 34), (80, 66), (8, 66), (13, 34)]
    foot = [(3, 4), (85, 4), (81, 13), (44, 20), (7, 13)]

    def mark(x, y):
        near_x, near_y = min(x, 60 - x), min(y, 52 - y)
        inside = (near_x < 3 and near_y < 12) or (near_y < 3 and near_x < 12)
        return (*WHITE, 230 if inside else 0)

    bar = [(3, 3), (68, 3), (73, 8), (73, 11), (68, 16), (3, 16)]
    return {
        "tframe": paint(112, 80, framed(tee, 3)), "pframe": paint(88, 62, portrait), "pip": paint(20, 20, pip),
        "bar": paint(78, 20, framed(bar, 1.2, 1.8, (20, 70, 130, 170), 1)), "ribbon": paint(80, 16, ribbon),
        "active": paint(94, 83, framed(rectangle(6, 6, 82, 71), 3)), "cell": paint(64, 8, cell),
        "arrowh": paint(9, 11, arrow([(0, 5.5), (5, 0), (5, 3), (9, 3), (9, 8), (5, 8), (5, 11)])),
        "arrowv": paint(11, 9, arrow([(5.5, 9), (0, 4), (3, 4), (3, 0), (8, 0), (8, 4), (11, 4)])),
        "knob": paint(16, 16, knob), "lhead": paint(88, 72, framed(head, 1.5, 3)),
        "lfoot": paint(88, 24, framed(foot, 1.5, 3)), "lmark": paint(60, 52, mark),
    }


# ---- pictures of 2001 (and, for the icons, 2002) on the disc: name -> (folder, number, bank)

OLD = "cloudtreasure"  # its bank TEX0 is an older one: the folder's level was made for the build of 2001
TEXTURES = [
    ("choose", OLD, 458), ("rotate", OLD, 459), ("confirm", OLD, 460), ("logo", OLD, 457), ("holo", OLD, 438),
    ("noise", OLD, 440), ("wingl", OLD, 445), ("platel", OLD, 446), ("plater", OLD, 447), ("wingr", OLD, 448),
    ("platem", OLD, 434), ("bigtl", OLD, 441), ("bigtr", OLD, 442), ("bigbl", OLD, 443), ("bigbr", OLD, 444),
    ("face0", OLD, 461), ("face1", OLD, 462), ("face2", OLD, 463), ("a", OLD, 464), ("b", OLD, 465),
    ("scarab", "", 22, "TEXPRE"), ("badge", "Copy of swaphol", 901), ("mask", OLD, 524),
    ("fox", "frontend", 527), ("snow", "frontend", 544), ("tricky", "", 33, "TEXPRE"), ("pack", "", 37, "TEXPRE"),
    ("staff", "", 38, "TEXPRE"), ("cstick", "", 62, "TEXPRE"),
    "tframe", "pframe", "pip", "bar", "ribbon", "active", "arrowh", "arrowv", "knob", "cell", "lhead", "lfoot", "lmark",
    ("map", "Copy of swaphol", 802),
    # display before E3: stars from empty to full, bar, maps of SwapStone Hollow, CloudRunner Fortress, Northern Wastes
    *((f"early{n}", "frontend", n) for n in (540, 541, 542, 543, 544, 513, 514, 918, 913, 906)),
    ("tail", OLD, 400), ("bolt", OLD, 525),  # the curled end of the line below what a button does
    ("distract", "insidegal", 553),  # Tricky's command that has no picture in the folders of 2002
]
FONT = [  # number in the same bank, its characters from left to right
    (914, "abcdefghijklm"), (915, "nopqrstuvwxyz"), (916, "ABCDEFGHIJKLM"), (917, "NOPQRSTUVWXYZ"),
    (918, "1234567890"), (919, "()!?&$-+:;',.\x01/\\@%<>"),
]
COPYRIGHT_SIGN = "\x01"


def font(bank):
    """Cut the strips of the slanted font into letters: {character: (width, rows of 16 levels)}."""
    letters = {}
    for number, characters in FONT:
        width, height, pixels = bank.pixels(OLD, number)
        rows = [[pixels[y * width + x][0] // 17 for x in range(width)] for y in range(height)]
        rows = [[v if v > 2 else 0 for v in row] for row in rows]
        runs, start = [], None
        for x in range(width + 1):
            full = x < width and any(row[x] for row in rows)
            if full and start is None:
                start = x
            elif not full and start is not None:
                runs.append((start, x))
                start = None
        if len(runs) != len(characters):
            raise ValueError(f"font strip {number}: {len(runs)} letters, not {len(characters)}")
        for character, (a, b) in zip(characters, runs):
            letters[character] = [row[a:b] for row in rows]
    return letters


def font_pictures(letters):
    """One picture with a soft shadow for each strip, and the place of every letter in it."""
    pictures, places = [], {}
    for number, (_, characters) in enumerate(FONT):
        width = sum(len(letters[c][0]) + 3 for c in characters)
        level = [[0] * width for _ in range(18)]
        left = 1
        for c in characters:
            size = len(letters[c][0])
            for y, row in enumerate(letters[c]):
                level[y][left:left + size] = row
            places[c] = (number, left, size + 1, size + (0 if size > 6 else 1))
            left += size + 3
        out = []
        for y in range(18):
            for x in range(width):
                light = level[y][x]
                dark = level[y - 1][x - 1] if x and y else 0
                alpha = max(light, dark * 3 // 4)
                out.append((light * 15 // alpha * 17 if alpha else 0,) * 3 + (alpha * 17,))
        pictures.append(encode(width, 18, out, 2))
    return pictures, places


# ---------------------------------------------------------------------------------- missions

def mission_texts(disc):
    """Names, prompts and briefings of the mission list in default.dol, the executable with the leftovers of 2001."""
    data = disc.read("default.dol")
    start = data.index(b"ThornTail Hollow\0CloudRunner Fortress") if b"ThornTail Hollow\0CloudRunner" in data \
        else data.index(b"ThornTail Hollow\0")
    strings = [s.decode("latin1") for s in data[start:start + 0x1000].split(b"\0") if s]
    names = strings[:4]
    prompts = {key: next(s for s in strings if s.startswith(head)) for key, head in
               (("return", "Press 'PAUSE'"), ("quit", "'A' Quit"), ("play", "Press 'A'"))}
    briefings = {}
    for speaker, first in (("Pepper", "General Pepper"), ("Peppy", "CloudRunner Fortress is"),
                           ("Slippy", "Hi Fox."), ("Rob", "Greetings, Fox")):
        begin = data.index(first.encode(), start)
        lines = []
        for line in data[begin:begin + 0x400].split(b"\0"):
            if line:
                lines.append(line.decode("latin1"))
                if line.endswith(b" out."):
                    break
        briefings[speaker] = "\n".join(lines)
    begin = data.index(b"TM & ^ 2001")
    # ^ and # stand for signs of the font: the copyright sign and the bar between the names
    line = " ".join(data[begin:data.index(b"\0", begin)].decode("latin1").split())
    prompts["copyright"] = line.replace("^", COPYRIGHT_SIGN).replace("#", "/")
    return names, prompts, briefings


GROUP = 0x8000  # with this, the number of a group of objects of the map instead of a game bit
EFFECT = 0x2000  # with this, the number of a sky or fog of ENVFXACT.bin
# two staff powers, or the C-stick has nothing to show (which ones Fox had is not known), and the permission to open the
# list, which the shipped game only gives later in the story
# with these the lift behind the last door of the prison carries Fox up: the generator, and the lift itself, which a TriggerPlane
# at its foot should switch on but never does
POWER = [(0x57, 1), (0x58, 1)]
POWERS = [(0x2D, 1), (0x40, 1), (0xA7B, 1)]
# In the recording of the prison, "CLOUDRUNNER CALL" is in the list of items: bit 0x953 is the thing that has this description.
PRISON = [(0x953, 1), (0x94E, 1)]
# Descriptions that the show had in other words than GAMETEXT.bin ("PROJECTILE", "SHARPCLAW ILLUSION"), read from the recordings
SHOWN = {88: "THORNTAIL\nInhabitants Of SwapHollow",
         0: "HEEL\nReturns your Sidekick\nback to you", 13: "PROJECTILE SPELL\nShoot stuff", 14: "HOLOGRAM PROJECTOR\nTransforms your spectral\nimage."}
# map, number of the setuppoint, speaker of the briefing, game bits to set
START = {
    # 4E4 and 4E5: Tricky is there and follows; sky and fog as the level control of the map starts them
    "ThornTail Hollow": (7, 2, "Pepper", [*POWERS, (0x4E4, 1), (0x4E5, 1), (EFFECT | 0x1BB, 1), (EFFECT | 0x1BC, 1),
                                          (EFFECT | 0x1BD, 1)]),
    # group 2: the queen's scene behind the gap in the wall; sky and fog of the arrival by Arwing
    "CloudRunner Fortress": (12, 2, "Peppy", [*POWERS, (GROUP | 2, 1), (EFFECT | 0x1FB, 1), (EFFECT | 0x1FD, 1)]),
    "Dark Ice Mines Boss": (28, 0, "Slippy", [*POWERS, (0x4E4, 1), (0x4E5, 1)]),
    "Test of Fear": (32, 1, "Rob", []),
}
ORDER = ["ThornTail Hollow", "CloudRunner Fortress", "Dark Ice Mines Boss", "Test of Fear"]


class Assets:
    """The data block of the added program."""

    def __init__(self):
        self.data = bytearray(16 + 16 * 4 + 128 * 8 + 5 * 28 + 96 * 4 + 112 * 4 + 4)

    def put(self, data, align=4):
        self.data += bytes(-len(self.data) % align)
        address = ASSETS + len(self.data)
        self.data += data
        return address

    def string(self, text):
        return self.put(text.encode("latin1") + b"\0")

    def set(self, offset, fmt, *values):
        struct.pack_into(">" + fmt, self.data, offset, *values)


def make_assets(disc, parts):
    bank, block = Bank(disc), Assets()
    names, prompts, briefings = mission_texts(disc)
    own = own_pictures()
    listed = [own[t] if isinstance(t, str) else None if t[0].startswith("early") and "earlyhud" not in parts
              else bank.get(*t[1:]) for t in TEXTURES]
    strips, places = font_pictures(font(bank))
    order = [n for n in ORDER if n in names and (n != "Test of Fear" or "testoffear" in parts)]
    options = sum(bit for bit, name in ((1, "hud"), (2, "letterbox"), (8, "window"), (16, "menu"),
                                          (32, "debug"), (64, "earlyhud")) if name in parts)
    block.set(0, "4I", MAGIC, options, len(order), 0)
    words = [prompts["copyright"], prompts["play"], prompts["return"], prompts["quit"], "status", "scarabs", "PRESS",
             "active", "Paused", "magic", "inventory", "tricky", "cancel",
             "lift\0jump\0throw\0\0fire\0"]  # the actions 2 to 6 of 2002 by their names in GAMETEXT.bin; 5, put down, has none
    for i, text in enumerate(words):
        block.set(16 + 4 * i, "I", block.string(text))
    for c, (strip, left, width, step) in places.items():
        block.set(80 + 8 * ord(c), "4h", len(TEXTURES) + strip, left, width, step)
    block.set(80 + 8 * ord(" "), "4h", 0, 0, 0, 7)
    for i, name in enumerate(order):
        number, point, speaker, bits = START[name]
        face = [t if isinstance(t, str) else t[0] for t in TEXTURES].index("face0") if speaker == "Slippy" else -1
        flags = block.put(struct.pack(f">{2 * len(bits) + 1}H", *(v for b in bits for v in b), 0xFFFF))
        block.set(1104 + 28 * i, "3i2I2hI", number, point, 1, block.string(name), block.string(briefings[speaker]),
                  face, 3 if face >= 0 else 0, flags)
    for i, picture in enumerate(listed + strips):
        block.set(1244 + 4 * i, "I", block.put(picture, 32) if picture else 0)
    for i, strings in enumerate(old_texts(disc)[3]):
        text = SHOWN.get(i) or "\n".join(part.strip() for part in strings.split("|") if part.strip())
        block.set(1628 + 4 * i, "I", block.string(text))
    prison = PRISON + (POWER if "power" in parts else [])
    block.set(1628 + 4 * 112, "I", block.put(struct.pack(f">{2 * len(prison) + 1}H", *(v for b in prison for v in b), 0xFFFF)))
    return bytes(block.data), order


# ---------------------------------------------------------------------------------- texts

FONT_ID = 5  # the font of messages in gametext


def old_texts(disc):
    """The texts of 2001: {number: strings} of GAMETEXT.bin, which main.dol no longer reads."""
    rows = gamedata.read_n64_text(disc.read("GAMETEXT.tab"), disc.read("GAMETEXT.bin"))[0]["texts"]
    return {row["text"]: row["strings"] for row in rows}


def message_files(disc, folder=None):
    return [p for p in disc.files if re.fullmatch(r"gametext/(?:[^/]+/)?[^/]*English\.bin", p) and disc.files[p][1]
            and (folder is None or p.split("/")[1] == folder)]


def new_font(messages, letters):
    """Put the slanted font into a file of messages, in place of the plain one."""
    width, x, y, rows, number = 384, 0, 0, [], None
    for letter in messages.letters:
        code, picture = letter[0], letter[10]
        c = COPYRIGHT_SIGN if code == 0xA9 else chr(code)
        if letter[9] != FONT_ID or c not in letters:
            continue
        shape = letters[c]
        size = len(shape[0])
        if x + size + 1 > width:
            x, y = 0, y + 17
        while len(rows) < y + 24:
            rows += [bytearray(width) for _ in range(8)]
        for v, row in enumerate(shape):
            rows[y + v][x:x + size] = bytes(row)
        # place in the picture; free space left, right, above, below; size; font; picture
        letter[1:] = [x, y, 0, 0 if size > 6 else 1, 3, 2, size, len(shape), FONT_ID, picture]
        x += size + 1
        number = picture
    data = bytearray()
    for top in range(0, len(rows), 8):
        for left in range(0, width, 8):
            for v in range(top, top + 8):
                data += bytes(rows[v][u] << 4 | rows[v][u + 1] for u in range(left, left + 8, 2))
    out, at, k = b"", 0, 0
    while True:
        fmt, bits, w, h = struct.unpack_from(">4H", messages.pictures, at)
        if not w:
            break
        size = w * h * bits // 8
        if k == number:
            out += struct.pack(">4H", 2, 4, width, len(rows)) + data
        else:
            out += messages.pictures[at:at + 8 + size]
        at, k = at + 8 + size, k + 1
    messages.pictures = out + bytes(8)


# ---------------------------------------------------------------------------------- features

class Work:
    """What the features work on: the disc, main.dol and the files that will be written."""

    def __init__(self, disc, tier, features, extras):
        self.disc, self.dol, self.files, self.tier = disc, Dol(disc.read("sys/main.dol")), {}, tier
        repair(self.dol)
        self.parts, self.messages = set(features) | set(extras), {}
        if "earlyhud" in self.parts:  # the film before E3 has both in the same scene
            self.parts.add("letterbox")
        self.entry, self.order = {}, []

    def read(self, path):
        return self.files[path] if path in self.files else self.disc.read(path)

    def message(self, path):
        if path not in self.messages:
            self.messages[path] = Messages(self.read(path))
        return self.messages[path]


def stop_display(always):
    """The four lines for a game that has stopped, or for every picture."""
    code, mark = (PARTS / "hwtest.bin").read_bytes(), b"HWT1"
    if code.count(mark) != 1:
        raise ValueError("hwtest.bin has no place for its mode")
    return code.replace(mark, struct.pack(">I", always))


def add_program(work):
    """The new code and its pictures; features only send calls of the game to it."""
    code = (PARTS / "payload_2001.bin").read_bytes()
    work.entry = dict(zip(("boot", "start", "menu", "place", "hud", "control", "pads", "warp", "burst", "name"),
                          struct.unpack_from(">10I", code, 4)))
    if struct.unpack_from(">I", code)[0] != MAGIC or LOAD + len(code) > ASSETS:
        raise ValueError("payload_2001.bin does not fit")
    data, work.order = make_assets(work.disc, work.parts)
    if LOAD + len(code) > HWTEST:
        raise ValueError("no room for hwtest.bin")
    code += bytes(HWTEST - LOAD - len(code)) + stop_display("hwtest" in work.parts)
    work.dol.call(0x8004B2EC, 0x8024A698, HWTEST)
    work.dol.patch(0x801332CC, 0x60000000, 0x4811176D)  # the crash screen of the game would wipe the lines away
    work.dol.add(LOAD, code + bytes(ASSETS - LOAD - len(code)) + data)
    raise_heap(work.dol, ASSETS + len(data))
    work.dol.call(0x8012A660, 0x8011F570, work.entry["hud"])
    if "menu" in work.parts:
        work.dol.call(0x801B47E4, 0x80015FF4, work.entry["name"])
    if "ytarget" in work.parts:
        for address in (0x8002261C, 0x800228D0):
            work.dol.call(address, 0x800148DC, work.entry["pads"])
    print(f"added {len(code)} bytes of code and {len(data)} bytes of pictures and texts to main.dol")


def feature_menu(work):
    """level select of 2001 instead of the title, and back to it with START"""
    dol, order = work.dol, work.order
    folder = struct.unpack_from(">I", dol.data, dol.at(emu.MAP_TO_FOLDER + 4 * 41))[0]
    values = {"folder": folder, "map": 41, "point": 0, "player": 1, "mode": 1, "camera": -3 & 0xFFFF}
    for address, name, old in emu.START_MAP[2:]:  # without the first two: the sun needs the files of the title
        dol.patch(address, old & 0xFFFF0000 | values[name], old)
    dol.call(0x80112B94, 0x80022154, work.entry["boot"])
    dol.call(0x8020FC00, 0x800558EC, work.entry["start"])
    load(PARTS / "spaceworld.py").ways_out(dol, work.entry["warp"])
    dol.call(0x8012A588, 0x8012843C, work.entry["menu"])
    dol.call(0x8012A56C, 0x801290A4, work.entry["place"])
    dol.call(0x8012A7D0, 0x80125EA4, work.entry["control"])
    dol.patch(0x8020FE98, 0x2C000000 | len(order), 0x2C000005)  # places that can be chosen
    dol.patch(0x8020FE60, 0x38800000 | len(order) - 1, 0x38800004)
    dol.patch(0x80210E3C, 0x41820118, 0x41820080)  # do not draw the red arrow
    dol.write(0x803C5D90, bytes(4))  # the first of the list is chosen at first
    dol.write(0x803C5D80, bytes([START[name][0] for name in order] + [41] * (5 - len(order))))  # maps read early
    # head for each place, a number of a model of the object WORLDpepper
    for name, head in (("ThornTail Hollow", 1), ("Test of Fear", 3)):
        if name in order:
            dol.write(0x803C5D88 + order.index(name), bytes([head]))
    add_lasting_pictures(work)
    if "Test of Fear" in order:
        add_rob(work)


LASTING = (337, 362, 1498, 528, 1530)  # two soft round lights, clouds and two pictures of the sky


def add_lasting_pictures(work):
    """Pictures for the folder of the map screen that the program asks for once, when it starts, and then keeps. 2002 starts with the
    title, whose folder has them. Without this, the four-coloured picture for missing ones stays through all missions."""
    land = load(PARTS / "land.py")
    table = work.disc.read("TEXTABLE.bin")
    disc = land.Changed(work.disc, work.files)
    bank, title = land.Bank(disc, "worldmap", "TEX0"), land.Bank(disc, "gamefront", "TEX0")
    for picture in LASTING:
        number = struct.unpack_from(">H", table, 2 * picture)[0]
        if bank.tab[number] & 0xFFFFFF == 0:  # not there: the entry points to the picture for missing ones
            bank.add(picture, title.frames(number), number)
    work.files.update(bank.files())


LIFT = 6.0  # ROB's head is smaller than those of the map screen and has to be higher in the window


def add_animations(work, source, target, numbers):
    """Copies animations from the folder of one level to that of another. They lie in the order of their numbers, and an entry
    without one holds the place of the next."""
    def table(folder):
        data = work.files.get(f"{folder}/ANIM.TAB") or work.disc.read(f"{folder}/ANIM.TAB")
        return [v for v, in struct.iter_unpack(">I", data[:len(data) & ~3])]

    old, tab, data = table(source), table(target), work.disc.read(f"{source}/ANIM.BIN")
    bank = work.files.get(f"{target}/ANIM.BIN") or work.disc.read(f"{target}/ANIM.BIN")
    end, entry = tab.index(0xFFFFFFFF), 0x10000000
    new, places, count = bytearray(), [], 0
    for i in range(end):
        here = tab[i] & 0xFFFFFFF
        piece = bank[here:tab[i + 1] & 0xFFFFFFF if i + 1 < end else len(bank)]
        there = entry if tab[i] & entry else 0
        if not there and i in numbers and old[i] & entry:
            piece, there, count = data[old[i] & 0xFFFFFFF:old[i + 1] & 0xFFFFFFF], entry, count + 1
        places.append(there | len(new))
        new += piece
    work.files[f"{target}/ANIM.TAB"] = struct.pack(f">{len(tab)}I", *places, *tab[end:])
    work.files[f"{target}/ANIM.BIN"] = bytes(new)
    return count


def add_models(work, source, target, numbers):
    """Copies models with their pictures and animations from the folder of one level to that of another"""
    disc, files, land = work.disc, work.files, load(PARTS / "land.py")
    old, pack = disc.read(f"{source}/MODELS.tab"), disc.read(f"{source}/MODELS.bin")
    tab, data = (bytearray(files.get(f"{target}/MODELS.{end}") or disc.read(f"{target}/MODELS.{end}")) for end in ("tab", "bin"))
    theirs, bank, moves = land.Bank(disc, source), land.Bank(disc, target), sfa_models.model_animations(disc)
    animations = set()
    for number in numbers:
        entry = struct.unpack_from(">I", old, 4 * number)[0]
        if entry >> 28 != 1 or struct.unpack_from(">I", tab, 4 * number)[0] >> 28:
            raise ValueError(f"model {number}: not in {source}, or already in {target}")
        at = entry & 0xFFFFFF
        data += bytes(-len(data) % 32)
        struct.pack_into(">I", tab, 4 * number, 0x10000000 | len(data))
        data += pack[at:at + 0x24 + struct.unpack_from(">I", pack, at + 12)[0]]
        for picture in sfa_models.load(sfa_models.unpack(sfa_models.packed_model(pack, at))[0]).textures:
            if not bank.has(picture):
                bank.add((source, picture), theirs.frames(picture), picture)
        animations |= {n for n, _ in moves.get(number, ())}
    files[f"{target}/MODELS.tab"], files[f"{target}/MODELS.bin"] = bytes(tab), bytes(data + bytes(-len(data) % 32))
    files.update(bank.files())
    return add_animations(work, source, target, animations)


def add_rob(work):
    """ROB's head for his briefing: the 2002 map screen has the heads of the others only (Slippy, General Pepper, Peppy).

    The fourth model of the object WORLDpepper is the first again; it becomes the head that the game shows for his
    messages in the levels (commRobHead). The folder of the map screen gets that model, its picture and its talking animation."""
    disc, files, source, target = work.disc, work.files, "crfort", "worldmap"
    head, picture, talk = 441, 1790, 2442

    def read(path):
        return bytearray(files.get(path) or disc.read(path))

    table, objects = disc.read("OBJECTS.tab"), read("OBJECTS.bin")
    at = next(o for o, in struct.iter_unpack(">I", table[:len(table) & ~3])
              if objects[o + 0x58:o + 0x64] == b"WORLDpepper\0")
    models = at + struct.unpack_from(">I", objects, at + 8)[0]
    if struct.unpack_from(">4I", objects, models) != (428, 426, 427, 428):
        raise ValueError("WORLDpepper has other models")
    struct.pack_into(">I", objects, models + 12, head)
    files["OBJECTS.bin"] = bytes(objects)

    old, tab, data = disc.read(f"{source}/MODELS.tab"), read(f"{target}/MODELS.tab"), read(f"{target}/MODELS.bin")
    pack, at = disc.read(f"{source}/MODELS.bin"), struct.unpack_from(">I", old, 4 * head)[0] & 0xFFFFFF
    model = bytearray(sfa_models.unpack(sfa_models.packed_model(pack, at))[0])
    root = struct.unpack_from(">I", model, 0x3C)[0] + 8  # height of the first joint
    struct.pack_into(">f", model, root, struct.unpack_from(">f", model, root)[0] + LIFT)
    packed = zlib.compress(model, 9)
    data += bytes(-len(data) % 32)
    struct.pack_into(">I", tab, 4 * head, 0x10000000 | len(data))
    data += pack[at:at + 12] + struct.pack(">I", len(packed) + 16) + pack[at + 16:at + 36]
    data += struct.pack(">4s3I", b"ZLB\0", 1, len(model), len(packed)) + packed
    files[f"{target}/MODELS.tab"], files[f"{target}/MODELS.bin"] = bytes(tab), bytes(data + bytes(-len(data) % 32))

    land = load(PARTS / "land.py")
    bank = land.Bank(disc, target)
    bank.add((source, picture), land.Bank(disc, source).frames(picture), picture)
    files.update(bank.files())

    add_animations(work, source, target, [talk])


def feature_levels(work):
    """let the boss of Dark Ice Mines be started alone: read the folder with the models of Fox and Tricky too"""
    parent = 0x802BC040 + 2 * 35  # the folder that is read with folder 35, bossgaldon: none in the shipped game
    work.dol.write(parent, struct.pack(">h", 34))


# The window between two cells of the prison (block 632 of the terrain); its sill is 67 above the floor. In 2002 the line at which
# Fox pulls himself up starts at 1341, the top of a stone that has to be pushed there first. In the recordings he jumps up to it
# from the floor (1307). 63 is as high as such a line can be: from 64 on he does not try.
WINDOW = 632, {(135, 136, 83, 46): struct.pack(">6h4B2h", 135, 136, 1307, 1307, 83, 46, 0, 63, 0x8E, 0x86, -1, 0)}
KEEP = set()  # objects that stay although the old ground does not fit
REMOVE = {7: {294916}, 32: {5657}}  # map -> objects: the gate of the cave that did not exist yet; the spirit of the shrine
BURIED = -30000.0
# The SharpClaw of the recorded Test of Fear, where he is seen: type, length, flags, place, number, settings
ENEMY = struct.pack(">H6B3fI", 0x011, 0x0E, 0, 0x20, 4, 0x96, 0x78, 642, 42, -1100, 299227) + bytes.fromhex(
    "ffffffffffff00000000000000000001 00ff00000000ff32ffff060000010000")


def feature_land(work):
    """older landscape of ThornTail Hollow and CloudRunner Fortress (rebuild/land.py)"""
    land = load(PARTS / "land.py")
    new, disc = {}, work.disc
    moves = {}
    for number, level in ((7, land.hollow), (12, land.fortress)):
        changed, old, later = level(disc)
        new.update(changed)
        moves[number], lost = land.moved_objects(disc, number, old, later)
        # things of 2002 for which the older ground has no place go far below it: the list keeps its order
        moves[number].update({uid: BURIED for _, uid, _ in lost if uid not in KEEP})
        moves[number].update({uid: BURIED for uid in REMOVE.get(number, ())})
        if number == 12:
            new["HITS.bin"] = land.edit_lines(disc, new["HITS.bin"], *WINDOW)
            new["HITS.bin"] = land.fit_lines((disc.read("HITS.tab"), new["HITS.bin"]), land.first_block(disc, 19),
                                             old, later)[0]
        print(f"land: map {number}, {len(moves[number])} objects put at a new height, {len(lost)} of them out of sight")
    new.update(land.move_objects(disc, moves, work.files))
    work.files.update(new)
    print("land: these are the oldest files of the two levels that fit. Which version of the Fortress was shown in 2001 "
          "is not known")


def feature_testoffear(work):
    """fourth mission, Test of Fear: the hall with a solid floor and the SharpClaw of the recording, who goes in a red cloud"""
    land, disc = load(PARTS / "land.py"), work.disc
    changed, old, later = land.shrine(disc)
    work.files.update(changed)
    moves, lost = land.moved_objects(disc, 32, old, later)
    moves.update({uid: BURIED for uid in {uid for _, uid, _ in lost} | REMOVE[32]})
    work.files.update(land.move_objects(disc, {32: moves}, work.files))
    work.files.update(land.add_object(disc, 32, ENEMY, work.files))
    work.dol.call(0x801462B4, 0x80099BD0, work.entry["burst"])  # a red cloud for a beaten enemy
    count = add_models(work, "crfort", "mmshrine", [21, 113])  # the SharpClaw and his mace
    print(f"testoffear: a SharpClaw with {count} animations; {len(lost)} objects of the later pit are out of sight")


def feature_hud(work):
    """status display of 2001"""
    dol = work.dol
    dol.patch(0x8011DB0C, 0x3B600000, 0x83610024)  # hearts, staff, sidekick of 2002: opacity 0
    dol.patch(0x8011FBB0, 0x4800073C, 0x4182073C)  # its display of the buttons
    dol.patch(0x8011EB38, 0x4E800020, dol.word(0x8011EB38))  # its counters
    dol.patch(0x80109F44, 0x38000000, 0x38000030)  # black bars of the camera that looks at a target, as at the boss
    marker = load(PARTS / "marker.py")  # the white point over a target instead of the heart
    start, end = marker.CALLS
    dol.patch(start, branch(start, end, 0), dol.word(start))
    work.files.update(marker.files(work.disc, work.files))
    if "menu" in work.parts:  # the direction of the C-stick chooses the list (hookControl), not what the camera has marked
        dol.patch(0x8012AA4C, 0x480000AC, 0x4BFD4279)
        dol.patch(0x801219C0, 0x4800003C, 0x4182003C)  # the round picture of Tricky's command: it is in the box "active"


def feature_earlyhud(work):
    """status display before E3, with black bars in a fight (instead of hud)"""
    feature_hud(work)


def feature_window(work):
    """message window of 2001"""


def feature_font(work):
    """slanted font of 2001 in all messages"""
    letters = font(Bank(work.disc))
    for path in message_files(work.disc):
        new_font(work.message(path), letters)


def feature_texts(work):
    """texts of 2001 for objects and items"""
    old, count = old_texts(work.disc), 0
    # The texts from number 10000 on are the 112 strings of text 3 of 2001, in the same order. A few numbers
    # were given to something new; their heading begins with another word.
    for path in message_files(work.disc):
        messages = work.message(path)
        for number, text in enumerate(old[3]):
            strings = [part.strip().encode("latin1") for part in text.split("|")]
            if messages.heading(10000 + number) == strings[0].split(b" ")[0].upper():
                count += messages.replace(10000 + number, strings)
    # What a ThornTail says in the recording of the Hollow; the disc does not have this line, it is read from the picture
    work.message("gametext/SwapHol/English.bin").reword(
        633, b"The Fire Weeds are on the tree, summer will soon be here.", b"Have you woken the Swapstone yet.")
    print(f"texts: {count} messages with the words of 2001")


# Queen's scene. Speech file -> second in the film of the show floor at which it starts, and its line in GAMETEXT.bin
SCENE_ZERO = 10.0  # second of the film at which the scene begins (the status display goes away)
SCENE = [("a_gn", 12.2, ("You dare to", "It is something")), ("b_qu", 18.7, ("My tribe will",)),
         ("c_qu", 23.0, ("...you're just",)), ("d_kt", 25.7, ("She's the Queen",)),
         ("e_gn", 27.6, ("I assure you",)), ("f_qu", 34.9, ("Aaaa",)),
         ("g_gn", 37.8, ("For the last",)), ("h_qu", 44.6, ("Never",)), ("i_gn", 51.8, ("Enough. Show",))]
SPEAKER = {"gn": (85, 255, 85, 255), "qu": (255, 255, 255, 255), "kt": (255, 255, 0, 255)}
SCENE_TEXT, SCENE_STREAM = 16, 65  # message of folder CRFort and stream that sequence 0x41 uses
FRAME, RATE = 28, 48000  # samples in 32 bytes of a stream, samples per second


# Commands of trigger objects: when, what, two bytes for it. 12 40 42 sets game bit 0x42, which starts the scene. The
# trigger in the gap of the wall still has this command, but "when" is 0, never; in 2002 the trigger at the start of the
# courtyard does it. In the recordings Fox walks to the gap first, so the two change places.
QUEEN_TRIGGERS = {12: {198753: [(0x18, bytes.fromhex("00124042"), bytes.fromhex("05124042"))],
                       1398: [(0x1C, bytes.fromhex("05124042"), bytes.fromhex("00124042"))]}}


# The floating crates in the river below each keep one of the 20 places for running sequences, and with 16 of them always
# loaded there is no place left for the queen's scene. One crate of the map (295159) is only loaded near Fox; the others
# get the same flags.
CRATES = [294969, 294970, 294971, 305405, 305408, 305412, 305413, 305417, 305418, 305419, 305421, 305422, 305423, 305424,
          305425, 305474]
QUEEN_TRIGGERS[12].update({uid: [(4, b"\x10", b"\x04"), (6, None, b"\x63")] for uid in CRATES})


def feature_scene(work):
    """older version of the queen's scene in CloudRunner Fortress: speech and texts"""
    lines = [s.replace("|", " ").strip() for strings in old_texts(work.disc).values() for s in strings]
    sound, strings = bytearray(), [b"\xEE\x80\x80" + struct.pack(">H", SCENE_STREAM)]
    for name, second, heads in SCENE:
        data = work.disc.read(f"streams/CRF/cf03{name}.adp")
        data = data.rstrip(b"\0")
        data += bytes(-len(data) % 32)
        start = int((second - SCENE_ZERO) * RATE / FRAME) * 32
        if start < len(sound):
            sound = sound[:start]
        sound += SILENCE * ((start - len(sound)) // 32) + data
        length = len(data) / 32 * FRAME / RATE
        for i, head in enumerate(heads):
            text = next(line for line in lines if line.startswith(head))
            at = second - SCENE_ZERO + i * length / 2
            strings.append(mark(0xE018, int(at // 60), int(at % 60 + .5), 0) + mark(0xF8FF, *SPEAKER[name[2:]])
                           + text.encode("latin1"))
    strings.insert(1, mark(0xE018, 0, 0, 0) + b" ")
    end = len(sound) / 32 * FRAME / RATE + 1
    strings.append(mark(0xE018, int(end // 60), int(end % 60 + .5), 0) + b" ")
    sound += SILENCE * (RATE // FRAME)  # a second of rest
    sound += SILENCE * (-len(sound) // 32 % 1024)
    work.files["streams/CRF/cf03a_gn.adp"] = bytes(sound)
    table = bytearray(work.read("audio/data/Streams.bin"))
    row = next(i for i in range(0, len(table), 20) if table[i:i + 2] == struct.pack(">H", SCENE_STREAM))
    table[row + 4:row + 20] = b"CRF/cf03a_gn".ljust(16, b"\0")
    work.files["audio/data/Streams.bin"] = bytes(table)
    if not work.message("gametext/CRFort/English.bin").replace(SCENE_TEXT, strings):
        raise ValueError("the message of the queen's scene was not found")
    time_lines(work.message("gametext/CRFort/English.bin"), *POWER_LINES)
    land = load(PARTS / "land.py")
    work.files.update(land.edit_objects(work.disc, {**QUEEN_TRIGGERS, **STAFF}, work.files))
    for entry in HALL:
        work.files.update(land.add_object(work.disc, 16, entry, work.files))
    add_models(work, "darkicemines", "clouddungeon", [KEY_MODEL])


# The freed CloudRunner in the hall. The speech of his scene (stream 75) is not on the disc, and his words (message 11) have no
# time marks. The program then takes the number of letters of a line for its second, so the first line comes after 36 seconds,
# when the scene is long over. These seconds follow his mouth and the key that he takes out; the last one is the end.
POWER_LINES = 11, (3, 7, 10, 14)


def time_lines(messages, number, seconds):
    """Gives the lines of a message their seconds"""
    text = next(t for t in messages.texts if t[0] == number)
    head, lines = text[2][0], [s for s in text[2][1:] if s.strip(b"\0 ")]
    if len(lines) + 1 != len(seconds):
        raise ValueError(f"message {number} is not as expected")
    lines = [mark(0xE018, 0, 0, 0) + b" \0"] + [mark(0xE018, 0, at, 0) + line for at, line in zip(seconds, lines + [b" \0"])]
    text[2] = [head] + lines


SILENCE = bytes(32)


def mark(code, *values):
    """A control character of a message with its values."""
    return chr(code).encode("utf-8") + struct.pack(f">{len(values)}H", *values)


def feature_spaceworld(work):
    """everything of August 2001: menu, display, scenes (not together with the others)"""
    load(PARTS / "spaceworld.py").install(work, sys.modules[__name__])


# ---------------------------------------------------------------------------------- versions

TIERS = {
    # a first look only: window and texts are those of the show, the places are not the older ones
    "early2001": ("build of the B-roll film, probably older than the show", ["earlyhud", "window", "font", "texts"]),
    "e32001": ("build that could be played at the E3 of May 2001",
               ["menu", "levels", "land", "hud", "window", "font", "texts", "scene", "testoffear"]),
    "spaceworld2001": ("build of the Space World show of August 2001", ["spaceworld"]),
}
# Fox's staff (CFPickKrystalSt) lies in the room of the guard in 2002, and only once bit 0x95 is set. In the recordings it lies on
# the floor of the locked cell behind the window. The place is estimated from the picture.
STAFF = {16: {274564: [(8, None, struct.pack(">3f", 870 - 1280, 1309, -16600 + 16640)), (0x24, b"\x00\x95", b"\xff\xff")]}}
# What the hall of the prison has in the recordings and not in 2002: the prison key in Fox's list, and a large basket in the empty cage.
# Both stand where Dinosaur Planet has them (December 2000: CFPrisonKey 0x922 and MediumBasket 0x42820); the settings are those
# of the CFPowerRoomKey of 2002 and of that basket.
KEY_MODEL = 0x322
HALL = (struct.pack(">H6B3fI", 192, 12, 0, 4, 4, 0x55, 0x55, 203, 1367, 410, 0x922)
        + bytes.fromhex("0a0005000044ffff00ff0000ffff0000ffffff00ffff0000"),
        struct.pack(">H6B3fI", 990, 9, 0, 4, 4, 0x78, 0x78, 74, 1349, 564, 0x42820) + bytes.fromhex("000100040048ffff00000000"))
FEATURES = {name[8:]: function for name, function in list(globals().items()) if name.startswith("feature_")}


# ---------------------------------------------------------------------------------- everything together

def names(text, known, parser):
    chosen = {name for name in text.split(",") if name}
    if chosen - set(known):
        parser.error(f"unknown: {', '.join(sorted(chosen - set(known)))}")
    return chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="plain image of the demo of May 2002 (StarFox051702)")
    parser.add_argument("target", help="the image to write")
    parser.add_argument("--tier", choices=TIERS, default="e32001", help="; ".join(
        f"{name}: {about} ({', '.join(features) or 'no features'})" for name, (about, features) in TIERS.items()))
    parser.add_argument("--without", default="", help="features to leave out: " + "; ".join(
        f"{name} = {function.__doc__}" for name, function in FEATURES.items()))
    parser.add_argument("--with", dest="extra", default="", help="more: " + "; ".join(
        f"{k} = {v}" for k, v in EXTRAS.items()) + "; or a feature the tier does not have")
    parser.add_argument("--plugin", action="append", default=[], help="Python module with files(disc)")
    options = parser.parse_args()
    features = [f for f in TIERS[options.tier][1] if f not in names(options.without, FEATURES, parser)]
    extra = names(options.extra, {**FEATURES, **EXTRAS}, parser)
    features += [f for f in FEATURES if f in extra and f not in features]
    if not features and not options.plugin:
        parser.error("nothing to do: no feature is left")
    if {"hud", "earlyhud"} <= set(features):
        parser.error("choose one of hud and earlyhud")
    if "spaceworld" in features and len(features) > 1:
        parser.error("the feature spaceworld cannot be combined with other features")
    build(options.source, options.target, options.tier, features, extra & set(EXTRAS), options.plugin)


def load(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(Path(path).resolve().parent))
    spec.loader.exec_module(module)
    return module


def check(source):
    """Only one disc is accepted: the patches are made for its main.dol."""
    if os.path.getsize(source) != SIZE:
        sys.exit(f"{source}: {os.path.getsize(source)} bytes, but the right image has {SIZE}")
    digest = hashlib.sha1()
    with open(source, "rb") as file:
        while piece := file.read(1 << 22):
            digest.update(piece)
    if digest.hexdigest() != SHA1:
        sys.exit(f"{source}: SHA-1 {digest.hexdigest()}, but the right image has {SHA1}")


def build(source, target, tier, features, extras=(), plugins=()):
    if os.path.exists(target) and os.path.samefile(source, target):
        sys.exit("source and target are the same file")
    check(source)
    work = Work(Disc(source), tier, features, extras)
    if "spaceworld" not in features:  # it brings its own program for the same place in memory
        add_program(work)
    for name in features:
        FEATURES[name](work)
    for path, messages in work.messages.items():
        work.files[path] = messages.bytes()
    title, date = LABELS[tier]
    work.files.update(label.files(work.disc, Bank(work.disc), title, f"Star Fox Adventures: Dinosaur Planet ({date})",
                                  f"A look back at the version of {date}.\nRebuilt by fans from the E3 2002 demo."))
    for path in plugins:
        module = load(path)
        new = module.files(work.disc)
        for name in sorted(set(new) & set(work.files)):
            print(f"{path}: replaces {name}, which a feature had changed")
        work.files.update(new)
        for address, data in (module.patches(work.disc) if hasattr(module, "patches") else {}).items():
            work.dol.write(address, data)
        print(f"{path}: {len(new)} files")
    emu.copy_image(source, target)
    with open(target, "r+b") as out:
        for path, data in work.files.items():
            emu.put_file(out, path, data)
        end = out.seek(0, os.SEEK_END)
        start = (end + 0x7FFF) & ~0x7FFF
        out.write(bytes(start - end) + work.dol.data + bytes(-len(work.dol.data) & 0x7FFF))
        out.seek(emu.DOL_OFFSET_FIELD)
        out.write(struct.pack(">I", start))
        size = out.seek(0, os.SEEK_END)
        label.set_length(out)
    if size > LIMIT:
        sys.exit(f"{target}: {size} bytes do not fit on a disc ({LIMIT})")
    print(f"{target}: {size} bytes, {tier}: {', '.join(features)}" + "".join(f", {e}" for e in sorted(extras)))


if __name__ == "__main__":
    main()
