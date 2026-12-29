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
        "the first scene with the queen: six lines translated from the recording, the signs as they are there; it has no speech, "
        "because none was found on the disc, and ends after these lines; the cameras are those of 2002",
        "the white screen between the landing and the staff: the game of 2002 lets Fox walk there",
        "the clock is set to noon, Tricky is put beside Fox after the staff scene with a full stomach, and the scene of the guards at the queen's gate is skipped",
        "Krystal's floating head and the door of the queen's gate, both of 2002, are gone",
        "the opening scene of the Tyrannosaurus level is skipped: in the recording the chase starts at once",
        "ten rings to collect in the flight, as in the film `crap starfox.h4m`; the level of 2002 asks for one",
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
        words = [p.replace("1 Gold Ring ", "10 Gold Rings ") for p in phrases(disc, folder, ident)[:count]]
        brief = wrapped(words, places, 380)
        struct.pack_into(">3i2I2hI", data, MISSIONS + 28 * i, number, point, 1, string(name), string(brief), -1, 0,
                         flags)
    for i, picture in enumerate([bank.get(*t) for t in TEXTURES] + strips):
        struct.pack_into(">I", data, PICTURES + 4 * i, put(picture, 32))
    return bytes(data)


def ways_out(dol, warp):
    """Every call of mapWarp goes to `warp`; where the title menu is asked for just before it, that is left out."""
    title = (0x38600004, None, 0x38600012, 0x38800000)  # li r3, 4; bl menuRequest; li r3, 0x12; li r4, 0
    found = 0
    for offset, start, size in zip(dol.words[:7], dol.words[18:25], dol.words[36:43]):
        if start >= LOAD or not size:
            continue
        code = struct.unpack_from(f">{size // 4}I", dol.data, offset)
        for i, word in enumerate(code):
            address = start + 4 * i
            if word >> 26 == 18 and word & 3 == 1 and (address + ((word & 0x3FFFFFC ^ 0x2000000) - 0x2000000)) == 0x800558EC:
                dol.call(address, 0x800558EC, warp)
                found += 1
                if all(want is None or want == got for want, got in zip(title, code[i - 4:i])):
                    dol.patch(address - 12, 0x60000000, code[i - 3])
    if not found:
        raise ValueError("main.dol: no call of mapWarp")


def patches(disc, dol, parts, base):
    code = (HERE / "payload_sw.bin").read_bytes()
    magic, *entries = struct.unpack_from(">10I", code)
    if magic != MAGIC or LOAD + len(code) > ASSETS:
        raise ValueError("payload_sw.bin does not fit")
    entry = dict(zip(("boot", "start", "menu", "place", "hud", "control", "flight", "staff", "warp"), entries))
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
        ways_out(dol, entry["warp"])
        dol.call(0x8012A56C, 0x801290A4, entry["place"])  # no name of the place on arrival
        dol.call(0x8012A548, 0x801290A4, entry["place"])  # the same while a message is on the screen
        dol.call(0x8012A7D0, 0x80125EA4, entry["control"])
        dol.patch(0x8020FE98, 0x2C000000 | len(STAGES), 0x2C000005)  # places that can be chosen
        dol.patch(0x8020FE60, 0x38800000 | len(STAGES) - 1, 0x38800004)
        dol.patch(0x80210E3C, 0x41820118, 0x41820080)  # do not draw the red arrow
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


def replace_text(data, old, new):
    """A text file of the disc with `old` replaced in all its lines. The new letters must be in its table."""
    count = struct.unpack_from(">I", data)[0]
    p = 4 + 16 * count
    if {ord(c) for c in new} - {struct.unpack_from(">I", data, 4 + 16 * i)[0] for i in range(count)}:
        raise ValueError(f"no letters for {new!r}")
    texts, size = struct.unpack_from(">2H", data, p)
    q = p + 4 + 12 * texts
    n = struct.unpack_from(">I", data, q)[0]
    at = list(struct.unpack_from(f">{n}I", data, q + 4))
    start = q + 4 + 4 * n
    strings, tail = data[start:start + size], data[start + size:]
    if at != sorted(at) or not strings.count(old.encode()):
        raise ValueError(f"{old!r} is not in the text file")
    lines = [strings[a:b].replace(old.encode(), new.encode()) for a, b in zip(at, at[1:] + [size])]
    at = [sum(map(len, lines[:i])) for i in range(n)]
    joined = b"".join(lines)
    joined += bytes(-len(joined) % 4)
    out = data[:p] + struct.pack(">2H", texts, len(joined)) + data[p + 4:q + 4] + struct.pack(f">{n}I", *at) + joined + tail
    gametext.parse(out)
    return out


QUEEN, DONOR = 20508, "gametext/TaskTexts003/English.bin"  # her first scene; a file whose letters include the signs
QUEEN_TEXT = [  # seconds in the recording, counted from the start of the scene
    (0.5, "What on earth is this sound?"),
    (3.0, "I'm Fox. Together with my team"),
    (6.2, "I came to save this planet."),
    (9.6, "&%$) +/$@/. Scales <"),
    (13.8, "+ '&$%/+Ice Mountain."),
    (17.2, "Sorry, I have no idea what you are saying."),
    (20.3, " "),
]


def queen_text(disc):
    """The text file of the scene with the lines of the recording. The scene's own file has no letters for the
    signs, so they come from another one, packed into a picture of their own (4 bits a pixel, squares of 8 x 8)."""
    donor, old = gametext.parse(disc.read(DONOR)), gametext.parse(disc.read(f"gametext/Sequences/{QUEEN}_English.bin"))
    letters = {c["code"]: c for c in donor["chars"] if c["font"] == 5}
    width, height, x, y, table = 256, 64, 0, 0, b""
    picture = [[0] * width for _ in range(height)]
    for code in sorted({ord(c) for _, text in QUEEN_TEXT for c in text}):
        c = letters[code]
        source, w, h = donor["textures"][c["texture"]], c["width"], c["height"]
        if x + w > width:
            x, y = 0, y + 20
        for v in range(h):
            for u in range(w):
                a, b = c["x"] + u, c["y"] + v
                at = (b // 8 * (source["width"] // 8) + a // 8) * 64 + b % 8 * 8 + a % 8
                picture[y + v][x + u] = source["data"][at // 2] >> (0 if at & 1 else 4) & 15
        table += struct.pack(">I2H4b4B", code, x, y, c["left"], c["right"], c["top"], c["bottom"], w, h, 5, 0)
        x += w
    pixels = [picture[r + v][c + u] for r in range(0, height, 8) for c in range(0, width, 8) for v in range(8) for u in range(8)]
    packed = bytes(a << 4 | b for a, b in zip(pixels[::2], pixels[1::2]))
    lines = ["\ue000".encode() + struct.pack(">H", 508) + b"\0"]
    for at, text in [(0, " ")] + QUEEN_TEXT:
        stamp = struct.pack(">3H", int(at) // 60, int(at) % 60, int(at % 1 * 30))
        lines.append("\ue018".encode() + stamp + text.encode() + b"\0")
    joined = b"".join(lines)
    joined += bytes(-len(joined) % 4)
    offsets = [sum(map(len, lines[:i])) for i in range(len(lines))]
    head = old["texts"][0]
    new = struct.pack(">I", len(table) // 16) + table + struct.pack(">2H", 1, len(joined))
    new += struct.pack(">2H4BI", QUEEN, len(lines), head["window"], head["h_align"], head["v_align"], head["language"], 0)
    new += struct.pack(f">{len(lines) + 1}I", len(lines), *offsets) + joined + struct.pack(">I", 0)
    new += struct.pack(">4H", 2, 4, width, height) + packed + bytes(8)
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
        # her scene in the words of the recording; no speech for it was found on the disc
        new[f"gametext/Sequences/{QUEEN}_English.bin"] = queen_text(disc)
        new["streams/TTH/QueenHT.adp"] = bytes(len(disc.read("streams/TTH/QueenHT.adp")))
    if "hud" in parts:  # the scene of the landing writes the name of the place like a subtitle
        for name in ("gametext/SwapHol/English.bin", "gametext/Sequences/1014_English.bin"):  # the first one is used
            new[name] = disc.read(name).replace(b"ThornTail Hollow\0", b" " * 16 + b"\0")
        name = "gametext/Arwing/English.bin"  # the subtitle at the start of the flight
        new[name] = replace_text(disc.read(name), "1 Gold Ring ", "10 Gold Rings ")
    if parts & {"speech", "staff"}:
        new["OBJECTS.bin"] = tiny_objects(disc, parts)
    return new


def install(work, base, parts=frozenset(PARTS)):
    """`work` has the disc, main.dol and the files that will be written."""
    patches(work.disc, work.dol, parts, base)
    work.files.update(files(work.disc, parts))
    if "menu" in parts:
        base.add_lasting_pictures(work)  # this version starts on the map screen too
