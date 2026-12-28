"""The tier `spaceworld2001` of ../rebuild_2001.py: the version of Nintendo's show Space World, August 2001.

`install(work, base)` changes the program and adds the files; `base` is the module rebuild_2001. REPORT lists what is
restored from the disc and what is remade.

The added program is `payload_sw.c` (compiled: `payload_sw.bin`). It stands at the same address as `payload_2001.bin`,
so only one of the two can be built in. No game data is in this file.
"""
import struct
from pathlib import Path

from sfa import gametext

HERE = Path(__file__).resolve().parent

PARTS = {
    "menu": "mission menu with the three parts of the show",
    "hud": "display of August 2001, on foot and in the Arwing",
    "window": "message window of August 2001",
    "map": "the yellow map of ThornTail Hollow",
    "staff": "from the landing straight to the staff, as in the recording",
    "speech": "older recording of Krystal's message with the staff, and subtitles that fit it",
}
REPORT = {
    "restored": [
        "health emblems, star emblem and bar, button panel, Scarab counter, flight display, window frame: insidegal/TEX0",
        "menu panels, winged plate, slanted font: cloudtreasure/TEX0",
        "yellow map of the Hollow: Copy of swaphol/TEX0",
        "Pepper's briefing for the Hollow: gametext/WorldMap, text 991",
        "Krystal's message: streams/TTH/th01g_kr to th01k_kr",
        "five of the seven subtitle lines: gametext/Sequences/21151",
    ],
    "remade": [
        "places on the screen, measured in the film `crap starfox.h4m` and in the recording of the show",
        "two names in the menu, translated from the Japanese ones in the recording",
        "the program that draws all this, and the way from the menu into the three parts",
        "briefings for the flight and for the Tyrannosaurus: sentences of the disc, but not known from the show",
        "two subtitle lines, translated from the Japanese ones in the recording",
        "silence between the speech files, set after the recording",
        "the white screen between the landing and the staff: the game of 2002 lets Fox walk there",
        "the clock is set to noon, Tricky is switched on after the staff scene, and the scene of the guards at the queen's gate is skipped",
        "Krystal's floating head and the door of the queen's gate, both of 2002, are hidden",
        "the closing plate of the menu",
    ],
}

LOAD, ASSETS, MAGIC = 0x803E4000, 0x803EA000, 0x53573031
MENU, NEW, COPY = "cloudtreasure", "insidegal", "Copy of swaphol"
TEXTURES = (
    [(MENU, n) for n in (458, 459, 460, 457, 440, 445, 446, 447, 448, 434, 464)] + [(COPY, 802)]
    + [(NEW, n) for n in (406, 405, 419, *range(409, 419), 430, 431, 432, 433, 435, 434, 436, 437,
                          420, 421, 422, 423, 424, 425, 426, 427, 428, 429, 458, 455, 457, 456, 439, 440, 442)])
GLYPHS, MISSIONS, PICTURES = 80, 1104, 1244  # places in the data block: see the structures in payload_sw.c

# name after the Japanese one in the recording and in its order, map, setuppoint, briefing: (set, text, phrases)
STAGES = [
    ("Arwing Stage", 58, 0, ("Arwing", 26, None)),
    ("Boss: Tyrannosaurus", 48, 0, ("WorldMap", 682, 1)),
    ("ThornTail Hollow", 7, 0, ("WorldMap", 991, None)),
]

# ---------------------------------------------------------------------------------- texts


def phrases(disc, folder, number):
    data = gametext.parse(disc.read(f"gametext/{folder}/English.bin"))
    return [gametext.plain(p).strip() for t in data["texts"] if t["id"] == number for p in t["phrases"]]


def wrapped(texts, places, width):
    """Break the phrases of a text into lines that fit the window."""
    lines = []
    for text in texts:
        line = ""
        for word in text.split():
            longer = f"{line} {word}".strip()
            if sum(7 if c == " " else places[c][3] for c in longer) > width and line:
                lines.append(line)
                line = word
            else:
                line = longer
        if line:
            lines.append(line)
    return "\n".join(lines)


# ---------------------------------------------------------------------------------- the added program

def make_assets(disc, parts, base):
    bank, data = base.Bank(disc), bytearray(PICTURES + 4 * 96)
    strips, places = base.font_pictures(base.font(bank))

    def put(new, align=4):
        data.extend(bytes(-len(data) % align))
        data.extend(new)
        return ASSETS + len(data) - len(new)

    def string(text):
        return put(text.encode("latin1") + b"\0")

    _, prompts, _ = base.mission_texts(disc)
    options = sum(bit for bit, name in ((1, "hud"), (2, "map"), (4, "staff"), (8, "window"), (16, "menu")) if name in parts)
    struct.pack_into(">4I", data, 0, MAGIC, options, len(STAGES), 0)
    # the recording shows "(C)" and not the sign
    texts = [prompts["copyright"].replace(base.COPYRIGHT_SIGN, "(C)"), prompts["play"], prompts["return"],
             prompts["quit"], "", "", "", "", "Paused"]
    for i, text in enumerate(texts):
        struct.pack_into(">I", data, 16 + 4 * i, string(text))
    for c, (strip, left, width, step) in places.items():
        struct.pack_into(">4h", data, GLYPHS + 8 * ord(c), len(TEXTURES) + strip, left, width, step)
    struct.pack_into(">4h", data, GLYPHS + 8 * ord(" "), 0, 0, 0, 7)
    flags = put(b"\xFF\xFF")
    for i, (name, number, point, (folder, ident, count)) in enumerate(STAGES):
        brief = wrapped(phrases(disc, folder, ident)[:count], places, 380)
        struct.pack_into(">3i2I2hI", data, MISSIONS + 28 * i, number, point, 1, string(name), string(brief), -1, 0,
                         flags)
    for i, picture in enumerate([bank.get(*t) for t in TEXTURES] + strips):
        struct.pack_into(">I", data, PICTURES + 4 * i, put(picture, 32))
    return bytes(data)


def patches(disc, dol, parts, base):
    code = (HERE / "payload_sw.bin").read_bytes()
    magic, *entries = struct.unpack_from(">9I", code)
    if magic != MAGIC or LOAD + len(code) > ASSETS:
        raise ValueError("payload_sw.bin does not fit")
    entry = dict(zip(("boot", "start", "menu", "place", "hud", "control", "flight", "staff"), entries))
    data = make_assets(disc, parts, base)
    dol.add(LOAD, code + bytes(ASSETS - LOAD - len(code)) + data)
    base.raise_heap(dol, ASSETS + len(data))
    if "menu" in parts:
        folder = struct.unpack_from(">I", dol.data, dol.at(base.emu.MAP_TO_FOLDER + 4 * 41))[0]
        values = {"folder": folder, "map": 41, "point": 0, "player": 1, "mode": 1, "camera": -3 & 0xFFFF}
        for address, name, old in base.emu.START_MAP[2:]:  # without the first two: the sun needs the files of the title
            dol.patch(address, old & 0xFFFF0000 | values[name], old)
        dol.call(0x80112B94, 0x80022154, entry["boot"])
        dol.call(0x8020FC00, 0x800558EC, entry["start"])
        dol.call(0x8012A588, 0x8012843C, entry["menu"])
        dol.call(0x8012A56C, 0x801290A4, entry["place"])
        dol.call(0x8012A7D0, 0x80125EA4, entry["control"])
        dol.patch(0x8020FE98, 0x2C000000 | len(STAGES), 0x2C000005)  # places that can be chosen
        dol.patch(0x8020FE60, 0x38800000 | len(STAGES) - 1, 0x38800004)
        dol.patch(0x80210E3C, 0x41820118, 0x41820080)  # do not draw the red arrow
        for address in (0x80171D18, 0x80171DFC):  # the name of the place does not appear on arrival
            dol.patch(address, 0x38000004, 0x38000001)
        dol.write(0x803C5D90, bytes(4))  # the first of the list is chosen at first
        dol.write(0x803C5D80, bytes([s[1] for s in STAGES] + [41] * (5 - len(STAGES))))  # maps read early
    if "staff" in parts:
        dol.call(0x801D1430, 0x8003B2D4, entry["staff"])
    dol.call(0x8012A660, 0x8011F570, entry["hud"])
    if "hud" in parts:
        dol.call(0x8012A4A8, 0x80122474, entry["flight"])
        dol.patch(0x8011DB0C, 0x3B600000, 0x83610024)  # hearts, staff, sidekick of 2002: opacity 0
        dol.patch(0x8011FBB0, 0x4800073C, 0x4182073C)  # its display of the buttons
        dol.patch(0x8011EB38, 0x4E800020, dol.word(0x8011EB38))  # its counters
    return dol


# ---------------------------------------------------------------------------------- Krystal's message

SCENE = 21151  # subtitles of the scene; the game takes them from gametext/Sequences and the sound from GetStaff
SPEECH = [("g", 0.0), ("h", 10.7), ("i", 15.6), ("j", 22.3), ("k", 34.7)]  # start in the recording of the show
TINY = [("speech", 668, b"SH_krystalHead"), ("staff", 651, b"SH_QueensDoor")]  # part, definition in OBJECTS.bin
FIRST = 4.0  # seconds from the start of the scene to the first word, like the first subtitle of 2002
SUBTITLES = [  # seconds after the first word; a number is a phrase of the disc's text, a string is remade
    (0.0, 2), (3.6, 3), (7.6, 4), (10.7, 5),
    (22.3, "If the staff glows and you feel its call through your hands"),
    (28.0, "it is a sign of a cave below. There you can power up the staff."),
    (34.7, 12), (39.5, None),
]


def speech(disc):
    """One stream of the older five. The format has blocks of 32 bytes for 28 samples at 48 kHz; zeros are silence."""
    size = len(disc.read("streams/TTH/GetStaff.adp"))
    out = bytearray()
    for letter, start in SPEECH:
        at = int((FIRST + start) * 48000 / 28) * 32
        out += bytes(max(0, at - len(out)))
        out += disc.read(f"streams/TTH/th01{letter}_kr.adp")
    return bytes(out[:size]).ljust(size, b"\0")


def subtitles(disc):
    """The text file of the scene with other lines and times. Its character table is kept."""
    path = f"gametext/Sequences/{SCENE}_English.bin"
    data = disc.read(path)
    count = struct.unpack_from(">I", data)[0]
    p = 4 + 16 * count
    known = {struct.unpack_from(">I", data, 4 + 16 * i)[0] for i in range(count)}
    texts, size = struct.unpack_from(">2H", data, p)
    heads = p + 4
    q = heads + 12 * texts
    n = struct.unpack_from(">I", data, q)[0]
    old = list(struct.unpack_from(f">{n}I", data, q + 4))
    start = q + 4 + 4 * n
    strings, tail = data[start:start + size], data[start + size:]
    whole = [strings[a:b] for a, b in zip(old, old[1:] + [size])]
    plain = [gametext.plain(gametext.decode_string(strings, a)[0]) for a in old]

    def time(seconds):
        return "\ue018".encode() + struct.pack(">3H", int(seconds) // 60, int(seconds) % 60, int(seconds % 1 * 30))

    colour = "\uf8ff".encode() + struct.pack(">4H", 170, 170, 255, 255)
    lines = [whole[0], whole[1]]
    for at, text in SUBTITLES:
        text = " " if text is None else plain[text] if isinstance(text, int) else text
        if {ord(c) for c in text} - known:
            raise ValueError(f"no letters for {text!r}")
        lines.append(time(FIRST + at) + (colour if text != " " else b"") + text.encode() + b"\0")
    if texts != 1:
        raise ValueError(f"{path}: {texts} texts")
    head = bytearray(data[heads:heads + 12])
    struct.pack_into(">H", head, 2, len(lines))
    offsets, at = [], 0
    for line in lines:
        offsets.append(at)
        at += len(line)
    joined = b"".join(lines)
    joined += bytes(-len(joined) % 4)
    new = data[:p] + struct.pack(">2H", 1, len(joined)) + head + struct.pack(f">{len(lines) + 1}I", len(lines),
                                                                             *offsets) + joined + tail
    gametext.parse(new)
    return new


def tiny_objects(disc, parts):
    """Two things of 2002 that the recording does not show become too small to see or to touch: Krystal's floating
    head beside her message, and the door in the gate to the queen."""
    table, data = disc.read("OBJECTS.tab"), bytearray(disc.read("OBJECTS.bin"))
    for part, number, name in TINY:
        at = struct.unpack_from(">I", table, 4 * number)[0]
        if data[at + 0x58:at + 0x68].split(b"\0")[0] != name:
            raise ValueError(f"OBJECTS.bin: object {number} is not {name}")
        if part in parts:
            struct.pack_into(">f", data, at + 4, 0.0005)
    return bytes(data)


def files(disc, parts):
    new = {}
    if "speech" in parts:
        new = {"streams/TTH/GetStaff.adp": speech(disc), f"gametext/Sequences/{SCENE}_English.bin": subtitles(disc)}
    if parts & {"speech", "staff"}:
        new["OBJECTS.bin"] = tiny_objects(disc, parts)
    return new


def install(work, base, parts=frozenset(PARTS)):
    """`work` has the disc, main.dol and the files that will be written."""
    patches(work.disc, work.dol, parts, base)
    work.files.update(files(work.disc, parts))
