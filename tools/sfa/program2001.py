"""Bring files/default.dol of the E3 2002 kiosk disc to its level select and into a level (for tools/boot_2001.py).

default.dol is a debug program from about May 2001 that lies unused on the disc. The data on the disc is a year newer. This module
converts the data of the user's own disc into the forms that the program reads, and changes the program where the disc has nothing to
convert. See docs/program_2001.md.

    dol, files = build(read, names)

read(path) returns a file of the disc as bytes, names is the list of all such paths. The result is the program to boot and a dictionary
{path: new contents} to write back. The module holds no game data: only our own code words, numbers and drawings.
"""
import struct
import zlib
from collections import defaultdict

from . import models as M
from . import program2001_code as code
from .blocks import unpack
from .gametext import parse

P = struct.pack_into
u16, u32 = M.u16, M.u32
WORLD_MAP, LEVEL_FOLDERS = 41, ("swaphol", "crfort", "bossgaldon", "mmshrine")
SKIP = ("frontend", "swapcircle", "cloudtreasure")   # already in the old form, or a different numbering
OLDER = SKIP + ("Copy of swaphol", "insidegal", "linklevel", "gpshrine")   # banks with older numbers: no source for others
PLAYER = (1, 1252, 1253)                             # Fox, Krystal, third model of the player
SKY = (1213, 1214)                                   # sun and moon
EMPTY = (0, 1215, 1216, 1217)                        # box for a missing model; back of the command menu (its pictures are gone)
OLD_MODEL = next(l for l in M.MODEL_LAYOUTS if l.name == "debug")
FREE = 770                                           # first free number of TEX0 for our own pictures


def clamp(v):
    return max(-32768, min(32767, int(round(v))))


def words(data):
    return list(struct.unpack(">%dI" % (len(data) // 4), data[:len(data) // 4 * 4]))


def pack(values):
    return struct.pack(">%dI" % len(values), *values)


def pad(out, step=32):
    while len(out) % step:
        out.append(0)


class Disc:
    """The user's files, and the ones converted so far."""

    def __init__(self, read, names):
        self.read, self.names, self.new = read, sorted(names), {}
        self.lower = {n.lower(): n for n in self.names}
        self.table = struct.unpack(">3120H", read("TEXTABLE.bin")[:6240])

    def has(self, name):
        return name in self.names

    def folders(self, name):
        """Folders that hold this file."""
        return [n[:-len(name) - 1] for n in self.names if n.endswith("/" + name) and n.count("/") == 1]


# ---------------------------------------------------------------- program

class Dol:
    def __init__(self, data):
        self.d = bytearray(data)
        h = struct.unpack(">54I", data[:216])
        self.parts = [(h[i], h[18 + i], h[36 + i]) for i in range(18) if h[36 + i]]

    def at(self, address):
        for o, a, n in self.parts:
            if a <= address < a + n:
                return o + address - a
        raise ValueError(hex(address))

    def add(self, address, data):
        i = next(i for i in range(7) if not u32(self.d, 0x90 + 4 * i))
        pad(self.d)
        P(">I", self.d, 4 * i, len(self.d))
        P(">I", self.d, 0x48 + 4 * i, address)
        P(">I", self.d, 0x90 + 4 * i, len(data))
        self.d += data


def program(data, start=WORLD_MAP):
    """The program with our changes. start: map to begin on; None keeps the development menu."""
    dol = Dol(data)
    for address, old, new, _ in code.CHANGES:
        o = dol.at(address)
        if u32(dol.d, o) != old:
            raise ValueError("this is not the default.dol of the kiosk disc")
        P(">I", dol.d, o, new)
    if start is not None:
        for address, value in ((0x800792E8, 0x38600000 | start), (0x800792F4, 0x38C00001), (0x800792FC, 0x38600002)):
            P(">I", dol.d, dol.at(address), value)
    for address, text, size in code.PARTS:
        block = bytes.fromhex(text)
        dol.add(address, block + bytes(size - len(block)))
    return bytes(dol.d)


# ---------------------------------------------------------------- models and terrain

class Bits:
    def __init__(self):
        self.v = self.n = 0

    def put(self, v, n):
        self.v |= (v & (1 << n) - 1) << self.n
        self.n += n

    def bytes(self):
        return self.v.to_bytes((self.n + 7) // 8, "little")


def restream(mesh, data, layout, joint):
    """Drawing commands: display list numbers of 8 bits become 6 bits."""
    b = M.Bits(data, u32(data, layout.streams[0][0]), u16(data, layout.streams[0][1]))
    w, shader = Bits(), mesh.shaders[0]
    while True:
        c = b.get(4)
        w.put(c, 4)
        if c == 1:
            i = b.get(6)
            w.put(i, 6)
            shader = mesh.shaders[i]
        elif c == 2:
            i = b.get(layout.wide)
            if i > 63:
                raise ValueError("more than 64 display lists")
            w.put(i, 6)
        elif c == 3:
            for _ in range(2 + (shader.arrays & 1) + (shader.arrays >> 1 & 1)):
                w.put(b.get(1), 1)
        elif c == 4:
            k = b.get(4)
            w.put(k, 4)
            for _ in range(k):
                w.put(joint(b.get(8)), 8)
        elif c == 5:
            return w.bytes()
        else:
            raise ValueError("drawing command")


def model(d, empty=False):
    """An unpacked model in the old form: other header, positions without fraction bits and relative to their joint, normals of 16 bits."""
    n = next(l for l in M.MODEL_LAYOUTS if M.fits(d, l))
    if n.name == "debug":
        return d
    if n.name == "oldest":
        raise ValueError("oldest form")
    mesh, cur, size = M.Mesh(d, n), n.name == "current", len(d)
    out = bytearray(0xC0)

    def add(data):
        pad(out)
        a = len(out)
        out.extend(data)
        return a

    out[0:0x48] = d[0:0x48]
    if cur:
        out[0x40:0x4C] = d[0x40:0x44] + bytes(8)
    k = 0x18 if cur else 0
    out[2:4] = bytes((d[2] & 1, d[3] & 0xA0 | 0x10))             # 0x10: drawn by the GameCube code; every old model has it
    out[0x70:0x94] = d[0x70 + k:0x94 + k]
    P(">I", out, 0x7C, 0)
    more = [0x54, 0x58, 0x5C, 0xA4, 0xA8, 0xD0, 0xD4, 0xDC] if cur else [0x8C, 0x90, 0xB8, 0xBC, 0xC4]
    ends = sorted({u32(d, o) for o in list(range(0x18, 0x4C, 4)) + more
                   if 0xC0 <= u32(d, o) < size and not (cur and 0x44 <= o < 0x4C)} | {size})

    def chunk(p):
        s = u32(d, p)
        return d[s:min(e for e in ends if e > s)]

    count = [u16(d, o) for o in (n.position_count, n.normal_count, n.color_count, n.coord_count)]
    pos, joints = [list(v) for v in mesh.positions], len(mesh.joints)
    formats, pair = defaultdict(set), {}
    for corners in mesh.groups.values():
        for v in corners:
            formats[v[2]].add(v[1])
            if v[0] is not None and mesh.blends and v[0] >= joints:
                pair.setdefault(v[2], v[0])

    def main_joint(j):
        if j < joints or not mesh.blends:
            return j
        a, b, weight = mesh.blends[j - joints][:3]
        return a if weight >= 2 else b

    one = 1 << n.fraction
    for i, v in enumerate(pos):
        f = min(formats.get(i, {5}))
        if i in pair:
            rest = mesh.joints[main_joint(pair[i])][4:]
            scale = 256 if f in (3, 6) else one if f == 5 else 1
            for a in range(3):
                v[a] = clamp(v[a] - rest[a] * scale)
        if one != 1 and f not in (3, 6, 7):
            for a in range(3):
                v[a] = round(v[a] / one)
    P(">I", out, 0x28, add(b"".join(struct.pack(">3h", *v) for v in pos)))
    if u32(d, 0x2C) and count[1]:
        raw = struct.unpack_from(">%db" % (count[1] * (9 if d[0x24] & 8 else 3)), d, u32(d, 0x2C))
        P(">I", out, 0x2C, add(struct.pack(">%dh" % len(raw), *(x * 256 for x in raw))))
    for o, q in ((0x30, count[2] * 2), (0x34, count[3] * 4), (0x20, d[n.texture_count] * 4), (0x3C, joints * 28)):
        s = u32(d, o)
        if s:
            P(">I", out, o, add(d[s:s + q]))
    for o in (0x40, 0x18, 0x1C):
        if u32(d, o):
            P(">I", out, o, add(chunk(o)))
    shaders, base = bytearray(), u32(d, n.shaders)
    for i in range(d[n.shader_count]):
        r = d[base + i * n.shader_size:base + (i + 1) * n.shader_size]
        o = bytearray(r[:0x40])
        if cur:
            fl = u32(r, 0x3C)
            o[0x1C:0x20] = b"\xff" * 4
            P(">HBB", o, 0x38, (4 if fl & 8 else 0) | (0x10 if fl & 0x400 else 0) | (0x40 if fl & 0x40000000 else 0), r[0x40] | 8, r[0x41])
            P(">I", o, 0x3C, r[0x22] << 24)
            o[0x21:0x24] = bytes(3)
        else:
            P(">H", o, 0x38, u16(r, 0x38) >> 1)
        shaders += o
    P(">I", out, 0x38, add(shaders))
    records, base = bytearray(), u32(d, n.lists)
    for i in range(d[n.list_count]):
        r = d[base + i * n.list_size:base + (i + 1) * n.list_size]
        o = bytearray(0x34)
        o[4:0x12] = r[4:0x12]
        dl = d[u32(r, 0):][:u16(r, 4)]
        dl += bytes(-len(dl) & 31)
        P(">IH", o, 0, add(dl), len(dl))
        records += o
    P(">I", out, 0x94, add(records))
    stream = b"\x05" if empty else restream(mesh, d, n, main_joint)
    P(">IH", out, 0x98, add(stream + bytes(8)), len(stream))
    morphs, at = d[0xF9 if cur else 0xDF], u32(d, 0xDC if cur else 0xC4)
    if morphs and at:
        t = struct.unpack_from(">%dI" % morphs, d, at)
        first = min(t + (at,))
        moved = add(d[first:min([x for x in ends if x > max(t)] or [size])]) - first
        P(">I", out, 0xA0, at + moved)
        for i in range(morphs):
            P(">I", out, at + moved + 4 * i, t[i] + moved)
    else:
        morphs = 0
    skin = u32(d, n.skin)
    if skin and u16(d, n.skin_count):
        P(">I", out, 0x8C, add(d[skin:skin + 0x74 * u16(d, n.skin_count)]))
        P(">I", out, 0x90, add(chunk(n.skin_weights)))
    else:
        out[0x70:0x94] = bytes(0x24)
    out[0xA4:0xA8] = d[0xE0:0xE4] if cur else d[0xC8:0xCC]
    P(">4H", out, 0xA8, *count)
    out[0xB0:0xB4] = (d[0xEC:0xEE] if cur else d[0xD4:0xD6]) + b"\0\0"
    small = (0xF0, 0xF1, 0xF2, 0xF3, 0xF5, 0xF7, 0xF8, 0xF9, 0xFA) if cur else (0xD8, 0xD9, 0xDA, 0xDB, 0xDC, 0xDD, 0xDE, 0xDF, 0xE0)
    out[0xB4:0xBD] = bytes(d[x] for x in small)
    out[0xBB] = morphs
    pad(out)
    P(">I", out, 0x0C, len(out))
    return bytes(out)


def zlb(data):
    z = zlib.compress(data, 9)
    return struct.pack(">4s3I", b"ZLB\0", 1, len(data), len(z)) + z


def models(disc, folder):
    """MODELS.tab and MODELS.bin of one folder."""
    tab, data = words(disc.read(folder + "/MODELS.tab")), disc.read(folder + "/MODELS.bin")
    out, seen, end = bytearray(), {}, tab.index(0xFFFFFFFF) if 0xFFFFFFFF in tab else len(tab)
    for i in range(end):
        e = tab[i]
        at = e & 0xFFFFFF
        tab[i] = 0
        if not e >> 28 & 3 or at >= len(data):
            continue
        if at not in seen:
            try:
                m = model(unpack(data, at + 0x24)[0], i in EMPTY)
            except (ValueError, StopIteration, TypeError):
                continue
            pad(out)
            seen[at] = 0x10000000 | len(out)
            block = zlb(m)
            head = bytearray(data[at:at + 0x24])                  # the rest holds the number of animations and the largest one
            P(">4I", head, 0, 0xF0F0F0F0, len(m), 0xC, len(block))
            out += head + block
        tab[i] = seen[at]
    pad(out)
    return pack(tab), bytes(out)


def terrain_layout(b):
    for l in M.BLOCK_LAYOUTS:
        if M.fits(b, l):
            try:
                mesh = M.Mesh(b, l, True)
            except Exception:                                    # not this layout
                continue
            if not mesh.notes:
                return l, mesh
    raise ValueError("terrain layout")


def block(d):
    """A terrain block in the old form: other header, no height of its own, whole units."""
    l, mesh = terrain_layout(d)
    cur, f, out = l.name == "current", 1 << l.fraction, bytearray(0xC0)

    def add(data):
        pad(out)
        a = len(out)
        out.extend(data)
        return a

    height = struct.unpack_from(">h", d, l.height)[0] if l.height else 0
    k = 0 if cur else 2
    points, colors, coords, polygons, groups = (u16(d, o - k) for o in (0x90, 0x94, 0x96, 0x98, 0x9A))
    textures, lists, shaders = d[0xA0 - k], d[0xA1 - k], d[0xA2 - k]
    if lists > 64 or shaders > 64:
        raise ValueError("too many display lists or shaders")
    P(">H", out, 6, 8)

    P(">I", out, 0x58, add(b"".join(struct.pack(">3h", clamp(x / f), clamp(y / f + height), clamp(z / f)) for x, y, z in
                                    struct.iter_unpack(">3h", d[u32(d, l.positions):][:points * 6]))))
    P(">I", out, 0x5C, add(d[u32(d, l.colors):][:colors * 2] if colors else b"\xff\xff" * 2))
    P(">I", out, 0x60, add(d[u32(d, l.coords):][:coords * 4] or bytes(4)))
    numbers = d[u32(d, l.textures):][:textures * 4]
    P(">I", out, 0x54, add(numbers or bytes(4)))
    P(">I", out, 0x4C, add(d[u32(d, 0x4C):][:polygons * 8] or bytes(8)))
    g = bytearray(d[u32(d, 0x50):][:(groups + 1) * 0x14])
    for i in range(groups + 1 if height else 0):
        for o in (6, 8):
            P(">h", g, i * 0x14 + o, clamp(struct.unpack_from(">h", g, i * 0x14 + o)[0] + height))
    P(">I", out, 0x50, add(g))
    records = bytearray()
    for i in range(shaders):
        r = d[u32(d, l.shaders) + i * l.shader_size:][:l.shader_size]
        o = bytearray(r[:0x40])
        if l.shader_size == 0x44:
            fl = u32(r, 0x3C)
            o[0x3A:0x40] = r[0x40:0x42] + bytes(4)
            P(">i", o, 0x34, -1)
        else:
            fl = u16(r, 0x38)
        old = l.shader_size == 0x40
        P(">H", o, 0x38, (fl >> 1 & 0xF) | (0x10 if fl & (0x20 if old else 0x400) else 0)
          | (0x40 if fl & (0x40000080 if old else 0x40000000) else 0))
        records += o
    P(">I", out, 0x64, add(records))
    records = bytearray()
    for i in range(lists):
        r = d[u32(d, l.lists) + i * l.list_size:][:l.list_size]
        o = bytearray(0x34)
        dl = d[u32(r, 0):][:u16(r, 4)]
        dl += bytes(-len(dl) & 31)
        box = struct.unpack_from(">6h", r, 6)
        P(">IH6h", o, 0, add(dl), len(dl), *(clamp(v / f + (height if j in (1, 4) else 0)) for j, v in enumerate(box)))
        records += o
    P(">I", out, 0x68, add(records))
    for (p, s), q in zip(l.streams, (0x74, 0x7C, 0x84)):
        if u16(d, s):
            stream = restream(mesh, d, l._replace(streams=((p, s),)), lambda j: j)
            P(">IH", out, q, add(stream + bytes(8)), len(stream))
    out[0x8A:0x8E] = d[0x8A:0x8E]
    P(">8H", out, 0x8E, points, 0, colors, coords, polygons, groups, 0, 0)
    out[0x9E:0xA1] = bytes((textures, lists, shaders))
    out[0xA1:0xB0] = d[l.label:l.label + 11] + bytes(4)
    pad(out)
    P(">I", out, 8, len(out))
    return bytes(out)


def terrain(disc, base):
    """modNN.tab and modNN.bin of a folder; base is the path without the ending."""
    tab = words(disc.read(base + ".tab"))
    used = [i for i, e in enumerate(tab) if e >> 24 == 0x10]
    found = {}
    if disc.has(base + ".zlb.bin"):
        data = disc.read(base + ".zlb.bin")
        for i in used:
            b = unpack(data, tab[i] & 0xFFFFFF)[0] if tab[i] & 0xFFFFFF < len(data) else None
            if b:
                found[i] = b
    else:
        data, at = disc.read(base + ".bin"), 0
        for i in used:
            if at + 0xB0 >= len(data) or not 0xB0 <= u32(data, at + 8) <= len(data) - at:
                break
            found[i] = data[at:at + u32(data, at + 8)]
            at += u32(data, at + 8)
    if not found:
        return None
    out, last = bytearray(), max(found)
    for i in found:
        try:
            b = block(found[i])
        except (ValueError, KeyError, IndexError, struct.error):
            tab[i] = 0
            continue
        tab[i] = 0x10000000 | len(out)
        out += b
    for i, v in ((last + 1, 0x10000000 | len(out)), (last + 2, 0xFFFFFFFF)):
        if i < len(tab):
            tab[i] = v
    return pack(tab), bytes(out)


# ---------------------------------------------------------------- pictures

def picture(w, h, pixel):
    """RGB5A3 texture of our own; pixel(x, y) gives red, green, blue, alpha from 0 to 255."""
    d = bytearray(0x60)
    P(">2H", d, 0xA, w, h)
    d[0xF] = d[0x10] = d[0x19] = d[0x1A] = 1
    d[0x16] = 5
    for ty in range(0, h, 4):
        for tx in range(0, w, 4):
            for y in range(4):
                for x in range(4):
                    r, g, b, a = pixel(tx + x, ty + y)
                    d += struct.pack(">H", 0x8000 | r >> 3 << 10 | g >> 3 << 5 | b >> 3 if a >= 0xF0
                                     else a >> 5 << 12 | r >> 4 << 8 | g >> 4 << 4 | b >> 4)
    return bytes(d)


def letters(disc):
    """The letters of the disc's gametext files: {character: (font, width, height, top, pixels)}. Font 5 is the wide one."""
    out = {}
    for p in disc.names:
        if not (p.startswith("gametext/") and p.endswith(".bin")):
            continue
        r = parse(disc.read(p))
        for c in r["chars"] if r else ():
            old = out.get(c["code"])
            if c["font"] not in (0, 5) or old and (c["font"] == 0 or old[0] == 5):
                continue
            t, px = r["textures"][c["texture"]], {}
            for y in range(c["height"]):
                for x in range(c["width"]):
                    X, Y = c["x"] + x, c["y"] + y
                    b = t["data"][(Y // 8) * (t["width"] // 8) * 32 + (X // 8) * 32 + (Y % 8) * 4 + (X % 8) // 2]
                    px[x, y] = b & 15 if X & 1 else b >> 4
            out[c["code"]] = (c["font"], c["width"], c["height"], c["top"] if c["font"] == 5 else 0, px)
    return out


INSTEAD = {"{": "(", "}": ")", "[": "(", "]": ")", "`": "'", "|": "!", "_": "-", "*": "+", "=": "-", "#": "/", "^": "\u00a9"}


def fonts(disc):
    """Pictures for FONTS.bin. Its own are on no bank of the disc: the cells and spacing are original, the letter shapes are not."""
    glyphs, f, out = letters(disc), disc.read("FONTS.bin"), {}
    for k in range(1, u32(f, 0)):
        b = f[4 + k * 0x8C0:][:0x8C0]
        numbers, line = [x for x in struct.unpack(">64H", b[0x40:0xC0]) if x != 0xFFFF], u16(b, 0x22)
        cells = [(c,) + tuple(b[0xC0 + 8 * c:0xC8 + 8 * c]) for c in range(33, 256) if b[0xC0 + 8 * c] != 255]
        grow = 1 if b[:32].split(b"\0")[0].endswith(b"Out") else 0
        for n, number in enumerate(numbers):
            mine = [c for c in cells if c[1] == n]
            if not mine:
                continue
            W, H = (next(2 ** e for e in range(3, 10) if 2 ** e >= max(c[o] + c[o + 2] for c in mine)) for o in (5, 6))
            level = [[0] * W for _ in range(H)]
            for ch, _, _, _, _, u, v, cw, chh in mine:
                g = glyphs.get(ch) or glyphs.get(ord(INSTEAD.get(chr(ch), "?")))
                if g:
                    draw_letter(level, g, u, v, cw, chh, grow, line)
            d = bytearray(picture(8, 8, lambda x, y: (0, 0, 0, 0))[:0x60])
            P(">2H", d, 0xA, W, H)
            for ty in range(0, H, 4):
                for tx in range(0, W, 4):
                    for y in range(4):
                        for x in range(4):
                            q = level[ty + y][tx + x] / 15
                            d += struct.pack(">H", int(q * 7 + .5) << 12 | int(q * 15 + .5) * 0x111)
            out[number] = bytes(d)
    return out


def draw_letter(level, glyph, u, v, cw, chh, grow, line):
    font, gw, gh, top, px = glyph
    tall = 21.0 if font == 5 else gh
    sy = chh / tall if chh * 1.4 > line else 1
    lean = .2 if grow or chh > 12 else 0                         # the letters in the show videos are slanted
    sx = min((cw - 2 * grow - lean * chh / 2) / gw, 1.6 * sy)

    def sample(x, y):
        gx, gy = (x + lean * (y - chh / 2) - (cw - gw * sx) / 2 + .5) / sx - .5, (y + .5) / sy - top - .5
        ix, iy = int(gx // 1), int(gy // 1)
        fx, fy = gx - ix, gy - iy
        return sum(px.get((ix + a, iy + b), 0) * (fx if a else 1 - fx) * (fy if b else 1 - fy) for a in (0, 1) for b in (0, 1))

    around = range(-grow, grow + 1)
    for y in range(chh):
        for x in range(cw):
            if y + v < len(level) and x + u < len(level[0]):
                level[y + v][x + u] = min(15, 1.15 * max(sample(x + a, y + b) for a in around for b in around))


LINE, FILL, NONE = (190, 235, 255, 255), (16, 58, 112, 0xDF), (0, 0, 0, 0)
BRIEFING = {451: (1, 1), 452: (0, 1), 453: (2, 1), 454: (1, 0), 1031: (2, 0), 1032: (1, 2), 1033: (0, 2), 1034: (2, 2)}
SPEAKER = {1038: (1, 1), 1039: (0, 1), 1040: (2, 1), 1041: (1, 0), 1042: (2, 0), 1043: (1, 2), 1044: (0, 2)}


def border(ox, oy, start, width):
    d = max(ox, oy)
    if d < start:
        return FILL
    if d < start + width:
        return LINE if d - start < width - 1 else (96, 180, 240, 255)
    if ox > start and oy > start and abs(ox - oy) < 3 and d < start + width + 7:
        return LINE
    return NONE


def emblem(x, y):
    q = ((x - 44) / 32) ** 2 + ((y - 18) / 12) ** 2
    if .55 < q < 1:
        return LINE
    if q <= .55:
        return (40, 120, 220, 255) if q < .2 else (16, 58, 112, 255)
    return LINE if 25 <= y < 29 and x < 20 or 72 <= x < 76 and y < 16 else NONE


def window(number):
    """Our drawing of a piece of the briefing window; the rest of the lost interface pictures become empty."""
    if number == 1433:
        return picture(8, 8, lambda x, y: FILL)
    if number == 1057:
        return picture(80, 32, emblem)
    for group, W, H, start, width in ((BRIEFING, 32, 28, 7, 5), (SPEAKER, 8, 8, 1, 4)):
        if number in group:
            a, b = group[number]                                 # side: 0 middle, 1 before, 2 after
            w, h = W if a else 8, H if b else 8
            return picture(w, h, lambda x, y: border((w - 1 - x if a == 1 else x + 1) if a else 0,
                                                     (h - 1 - y if b == 1 else y + 1) if b else 0, start, width))
    return picture(8, 8, lambda x, y: NONE)


def interface(disc, dol):
    """TEXTABLE.bin with free numbers for the interface pictures that it sends to a test picture, and those pictures."""
    ids = set(struct.unpack_from(">95h", dol, Dol(dol).at(0x80304F70))) | {71, 628, 935, 993, 1127}
    table, pictures = bytearray(disc.read("TEXTABLE.bin")), {}
    for k, i in enumerate(sorted(i for i in ids if i > 0 and disc.table[i] == 0)):
        P(">H", table, 2 * i, FREE + k)
        pictures[FREE + k] = window(i)
    return bytes(table), pictures


def add_pictures(tab, data, pictures):
    """TEX0 or TEX1 bank with the pictures it lacks."""
    v, out = words(tab), bytearray(data)
    for i, p in pictures.items():
        if v[i] >> 30 and v[i] != 0xFFFFFFFF or i >= len(v) - 8:
            continue
        pad(out)
        head, p = p if isinstance(p, tuple) else (0x81, p)
        v[i] = head << 24 | len(out) // 2
        out += p
    pad(out)
    if v[-8]:
        v[-8] = sum(pack(v[:-8]))                                # sum of the bytes; the program stops if it is wrong
    return pack(v), bytes(out)


def all_pictures(disc):
    """{number: packed picture} of TEX0 over all folders."""
    out = {}
    for f in disc.folders("TEX0.tab"):
        if f in OLDER:
            continue
        data = disc.read(f + "/TEX0.bin")
        for i, e in enumerate(words(disc.read(f + "/TEX0.tab"))):
            at = (e & 0xFFFFFF) * 2
            if e >> 24 == 0x81 and i not in out and data[at:at + 3] == b"ZLB":
                out[i] = data[at:at + 16 + u32(data, at + 12)]
    return out


# ---------------------------------------------------------------- maps, objects, player

def placements(part):
    """Records of a packed object list."""
    x, p = zlib.decompressobj().decompress(part[0x30:]), 0
    while p + 24 <= len(x) and x[p + 2]:
        yield x[p:p + x[p + 2] * 4]
        p += x[p + 2] * 4


def maps(disc, drop):
    """MAPS.tab and MAPS.bin with the object list as part 4 of 7. drop: {map: object types to leave out}"""
    v, data = words(disc.read("MAPS.tab")), disc.read("MAPS.bin")
    out, m = bytearray(data), 0
    while 7 * m + 7 < len(v) and all(v[7 * m + k] <= v[7 * m + k + 1] <= len(data) for k in range(7)):
        a, b, c, d = v[7 * m + 4:7 * m + 8]
        part = data[c:d]
        if m in drop:
            size = len(zlib.decompressobj().decompress(part[0x30:]))
            z = zlib.compress(b"".join(r for r in placements(part) if u16(r, 0) not in drop[m]).ljust(size, b"\0"), 9)
            part = (part[:0x2C] + struct.pack(">I", len(z)) + z).ljust(d - c, b"\0")
            if len(part) != d - c:
                raise ValueError("object list grew")
        out[a:d] = part + data[a:c]
        v[7 * m + 5], v[7 * m + 6] = a + d - c, b + d - c
        m += 1
    return pack(v), bytes(out)


def world(disc):
    """globalma.bin without the maps from 64 up, for which the program has no room, and WARPTAB.bin
    with the first two levels of the select. The disc's own entries 0x2B and 0x1D already lie in
    Test of Fear and the boss level."""
    g = disc.read("globalma.bin")
    g = [g[i:i + 12] for i in range(0, len(g) - 11, 12)]
    g = [e for e in g if struct.unpack_from(">h", e, 6)[0] < 64]
    where = {struct.unpack_from(">h", e, 6)[0]: struct.unpack_from(">3h", e) for e in reversed(g)}
    v, data, warps = words(disc.read("MAPS.tab")), disc.read("MAPS.bin"), bytearray(disc.read("WARPTAB.bin"))
    for entry, m in ((0x63, 7), (0x61, 12)):
        for r in placements(data[v[7 * m + 6]:v[7 * m + 7]]):
            if u16(r, 0) == 0xD and r[0x19] == 0:                # first setuppoint of the map
                x, y, z = struct.unpack_from(">3f", r, 8)
                column, row, layer = where[m]
                P(">3fi", warps, 16 * entry, x + 640 * column, y, z + 640 * row, layer)
                break
    return b"".join(g).ljust(768, b"\0"), bytes(warps)


# header of an object definition: to, from, length
FIELDS = ((0x00, 0x00, 0x50), (0x5F, 0x58, 0x0F), (0x6F, 0x57, 1), (0x5A, 0x52, 2), (0x5C, 0x54, 3), (0x70, 0x68, 4), (0x76, 0x6C, 8),
          (0x8E, 0x74, 6), (0x94, 0x7C, 4), (0x98, 0x7B, 1), (0x99, 0x80, 3), (0x9C, 0x83, 5), (0xA0, 0x88, 0x18))
OFFSETS = (8, 0xC, 0x10, 0x18, 0x1C, 0x20, 0x24, 0x28, 0x2C, 0x40)
# numbers of the object modules: shipped, in this program, how many in a row
MODULES = ((0x0, 0x5, 5), (0x6, 0xC, 10), (0x11, 0x16, 2), (0x14, 0x1D, 3), (0x17, 0x1B, 1), (0x18, 0x22, 21), (0x2F, 0x38, 1), (0x34, 0x39, 3),
           (0x39, 0x3E, 1), (0x3C, 0x45, 2), (0x3E, 0x43, 2), (0x42, 0x47, 3), (0x45, 0x54, 20), (0x5C, 0x6A, 82), (0xC7, 0xD5, 1),
           (0xC9, 0xD2, 1), (0xCE, 0xD6, 1), (0xD0, 0xDD, 6), (0xD7, 0xE4, 1), (0xDF, 0xE7, 1), (0xE2, 0xE9, 10), (0xEF, 0xF5, 3),
           (0xF2, 0xF3, 1), (0xF3, 0xFA, 12), (0xFF, 0x107, 7), (0x107, 0x10F, 2), (0x10A, 0x111, 5), (0x110, 0x118, 13), (0x11D, 0x127, 1),
           (0x11E, 0x12C, 2), (0x120, 0x130, 4), (0x12B, 0x12F, 2), (0x12D, 0x136, 19), (0x142, 0x149, 1), (0x143, 0xF4, 1), (0x144, 0x14A, 17),
           (0x156, 0x15B, 4), (0x15C, 0x161, 5), (0x162, 0x167, 2), (0x165, 0x16A, 2), (0x16A, 0x16F, 2), (0x16E, 0x173, 4), (0x174, 0x179, 1),
           (0x176, 0x17B, 1), (0x178, 0x17D, 2), (0x17B, 0x180, 1), (0x17D, 0x182, 1), (0x17F, 0x184, 1), (0x183, 0x188, 9), (0x18E, 0x191, 10),
           (0x19A, 0x19D, 2), (0x19D, 0x1A0, 5), (0x1A5, 0x1A8, 7), (0x1B0, 0x1B1, 1), (0x1B3, 0x1BC, 1), (0x1B5, 0x1C5, 12), (0x1C1, 0x1D2, 1),
           (0x1C2, 0x1F5, 1), (0x1C3, 0x1D8, 7), (0x1CA, 0x1E0, 16), (0x1DA, 0x1F2, 1), (0x1DB, 0x1F4, 1), (0x1E1, 0x1F7, 1), (0x1E3, 0x1FB, 2),
           (0x1E6, 0x200, 1), (0x1E8, 0x203, 20), (0x1FE, 0x212, 2), (0x201, 0x21A, 19), (0x214, 0x228, 1), (0x215, 0x22A, 2), (0x217, 0x231, 8),
           (0x21F, 0x23A, 34), (0x244, 0x25E, 17), (0x256, 0x272, 1), (0x259, 0x27A, 1), (0x25B, 0x27B, 1), (0x269, 0x271, 1), (0x284, 0x28C, 2),
           (0x287, 0x28F, 1), (0x28B, 0x293, 1), (0x295, 0x299, 1), (0x297, 0x29D, 8), (0x29F, 0x2A0, 1), (0x2A0, 0x2A6, 1), (0x2A1, 0x229, 1),
           (0x2A2, 0x2A7, 1), (0x2A4, 0x2A8, 4), (0x2A8, 0x2A7, 1), (0x2AA, 0x2B0, 1), (0x2AD, 0x2B3, 1), (0x2B0, 0x2B6, 7), (0x2B9, 0x2AF, 1),
           (0x2BA, 0x2BF, 1), (0x2BC, 0x2C1, 2), (0x2C2, 0x2C7, 3), (0x2C6, 0x2CB, 1), (0x2C8, 0x2CD, 1), (0x2C9, 0x2C9, 1), (0x2CD, 0x2D1, 25),
           (0x2E6, 0x2EB, 1), (0x2E9, 0x2ED, 1), (0x2EC, 0x2EF, 1), (0x2ED, 0x2F1, 9), (0x2F9, 0x2FA, 2))


def objects(disc):
    """OBJECTS.tab and OBJECTS.bin: a longer header, other module numbers, Fox as first model of the player."""
    tab, data = words(disc.read("OBJECTS.tab")), disc.read("OBJECTS.bin")
    module = {a + k: b + k for a, b, n in MODULES for k in range(n)}
    index = struct.unpack(">%dh" % (len(disc.read("OBJINDEX.bin")) // 2), disc.read("OBJINDEX.bin"))
    out, new = bytearray(), []
    for i in range(tab.index(0xFFFFFFFF) - 1):
        o, h = data[tab[i]:tab[i + 1]], bytearray(0xB8)
        for to, at, n in FIELDS:
            h[to:to + n] = o[at:at + n]
        for p in OFFSETS:
            if u32(o, p) or p in (8, 0xC, 0x10, 0x2C):
                P(">I", h, p, u32(o, p) + 0x18)
        P(">H", h, 0x58, module[u16(o, 0x50)] + 1 if u16(o, 0x50) in module else 0)
        new.append(len(out))
        out += h + o[0xA0:]
        pad(out)
    for kind in (0x00, 0x1F):
        at = new[index[kind]]
        P(">3I", out, at + u32(out, at + 8), *PLAYER)
    new += [len(out), 0xFFFFFFFF]
    return pack(new + [0] * (-len(new) & 7)), bytes(out)


def animations(disc):
    """The player's animations, each from the first folder that has it."""
    first = struct.unpack(">%dH" % (len(disc.read("MODANIM.TAB")) // 2), disc.read("MODANIM.TAB"))
    data, wanted, out = disc.read("MODANIM.BIN"), set(), {}
    for m in PLAYER:
        wanted |= {x for x, in struct.iter_unpack(">h", data[first[m]:first[m + 1]]) if x >= 0}
    for f in disc.folders("ANIM.TAB"):
        if f in OLDER:
            continue
        tab, bank = words(disc.read(f + "/ANIM.TAB")), None
        for i in wanted - out.keys():
            if tab[i] >> 28 == 1:
                bank = bank or disc.read(f + "/ANIM.BIN")
                out[i] = bank[tab[i] & 0xFFFFFFF:tab[i + 1] & 0xFFFFFFF]
    return out


def add_player(disc, folder, extra):
    """Animations, player models, sun and moon that a folder lacks."""
    if extra:
        tab, data, out = words(disc.read(folder + "/ANIM.TAB")), disc.read(folder + "/ANIM.BIN"), bytearray()
        n, new = tab.index(0xFFFFFFFF) - 1, []
        for i in range(n):                                       # the size of an entry is the distance to the next one
            x, flag = data[tab[i] & 0xFFFFFFF:tab[i + 1] & 0xFFFFFFF], tab[i] >> 28
            if not flag and i in extra:
                x, flag = extra[i], 1
            new.append(flag << 28 | len(out))
            out += x
        disc.new[folder + "/ANIM.TAB"], disc.new[folder + "/ANIM.BIN"] = pack(new + [len(out)] + tab[n + 1:]), bytes(out)
    tab, data = words(disc.new[folder + "/MODELS.tab"]), bytearray(disc.new[folder + "/MODELS.bin"])
    for i in (PLAYER if extra else ()) + SKY:
        if tab[i] >> 28 == 1:
            continue
        for f in disc.folders("MODELS.tab"):
            t = words(disc.new[f + "/MODELS.tab"]) if f not in OLDER and f + "/MODELS.tab" in disc.new else ()
            if i < len(t) and t[i] >> 28 == 1:
                b, at = disc.new[f + "/MODELS.bin"], t[i] & 0xFFFFFF
                tab[i] = 0x10000000 | len(data)
                data += b[at:at + 0x24 + u32(b, at + 0xC)]
                pad(data)
                break
    disc.new[folder + "/MODELS.tab"], disc.new[folder + "/MODELS.bin"] = pack(tab), bytes(data)


def player_pictures(disc):
    """{number: (first byte of the entry, packed picture)} of TEX1 that the models of the player, the sun and the moon use."""
    wanted, out = set(), {}
    for f in disc.folders("MODELS.tab"):
        if f in OLDER:
            continue
        tab, data = words(disc.read(f + "/MODELS.tab")), None
        for i in PLAYER + SKY:
            if i < len(tab) and tab[i] >> 28 == 1:
                data = data or disc.read(f + "/MODELS.bin")
                d = unpack(data, (tab[i] & 0xFFFFFF) + 0x24)[0]
                n = next(l for l in M.MODEL_LAYOUTS if M.fits(d, l))
                for t in struct.unpack_from(">%dI" % d[n.texture_count], d, u32(d, 0x20)):
                    wanted.add(t)                                # a place in TEX1, not a number of TEXTABLE
    for f in disc.folders("TEX1.tab"):
        if f in OLDER:
            continue
        tab, data = words(disc.read(f + "/TEX1.tab")), None
        places = sorted({(x & 0xFFFFFF) * 2 for x in tab[:-8] if x >> 30 and x != 0xFFFFFFFF})
        for i in sorted(wanted - out.keys()):
            if i < len(tab) - 8 and tab[i] >> 30 and tab[i] != 0xFFFFFFFF:
                data = data or disc.read(f + "/TEX1.bin")
                at = (tab[i] & 0xFFFFFF) * 2
                end = next((p for p in places if p > at), len(data))
                out[i] = (tab[i] >> 24, data[at:end])            # up to the next picture: some have several frames
    return out


def build(read, names, start=WORLD_MAP):
    """(program, {path: contents}); see the top of the file."""
    disc = Disc(read, names)
    dol = read("default.dol")
    for f in disc.folders("MODELS.tab"):
        if f not in SKIP:
            disc.new[f + "/MODELS.tab"], disc.new[f + "/MODELS.bin"] = models(disc, f)
    for n in disc.names:
        f, _, file = n.partition("/")
        if file.startswith("mod") and file.endswith(".tab") and f not in SKIP and n != "animtest/mod41.tab" and disc.has(n[:-3] + "bin"):
            r = terrain(disc, n[:-4])
            if r:
                disc.new[n], disc.new[n[:-3] + "bin"] = r
    disc.new["TEXTABLE.bin"], lost = interface(disc, dol)
    own = {i: zlb(p) for i, p in {**fonts(disc), **lost}.items()}
    every = {**all_pictures(disc), **own}
    for n in disc.names:
        f = n[:-9]
        if (n == "TEX0.tab" or n.endswith("/TEX0.tab")) and f not in SKIP + ("insidegal", "Copy of swaphol") and len(read(n)) >= 3000:
            full = f in ("", "worldmap", "animtest") + LEVEL_FOLDERS
            disc.new[n], disc.new[n[:-3] + "bin"] = add_pictures(read(n), read(n[:-3] + "bin"), every if full else own)
    player = player_pictures(disc)
    for f in LEVEL_FOLDERS + ("worldmap",):
        t, b = f + "/TEX1.tab", f + "/TEX1.bin"
        disc.new[t], disc.new[b] = add_pictures(read(t), read(b), player)
    # 0x811 is a newer shield of the World Map, 0x58 another object that this program can not run
    disc.new["MAPS.tab"], disc.new["MAPS.bin"] = maps(disc, {WORLD_MAP: {0x811, 0x58}})
    disc.new["globalma.bin"], disc.new["WARPTAB.bin"] = world(disc)
    disc.new["OBJECTS.tab"], disc.new["OBJECTS.bin"] = objects(disc)
    extra = animations(disc)
    for f in LEVEL_FOLDERS:
        add_player(disc, f, extra)
    add_player(disc, "worldmap", None)
    return program(dol, start), disc.new
