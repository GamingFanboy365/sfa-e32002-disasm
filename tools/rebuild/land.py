"""Older landscapes of the disc, rewritten so that the shipped executable (sys/main.dol) reads them.

    files(disc) -> {path on the disc: new contents}

`disc` needs .files (a dict or set of paths) and .read(path) -> bytes, like the class Disc in tools/sfa/disc.py.
Only the standard library is used, and everything that is written comes from the disc."""
import re
import struct
import zlib

TRIANGLES, STRIP, FAN, QUADS = 0x90, 0x98, 0xA0, 0x80


def u16(d, at):
    return d[at] << 8 | d[at + 1]


def s16(d, at):
    return struct.unpack_from(">h", d, at)[0]


def u32(d, at):
    return struct.unpack_from(">I", d, at)[0]


# ------------------------------------------------------------------ containers

def zlb(data):
    packed = zlib.compress(data, 9)
    return b"ZLB\0" + struct.pack(">3I", 1, len(data), len(packed)) + packed


def unzlb(data, at=0):
    size, packed = struct.unpack_from(">2I", data, at + 8)
    out = zlib.decompress(data[at + 16:at + 16 + packed])
    if len(out) != size:
        raise ValueError(f"ZLB output is {len(out)} bytes, not {size}")
    return out


def lzo1x(data):
    """Decompresses an LZO1X stream."""
    out = bytearray()
    ip, state = 0, 0

    def run(base):
        nonlocal ip
        n = 0
        while data[ip] == 0:
            n += 255
            ip += 1
        n += base + data[ip]
        ip += 1
        return n

    def copy(distance, length):
        if distance > len(out):
            raise ValueError("LZO match before the start of the output")
        for _ in range(length):
            out.append(out[-distance])

    if data[0] > 17:
        n = data[0] - 17
        out += data[1:1 + n]
        ip, state = 1 + n, min(n, 4)
    while True:
        t = data[ip]
        ip += 1
        if t < 16:
            if state == 0:
                n = 3 + (t if t else run(15))
                out += data[ip:ip + n]
                ip += n
                state = 4
                continue
            b = data[ip]
            ip += 1
            if state < 4:
                copy(1 + (t >> 2) + (b << 2), 2)
            else:
                copy(2049 + (t >> 2) + (b << 2), 3)
            state = t & 3
        elif t < 64:
            base = 31 if t >= 32 else 7
            n = 2 + (t & base or run(base))
            low = data[ip] | data[ip + 1] << 8
            ip += 2
            if t >= 32:
                copy(1 + (low >> 2), n)
            else:
                distance = ((t & 8) << 11) + (low >> 2)
                if distance == 0:
                    break
                copy(0x4000 + distance, n)
            state = low & 3
        else:
            b = data[ip]
            ip += 1
            if t < 128:
                copy(1 + (t >> 2 & 7) + (b << 3), 3 + (t >> 5 & 1))
            else:
                copy(1 + (t >> 2 & 7) + (b << 3), 5 + (t >> 5 & 3))
            state = t & 3
        out += data[ip:ip + state]
        ip += state
    return bytes(out)


def split_blocks(data):
    """Uncompressed terrain file -> [block]"""
    out, p = [], 0
    while p + 12 <= len(data) and u32(data, p + 8):
        out.append(data[p:p + u32(data, p + 8)])
        p += u32(data, p + 8)
    return out


def words(data):
    return [v for v, in struct.iter_unpack(">I", data[:len(data) // 4 * 4])]


def current_blocks(disc, folder, number):
    """[block] of mod<N>.zlb.bin in the order of the numbers. The last entry of the .tab is the end of the file."""
    data = disc.read(f"{folder}/mod{number}.zlb.bin")
    places = [v & 0xFFFFFF for v in words(disc.read(f"{folder}/mod{number}.tab")) if v >> 24 == 0x10]
    return [unzlb(data, p) for p in places if data[p:p + 4] == b"ZLB\0"]


def file_index(number):
    """Number of mod<N> in the tables of the disc: there is no mod5."""
    return number - 1 if number > 5 else number


def first_block(disc, number):
    """Number that block 0 of mod<N> has in HITS.tab"""
    return struct.unpack_from(">h", disc.read("TRKBLK.tab"), 2 * file_index(number))[0]


def pack_blocks(blocks, old_tab):
    """(mod<N>.zlb.bin, mod<N>.tab). The new blocks take the places of the entries that the old .tab has."""
    tab = words(old_tab)
    places = [i for i, v in enumerate(tab) if v >> 24 == 0x10]
    if len(blocks) > len(places):
        raise ValueError(f"{len(blocks)} blocks, but only {len(places)} places")
    data = b""
    for i, block in zip(places, blocks):
        tab[i] = 0x10000000 | len(data)
        data += zlb(block)
    for i in places[len(blocks):]:      # the end of the file
        tab[i] = 0x10000000 | len(data)
    return data + bytes(-len(data) & 31), struct.pack(f">{len(tab)}I", *tab)


# ------------------------------------------------------------------ blocks of any generation

class Kind:
    """Places of the fields in the header of a terrain block."""

    def __init__(self, name, label, streams, counts, shader, record, fraction=0, height=None):
        self.name, self.label, self.streams = name, label, streams
        self.textures, self.positions, self.colors, self.coords, self.shaders, self.lists = 0x54, 0x58, 0x5C, 0x60, 0x64, 0x68
        self.faces, self.groups = 0x4C, 0x50
        (self.n_positions, self.n_colors, self.n_coords, self.n_faces, self.n_groups,
         self.n_textures, self.n_lists, self.n_shaders) = counts
        self.shader, self.record, self.fraction, self.height = shader, record, fraction, height


STREAMS, DEBUG_STREAMS = ((0x78, 0x84), (0x7C, 0x86), (0x80, 0x88)), ((0x74, 0x78), (0x7C, 0x80), (0x84, 0x88))
COUNTS = 0x8E, 0x92, 0x94, 0x96, 0x98, 0x9E, 0x9F, 0xA0
CURRENT = Kind("current", 0xA4, STREAMS, (0x90, 0x94, 0x96, 0x98, 0x9A, 0xA0, 0xA1, 0xA2), 0x44, 0x1C, 3, 0x8E)
OLD = Kind("old", 0xA2, STREAMS, COUNTS, 0x44, 0x38)
DEBUG = Kind("debug", 0xA1, DEBUG_STREAMS, COUNTS, 0x40, 0x34)
DEBUG2 = Kind("debug2", 0xA1, DEBUG_STREAMS, COUNTS, 0x44, 0x38)
DEBUG3 = Kind("debug3", 0xA1, DEBUG_STREAMS, COUNTS, 0x40, 0x38)

# flags of a surface in the current generation
FOG, ONE_SIDED, HOLES, BLEND, WATER = 4, 8, 0x400, 0x40000000, 0x80000000


class Surface:
    """head: the first 0x24 bytes of the record, the same in all generations; layers: [(texture, mode, scroll)];
    effect: texture of a reflection or None."""

    def __init__(self, head, layers, effect, tail, flags, arrays):
        self.head, self.layers, self.effect, self.tail, self.flags, self.arrays = head, layers, effect, tail, flags, arrays


class Part:
    """One display list: surface number, stream (0 solid, 1 see-through, 2 water), sizes of the numbers, primitives.
    A primitive is (kind, format, [(position, color, coord, ...)])."""

    def __init__(self, stream, surface, wide, primitives):
        self.stream, self.surface, self.wide, self.primitives = stream, surface, wide, primitives


class Block:
    def __init__(self, data):
        self.name = re.search(rb"mod\d+\.\d+", data[0x90:0xC0]).group().decode()
        errors = []
        for kind in (CURRENT, OLD, DEBUG, DEBUG2, DEBUG3):
            if data[kind.label:kind.label + 3] != b"mod":
                continue
            try:
                self._read(data, kind)
                return
            except (ValueError, IndexError, struct.error) as e:
                errors.append(f"{kind.name}: {e}")
        raise ValueError(self.name + ": " + "; ".join(errors))

    def _read(self, d, k):
        self.kind, scale = k, 1 << k.fraction
        up = s16(d, k.height) if k.height else 0

        def rows(pointer, count, form):
            row, start = struct.Struct(">" + form), u32(d, pointer)
            return list(row.iter_unpack(d[start:start + u16(d, count) * row.size]))

        self.flags = u16(d, 4)
        self.positions = [(x / scale, y / scale + up, z / scale) for x, y, z in rows(k.positions, k.n_positions, "3h")]
        self.colors = [c for c, in rows(k.colors, k.n_colors, "H")]
        self.coords = rows(k.coords, k.n_coords, "2h")
        self.textures = [u32(d, u32(d, k.textures) + 4 * i) for i in range(d[k.n_textures])]
        self.faces = rows(k.faces, k.n_faces, "4H")
        count = u16(d, k.n_groups)
        groups = [struct.unpack_from(">H6h3H", d, u32(d, k.groups) + 20 * i) for i in range(count + 1)] if count else []
        # [(faces, bytes 0E, 10, 12)]
        self.groups = [(self.faces[a[0]:b[0]], *a[7:]) for a, b in zip(groups, groups[1:])]
        if groups and groups[-1][0] != len(self.faces):
            raise ValueError("the groups do not hold all faces")
        self.surfaces = [self._surface(d, u32(d, k.shaders) + i * k.shader, k) for i in range(d[k.n_shaders])]
        self.parts = []
        for stream, (pointer, size) in enumerate(k.streams):
            if u32(d, pointer) and u16(d, size):
                self._stream(d, u32(d, pointer), u16(d, size), k, stream)

    def _surface(self, d, at, k):
        if k.shader == 0x44 and u32(d, at + 0x40):
            flags, arrays, count = u32(d, at + 0x3C), d[at + 0x40], d[at + 0x41]
        else:
            old, arrays, count = u16(d, at + k.shader - 8), d[at + k.shader - 6], d[at + k.shader - 5]
            if k.shader == 0x44:
                flags = old & 0x41F | (BLEND if old & 0x4000 else 0)
            else:
                flags = old & 0x1F | (HOLES if old & 0xA0 else 0)
        layers = [(*struct.unpack_from(">iB", d, at + 0x24 + 8 * i), d[at + 0x29 + 8 * i]) for i in range(2)][:count]
        effect = struct.unpack_from(">i", d, at + 0x34)[0]
        tail = d[at + 0x38:at + 0x3C] if k.shader == 0x44 else b"\xFF" * 4
        if any(not -1 <= i < len(self.textures) for i, _, _ in layers):
            raise ValueError("a surface names a texture that is not in the list")
        return Surface(d[at:at + 0x24], layers, None if effect == -1 else effect, tail, flags, arrays)

    def _stream(self, d, start, size, k, stream):
        bits, at = int.from_bytes(d[start:start + size], "little"), 0

        def get(n):
            nonlocal at
            at += n
            if at > size * 8:
                raise ValueError("the drawing commands have no end")
            return bits >> at - n & (1 << n) - 1

        surface, wide = None, None
        while True:
            command = get(4)
            if command == 1:
                surface = get(6)
                if surface >= len(self.surfaces):
                    raise ValueError("surface past the end")
            elif command == 2:
                self._list(d, u32(d, k.lists) + k.record * get(8), k, stream, surface, wide)
            elif command == 3:
                wide = get(1), get(1), get(1)
            elif command == 4:
                get(8 * get(4))         # matrix numbers: always 0 in terrain
            elif command == 5:
                return
            else:
                raise ValueError(f"drawing command {command}")

    def _list(self, d, at, k, stream, surface, wide):
        start, size = u32(d, at), u16(d, at + 4)
        if not start or not size:
            raise ValueError("an empty display list")
        s = self.surfaces[surface or 0]
        count = 1 if s.flags & WATER else len(s.layers)
        extra = "x" if s.arrays & 0x20 else ""      # a byte for each vertex that the shipped program does not read
        for coords in range(count, -1, -1):
            row = struct.Struct(">" + "BH"[wide[0]] + extra + "BH"[wide[1]] + "BH"[wide[2]] * coords)
            try:
                primitives = self._primitives(d[start:start + size], row)
                break
            except ValueError as e:
                problem = e
        else:
            raise ValueError(f"display list: {problem}")
        self.parts.append(Part(stream, surface, wide, primitives))

    def _primitives(self, data, row):
        out, p = [], 0
        while p < len(data):
            command = data[p]
            if not command:
                p += 1
                continue
            if not 0x80 <= command < 0xA8 or command >> 3 == 0x11 or p + 3 > len(data):
                raise ValueError(f"command {command:#x}")
            n = u16(data, p + 1)
            p += 3
            if p + n * row.size > len(data):
                raise ValueError("a primitive is cut")
            vertices = list(row.iter_unpack(data[p:p + n * row.size]))
            for v in vertices:
                if v[0] >= len(self.positions) or v[1] >= len(self.colors) or any(t >= len(self.coords) for t in v[2:]):
                    raise ValueError("a number past the end")
            out.append((command & 0xF8, command & 7, vertices))
            p += n * row.size
        return out

    def corners(self, numbers):
        """The same for a triangle in two versions of a block."""
        return tuple(sorted(tuple(round(c) for c in self.positions[i]) for i in numbers))

    def drawn(self):
        """{corners of a drawn triangle: its Part}"""
        out = {}
        for part in self.parts:
            for kind, _, v in part.primitives:
                n = len(v)
                if kind == TRIANGLES:
                    t = [(i, i + 1, i + 2) for i in range(0, n - 2, 3)]
                elif kind == STRIP:
                    t = [(i, i + 1, i + 2) for i in range(n - 2)]
                elif kind == FAN:
                    t = [(0, i + 1, i + 2) for i in range(n - 2)]
                else:
                    t = [x for i in range(0, n - 3, 4) for x in ((i, i + 1, i + 2), (i, i + 2, i + 3))]
                for a in t:
                    out[self.corners([v[i][0] for i in a])] = part
        return out


# ------------------------------------------------------------------ writer

class BitWriter:
    def __init__(self):
        self.value, self.at = 0, 0

    def put(self, v, n):
        self.value |= v << self.at
        self.at += n

    def bytes(self):
        return self.value.to_bytes(self.at + 7 >> 3, "little")


def write_block(b, textures, flags=None):
    """The block in the form that main.dol reads. `textures`: the new number for each of b.textures."""
    k = CURRENT
    low, high = min(p[1] for p in b.positions), max(p[1] for p in b.positions)
    up = round((low + high) / 2)

    def scale(v):
        v = round(v * 8)
        if not -0x8000 <= v < 0x8000:
            raise ValueError(f"{b.name}: a position is too far away")
        return v

    points = [(scale(x), scale(y - up), scale(z)) for x, y, z in b.positions]
    out = bytearray(0xB8)

    def add(data, align=4):
        out.extend(bytes(-len(out) % align))
        at = len(out)
        out.extend(data)
        return at

    # A list with fewer texture coordinates than its surface has layers gets a surface of its own.
    surfaces, parts, seen = [], [], {}
    for part in b.parts:
        s = b.surfaces[part.surface or 0]
        have = min((len(v) - 2 for _, _, rows in part.primitives for v in rows), default=len(s.layers))
        layers = s.layers[:1] if s.flags & WATER else s.layers[:have]
        stream = 0 if part.stream == 1 and not s.flags & BLEND else part.stream   # cut-out pictures are now drawn with the solid parts
        key = part.surface, len(layers)
        if key not in seen:
            seen[key] = len(surfaces)
            surfaces.append((s, layers))
        parts.append((stream, seen[key], part))
    if len(surfaces) > 64 or len(parts) > 255:
        raise ValueError(f"{b.name}: {len(surfaces)} surfaces, {len(parts)} lists")
    parts.sort(key=lambda p: p[0])
    record_at = len(out)
    out.extend(bytes(k.record * len(parts)))
    streams = [BitWriter() for _ in range(3)]
    for number, (stream, surface, part) in enumerate(parts):
        data, used, wide = bytearray(), set(), part.wide
        count = len(surfaces[surface][1])
        row = struct.Struct(">" + "BH"[wide[0]] + "BH"[wide[1]] + "BH"[wide[2]] * count)
        for kind, form, vertices in part.primitives:
            data += struct.pack(">BH", kind | form, len(vertices))
            for v in vertices:
                data += row.pack(*v[:2 + count])
                used.add(v[0])
        data += bytes(-len(data) & 31)
        at, bits = add(data, 32), streams[stream]
        first = bits.at
        bits.put(1, 4)
        bits.put(surface, 6)
        bits.put(3, 4)
        for v in wide:
            bits.put(v, 1)
        bits.put(4, 4)
        bits.put(1, 4)
        bits.put(0, 8)
        second = bits.at
        bits.put(2, 4)
        bits.put(number, 8)
        box = [f((points[i][a] for i in used), default=0) for f in (min, max) for a in range(3)]
        struct.pack_into(">IH6h3HB", out, record_at + k.record * number, at, len(data), *box, number, first, second, (7, 12, 11)[stream])
    for bits, (field, size) in zip(streams, k.streams):
        if bits.at:
            bits.put(5, 4)
            data = bits.bytes()
            struct.pack_into(">H", out, size, len(data))
            struct.pack_into(">I", out, field, add(data, 1))
    shaders = b""
    for s, layers in surfaces:
        rows = [struct.pack(">iBBH", i, mode, scroll, 0) for i, mode, scroll in layers] + [bytes(8)] * (2 - len(layers))
        shaders += (s.head + b"".join(rows) + struct.pack(">i", -1 if s.effect is None else s.effect) + s.tail
                    + struct.pack(">IBBH", s.flags, s.arrays & ~0x20, len(layers), 0))
    faces, groups = [], b""
    for members, a, kind, extra in b.groups:
        ps = [b.positions[i] for f in members for i in f[:3]]
        box = []
        for axis in range(3):
            v = [p[axis] - (up if axis == 1 else 0) for p in ps] or [0]
            box += [int(min(v) // 1), -int(-max(v) // 1)]
        groups += struct.pack(">H6h3H", len(faces), *box, a, kind, extra)
        faces += members
    groups += struct.pack(">H", len(faces)) + bytes(18)
    struct.pack_into(">I", out, k.lists, record_at)
    for field, data, align in (
            (k.positions, b"".join(struct.pack(">3h", *p) for p in points), 32),
            (k.colors, struct.pack(f">{len(b.colors)}H", *b.colors), 32),
            (k.coords, b"".join(struct.pack(">2h", *c) for c in b.coords), 32),
            (k.textures, struct.pack(f">{len(textures)}I", *textures), 4), (k.shaders, shaders, 4), (k.groups, groups, 4),
            (k.faces, b"".join(struct.pack(">4H", *f) for f in faces), 4)):
        struct.pack_into(">I", out, field, add(data, align))
    for field, n in ((k.n_positions, len(points)), (k.n_colors, len(b.colors)), (k.n_coords, len(b.coords)),
                     (k.n_faces, len(faces)), (k.n_groups, len(b.groups))):
        struct.pack_into(">H", out, field, n)
    out[k.n_textures], out[k.n_lists], out[k.n_shaders] = len(textures), len(parts), len(surfaces)
    struct.pack_into(">H", out, 4, b.flags if flags is None else flags)
    struct.pack_into(">3h", out, 0x8A, int(low // 1), -int(-high // 1), up)
    out[k.label:k.label + len(b.name)] = b.name.encode()
    out.extend(bytes(-len(out) & 31))
    struct.pack_into(">I", out, 8, len(out))
    return bytes(out)


# ------------------------------------------------------------------ textures

def texture(data, at):
    """The contents of the compressed or stored block at `at`."""
    magic = data[at:at + 4]
    if magic == b"ZLB\0":
        return unzlb(data, at)
    if magic == b"LZOn":
        return lzo1x(data[at + 16:at + 16 + u32(data, at + 12)])
    if magic == b"DIRn":
        inner = data[at + 0x20:at + 0x20 + u32(data, at + 8)]
        return texture(inner, 0) if inner[:4] in (b"ZLB\0", b"LZOn") else inner
    raise ValueError(f"no texture at {at:#x}")


class Changed:
    """The disc with the files that other parts have already changed."""

    def __init__(self, disc, files):
        self.changed, self.disc, self.files = files, disc, disc.files

    def read(self, path):
        return bytes(self.changed.get(path) or self.disc.read(path))


class Bank:
    """TEX1.bin and TEX1.tab of a folder. Pictures of other folders can be added under numbers that are not in use."""

    def __init__(self, disc, folder, name="TEX1"):
        self.disc, self.folder, self.name = disc, folder, name
        self.data, self.tab = disc.read(f"{folder}/{name}.bin"), words(disc.read(f"{folder}/{name}.tab"))
        self.count = self.tab.index(0xFFFFFFFF)
        self.added = {}         # (folder, number) -> new number

    def has(self, number):
        return number < self.count and self.tab[number] >> 31 == 1

    def frames(self, number):
        entry = self.tab[number]
        at, count = (entry & 0xFFFFFF) * 2, entry >> 24 & 0x7F
        offsets = struct.unpack_from(f">{count}I", self.data, at) if count > 1 else (0,)
        return [texture(self.data, at + o) for o in offsets]

    def free_numbers(self, others, files=None):
        """Numbers that neither this bank nor any of the .tab files `others` uses. files: {path: new contents} of the parts that were
        rebuilt before; their added pictures have numbers too, and the same number twice shows one picture in place of the other."""
        files = files or {}
        used = {i for path in others for i, v in enumerate(words(files.get(path) or self.disc.read(path))[:self.count]) if v >> 31}
        return iter([i for i in range(self.count - 2, 1, -1) if self.tab[i] == 0x01000000 and i not in used])

    def add(self, key, frames, number):
        packed = [zlb(f) for f in frames]
        packed = [p + bytes(-len(p) & 31) for p in packed]
        head = b""
        if len(packed) > 1:
            at = 4 * len(packed) + 31 & ~31
            head = struct.pack(f">{len(packed)}I", *[at + sum(map(len, packed[:i])) for i in range(len(packed))])
            head += bytes(-len(head) & 31)
        self.data += bytes(-len(self.data) & 31)
        self.tab[number] = 0x80000000 | len(packed) << 24 | len(self.data) // 2
        self.data += head + b"".join(packed)
        self.added[key] = number

    def files(self):
        return {f"{self.folder}/{self.name}.bin": self.data, f"{self.folder}/{self.name}.tab": struct.pack(f">{len(self.tab)}I", *self.tab)}


def is_soft(frame):
    """True if a picture has many half transparent points and must be blended; False if its holes only need a test."""
    width, height, form = u16(frame, 0x0A), u16(frame, 0x0C), frame[0x16]
    if form not in (2, 3, 5, 6):        # IA4, IA8, RGB5A3, RGBA8
        return form < 2
    data = frame[0x60:0x60 + width * height * {2: 1, 6: 4}.get(form, 2)]
    if form == 2:
        alpha = [v >> 4 for v in data]
    elif form == 3:
        alpha = [v >> 4 for v in data[::2]]
    elif form == 5:
        alpha = [15 if v & 0x80 else v >> 3 for v in data[::2]]
    else:
        alpha = [data[i + j] >> 4 for i in range(0, len(data), 64) for j in range(0, 32, 2)]
    return sum(1 < a < 14 for a in alpha) * 3 > len(alpha)


OWN_NUMBERS = ("frontend", "swapcircle", "insidegal", "linklevel", "Copy of swaphol", "cloudtreasure", "gpshrine")


def current_banks(disc):
    """The TEX1.tab of all folders that share the texture numbers of 2002."""
    return [p for p in disc.files if p.endswith("/TEX1.tab") and p.split("/")[0] not in OWN_NUMBERS]


# ------------------------------------------------------------------ ThornTail Hollow

HOLLOW, HOLLOW_2001 = "swaphol", "Copy of swaphol"
WATER_PICTURE = 557             # the river of 2002 in swaphol/TEX1


def add_flags(block, later):
    """The 2002 program knows two flags of collision faces that the old files do not have yet: 2, only for some tests (leaves),
    and 4, receives shadows. They are taken from the same triangles in the later version, or guessed from the picture."""
    known = {}
    for faces, *rest in later.groups:
        for f in faces:
            known[later.corners(f[:3])] = rest
    drawn = block.drawn()
    out = []
    for faces, a, kind, flags in block.groups:
        votes = {}
        for f in faces:
            rest = known.get(block.corners(f[:3]))
            if rest:
                votes[tuple(rest)] = votes.get(tuple(rest), 0) + 1
        if votes:
            a, kind, flags = max(votes, key=votes.get)
        else:
            parts = [drawn.get(block.corners(f[:3])) for f in faces]
            if any(p and p.stream == 1 for p in parts):
                flags |= 2
            elif kind != 24 and not flags & 8:
                flags |= 4
        out.append((faces, a, kind, flags))
    block.groups = out


def water(block, bank_number):
    """Lists of the water stream name no surface in the old files; the program of that time had one built in."""
    parts = [p for p in block.parts if p.stream == 2]
    if parts:
        block.textures.append(bank_number)
        head = struct.pack(">9I", 0xFF, 0xFFFFFFFF, 0, 0xFF000000, 0xFFFFFFFF, 0, 0, 0xFFFFFFFF, 0)
        block.surfaces.append(Surface(head, [(len(block.textures) - 1, 0x80, 0)], None, b"\xFF" * 4, 0xC0580000 | FOG, 6))
        for p in parts:
            p.surface = len(block.surfaces) - 1
            p.primitives = [(kind, form, [v[:3] for v in rows]) for kind, form, rows in p.primitives]


def see_through(block, bank):
    """The old files have one kind of see-through surface; now blended ones and ones with holes are told apart."""
    for p in block.parts:
        s = block.surfaces[p.surface or 0]
        if p.stream == 1 and s.layers and is_soft(bank.frames(block.textures[s.layers[0][0]])[0]):
            s.flags = s.flags & ~HOLES | BLEND


def heights(block, x, z):
    """Heights of the collision faces of a block above and below a point."""
    out = []
    for faces, *_ in block.groups:
        for f in faces:
            (ax, ay, az), (bx, by, bz), (cx, cy, cz) = [block.positions[i] for i in f[:3]]
            if not (min(ax, bx, cx) - 1 <= x <= max(ax, bx, cx) + 1 and min(az, bz, cz) - 1 <= z <= max(az, bz, cz) + 1):
                continue
            area = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
            if abs(area) < 1:
                continue
            u = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / area
            v = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / area
            if u >= -.05 and v >= -.05 and u + v <= 1.05:
                out.append(u * ay + v * by + (1 - u - v) * cy)
    return out


def turn_weights(block):
    """Surfaces with two pictures: the alpha of a corner is the weight of the first one now, but in some old files of the second one."""
    turned = {}
    for p in block.parts:
        s = block.surfaces[p.surface or 0]
        if len(s.layers) < 2 or p.stream:
            continue
        primitives = []
        for kind, form, rows in p.primitives:
            new = []
            for v in rows:
                if v[1] not in turned:
                    color = block.colors[v[1]] ^ 15
                    if color not in block.colors:
                        block.colors.append(color)
                    turned[v[1]] = block.colors.index(color)
                new.append((v[0], turned[v[1]], *v[2:]))
            primitives.append((kind, form, new))
        p.primitives = primitives
        if any(v[1] > 0xFF for _, _, rows in primitives for v in rows):
            p.wide = p.wide[0], 1, p.wide[2]


HIT_LINE = struct.Struct(">6h8s")


def edit_lines(disc, data, block, edits):
    """HITS.bin `data` in which lines of a block, given by (x1, x2, z1, z2), are replaced by other 20 bytes."""
    start, end = struct.unpack_from(">2I", disc.read("HITS.tab"), 4 * block)
    data, left = bytearray(data), dict(edits)
    for p in range(start, end - 19, 20):
        x1, x2, _, _, z1, z2 = struct.unpack_from(">6h", data, p)
        if (x1, x2, z1, z2) in left:
            data[p:p + 20] = left.pop((x1, x2, z1, z2))
    if left:
        raise ValueError(f"HITS.bin: no lines at {list(left)} in block {block}")
    return bytes(data)


def fit_lines(lines, first, blocks, later, reach=12):
    """HITS.bin with only those lines (walls that stop the player) of `blocks` at whose ends the ground is as high as in the `later`
    version, for which they were made. The old lines are not on the disc. lines: (HITS.tab, HITS.bin); first: number of the first
    block there. Returns (HITS.bin, kept, dropped)."""
    tab, data = words(lines[0]), bytearray(lines[1])
    kept = dropped = 0

    def ground(block, x, y, z):
        return min(heights(block, x, z), key=lambda h: abs(h - y), default=None)

    for i, (block, new) in enumerate(zip(blocks, later)):
        start, end = tab[first + i], tab[first + i + 1]
        keep = b""
        for at in range(start, end - HIT_LINE.size + 1, HIT_LINE.size):
            x1, x2, y1, y2, z1, z2, _ = HIT_LINE.unpack_from(data, at)
            if not any(data[at:at + HIT_LINE.size]):
                continue
            pairs = [(ground(block, *p), ground(new, *p)) for p in ((x1, y1, z1), (x2, y2, z2))]
            if all(h == g or None not in (h, g) and abs(h - g) <= reach for h, g in pairs):
                keep += data[at:at + HIT_LINE.size]
                kept += 1
            else:
                dropped += 1
        data[start:end] = keep + bytes(end - start - len(keep))
    return bytes(data), kept, dropped


# In the pictures of the show the drum with the ring of columns is plain masonry and the wall of the terrace is rock. No file on the
# disc has that state: in the closest one both have the ornament with the scarab (1026). These two swaps are a reconstruction.
ORNAMENT, MASONRY, ROCK = 1026, 614, 1036
DRUM = "mod13.10", "mod13.17"


def hollow(disc, plain_stone=True):
    """({path: contents}, blocks of the old landscape, blocks of the landscape of 2002)"""
    later = {b.name: b for b in map(Block, current_blocks(disc, HOLLOW, 13))}
    old = [Block(b) for b in split_blocks(disc.read(HOLLOW_2001 + "/mod13.bin"))]
    later = [later[b.name] for b in old]
    bank, source = Bank(disc, HOLLOW), Bank(disc, HOLLOW_2001)
    free = bank.free_numbers(current_banks(disc))
    blocks = []
    for b, new in zip(old, later):
        add_flags(b, new)
        see_through(b, source)
        turn_weights(b)
        if plain_stone:
            b.textures = [t if t != ORNAMENT else MASONRY if b.name in DRUM else ROCK for t in b.textures]
        numbers = []
        for t in b.textures:
            if (HOLLOW_2001, t) not in bank.added:
                bank.add((HOLLOW_2001, t), source.frames(t), next(free))
            numbers.append(bank.added[HOLLOW_2001, t])
        b.textures = numbers
        water(b, WATER_PICTURE)
        blocks.append(write_block(b, b.textures, new.flags))
    data, tab = pack_blocks(blocks, disc.read(HOLLOW + "/mod13.tab"))
    lines = fit_lines((disc.read("HITS.tab"), disc.read("HITS.bin")), first_block(disc, 13), old, later)[0]
    return {f"{HOLLOW}/mod13.zlb.bin": data, f"{HOLLOW}/mod13.tab": tab, **bank.files(), "HITS.bin": lines}, old, later


# ------------------------------------------------------------------ objects of the later landscape on the old ground

MAP_FILES = {7: (HOLLOW, 13)}
FREE_OBJECTS = 68, 75, 76, 77, 84, 110, 560, 796, 1511      # curves, cameras and triggers: not things that stand on the ground
START = 13                                                  # where the player begins
MAPS_MAGIC = 0xFACEFEED


def placements(disc, number, data=None, tab=None):
    """(list of placed objects of a map, unpacked; start and end of it in MAPS.bin)"""
    data, tab = data or disc.read("MAPS.bin"), tab or words(disc.read("MAPS.tab"))
    start, end = tab[7 * number + 6], tab[7 * number + 7]
    if u32(data, start) != MAPS_MAGIC:
        raise ValueError(f"map {number} has no list of objects")
    return unzlb(data, start + 0x20), start, end


def moved_objects(disc, number, old, new, highest=60, lowest=-100):
    """Objects of a map that hang in the air or are buried on the older ground.
    Returns ({number of the object (u32 at 0x14): new height}, [(type, number, height difference or None)] that no height can help)."""
    maps, tab = disc.read("MAPS.bin"), words(disc.read("MAPS.tab"))
    width, _, left, top = struct.unpack_from(">4h", maps, tab[7 * number])
    grid = words(maps[tab[7 * number + 1]:tab[7 * number + 2]])
    by_name = [{b.name: b for b in blocks} for blocks in (old, new)]
    base = MAP_FILES[number][1]
    moves, lost, p = {}, [], 0
    data = placements(disc, number, maps, tab)[0]
    while p + 0x18 <= len(data) and data[p + 2]:
        kind, uid = u16(data, p), u32(data, p + 0x14)
        x, y, z = struct.unpack_from(">3f", data, p + 8)
        p += data[p + 2] * 4
        x, z = x + left * 640, z + top * 640
        cell = int(x // 640) + int(z // 640) * width
        if kind in FREE_OBJECTS or not 0 <= cell < len(grid) or not 0 <= x < width * 640:
            continue
        name = f"mod{base}.{grid[cell] >> 17 & 0x3F}"
        if grid[cell] >> 23 != file_index(base) or name not in by_name[1]:
            continue
        now, then = [heights(b[name], x % 640, z % 640) if name in b else [] for b in by_name]
        ground = min(then, key=lambda h: abs(h - y), default=None)
        if ground is None or abs(ground - y) > 40:
            continue
        change = min((h - ground for h in now), key=abs, default=None)
        if change is None or kind != START and not lowest <= change <= highest:
            lost.append((kind, uid, None if change is None else round(change)))
        elif abs(change) >= 3:
            moves[uid] = y + change
    return moves, lost


def move_objects(disc, moves, files=None):
    """{map: {number of the object: height}} -> new MAPS.bin and MAPS.tab. `files`: earlier changes of the two files, if any."""
    return edit_objects(disc, {m: {uid: [(12, None, struct.pack(">f", y))] for uid, y in wanted.items()}
                               for m, wanted in moves.items()}, files)


def add_object(disc, number, entry, files=None):
    """One more object for a map -> new MAPS.bin and MAPS.tab. It goes to the start of the list: the program looks for objects
    without a group only up to the first group or curve (mapScanRecords)."""
    return edit_objects(disc, {number: {}}, files, entry)


def edit_objects(disc, edits, files=None, entry=b""):
    """{map: {number of the object: [(offset in its entry, old bytes or None, new bytes)]}} -> new MAPS.bin and MAPS.tab"""
    files = files or {}
    data, tab = files.get("MAPS.bin") or disc.read("MAPS.bin"), words(files.get("MAPS.tab") or disc.read("MAPS.tab"))
    for number, wanted in edits.items():
        objects, start, end = placements(disc, number, data, tab)
        objects, p = bytearray(objects), 0
        while p + 0x18 <= len(objects) and objects[p + 2]:
            for at, old, new in wanted.get(u32(objects, p + 0x14), ()):
                if old is not None and objects[p + at:p + at + len(old)] != old:
                    raise ValueError(f"map {number}: an object is not as expected")
                objects[p + at:p + at + len(new)] = new
            p += objects[p + 2] * 4
        if entry:
            objects = entry + objects[:p] + bytes(-(p + len(entry)) & 7)
            header = tab[7 * number]
            data = bytearray(data)
            struct.pack_into(">H", data, header + 8, p + len(entry))
            struct.pack_into(">H", data, header + 0x1C, u16(data, header + 0x1C) + 1)
            data = bytes(data)
        packed = zlb(bytes(objects))
        new = struct.pack(">4I", MAPS_MAGIC, len(objects), 8, len(packed)) + data[start + 16:start + 0x20] + packed
        new += bytes(-len(new) & 15)
        data = data[:start] + new + data[end:]
        after = 7 * number + 7
        tab[after:] = [v if v in (0, 0xFFFFFFFF) else v + len(new) - (end - start) for v in tab[after:]]
    return {"MAPS.bin": data, "MAPS.tab": struct.pack(f">{len(tab)}I", *tab)}


# ------------------------------------------------------------------ levels whose old file has the pictures of the later one

def drawn_pictures(blocks):
    """{(block, corners of a triangle): numbers of its pictures}"""
    out = {}
    for b in blocks:
        for corners, part in b.drawn().items():
            layers = b.surfaces[part.surface or 0].layers
            if part.stream < 2 and all(layer[0] >= 0 for layer in layers):
                out[b.name, corners] = [b.textures[layer[0]] for layer in layers]
    return out


def match_pictures(old, later):
    """{number of a picture in the old files: number in the later ones}, by majority of the triangles that both versions have."""
    before, after, votes = drawn_pictures(old), drawn_pictures(later), {}
    for key, numbers in before.items():
        if len(after.get(key, ())) == len(numbers):
            for a, b in zip(numbers, after[key]):
                votes.setdefault(a, {}).setdefault(b, 0)
                votes[a][b] += 1
    return {a: max(v, key=v.get) for a, v in votes.items()}


def old_level(disc, path, folder, number, water_picture, by_hand, places=None, change=None):
    """The same as hollow() for a level whose own pictures are only on the disc under later numbers. by_hand: pictures of surfaces
    that the later version no longer has, chosen by looks; None removes the surface. places: {number of a block in the old file: number
    in the later one}, if they are not the same. change: called with the old blocks first."""
    later = [Block(b) for b in current_blocks(disc, folder, number)]
    old = [Block(b) for b in split_blocks(disc.read(path))]
    if change:
        change(old)
    for b in old if places else ():
        base, _, n = b.name.partition(".")
        b.name = f"{base}.{places[int(n)]}"
    names = {b.name: b for b in later}
    pictures, bank, blocks = {**by_hand, **match_pictures(old, later)}, Bank(disc, folder), {}
    for b in old:
        new = names[b.name]
        add_flags(b, new)
        b.parts = [p for p in b.parts if p.stream == 2 or not b.surfaces[p.surface or 0].layers
                   or pictures.get(b.textures[b.surfaces[p.surface or 0].layers[0][0]], 0) is not None]
        b.textures = [pictures.get(t, t) or 0 for t in b.textures]
        for p in b.parts:
            layers = b.surfaces[p.surface or 0].layers
            if p.stream < 2 and layers and not bank.has(b.textures[layers[0][0]]):
                raise ValueError(f"{b.name}: no picture {b.textures[layers[0][0]]}")
        see_through(b, bank)
        water(b, water_picture)
        blocks[b.name] = write_block(b, b.textures, new.flags)
    everything = [blocks.get(b.name) or write_block(b, b.textures) for b in later]
    data, tab = pack_blocks(everything, disc.read(f"{folder}/mod{number}.tab"))
    return {f"{folder}/mod{number}.zlb.bin": data, f"{folder}/mod{number}.tab": tab}, old, [names[b.name] for b in old]


FORTRESS_PICTURES = {101: 104, 105: 107, 106: 108, 422: 109, 2018: 92, 2020: 92, 5: 399, 2047: 411, 1936: 90, 2645: None}


def fortress(disc):
    return old_level(disc, "mod19.bin", "crfort", 19, 414, FORTRESS_PICTURES)


MAP_FILES[12] = "crfort", 19

# the lists of pictures of both versions have the same order
SHRINE_PICTURES = {1015: 1085, 1017: 1086, 1031: 1104, 1030: 1103, 1027: 1100, 1035: 1090, 1013: 1084, 1012: 1083, 1021: 1091,
                   2718: 1119, 1029: 1102, 1032: 1106, 178: 1099, 1033: 1108, 1038: 1115, 1018: 1087, 1022: 1092, 1014: 1110}


DARK_WATER = 0x122F  # red, green, blue and strength, 4 bits each; by eye after the recording


def dark_ring(blocks, picture=1119):
    """The standing disc of water in the great ring at the end of the hall is pale grey in 2002. In the recording it is nearly black,
    with faint lights. The water of the program takes no colour from the level, so the disc becomes an ordinary see-through surface."""
    for b in blocks:
        if b.name not in ("mod41.0", "mod41.1"):
            continue

        def disc(rows):
            return all(b.positions[r[0]][1] > 60 and b.positions[r[0]][2] < 288 for r in rows)
        dark, wide = [], None
        for p in b.parts:
            if p.stream != 2:
                continue
            kept = []
            for kind, form, rows in p.primitives:
                if kind == TRIANGLES:
                    pieces = [rows[i:i + 3] for i in range(0, len(rows) - 2, 3)]
                    dark += [(kind, form, r) for r in pieces if disc(r)]
                    rows = [r for piece in pieces if not disc(piece) for r in piece]
                elif disc(rows):
                    dark.append((kind, form, rows))
                    rows = []
                if rows:
                    kept.append((kind, form, rows))
            p.primitives, wide = kept, p.wide
        if not dark:
            raise ValueError(f"{b.name}: no water in the ring")
        b.colors.append(DARK_WATER)
        b.textures.append(picture)
        head = next(s.head for s in b.surfaces if s.layers)
        b.surfaces.append(Surface(head, [(len(b.textures) - 1, 0x80, 0)], None, b"\xFF" * 4, BLEND | FOG, 6))
        b.parts.append(Part(1, len(b.surfaces) - 1, (wide[0], 1, wide[2]),
                            [(kind, form, [(r[0], len(b.colors) - 1, *r[2:3]) for r in rows]) for kind, form, rows in dark]))


def shrine(disc):
    """The Test Of Fear without the pit: one hall of 2 x 4 blocks with a solid floor."""
    return old_level(disc, "mmshrine/mod41.bin", "mmshrine", 41, 1119, SHRINE_PICTURES, {0: 12, 1: 11, 2: 10, 3: 9, 4: 8, 5: 7, 6: 6, 7: 5},
                     dark_ring)


MAP_FILES[32] = "mmshrine", 41


def files(disc, plain_stone=True):
    """The Hollow and the Fortress of the playable demo of 2001 for the program of 2002. plain_stone=False: exactly as in the old files."""
    out, old, later = hollow(disc, plain_stone)
    moves = {7: moved_objects(disc, 7, old, later)[0]}
    more, old, later = fortress(disc)
    out.update(more)
    moves[12] = moved_objects(disc, 12, old, later)[0]
    out["HITS.bin"] = fit_lines((disc.read("HITS.tab"), out["HITS.bin"]), first_block(disc, 19), old, later)[0]
    out.update(move_objects(disc, moves))
    return out
