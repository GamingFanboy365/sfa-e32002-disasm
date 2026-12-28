"""Terrain of BLOCKS.bin (oldest GameCube form) for the shipped program, and pictures of the Nintendo 64 ROM in GameCube form.

The landscapes are the ones of the Nintendo 64 game: for Willow Grove, Dragon Rock and four others nearly all triangles are the same."""
import struct

import land
from land import CURRENT, HOLES, Bank, Block, Part, Surface, u16, u32

GROUND = 25              # kind of surface of most groups in the later landscapes
STRIP = 80              # a face mask has one bit for each strip of 80 units: x in the low byte, z in the high one


def face_mask(points):
    out = 0
    for shift, axis in ((0, 0), (8, 2)):
        low, high = min(p[axis] for p in points), max(p[axis] for p in points)
        for i in range(8):
            if low <= (i + 1) * STRIP and high >= i * STRIP:
                out |= 1 << i + shift
    return out


class OldBlock(Block):
    """A block of BLOCKS.bin with the attributes of land.Block."""

    def __init__(self, d):
        end = d.index(b"\0", 0x9B)
        self.name = d[0x9B:end].decode()
        self.kind = CURRENT
        self.flags = 8

        def rows(pointer, count, form):
            row, start = struct.Struct(">" + form), u32(d, pointer)
            return list(row.iter_unpack(d[start:start + count * row.size]))

        self.positions = [tuple(map(float, p)) for p in rows(0x5C, u16(d, 0x86), "3h")]
        self.colors = [c for c, in rows(0x60, u16(d, 0x8A), "H")]
        self.coords = rows(0x64, u16(d, 0x8C), "2h")
        self.textures = [t for t, in rows(0x58, d[0x98], "I")]
        self.surfaces = [self._shader(d[u32(d, 0x68) + 0x3C * i:][:0x3C]) for i in range(d[0x9A])]
        faces = [(*f[:3], face_mask([self.positions[i] for i in f[:3]])) for f in rows(0x4C, u16(d, 0x8E), "8H")]
        count = u16(d, 0x92)
        groups = [struct.unpack_from(">H6h3H", d, u32(d, 0x50) + 20 * i) for i in range(count + 1)] if count else []
        # The last fields hold leftovers of the tool; only the bits 2 and 4 are kept.
        self.groups = [(faces[a[0]:b[0]], 0, 0, a[9] & 6) for a, b in zip(groups, groups[1:])]
        self.parts = []
        self._commands(d)

    @staticmethod
    def _shader(r):
        """0x3C bytes: the head as later, two layers, the reflection, then arrays, flags, number of layers"""
        arrays, raw, count = r[0x38], r[0x39], r[0x3A]
        layers = [(*struct.unpack_from(">iB", r, 0x24 + 8 * i), r[0x29 + 8 * i]) for i in range(2)][:count]
        effect = struct.unpack_from(">i", r, 0x34)[0]
        flags = (raw & 0x0F) << 1 | (HOLES if raw & 0x10 else 0)
        return Surface(r[:0x24], layers, None if effect == -1 else effect, b"\xFF" * 4, flags & 0x40C, arrays)

    def _commands(self, d):
        start, size = u32(d, 0x7C), u16(d, 0x80)
        bits, at = int.from_bytes(d[start:start + size], "little"), 0

        def get(n):
            nonlocal at
            at += n
            return bits >> at - n & (1 << n) - 1

        surface = wide = None
        while at < size * 8:
            command = get(4)
            if command == 1:
                surface = get(6)
            elif command == 2:
                number = get(6)
                at_list, length = u32(d, u32(d, 0x6C) + 4 * number), u16(d, u32(d, 0x70) + 2 * number)
                layers = len(self.surfaces[surface].layers)
                row = struct.Struct(">" + "BH"[wide[0]] + "BH"[wide[1]] + "BH"[wide[2]] * layers)
                self.parts.append(Part(0, surface, wide, self._primitives(d[at_list:at_list + length], row)))
            elif command == 3:
                wide = get(1), get(1), get(1)
            elif command == 4:
                get(8 * get(4))
            elif command == 5:
                return
            else:
                raise ValueError(f"{self.name}: drawing command {command}")


def old_blocks(disc, number):
    return [OldBlock(b) for b in land.split_blocks(disc.read("BLOCKS.bin")) if b[0x9B:].startswith(b"mod%d." % number)]


# ------------------------------------------------------------------ pictures of the ROM

def rom_picture(frame):
    """An unpacked picture of TEX0/TEX1 of the ROM -> (width, height, wrap s, wrap t, [(r, g, b, a)])"""
    w, h, form = frame[0] | (frame[0x1B] >> 4) << 8, frame[1] | (frame[0x1B] & 15) << 8, frame[2] & 15
    if len(frame) == 0x20 + 2736 and (w, h) == (32, 44):        # with smaller copies behind it
        h = 32
    bits = (32, 16, 8, 4, 16, 8, 4, 4)[form]
    row, half = w * bits // 8, 8 if form == 0 else 4
    data = bytearray(frame[0x20:0x20 + row * h])
    for y in range(1, h, 2):                                    # odd lines have the halves of each 64 (128) bits swapped
        for i in range(y * row, (y + 1) * row - half, 2 * half):
            data[i:i + half], data[i + half:i + 2 * half] = data[i + half:i + 2 * half], data[i:i + half]

    def color16(v):
        r, g, b = v >> 11, v >> 6 & 31, v >> 1 & 31
        return r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2, 255 * (v & 1)

    if form == 0:
        points = list(struct.iter_unpack("4B", data))
    elif form == 1:
        points = [color16(v) for v, in struct.iter_unpack(">H", data)]
    elif form == 2:
        points = [(v, v, v, 255) for v in data]
    elif form == 4:
        points = [(i, i, i, a) for i, a in struct.iter_unpack("2B", data)]
    elif form == 5:
        points = [((v >> 4) * 17,) * 3 + ((v & 15) * 17,) for v in data]
    else:
        nibbles = [n for v in data for n in (v >> 4, v & 15)]
        if form == 3:
            points = [(v * 17,) * 3 + (255,) for v in nibbles]
        elif form == 6:
            points = [((v >> 1) * 255 // 7,) * 3 + (255 * (v & 1),) for v in nibbles]
        else:
            start = 0x20 + w * (frame[1] | (frame[0x1B] & 15) << 8) * bits // 8
            palette = [color16(v) for v, in struct.iter_unpack(">H", frame[start:start + 32])]
            points = [palette[v] for v in nibbles]
    wrap = {0: 1, 1: 2, 2: 0}                                   # repeat, mirror, clamp
    return w, h, wrap.get(frame[0x1C], 1), wrap.get(frame[0x1E], 1), points


def tiles5a3(w, h, points):
    out = bytearray()
    for ty in range(0, h, 4):
        for tx in range(0, w, 4):
            for y in range(ty, ty + 4):
                for x in range(tx, tx + 4):
                    r, g, b, a = points[min(y, h - 1) * w + min(x, w - 1)]
                    out += struct.pack(">H", 0x8000 | r >> 3 << 10 | g >> 3 << 5 | b >> 3 if a >= 0xE0
                                       else a >> 5 << 12 | r >> 4 << 8 | g >> 4 << 4 | b >> 4)
    return bytes(out)


def smaller(w, h, points):
    W, H, out = max(1, w // 2), max(1, h // 2), []
    for y in range(H):
        for x in range(W):
            four = [points[min(2 * y + j, h - 1) * w + min(2 * x + i, w - 1)] for j in (0, 1) for i in (0, 1)]
            weight = sum(p[3] for p in four)
            out.append(tuple(sum(p[c] * p[3] for p in four) // weight if weight else sum(p[c] for p in four) // 4 for c in range(3))
                       + (weight // 4,))
    return W, H, out


def gc_picture(w, h, wrap_s, wrap_t, points, small=True):
    """The game's texture: 0x60 bytes of header, RGB5A3, and smaller copies."""
    head, data, levels = bytearray(0x60), tiles5a3(w, h, points), 0
    size = w, h
    while small and w > 4 and h > 4:
        w, h, points = smaller(w, h, points)
        data += tiles5a3(w, h, points)
        levels += 1
    struct.pack_into(">3H", head, 0x0A, *size, 1)
    head[0x10], head[0x16], head[0x17], head[0x18] = 1, 5, wrap_s, wrap_t
    head[0x19], head[0x1A], head[0x1D] = 5 if levels else 1, 1, levels
    return bytes(head) + data + bytes(-len(data) & 31)


# ------------------------------------------------------------------ one landscape

def convert(disc, number, bank, picture):
    """([current blocks as bytes], [OldBlock]). picture(old number) -> (key, [frames]) or a number of `bank`."""
    free = bank.free_numbers(land.current_banks(disc))
    done, blocks, old = {}, [], old_blocks(disc, number)
    for b in old:
        used = {layer[0] for p in b.parts for layer in b.surfaces[p.surface].layers}
        for i, t in enumerate(b.textures):
            if i not in used:
                b.textures[i] = 0
                continue
            if t not in done:
                found = picture(t)
                if not isinstance(found, int):
                    if found[0] not in bank.added:
                        bank.add(found[0], found[1], next(free))
                    found = bank.added[found[0]]
                done[t] = found
            b.textures[i] = done[t]
        for i, (faces, a, kind, flags) in enumerate(b.groups):
            b.groups[i] = faces, a, GROUND, flags & 2 or 4                   # 2: things pass through
        lift_overlays(b)
        blocks.append(land.write_block(b, b.textures))
    return blocks, old


def lift_overlays(b):
    """Pictures laid over other triangles: the N64 has a depth test made for it.  Here they are blended and lie one unit in front.
    Where such a picture goes on beside the overlay it is solid, on the other side it fades out: in the ROM the alpha of
    these corners is 0 and 255 (the weight of the picture below); BLOCKS.bin has lost it."""
    def triangles(p):
        for kind, _, v in p.primitives:
            n = len(v)
            for i in range(0, n - 2, 3 if kind == land.TRIANGLES else 1):
                yield ((v[0], v[i + 2], v[i + 1]) if kind == land.FAN else (v[i], v[i + 1], v[i + 2]) if kind == land.STRIP and i & 1
                       else (v[i], v[i + 2], v[i + 1]))         # front side counterclockwise

    def corners(t):
        return b.corners([v[0] for v in t])

    solid = [p for p in b.parts if not b.surfaces[p.surface].flags & HOLES]
    below = {corners(t) for p in solid for t in triangles(p)}
    for p in b.parts:
        s = b.surfaces[p.surface]
        if not s.flags & HOLES or not all(corners(t) in below for t in triangles(p)):
            continue
        beside = {b.positions[v[0]] for q in solid if b.surfaces[q.surface].layers[:1] == s.layers[:1] for t in triangles(q) for v in t}
        normal, moved = {}, {}
        for t in triangles(p):
            k, l, m = (b.positions[v[0]] for v in t)
            u, w = [y - x for x, y in zip(k, l)], [y - x for x, y in zip(k, m)]
            n = [u[i - 2] * w[i - 1] - u[i - 1] * w[i - 2] for i in range(3)]
            for v in t:
                normal[v[0]] = [x + y for x, y in zip(normal.get(v[0], (0, 0, 0)), n)]
        p.stream, s.flags = 1, s.flags & ~HOLES | land.BLEND
        for kind, form, rows in p.primitives:
            for i, v in enumerate(rows):
                if v[:2] not in moved:
                    at, n = b.positions[v[0]], normal.get(v[0], (0, 1, 0))
                    size = sum(x * x for x in n) ** .5 or 1
                    moved[v[:2]] = len(b.positions), len(b.colors)
                    b.positions.append(tuple(x + y / size for x, y in zip(at, n)))
                    b.colors.append(b.colors[v[1]] & 0xFFF0 | (0 if beside and at not in beside else 15))
                rows[i] = (*moved[v[:2]], *v[2:])
        p.wide = 1, 1, 1


def new_files(disc, number, blocks):
    """(mod<N>.zlb.bin, mod<N>.tab) of a landscape that has none yet"""
    first, places, data = land.first_block(disc, number), [], b""
    for b in blocks:
        places.append(0x10000000 | len(data))
        data += land.zlb(b)
        data += bytes(-len(data) & 31)
    tab = [0] * first + places + [0xFFFFFFFF]
    return data, struct.pack(f">{len(tab)}I", *tab) + bytes(4 * (-len(tab) % 8))
