"""Dinosaur Planet for the GameCube: a reconstruction that runs on the program of the E3 2002 demo disc.

    files(disc, rom=None) -> {path on the disc: new contents}

Without a ROM only things of the disc are used. `rom` (bytes of the user's own Nintendo 64 ROM) adds what the disc no longer has."""
import re
import struct
import zlib
from pathlib import Path

import hero
import land
import speech
import terrain
from sfa import gamedata
from sfa import models as sfa_models
from land import u32, words
from messages import Messages

GROVE, GROVE_FILE, FOLDER = 37, 1, "animtest"

ROM_FILES = {"MPEG.tab": 0x08, "MPEG.bin": 0x09, "GAMETEXT.bin": 0x13, "GAMETEXT.tab": 0x14, "MAPS.bin": 0x1F, "MAPS.tab": 0x20,
             "TEX1.bin": 0x24, "TEX1.tab": 0x25, "TEX0.bin": 0x27, "TEX0.tab": 0x28, "BLOCKS.bin": 0x29, "BLOCKS.tab": 0x2A,
             "TRKBLK.tab": 0x2B, "HITS.bin": 0x2C, "HITS.tab": 0x2D, "MODELS.tab": 0x2E, "MODELS.bin": 0x2F,
             "MODANIM.tab": 0x31, "MODANIM.bin": 0x32, "ANIM.tab": 0x33, "ANIM.bin": 0x34, "AMAP.tab": 0x35, "AMAP.bin": 0x36,
             "OBJECTS.tab": 0x41, "OBJECTS.bin": 0x42, "OBJINDEX.bin": 0x43}


class Rom:
    """Files of the ROM (1 December 2000). It has a table without names; the order is that of the names on the disc."""
    TABLE, START = 0xA4970, 0xA4AA0

    def __init__(self, data):
        if data[:4] == b"\x37\x80\x40\x12":
            swapped = bytearray(data)
            swapped[::2], swapped[1::2] = data[1::2], data[::2]
            data = bytes(swapped)
        if u32(data, self.TABLE) != 74:
            raise ValueError("this is not the ROM of December 2000")
        self.data = data

    def read(self, name):
        a, b = struct.unpack_from(">2I", self.data, self.TABLE + 4 + 4 * ROM_FILES[name])
        return self.data[self.START + a:self.START + b]

    @staticmethod
    def unpack(data, at=0):
        return zlib.decompressobj(-15).decompress(data[at + 5:], int.from_bytes(data[at:at + 4], "little"))

    def frames(self, bank, number):
        """Unpacked pictures of an entry of TEX0 or TEX1"""
        tab, data = self.read(bank + ".tab"), self.read(bank + ".bin")
        entry = u32(tab, 4 * number)
        start, count = entry & 0xFFFFFF, entry >> 24
        return [self.unpack(data, start + (u32(data, start + 8 * i) if count > 1 else 0)) for i in range(count)]

    def picture(self, number):
        """TEX1 picture in the GameCube form"""
        return [terrain.gc_picture(*terrain.rom_picture(f)) for f in self.frames("TEX1", number)]


# Picture numbers of BLOCKS.bin -> TEX1 of the ROM. Found by comparing all triangles that both have.
PICTURES = {
    794: 900, 795: 901, 796: 902, 797: 903, 931: 1053, 1084: 1400, 1085: 1401, 1086: 1402, 1087: 1403, 1088: 1404, 1089:
    1405, 1090: 1406, 1091: 1407, 1092: 1408, 1093: 1409, 1094: 1410, 1095: 1411, 1097: 1413, 1098: 1414, 1099: 1415, 1100:
    1416, 1101: 1417, 1102: 1418, 1103: 1419, 1104: 1420, 1106: 1422, 1107: 1423, 1109: 1425, 1110: 1426, 1111: 1427, 1112:
    1428, 1113: 1429, 1115: 1431, 1116: 1432, 1117: 1433, 1118: 1435, 1119: 1436, 1120: 1437, 1347: 1761, 1927: 2468, 1928:
    2469, 1936: 2478, 1951: 2498, 1952: 2499, 1953: 2500, 1954: 2501, 1955: 2502, 2784: 3549}
# Without a ROM: the picture of the 2002 landscapes with the nearest colour, contrast and share of holes. A choice of this script, not evidence.
STAND_INS = {
    794: ("warlock", 1304), 795: ("warlock", 1315), 796: ("darkicemines", 219), 797: ("dbshrine", 1115), 931: ("animtest",
    11), 1084: ("lightfoot", 784), 1085: ("animtest", 8), 1086: ("darkicemines2", 438), 1087: ("lightfoot", 784), 1088:
    ("bosstrex", 1137), 1089: ("bosstrex", 1137), 1090: ("nwastes", 919), 1091: ("nwastes", 919), 1092: ("mmpass", 896),
    1093: ("lightfoot", 784), 1094: ("swaphol", 549), 1095: ("animtest", 14), 1097: ("dragrockbot", 313), 1098: ("bosstrex",
    1134), 1099: ("arwingdragon", 368), 1100: ("darkicemines2", 438), 1101: ("darkicemines2", 455), 1102: ("darkicemines2",
    438), 1103: ("warlock", 1304), 1104: ("darkicemines2", 438), 1106: ("lightfoot", 770), 1107: ("bosstrex", 1134), 1109:
    ("animtest", 14), 1110: ("warlock", 595), 1111: ("warlock", 595), 1112: ("animtest", 10), 1113: ("cloudrace", 1529),
    1115: ("crfort", 1552), 1116: ("dragrockbot", 246), 1117: ("bosstrex", 1137), 1118: ("darkicemines2", 191), 1119:
    ("magiccave", 526), 1120: ("lightfoot", 772), 1347: ("lightfoot", 756), 1927: ("dfptop", 1009), 1928: ("crfort", 102),
    1936: ("arwingcloud", 353), 1951: ("capeclaw", 75), 1952: ("capeclaw", 44), 1953: ("capeclaw", 44), 1954: ("capeclaw",
    75), 1955: ("swaphol", 548), 2784: ("darkicemines", 222)}


def sabre(disc, rom, bank):
    """MODELS.bin and MODELS.tab of the folder with the ROM's Sabre in place of player model 1. Adds his pictures to `bank`."""
    tab, data = rom.read("MODELS.tab"), rom.read("MODELS.bin")
    model = rom.unpack(data, u32(tab, 4 * hero.SABRE) + 8)
    numbers, sizes, holes = [], [], []
    free = bank.free_numbers(land.current_banks(disc))
    for i in range(model[0x73]):
        picture = u32(model, u32(model, 0) + 8 * i)
        points = [terrain.rom_picture(f) for f in rom.frames("TEX1", picture)]
        if ("rom", picture) not in bank.added:
            bank.add(("rom", picture), [terrain.gc_picture(*p) for p in points], next(free))
        numbers.append(bank.added["rom", picture])
        sizes.append(points[0][:2])
        holes.append(min(p[3] for p in points[0][4]) < 128)
    path = f"{FOLDER}/MODELS"
    tab, data = bytearray(disc.read(path + ".tab")), disc.read(path + ".bin")
    for number, change in ((hero.MODEL, lambda old: hero.convert(old, model, numbers, sizes, holes)), (hero.BACKPACK, hero.empty)):
        at = u32(tab, 4 * number) & 0xFFFFFF
        new = change(sfa_models.unpack(sfa_models.packed_model(data, at))[0])
        packed = zlib.compress(new, 9)
        data += bytes(-len(data) % 32)
        struct.pack_into(">I", tab, 4 * number, 0x10000000 | len(data))
        data += struct.pack(">4I", 0xFACEFEED, len(new), u32(data, at + 8), len(packed) + 0x10) + data[at + 0x10:at + 0x24]
        data += struct.pack(">4s3I", b"ZLB\0", 1, len(new), len(packed)) + packed
    return {path + ".tab": bytes(tab), path + ".bin": data + bytes(-len(data) % 32)}


def grove(disc, rom):
    """Willow Grove, map 37: 13 blocks of BLOCKS.bin"""
    bank = land.Bank(disc, FOLDER)

    def picture(number):
        if rom:
            return ("rom", PICTURES[number]), rom.picture(PICTURES[number])
        folder, other = STAND_INS[number]
        if folder == FOLDER:
            return other
        return (folder, other), land.Bank(disc, folder).frames(other)

    blocks, _ = terrain.convert(disc, GROVE_FILE, bank, picture)
    data, tab = terrain.new_files(disc, GROVE_FILE, blocks)
    return {**(sabre(disc, rom, bank) if rom else {}), f"{FOLDER}/mod{GROVE_FILE}.zlb.bin": data, f"{FOLDER}/mod{GROVE_FILE}.tab": tab, **bank.files()}


def records(data):
    p = 0
    while p + 0x18 <= len(data) and data[p + 2]:
        yield data[p:p + 4 * data[p + 2]]
        p += 4 * data[p + 2]


def object_names(read, name_at):
    """[name or None] by the type number used in maps"""
    data, tab = read("OBJECTS.bin"), words(read("OBJECTS.tab"))
    index = struct.unpack(f">{len(read('OBJINDEX.bin')) // 2}h", read("OBJINDEX.bin"))

    def name(n):
        at = tab[n] + name_at if 0 <= n < len(tab) and tab[n] < len(data) else len(data)
        return data[at:at + 15].split(b"\0")[0][:11] or None

    return [name(n) for n in index]


def rom_objects(disc, rom, number):
    """Placed objects of a map of the ROM that the program of 2002 knows, and the names of those it does not know."""
    known, lengths = object_names(disc.read, 0x58), {}
    tab = words(disc.read("MAPS.tab"))
    for m in range(len(tab) // 7 - 1):
        try:
            for r in records(land.placements(disc, m)[0]):
                lengths.setdefault(known[land.u16(r, 0)], set()).add(len(r))
        except (ValueError, IndexError, struct.error, zlib.error):
            continue
    names, data, tab = object_names(rom.read, 0x5F), rom.read("MAPS.bin"), words(rom.read("MAPS.tab"))
    kept, unknown = [], []
    for r in records(data[tab[7 * number + 4]:tab[7 * number + 5]]):
        name = names[land.u16(r, 0)]
        if len(r) in lengths.get(name, ()):
            kept.append(struct.pack(">H", known.index(name)) + r[2:])
        else:
            unknown.append(name.decode("latin1"))
    return kept, unknown


def with_objects(disc, number, kept):
    """MAPS.bin and MAPS.tab with another list of objects for a map"""
    data, tab = disc.read("MAPS.bin"), words(disc.read("MAPS.tab"))
    _, start, end = land.placements(disc, number, data, tab)
    objects, header = b"".join(kept), tab[7 * number]
    data = data[:header + 8] + struct.pack(">H", len(objects)) + data[header + 10:]
    packed = land.zlb(objects)
    new = struct.pack(">4I", land.MAPS_MAGIC, len(objects), 8, len(packed)) + data[start + 16:start + 0x20] + packed
    new += bytes(-len(new) & 15)
    after = 7 * number + 7
    tab[after:] = [v if v in (0, 0xFFFFFFFF) else v + len(new) - (end - start) for v in tab[after:]]
    return {"MAPS.bin": data[:start] + new + data[end:], "MAPS.tab": struct.pack(f">{len(tab)}I", *tab)}


def files(disc, rom=None):
    rom = Rom(rom) if rom else None
    out = grove(disc, rom)
    if rom:
        out.update(with_objects(disc, GROVE, rom_objects(disc, rom, GROVE)[0]))
    # The start points lie up to 4 units below the ground.
    out.update(land.move_objects(disc, {GROVE: {0x324A6: -778.0, 0x3475F: -1310.0, 0x3479A: -1334.0}}, out))
    out.update(message_files(disc, rom))
    out.update(speech.files(disc))
    return out


# ------------------------------------------------------------------ texts

# Names of the ROM for places that were renamed; each is in the texts or in the list of maps of the ROM.
NAMES = [("ThornTail Hollow", "SwapStone Hollow"), ("WarpStone", "SwapStone"), ("SnowHorn Wastes", "Northern Wastes")]
ITEMS, FIRST_ITEM = 3, 10000                        # text 3 of GAMETEXT.bin: string n is message 10000 + n


def rom_text(rom, number):
    """One text of the ROM: u32 offsets, then u16 number of codes, codes, strings that end with 0"""
    rows = gamedata.read_n64_text(rom.read("GAMETEXT.tab"), rom.read("GAMETEXT.bin"))[0]["texts"]
    return next(r["strings"] for r in rows if r["text"] == number)


def message_files(disc, rom):
    """gametext/<folder>/English.bin with the names of the ROM and the older words for items and places"""
    old = gamedata.read_n64_text(disc.read("GAMETEXT.tab"), disc.read("GAMETEXT.bin"))[0]["texts"]
    lists = [next(r["strings"] for r in old if r["text"] == ITEMS)]
    if rom:
        lists.insert(0, rom_text(rom, ITEMS))
    out = {}
    for path in disc.files:
        if not re.fullmatch(r"gametext/[^/]+/English\.bin", path) or not disc.files[path][1]:
            continue
        m = Messages(disc.read(path))
        letters, before = {c[0] for c in m.letters}, m.bytes()
        for text in m.texts:
            if FIRST_ITEM <= text[0] < FIRST_ITEM + 112 and b"Scarabs" not in text[2][-1]:
                heading = text[2][0].rstrip(b"\0").decode("latin1").split(" ")[0].upper()
                for strings in lists:
                    line = strings[text[0] - FIRST_ITEM] if text[0] - FIRST_ITEM < len(strings) else ""
                    parts = [p.strip() for p in line.split("|")]
                    if parts[0].split(" ")[0].upper() == heading and all(ord(c) in letters or c == " " for c in line if c != "|"):
                        words = [parts[0], " ".join(p for p in parts[1:] if p)][:len(text[2])]
                        text[2] = [w.encode("latin1") + b"\0" for w in words]
                        break
            for new_words in NAMES:
                a, b = (w.encode() for w in new_words)
                if all(c in letters for c in b if c != 32):
                    text[2] = [p.replace(a, b).replace(a.upper(), b.upper()) if all(c in letters for c in b.upper() if c != 32)
                               else p.replace(a, b) for p in text[2]]
        if m.bytes() != before:
            out[path] = m.bytes()
    return out


# ------------------------------------------------------------------ title and choice of the hero: main.dol

LOAD, ASSETS = 0x803E4000, 0x803E6000               # behind the game, at the start of the heap
MAP_TO_FOLDER = 0x802BBF14
HEROES = [(GROVE, 0, 1), (GROVE, 0, 0)]             # Sabre, Krystal: map, start point, player


def crop(width, points, x, y, w, h):
    return [p for row in range(y, y + h) for p in points[row * width + x:row * width + x + w]]


def title_picture(disc):
    """splashScreen.bin: 640 x 480, Y U Y V (video levels)"""
    data, points = disc.read("splashScreen.bin"), []
    for y0, u, y1, v in struct.iter_unpack("4B", data):
        for y in (y0, y1):
            y = 1.164 * (y - 16)
            points.append(tuple(max(0, min(255, round(c))) for c in
                                (y + 1.596 * (v - 128), y - .392 * (u - 128) - .813 * (v - 128), y + 2.017 * (u - 128))) + (255,))
    return terrain.gc_picture(512, 272, 0, 0, crop(640, points, 64, 104, 512, 272), False)


def card(disc, number):
    """SCREENS.bin: 320 x 240, RGB5A3; "Sabre's Adventure . . ." and "Krystal's Adventure . . ." """
    at = words(disc.read("SCREENS.tab"))[number]
    data, points = disc.read("SCREENS.bin")[at + 16:at + 16 + 320 * 240 * 2], [None] * (320 * 240)
    for i, (v,) in enumerate(struct.iter_unpack(">H", data)):
        block, inside = divmod(i, 16)
        x, y = block % 80 * 4 + inside % 4, block // 80 * 4 + inside // 4
        points[y * 320 + x] = tuple((v >> s & 31) * 255 // 31 for s in (10, 5, 0)) + (255,)
    points = crop(320, points, 32, 96, 256, 40)
    return terrain.gc_picture(256, 40, 0, 0, [(*p[:3], min(255, 6 * max(p[:3]))) for p in points], False)


def patches(disc, rom=None, code=None, message=0):
    """{address: bytes} for main.dol, and the added section as {"add": (address, bytes)}"""
    code = code or (Path(__file__).resolve().parent / "payload_dp.bin").read_bytes()
    magic, *hooks = struct.unpack_from(">4I", code)
    pictures = [title_picture(disc), card(disc, 0), card(disc, 1)]
    head = 4 * (2 + 6 + 1 + 7)
    places, data = [], b""
    for p in pictures:
        data += bytes(-(head + len(data)) % 32)
        places.append(ASSETS + head + len(data))
        data += p
    data = struct.pack(">16I", magic, 2, *HEROES[0], *HEROES[1], message, *places, *[0] * (7 - len(places))) + data
    if len(code) > ASSETS - LOAD:
        raise ValueError("the program is too long")
    end = (ASSETS + len(data) + 0x1F) & ~0x1F
    out = {"add": (LOAD, code + bytes(ASSETS - LOAD - len(code)) + data)}
    for address in (0x8023EBD4, 0x8023EC0C):        # the heap starts behind it
        out[address] = struct.pack(">2I", 0x3C600000 | (end + 0x8000) >> 16, 0x38630000 | end & 0xFFFF)
    for address, target in zip((0x80112B94, 0x8012A660, 0x8012A7D0), hooks):
        out[address] = struct.pack(">I", 0x48000001 | (target - address) & 0x3FFFFFC)
    out[MAP_TO_FOLDER + 4 * GROVE] = struct.pack(">I", 1)
    return out
