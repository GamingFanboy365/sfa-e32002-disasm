"""3D models (MODELS.bin), their animations (ANIM.BIN) and terrain (mod<N>.*, BLOCKS.bin, HITS.bin, MODLINES) as binary glTF.

The disc holds several generations of both formats. They differ in the places of the header fields and in the size of the
records; the drawing commands are the same. `MODEL_LAYOUTS` and `BLOCK_LAYOUTS` list them, newest first."""
import functools
import hashlib
import json
import math
import re
import struct
from typing import NamedTuple

from . import textures
from .blocks import find_blocks, unpack
from .gltf import FLOAT, S16, U8, U16, Gltf
from .job import CONVERTED, EMPTY, Job, Result, save
from .objects import read_defs, read_maps
from .tables import block_file, read_grid

TRIANGLES, STRIP, FAN, QUADS = 0x90, 0x98, 0xA0, 0x80
POS, NRM, CLR, TEX = 0, 1, 2, 3
EDGE = 640              # of a terrain block, in game units
BLEND, CUTOUT, ONE_SIDED = 1, 2, 4


class Layout(NamedTuple):
    """Where a generation of the format keeps its fields. A field that it does not have is None."""
    name: str
    size: int
    textures: int
    texture_count: int
    positions: int
    position_count: int
    normals: int
    normal_count: int
    colors: int
    color_count: int
    coords: int
    coord_count: int
    shaders: int
    shader_count: int
    shader_size: int
    lists: int
    list_count: int
    list_size: int          # 4: an array of pointers, and the sizes in an array of their own
    streams: tuple          # (pointer, u16 size) of each list of drawing commands
    joints: int = None
    joint_count: int = None
    blends: int = None
    blend_count: int = None
    skin: int = None        # pointer to the groups of vertices that the processor transforms
    skin_count: int = None
    skin_weights: int = None
    matrices: int = None    # number of extra texture matrices for each vertex
    sizes: int = None
    fraction: int = 3       # fraction bits of positions in vertex format 5
    height: int = None      # s16 height of a terrain block
    label: int = None       # name of a terrain block
    wide: int = 8           # bits of a display list number in the drawing commands


MODEL_LAYOUTS = (
    Layout("current", 0x0C, 0x20, 0xF2, 0x28, 0xE4, 0x2C, 0xE6, 0x30, 0xE8, 0x34, 0xEA, 0x38, 0xF8, 0x44, 0xD0, 0xF5, 0x1C,
           ((0xD4, 0xD8),), 0x3C, 0xF3, 0x54, 0xF4, 0xA4, 0x8A, 0xA8, 0xFA),
    Layout("old", 0x0C, 0x20, 0xDA, 0x28, 0xCC, 0x2C, 0xCE, 0x30, 0xD0, 0x34, 0xD2, 0x38, 0xDE, 0x40, 0xB8, 0xDC, 0x34,
           ((0xBC, 0xC0),), 0x3C, 0xDB, None, None, 0x8C, 0x72, 0x90, 0xE0, fraction=0),
    Layout("debug", 0x0C, 0x20, 0xB6, 0x28, 0xA8, 0x2C, 0xAA, 0x30, 0xAC, 0x34, 0xAE, 0x38, 0xBA, 0x40, 0x94, 0xB8, 0x34,
           ((0x98, 0x9C),), 0x3C, 0xB7, None, None, 0x8C, 0x72, 0x90, 0xBC, fraction=0, wide=6),
    Layout("oldest", 0x08, 0x1C, 0xAA, 0x24, 0x9E, 0x28, 0xA0, 0x2C, 0xA2, 0x30, 0xA4, 0x34, 0xAE, 0x38, 0x88, 0xAC, 4,
           ((0x90, 0x94),), 0x38, 0xAB, None, None, 0x80, 0x66, 0x84, 0xB0, sizes=0x8C, fraction=0, wide=6),
)

N = (None, None)
CURRENT_BLOCK = Layout(
    "current", 8, 0x54, 0xA0, 0x58, 0x90, *N, 0x5C, 0x94, 0x60, 0x96, 0x64, 0xA2, 0x44, 0x68, 0xA1, 0x1C,
    ((0x78, 0x84), (0x7C, 0x86), (0x80, 0x88)), height=0x8E, label=0xA4)
OLD_BLOCK = Layout(
    "old", 8, 0x54, 0x9E, 0x58, 0x8E, *N, 0x5C, 0x92, 0x60, 0x94, 0x64, 0xA0, 0x44, 0x68, 0x9F, 0x38,
    ((0x78, 0x84), (0x7C, 0x86), (0x80, 0x88)), fraction=0, label=0xA2)
DEBUG_BLOCK = OLD_BLOCK._replace(name="debug", streams=((0x74, 0x78), (0x7C, 0x80), (0x84, 0x88)), label=0xA1)
TEST_BLOCK = Layout(
    "test", 8, 0x58, 0xA4, 0x5C, 0x92, *N, 0x60, 0x96, 0x64, 0x98, 0x68, 0xA6, 0x40, 0x6C, 0xA5, 0x34,
    ((0x78, 0x7C), (0x80, 0x84), (0x88, 0x8C)), fraction=0, label=0xA7, wide=6)
EARLY_BLOCK = Layout(
    "early", 8, 0x58, 0xA0, 0x5C, 0x8E, *N, 0x60, 0x92, 0x64, 0x94, 0x68, 0xA2, 0x38, 0x6C, 0xA1, 4,
    ((0x7C, 0x80), (0x84, 0x88)), sizes=0x70, fraction=0, label=0xA3, wide=6)
OLDEST_BLOCK = EARLY_BLOCK._replace(
    name="oldest", texture_count=0x98, position_count=0x86, color_count=0x8A, coord_count=0x8C, shader_count=0x9A,
    list_count=0x99, streams=((0x7C, 0x80),), label=0x9B)
# The records of the debug generation grew without a change in the header, so each size is tried.
BLOCK_LAYOUTS = (CURRENT_BLOCK, OLD_BLOCK, DEBUG_BLOCK, DEBUG_BLOCK._replace(shader_size=0x40, list_size=0x34),
                 DEBUG_BLOCK._replace(shader_size=0x40), DEBUG_BLOCK._replace(shader_size=0x40, list_size=0x34, wide=6),
                 TEST_BLOCK, EARLY_BLOCK, OLDEST_BLOCK, OLDEST_BLOCK._replace(shader_size=0x3C))


def folder_of(path):
    """"warlock/MODELS.bin" -> "warlock/"; "" for a file in the root."""
    return path[:path.rfind("/") + 1]


def u16(data, at):
    return data[at] << 8 | data[at + 1]


def u32(data, at):
    return struct.unpack_from(">I", data, at)[0]


def fits(data, layout):
    """True if the arrays that the header names lie in the data and have room before the next one."""
    n = layout
    if len(data) < 0xC0 or u32(data, n.size) != len(data):
        return False
    parts = [(n.positions, u16(data, n.position_count), 6), (n.colors, u16(data, n.color_count), 2),
             (n.coords, u16(data, n.coord_count), 4), (n.textures, data[n.texture_count], 4),
             (n.shaders, data[n.shader_count], n.shader_size), (n.lists, data[n.list_count], n.list_size)]
    starts = [u32(data, p) for p, _, _ in parts] + [u32(data, p) for p, _ in n.streams]
    if n.label and data[n.label:n.label + 3] != b"mod":
        return False
    if not parts[0][1] or not parts[4][1] or max(starts) >= len(data) or not any(starts):
        return False
    ends = sorted(set(starts)) + [len(data)]
    for (_, count, size), start in zip(parts, starts):
        if count and (not start or start + count * size > min(e for e in ends if e > start)):
            return False
    return True


class Bits:
    """The drawing commands: a stream of bits, lowest bit first."""

    def __init__(self, data, start, size):
        self.data, self.at, self.end = data[start:start + size] + bytes(3), 0, size * 8

    def get(self, n):
        if self.at + n > self.end:
            raise ValueError("the drawing commands have no end")
        i, shift = self.at >> 3, self.at & 7
        self.at += n
        return (self.data[i] | self.data[i + 1] << 8 | self.data[i + 2] << 16) >> shift & (1 << n) - 1


class Shader(NamedTuple):
    color: tuple            # of a surface without texture
    alpha: int
    layers: list            # (number in the list of textures or -1, how it is mixed)
    flags: int              # BLEND, CUTOUT, ONE_SIDED
    raw_flags: int
    arrays: int             # 1: has normals, 2: has vertex colours
    texgens: int            # texture coordinates per vertex
    matrices: int           # extra matrix numbers that each vertex holds for reflections and similar effects


def read_shader(data, at, layout, block=False):
    size = layout.shader_size
    if size == 0x44 and u32(data, at + 0x40):
        raw, arrays, count = u32(data, at + 0x3C), data[at + 0x40], data[at + 0x41]
        flags = (bool(raw & (0x60000000 if block else 0x40000000)) * BLEND | bool(raw & 0x400) * CUTOUT
                 | bool(raw & 8) * ONE_SIDED)
    elif size >= 0x40:
        raw, arrays, count = u16(data, at + size - 8), data[at + size - 6], data[at + size - 5]
        flags = bool(raw & 0x40) * BLEND | bool(raw & 0x10) * CUTOUT | bool(raw & 4) * ONE_SIDED
    else:
        arrays, raw, count = data[at + size - 4], data[at + size - 3], data[at + size - 2]
        flags = bool(raw & 0x40) * BLEND | bool(raw & 0x10) * CUTOUT | bool(raw & 4) * ONE_SIDED
    first = 0x20 if size == 0x38 else 0x24
    layers = []
    for i in range(min(count, 2)):
        number, mode = struct.unpack_from(">iB", data, at + first + 8 * i)
        layers.append((number, mode))
    effect = 0
    if u32(data, at + 8) or u32(data, at + 0x14):
        effect = 3 if struct.unpack_from(">i", data, at + first + 0x10)[0] != -1 else 1
    single = block and raw >> 31
    return Shader(tuple(data[at + 4:at + 7]), data[at + 0xC], layers, flags, raw, arrays, 1 if single else count, effect)


def read_list(data, kinds):
    """Splits a display list into (kind of primitive, vertex format, vertices). `kinds` has (POS, NRM, CLR or TEX, size of the
    index); a size of None stands for a matrix number in one byte. Raises ValueError if it is not a proper display list."""
    row = struct.Struct(">" + "".join("BBH"[s or 0] for _, s in kinds))
    out, p, end = [], 0, len(data)
    while p < end:
        command = data[p]
        if command == 0:
            p += 1
            continue
        if not 0x80 <= command < 0xA8 or command >> 3 == 0x11 or p + 3 > end:
            raise ValueError(f"command {command:#x} in a display list")
        count = u16(data, p + 1)
        p += 3
        if p + count * row.size > end:
            raise ValueError("a display list ends inside a primitive")
        out.append((command & 0xF8, command & 7, list(row.iter_unpack(data[p:p + count * row.size]))))
        p += count * row.size
    return out


def triangles(kind, n):
    """Corners of the triangles of a primitive with n vertices, turned to be counter-clockwise: the GameCube's fronts are clockwise."""
    if kind == TRIANGLES:
        return [(i, i + 2, i + 1) for i in range(0, n - 2, 3)]
    if kind == STRIP:
        return [(i, i + 1, i + 2) if i & 1 else (i, i + 2, i + 1) for i in range(n - 2)]
    if kind == FAN:
        return [(0, i + 2, i + 1) for i in range(n - 2)]
    return [t for i in range(0, n - 3, 4) for t in ((i, i + 2, i + 1), (i, i + 3, i + 2))]


FRACTION = {0: 0, 3: 8, 5: None, 6: 8, 7: 0, "n64": 0}     # fraction bits of positions by vertex format; 5 depends on the generation
COORD_FRACTION = {0: 7, 5: 8, "n64": 0}                    # all others 10


class Mesh:
    """The geometry of a model or terrain block, sorted by material."""

    def __init__(self, data, layout, block=False):
        self.data, self.layout, self.block = data, layout, block
        n = layout
        self.textures = [u32(data, u32(data, n.textures) + 4 * i) for i in range(data[n.texture_count])]
        base = u32(data, n.shaders)
        self.shaders = [read_shader(data, base + i * n.shader_size, n, block) for i in range(data[n.shader_count])]
        self.positions = self._array(n.positions, n.position_count, 3, "h")
        self.colors = self._array(n.colors, n.color_count, 1, "H")
        self.coords = self._array(n.coords, n.coord_count, 2, "h")
        self.normals, self.normal_format = [], None
        self.joints, self.blends, self.skin = [], [], {}
        self.binormals = False
        if not block:
            self._read_normals()
            self._read_joints()
        self.groups = {}        # material -> list of triangle corners, as vertex tuples
        self.notes = set()
        self.missing = set()    # textures whose picture is not known
        self.skipped = 0        # display lists that make no sense
        for number, (pointer, size) in enumerate(n.streams):
            if u32(data, pointer) and u16(data, size):
                self._draw(Bits(data, u32(data, pointer), u16(data, size)), number)

    def _array(self, pointer, count, width, kind):
        start, n = u32(self.data, pointer), u16(self.data, count)
        if not start:
            return []
        return list(struct.iter_unpack(f">{width}{kind}", self.data[start:start + n * width * 2]))

    def _read_normals(self):
        n, data = self.layout, self.data
        start, count = u32(data, n.normals), u16(data, n.normal_count)
        if not start or not count:
            return
        self.binormals = bool(data[n.textures + 4] & 8) or n.name == "oldest"
        width = 9 if self.binormals else 3
        kind = "b" if n.name in ("current", "old") else "h"
        size = width * (1 if kind == "b" else 2)
        self.normals = [v[:3] for v in struct.iter_unpack(f">{width}{kind}", data[start:start + count * size])]

    def _read_joints(self):
        n, data = self.layout, self.data
        start = u32(data, n.joints)
        for i in range(data[n.joint_count] if start else 0):
            self.joints.append(struct.unpack_from(">b3x6f", data, start + 28 * i))
        if n.blends and data[n.blend_count]:
            start = u32(data, n.blends)
            self.blends = [tuple(data[start + 4 * i:start + 4 * i + 3]) for i in range(data[n.blend_count])]
        start, count = u32(data, n.skin), u16(data, n.skin_count)
        for i in range(count if start else 0):
            offset, weights = struct.unpack_from(">2I", data, start + 0x74 * i + 0x60)
            a, b, _, _, vertices, skip, _ = struct.unpack_from(">4BH2B", data, start + 0x74 * i + 0x6C)
            weights += u32(data, n.skin_weights)
            for k in range(vertices):
                number, rest = divmod(offset + skip, 6)
                if rest:
                    raise ValueError("a group of skinned vertices does not start at a vertex")
                self.skin[number + k] = (a, b, data[weights + 2 * k] / 128)

    def _sizes(self, bits, shader):
        """The command that says how long the indices of a vertex are."""
        n, long = self.layout, (lambda: 1 + bits.get(1))
        kinds = [(POS, long())]
        if self.block:
            if shader.arrays & 0x20:
                kinds.append((NRM, 0))      # one byte, the number of a normal in a table that is not in the file
            kinds.append((CLR, long()))
            width, count = long(), shader.texgens if shader else 1
        else:
            if shader.arrays & 1:
                kinds.append((NRM, long()))
            if shader.arrays & 2:
                kinds.append((CLR, long()))
            width, count = long(), shader.texgens
        return kinds + [(TEX, width)] * count

    def _draw(self, bits, stream):
        shader, material, kinds, slots = self.shaders[0], 0, None, {}
        if self.skin:
            slots[9] = -1       # vertices that the processor has already moved
        while True:
            command = bits.get(4)
            if command == 1:
                material = bits.get(6)
                if material >= len(self.shaders):
                    raise ValueError(f"material {material} of {len(self.shaders)}")
                shader = self.shaders[material]
            elif command == 2:
                number = bits.get(self.layout.wide)
                try:
                    self._list(number, kinds, slots, shader, (stream, material))
                except ValueError as e:
                    self.skipped += 1
                    self.notes.add(f"left out: {e}")
            elif command == 3:
                kinds = self._sizes(bits, shader)
            elif command == 4:
                for slot in range(bits.get(4)):
                    slots[slot] = bits.get(8)
            elif command == 5:
                return
            else:
                raise ValueError(f"drawing command {command}")

    def _list(self, number, kinds, slots, shader, key):
        n, data = self.layout, self.data
        if number >= data[n.list_count] or kinds is None:
            raise ValueError(f"display list {number} of {data[n.list_count]}")
        at = u32(data, n.lists) + number * n.list_size
        start = u32(data, at)
        size = u16(data, u32(data, n.sizes) + 2 * number) if n.sizes else u16(data, at + 4)
        if start + size > len(data):
            raise ValueError(f"display list {number} ends after the data")
        count = 1 + shader.matrices + data[n.matrices] if len(self.joints) > 1 else 0
        primitives, full = None, [(None, None)] * count + kinds
        while primitives is None:
            try:
                primitives = read_list(data[start:start + size], full)
                self._check(primitives, full, slots)
            except ValueError as e:
                # one model has a second texture, but no coordinates for it
                if len([k for k, _ in full if k == TEX]) < 2:
                    raise ValueError(f"display list {number}: {e}") from None
                primitives, full = None, full[:-1]
                self.notes.add("a texture layer has no coordinates")
        columns = {k: i for i, (k, _) in reversed(list(enumerate(full)))}
        c, t, m = columns.get(CLR), [i for i, (k, _) in enumerate(full) if k == TEX], columns.get(NRM)
        p, out, cache = columns[POS], self.groups.setdefault(key, []), {}
        for kind, form, rows in primitives:
            corners = []
            for row in rows:
                v = cache.get((form, row))
                if v is None:
                    matrix = slots[row[0] // 3 if count else 0] if self.joints else None
                    v = cache[form, row] = (matrix, form, row[p], row[m] if m is not None and self.normals else None,
                                            row[c] if c is not None and self.colors else None, *[row[i] for i in t])
                corners.append(v)
            for a, b, d in triangles(kind, len(corners)):
                if corners[a][2] != corners[b][2] != corners[d][2] != corners[a][2]:
                    out += (corners[a], corners[b], corners[d])

    def _check(self, primitives, kinds, slots):
        """Raises ValueError if a vertex points past the end of an array or to a matrix that is not loaded."""
        limits = {POS: len(self.positions), NRM: len(self.normals) if self.normals or not self.block else 256, CLR: len(self.colors) or 0x10000, TEX: len(self.coords)}
        columns = [(i, limits[k]) for i, (k, _) in enumerate(kinds) if k is not None]
        for _, _, rows in primitives:
            if rows and any(max(r[i] for r in rows) >= limit for i, limit in columns):
                raise ValueError("a vertex number is past the end of its array")
            if kinds[0][0] is None and any(r[0] % 3 or r[0] // 3 not in slots for r in rows):
                raise ValueError("a vertex uses a matrix that is not loaded")


N64_NAME, N64_OFFSET = 0x4D, 9


class N64Block:
    """A terrain block in the Nintendo 64 layout, with the same attributes as a Mesh. Only mod49.bin has them."""

    def __init__(self, data):
        self.data, self.layout = data, CURRENT_BLOCK._replace(name="nintendo 64", fraction=0, height=None)
        self.normals, self.joints, self.blends, self.skin = [], [], [], {}
        self.notes, self.missing, self.skipped, self.groups = set(), set(), 0, {}
        textures_at, points, faces, shapes = struct.unpack_from(">4I", data)
        vertices, triangle_count, shape_count = struct.unpack_from(">3H", data, 0x32)
        infos = [struct.unpack_from(">2I2H", data, textures_at + 16 * i) for i in range(data[0x4C])]
        self.textures = [i[0] for i in infos]
        rows = list(struct.iter_unpack(">3hH2h4B", data[points:points + 16 * vertices]))
        self.positions, self.colors = [r[:3] for r in rows], [(r[6:],) for r in rows]
        self.coords, self.shaders = [], []
        done = 0
        for i in range(shape_count):
            at = shapes + 24 * i
            flags, first, start = struct.unpack_from(">I2h", data, at)
            end = struct.unpack_from(">h", data, at + 24 + 6)[0]
            picture = data[at + 0x12]
            _, _, w, h = infos[picture] if picture < len(infos) else (0, 0, 32, 32)
            layers = [(picture, 0)] if picture < len(infos) else []
            self.shaders.append(Shader((255, 255, 255), 255, layers, 0, flags, 2, 1, 0))
            corners = self.groups.setdefault((2 if flags & 0x20000000 else 0, i), [])
            for t in range(start, end):
                for k in data[faces + 8 * t + 1:faces + 8 * t + 4]:
                    s, v = rows[first + k][4:6]
                    self.coords.append((s / 32 / (w or 32), v / 32 / (h or 32)))
                    corners.append((None, "n64", first + k, None, first + k, len(self.coords) - 1))
                done += 1
        if done != triangle_count:
            raise ValueError(f"{done} of {triangle_count} triangles")


def load(data, block=False):
    """The Mesh of a model or terrain block, with the layout that fits best. Raises ValueError if none does."""
    if block and data[N64_NAME:N64_NAME + 3] == b"mod":
        return N64Block(data)
    best, reason = None, "no geometry, or an unknown layout"
    for layout in BLOCK_LAYOUTS if block else MODEL_LAYOUTS:
        if fits(data, layout):
            try:
                mesh = Mesh(data, layout, block)
            except (ValueError, IndexError, struct.error) as e:
                reason = str(e)
                continue
            if not mesh.notes:
                return mesh
            if best is None or (mesh.skipped, len(mesh.notes)) < (best.skipped, len(best.notes)):
                best = mesh
    if best is None:
        raise ValueError(reason)
    if best.skipped and not any(best.groups.values()):
        raise ValueError("no display list could be read: " + min(best.notes))
    return best


# Folders whose texture bank has a numbering of its own; frontend and swapcircle share one. All other banks agree with each other.
OWN_NUMBERS = {"frontend/": "first", "swapcircle/": "first", "insidegal/": "insidegal", "linklevel/": "linklevel",
               "Copy of swaphol/": "swaphol", "cloudtreasure/": "cloudtreasure", "gpshrine/": "gpshrine"}


class Bank:
    """The TEX1 pictures of all folders. A picture that is missing in a folder is taken from another one with the same numbering."""

    def __init__(self, disc):
        self.disc, self.places, self.cache = disc, {}, {}
        for path in sorted(disc.files):
            if path.split("/")[-1] == "TEX1.tab" and path[:-3] + "bin" in disc:
                folder = path[:-len("TEX1.tab")]
                tab = disc.read(path)
                for i, (entry,) in enumerate(struct.iter_unpack(">I", tab[:len(tab) // 4 * 4])):
                    if entry == 0xFFFFFFFF:
                        break
                    if entry >> 31:
                        self.places.setdefault(i, {})[folder] = entry

    def get(self, number, folder):
        """(name, PNG, wrap modes, has transparent parts) or None. `folder` ends with a slash, except for the root."""
        places = self.places.get(number, {})
        if folder not in places:
            own = OWN_NUMBERS.get(folder)
            folder = next((f for f in places if OWN_NUMBERS.get(f) == own), None)
            if folder is None:
                return None
        key = folder, number
        if key not in self.cache:
            if len(self.cache) > 400:
                self.cache.clear()
            self.cache[key] = self._load(folder, number, places[folder])
        return self.cache[key]

    def _load(self, folder, number, entry):
        data = self.disc.read(folder + "TEX1.bin", (entry & 0xFFFFFF) * 2, 0x60000)     # more than the largest texture
        try:
            at = u32(data, 0) if entry >> 24 & 0x7F > 1 else 0
            info, pixels = textures.split(textures._frame(data, at)[0])
            w, h = info["width"], info["height"]
            rgba = textures.decode(info["format"], w, h, pixels)
        except (ValueError, struct.error, IndexError, KeyError):
            return None
        return (f"{folder}{number}", textures.png(w, h, rgba), (min(info["wrap_s"], 2), min(info["wrap_t"], 2)),
                min(rgba[3::4]) < 255)


@functools.lru_cache(1)
def bank(disc):
    return Bank(disc)


LINEAR = [((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in range(256)]


def unit(v):
    size = math.sqrt(sum(c * c for c in v))
    return tuple(c / size for c in v) if size else (0.0, 1.0, 0.0)


def add_geometry(out, mesh, folder, pictures, skeleton=False, numbers=None):
    """Adds the materials and one glTF mesh to `out`. Returns the number of the mesh, or None if it has no triangles. `numbers`
    translates the texture numbers of old terrain."""
    parts = []
    for (stream, number), corners in mesh.groups.items():
        if not corners:
            continue
        shader = mesh.shaders[number]
        order = {}
        corners = [order.setdefault(v, len(order)) for v in corners]
        vertices = list(order)
        attributes = {"POSITION": out.accessor([place(mesh, v) for v in vertices], limits=True)}
        if vertices[0][3] is not None:
            attributes["NORMAL"] = out.accessor([unit(mesh.normals[v[3]]) for v in vertices])
        if vertices[0][4] is not None:
            attributes["COLOR_0"] = out.accessor([color(mesh.colors[v[4]][0]) for v in vertices], U16, normalized=True)
        for i in range(len(vertices[0]) - 5):
            rows = []
            for v in vertices:
                scale = 1 << COORD_FRACTION.get(v[1], 10)
                s, t = mesh.coords[v[5 + i]]
                rows.append((s / scale, t / scale))
            attributes[f"TEXCOORD_{i}"] = out.accessor(rows)
        if skeleton:
            pairs = [weights(mesh, v) for v in vertices]
            attributes["JOINTS_0"] = out.accessor([(a, b, 0, 0) for a, b, _ in pairs], U8)
            attributes["WEIGHTS_0"] = out.accessor([(w, 1 - w, 0.0, 0.0) for _, _, w in pairs])
        parts.append({"attributes": attributes, "indices": out.indices(corners, len(vertices)),
                      "material": material(out, mesh, shader, number, stream, folder, pictures, vertices[0], numbers)})
    return out.add("meshes", {"primitives": parts}) if parts else None


def color(value):
    if isinstance(value, tuple):
        return (*[round(LINEAR[c] * 0xFFFF) for c in value[:3]], value[3] * 0x101)
    r, g, b, a = (value >> s & 15 for s in (12, 8, 4, 0))
    return (*[round(LINEAR[c * 17] * 0xFFFF) for c in (r, g, b)], a * 0x1111)


def place(mesh, v):
    """Position of a vertex. Vertices of a single joint are stored relative to it, except in the one skinned model of the
    oldest generation."""
    bits = FRACTION.get(v[1])
    scale = 1 / (1 << (mesh.layout.fraction if bits is None else bits))
    x, y, z = mesh.positions[v[2]]
    x, y, z = x * scale, y * scale, z * scale
    if v[0] is not None and 0 <= v[0] < len(mesh.joints) and not (mesh.skin and mesh.layout.name == "oldest"):
        rest = mesh.joints[v[0]][4:]
        return x + rest[0], y + rest[1], z + rest[2]
    return x, y, z


def weights(mesh, v):
    """(joint, second joint, weight of the first)"""
    if v[0] == -1:
        a, b, w = mesh.skin[v[2]]
    elif v[0] >= len(mesh.joints):
        a, b, quarters = mesh.blends[v[0] - len(mesh.joints)]
        w = quarters / 4
    else:
        return v[0], 0, 1.0
    return (a, 0, 1.0) if w >= 1 or a == b else (a, b, w)


def material(out, mesh, shader, number, stream, folder, pictures, vertex, numbers=None):
    r, g, b = (LINEAR[c] for c in shader.color)
    item = {"name": f"material{number}" + ("", ".transparent", ".water")[stream],
            "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1}, "doubleSided": not shader.flags & ONE_SIDED,
            "extras": {"flags": f"{shader.raw_flags:#x}", "layers": []}}
    surface, clear = item["pbrMetallicRoughness"], False
    for i, (index, mode) in enumerate(shader.layers):
        info = {"mode": mode}
        if 0 <= index < len(mesh.textures):
            info["texture"] = texture = mesh.textures[index]
            if numbers is None:
                found = pictures.get(texture, folder)
            else:
                source = numbers.get(texture)
                info["now"] = source and f"{source[0]}TEX1 {source[1]}"
                found = source and pictures.get(source[1], source[0])
            if found is None:
                info["missing"] = True
                mesh.missing.add(mesh.textures[index])
            else:
                name, png, wrap, holes = found
                used = {"index": out.texture(name, png, wrap)}
                info["picture"] = used["index"]
                if i == 0 and len(vertex) > 5:
                    surface["baseColorTexture"], clear = used, holes
        item["extras"]["layers"].append(info)
    if "baseColorTexture" not in surface:
        surface["baseColorFactor"] = [r, g, b, 1]
    if shader.flags & BLEND or stream:
        item["alphaMode"] = "BLEND"
    elif shader.flags & CUTOUT or clear and mesh.layout.shader_size == 0x38:
        item["alphaMode"], item["alphaCutoff"] = "MASK", 0.5
    if vertex[3] is None:           # its light is in the vertex colours
        item["extensions"] = {"KHR_materials_unlit": {}}
        if "KHR_materials_unlit" not in out.doc.setdefault("extensionsUsed", []):
            out.doc["extensionsUsed"].append("KHR_materials_unlit")
    return out.add("materials", item)


def model_glb(mesh, folder, pictures, extras):
    out = Gltf(extras)
    return out.bytes() if add_model(out, mesh, folder, pictures, extras["name"]) else None


def add_model(out, mesh, folder, pictures, name):
    """Adds a model with its skeleton. Returns whether it has triangles."""
    skeleton = len(mesh.joints) > 1
    shape = add_geometry(out, mesh, folder, pictures, skeleton)
    root = out.add("nodes", {"name": name})
    out.doc["scenes"][0]["nodes"].append(root)
    if shape is None:
        return False
    if not skeleton:
        out.doc["nodes"][root]["mesh"] = shape
        return True
    first = len(out.doc["nodes"])
    for i, (parent, x, y, z, *_) in enumerate(mesh.joints):
        out.add("nodes", {"name": f"joint{i:02}", "translation": [x, y, z]})
    for i, joint in enumerate(mesh.joints):
        parent = first + joint[0] if 0 <= joint[0] < len(mesh.joints) and joint[0] != i else root
        out.doc["nodes"][parent].setdefault("children", []).append(first + i)
    inverse = [(1.0, 0, 0, 0, 0, 1.0, 0, 0, 0, 0, 1.0, 0, -j[4], -j[5], -j[6], 1.0) for j in mesh.joints]
    skin = out.add("skins", {"joints": list(range(first, first + len(mesh.joints))), "skeleton": root,
                             "inverseBindMatrices": out.accessor(inverse, target=None)})
    out.doc["nodes"][root].setdefault("children", []).append(out.add("nodes", {"name": "mesh", "mesh": shape, "skin": skin}))
    return True


# ---------------------------------------------------------------- MODELS.bin

def model_entries(disc, path):
    """{number: offset} of a MODELS.bin or ANIM.BIN, from its .tab."""
    tab = struct.iter_unpack(">I", disc.read(path[:-3] + ("TAB" if path.endswith("BIN") else "tab")))
    found, size = {}, disc.files[path][1]
    for i, (entry,) in enumerate(tab):
        if entry == 0xFFFFFFFF:
            break
        if entry >> 24 and entry & 0xFFFFFF < size:
            found[i] = entry & 0xFFFFFF
    return found


def packed_model(data, at):
    """A model as it is stored: a header, which gives the size at 0x0C, and a compressed block."""
    if data[at:at + 4] not in (b"\xFA\xCE\xFE\xED", b"\xF0\xF0\xF0\xF0"):
        raise ValueError(f"no model at {at:#x}")
    return data[at + 0x24:at + 0x34 + u32(data, at + 0x0C)]


def plan_models(disc):
    """{(path, number): [(path, number), ...]} of every different model: its first place, and all places."""
    first, uses = {}, {}
    paths = sorted(p for p in disc.files if p.split("/")[-1] == "MODELS.bin" and p[:-3] + "tab" in disc)
    for path in paths:
        data = disc.read(path)
        for number, at in model_entries(disc, path).items():
            try:
                key = hashlib.sha1(packed_model(data, at)).digest()
            except (ValueError, struct.error):
                key = path, number      # do_models reports it
            place = first.setdefault(key, (path, number))
            uses.setdefault(place, []).append((path, number))
    return uses


def model_name(path, number):
    return f"models/{path[:-4]}/{number:04}"


def collision_glb(data, name):
    """The triangles that things collide with, or None. Known for the current generation only."""
    start, count = u32(data, 0x5C), u16(data, 0xEE)
    points, n = u32(data, 0x28), u16(data, 0xE4)
    if u32(data, 0x0C) != len(data) or not (start and count and points) or max(start + 8 * count, points + 6 * n) > len(data):
        return None
    faces = [f[:3] for f in struct.iter_unpack(">4H", data[start:start + 8 * count])]
    if max(map(max, faces)) >= n:
        return None
    out = Gltf({"name": name})
    scale = 1 / 256
    rows = [(x * scale, y * scale, z * scale) for x, y, z in struct.iter_unpack(">3h", data[points:points + 6 * n])]
    mesh = {"attributes": {"POSITION": out.accessor(rows, limits=True)}, "indices": out.indices([i for a, b, c in faces for i in (a, c, b)], n)}
    out.doc["scenes"][0]["nodes"].append(out.add("nodes", {"name": name, "mesh": out.add("meshes", {"primitives": [mesh]})}))
    return out.bytes()


def do_models(disc, out, path, numbers):
    """Writes some models of one MODELS.bin."""
    data, places, pictures = disc.read(path), model_entries(disc, path), bank(disc)
    made, problems, missing = [], [], 0
    for number in numbers:
        name = model_name(path, number)
        try:
            raw = unpack(packed_model(data, places[number]))[0]
            solid = collision_glb(raw, f"model {number} collision") if len(raw) > 0xF8 else None
            if solid:
                made.append(save(out, name + "_collision.glb", solid))
            if solid and not raw[0xF8]:
                continue        # nothing to draw
            mesh = load(raw)
            glb = model_glb(mesh, folder_of(path), pictures, {"name": f"model {number}", "from": path, "format": mesh.layout.name})
            if glb is None:
                problems.append(f"{number} has no triangles")
                continue
            made.append(save(out, name + ".glb", glb))
            missing += len(mesh.missing)
            problems += [f"{number}: {n}" for n in sorted(mesh.notes)]
        except (ValueError, IndexError, struct.error, TypeError) as e:
            problems.append(f"{number} failed: {e}")
    if missing:
        problems.append(f"{missing} textures are not on the disc")
    if not made:
        raise ValueError("; ".join(problems))
    return Result(CONVERTED, made, "; ".join(problems))


def do_model_list(disc, out):
    """Which file holds which model, where it is used, and which objects use it."""
    names = {}
    for d in read_defs(disc):
        for model in d["models"]:
            names.setdefault(model, []).append(d["name"])
    listing = {}
    for (path, number), uses in sorted(plan_models(disc).items(), key=lambda i: (i[0][1], i[0][0])):
        item = {"model": number, "in": sorted({p for p, _ in uses})}
        others = sorted({n for _, n in uses if n != number})
        if others:
            item["also_as"] = others
        if folder_of(path) not in OWN_NUMBERS and number in names:      # the old folders number their models differently
            item["objects"] = sorted(set(names[number]))
        listing[model_name(path, number)] = item
    index = {}
    for path in sorted(p for p in disc.files if p.split("/")[-1] == "MODELIND.bin"):
        data = disc.read(path)
        index.setdefault(struct.unpack(f">{len(data) // 2}h", data[:len(data) // 2 * 2]), []).append(path)
    tables = [{"in": paths, "numbers": list(numbers)} for numbers, paths in index.items()]
    made = [save(out, "models/models.json", listing), save(out, "models/MODELIND.json", tables)]
    if "ANIM.INDEX" in disc:
        made.append(save(out, "models/ANIM_INDEX.json", [v for v, in struct.iter_unpack(">H", disc.read("ANIM.INDEX"))]))
    return Result(CONVERTED, made, "what ANIM.INDEX counts is not known")


# ---------------------------------------------------------------- ANIM.BIN, MODANIM.BIN, AMAP.BIN

FRAMES_PER_SECOND = 30      # for the glTF files. The game sets the speed of an animation when it starts it


class Animation(NamedTuple):
    loops: bool
    blend: int              # speed of blending into it
    frames: int
    tracks: list            # for each track three axes of {"rotation", "scale", "position"}: raw values, one number or one per frame
    root: dict              # movement of the whole object, or None
    size: int


def read_animation(data, at):
    flags, frames_at, root_at, tracks, frames, frame_size, _ = struct.unpack_from(">xB2H4B", data, at)
    p, bit, out = at + 10, 0, []
    strings = [int.from_bytes(data[at + frames_at + i * frame_size:at + frames_at + (i + 1) * frame_size], "big") for i in range(frames)]

    def channel(word, mask, shift):
        """The upper bits of the word, plus a number from the bits of every frame."""
        nonlocal bit
        n = word & 15
        if not n:
            return word & mask
        bit += n
        down = frame_size * 8 - bit
        if down < 0:
            raise ValueError("the frames of an animation are too short")
        values = [((word & mask) + ((s >> down & (1 << n) - 1) << shift)) & 0xFFFF for s in strings]
        return values if any(v != values[0] for v in values) else (values or [0])[0]

    for _ in range(tracks):
        axes = []
        for _ in range(3):
            word = u16(data, p)
            p += 2
            axis = {"rotation": channel(word, 0xFFF0, 2)}
            if word & 0x10:
                word = u16(data, p)
                p += 2
                more = True
                if word & 0x10:
                    axis["scale"] = channel(word, 0xFFC0, 1)
                    more = word & 0x20
                    if more:
                        word = u16(data, p)
                        p += 2
                if more:
                    axis["position"] = channel(word, 0xFFF0, 0)
            axes.append(axis)
        out.append(axes)
    if p != at + frames_at or (bit + 7) // 8 != frame_size:
        raise ValueError("the channels of an animation do not fill its frames")
    root, end = None, at + frames_at + frames * frame_size
    if root_at:
        end = at + root_at
        scale, points = struct.unpack_from(">fh", data, end)
        end += 6
        root = {"scale": round(scale, 6), "points": points}
        for name in ("x", "y", "z", "rx", "ry", "rz"):
            mark = u16(data, end)
            end += 2
            if mark:
                root[name] = list(struct.unpack_from(f">{points}h", data, end))
                end += 2 * points
    return Animation(bool(flags & 0x10), flags & 15, frames, out, root, end - at)


def signed(v):
    return v - 0x10000 if v & 0x8000 else v


def animation_banks(disc):
    return sorted((p for p in disc.files if p.split("/")[-1] in ("ANIM.BIN", "PREANIM.BIN") and p[:-3] + "TAB" in disc),
                  key=lambda p: ("/" not in p, p))


def plan_animations(disc):
    """{(path, number): [paths]} of every different animation: its first place, and all files that have it."""
    first, uses = {}, {}
    for path in animation_banks(disc):
        data = disc.read(path)
        found = sorted(model_entries(disc, path).items(), key=lambda i: i[1])
        ends = [at for _, at in found[1:]] + [len(data)]
        for (number, at), end in zip(found, ends):
            place = first.setdefault((number, hashlib.sha1(data[at:end].rstrip(b"\0")).digest()), (path, number))
            uses.setdefault(place, []).append(path)
    return uses


def do_animations(disc, out, path, numbers):
    """Animations as numbers: degrees, factors and game units."""
    data, places, listing, problems = disc.read(path), model_entries(disc, path), {}, []
    change = {"rotation": lambda v: round(signed(v) * 180 / 0x8000, 2), "scale": lambda v: round((v or 0x400) / 0x400, 4),
              "position": lambda v: round(signed(v) / 512, 4)}
    for number in numbers:
        try:
            a = read_animation(data, places[number])
        except (ValueError, IndexError, struct.error) as e:
            problems.append(f"{number} failed: {e}")
            continue
        tracks = []
        for axes in a.tracks:
            track = {}
            for kind, convert in change.items():
                if any(kind in axis for axis in axes):
                    rows = [axis.get(kind, 0) for axis in axes]
                    track[kind] = [list(map(convert, r)) if isinstance(r, list) else convert(r) for r in rows]
            tracks.append(track)
        listing[number] = {"loops": a.loops, "blend": a.blend, "frames": a.frames, "tracks": tracks}
        if a.root:
            listing[number]["root"] = a.root
    text = ",\n".join(f"{json.dumps(str(k))}: {json.dumps(v, separators=(',', ':'))}" for k, v in listing.items())
    return Result(CONVERTED, [save(out, f"models/{path[:-4]}/{numbers[0]:04}-{numbers[-1]:04}.json", "{\n" + text + "\n}\n")], "; ".join(problems))


def model_animations(disc):
    """{model: [(animation or -1, track of every joint)]} from MODANIM and AMAP."""
    starts = [v for v, in struct.iter_unpack(">H", disc.read("MODANIM.TAB"))]
    rows_at = [v for v, in struct.iter_unpack(">I", disc.read("AMAP.TAB"))]
    numbers, rows, out = disc.read("MODANIM.BIN"), disc.read("AMAP.BIN"), {}
    for model in range(min(len(starts), len(rows_at)) - 1):
        a, b, size = starts[model], starts[model + 1], rows_at[model + 1] - rows_at[model]
        count = (b - a) // 2
        if count > 0 and size > 0 and size % count == 0:
            w = size // count
            out[model] = [(n, rows[rows_at[model] + i * w:rows_at[model] + (i + 1) * w])
                          for i, (n,) in enumerate(struct.iter_unpack(">h", numbers[a:b]))]
    return out


def quaternion(x, y, z):
    """First around x, then y, then z; 0x10000 is a full turn."""
    (sx, cx), (sy, cy), (sz, cz) = ((math.sin(v * math.pi / 0x10000), math.cos(v * math.pi / 0x10000)) for v in (x, y, z))
    return (sx * cy * cz - cx * sy * sz, cx * sy * cz + sx * cy * sz, cx * cy * sz - sx * sy * cz, cx * cy * cz + sx * sy * sz)


def curve(axes, kind, frames, default):
    """One row of three raw values per frame, or a single row if nothing moves; None if no axis has this kind."""
    if not any(kind in axis for axis in axes):
        return None
    values = [axis.get(kind, default) for axis in axes]
    if not any(isinstance(v, list) for v in values):
        return [tuple(values)]
    return list(zip(*[v if isinstance(v, list) else [v] * frames for v in values]))


def add_animation(out, name, animation, tracks, mesh, first, times):
    """`tracks` holds the track of every joint, `first` is the node of joint 0."""
    channels, samplers = [], []

    def add(joint, path, rows, component=FLOAT):
        n = len(rows)
        if n not in times:
            times[n] = out.accessor([(i / FRAMES_PER_SECOND,) for i in range(n)], limits=True, target=None)
        samplers.append({"input": times[n], "output": out.accessor(rows, component, normalized=component != FLOAT, target=None)})
        channels.append({"sampler": len(samplers) - 1, "target": {"node": first + joint, "path": path}})

    for joint, track in zip(range(len(mesh.joints)), tracks):
        axes = animation.tracks[track]
        rows, last = [], None
        for row in curve(axes, "rotation", animation.frames, 0):
            q = quaternion(*map(signed, row))
            if last and sum(a * b for a, b in zip(q, last)) < 0:
                q = tuple(-v for v in q)
            last = q
            rows.append(tuple(round(v * 32767) for v in q))
        if rows != [(0, 0, 0, 32767)]:
            add(joint, "rotation", rows, S16)
        rest = mesh.joints[joint][1:4]
        rows = curve(axes, "position", animation.frames, 0)
        if rows and rows != [(0, 0, 0)]:
            add(joint, "translation", [tuple(signed(v) / 512 + o for v, o in zip(row, rest)) for row in rows])
        rows = curve(axes, "scale", animation.frames, 0)
        if rows and rows != [(0, 0, 0)]:
            add(joint, "scale", [tuple((v or 0x400) / 0x400 for v in row) for row in rows])
    if channels:
        item = {"name": name, "channels": channels, "samplers": samplers, "extras": {"loops": animation.loops, "blend": animation.blend}}
        if animation.root:
            item["extras"]["root"] = animation.root
        out.add("animations", item)
    return bool(channels)


def do_animated_model(disc, out, path, number, places):
    """A model with all its animations. `places` has {animation: file}."""
    mesh = load(unpack(packed_model(disc.read(path), model_entries(disc, path)[number]))[0])
    glb = Gltf({"name": f"model {number}", "from": path})
    add_model(glb, mesh, folder_of(path), bank(disc), f"model {number}")
    first = next(i for i, n in enumerate(glb.doc["nodes"]) if n["name"] == "joint00")
    files, done, still, absent, problems, times = {}, set(), 0, 0, [], {}
    for animation, tracks in model_animations(disc)[number]:
        if animation < 0 or animation in done:
            continue
        done.add(animation)
        if animation not in places:
            absent += 1
            continue
        source = places[animation]
        if source not in files:
            files[source] = disc.read(source), model_entries(disc, source)
        data, offsets = files[source]
        try:
            if not add_animation(glb, f"anim_{animation:04}", read_animation(data, offsets[animation]), tracks, mesh, first, times):
                still += 1
        except (ValueError, IndexError, struct.error) as e:
            problems.append(f"animation {animation} failed: {e}")
    if absent:
        problems.append(f"{absent} of {len(done)} animations are not on the disc")
    if still:
        problems.append(f"{still} animations are the pose of the model itself")
    return Result(CONVERTED, [save(out, f"models/animated/{number:04}.glb", glb.bytes())], "; ".join(problems))


# ---------------------------------------------------------------- mod<N>.*, BLOCKS.bin

def read_blocks(disc, path):
    """The terrain blocks of a file, unpacked, in their order. The number of a block in its name is its place in the file."""
    data = disc.read(path)
    if ".zlb." in path or ".lzo." in path:
        return [unpack(data, at)[0] for at in find_blocks(data)]
    names = [m.start() for m in re.finditer(rb"mod\d+\.\d+", data)]
    if names and names[0] == N64_NAME + N64_OFFSET:
        starts = [n - N64_NAME for n in names]
        return [data[a:b] for a, b in zip(starts, starts[1:] + [len(data)])]
    out, p = [], 0
    while p + 12 <= len(data):
        size = u32(data, p + 8)
        if not 0x40 <= size <= len(data) - p:
            if out and not any(data[p:]):
                break
            raise ValueError(f"no terrain block at {p:#x}: its size would be {size:#x}, and the file has {len(data):#x} bytes")
        out.append(data[p:p + size])
        p += size
    return out


def block_name(data):
    found = re.search(rb"mod\d+\.\d+", data[0x90:0xC0]) or re.match(rb"mod\d+\.\d+", data[N64_NAME:N64_NAME + 10])
    return found.group().decode() if found else ""


def block_height(mesh):
    at = mesh.layout.height
    return struct.unpack_from(">h", mesh.data, at)[0] if at else 0


def surfaces(mesh):
    """{corners of a triangle: numbers of its textures}"""
    scale, up, found = 1 / (1 << mesh.layout.fraction), block_height(mesh), {}
    for (_, number), corners in mesh.groups.items():
        used = [mesh.textures[i] if 0 <= i < len(mesh.textures) else None for i, _ in mesh.shaders[number].layers]
        points = {v: (round(x * scale), round(y * scale + up), round(z * scale)) for v in set(corners) for x, y, z in (mesh.positions[v[2]],)}
        for i in range(0, len(corners), 3):
            found[tuple(sorted(points[v] for v in corners[i:i + 3]))] = used
    return found


def translate_textures(old, new):
    """{old texture number: number in the other version} for two versions of the same terrain, {number of the block: Mesh}.

    Where both versions of a block have the same triangle, its textures vote. A number counts if at least 80 % of its votes agree."""
    votes = {}
    for block, mesh in old.items():
        if block in new:
            now = surfaces(new[block])
            for triangle, used in surfaces(mesh).items():
                for a, b in zip(used, now.get(triangle, ())):
                    if a is not None and b is not None:
                        counts = votes.setdefault(a, {})
                        counts[b] = counts.get(b, 0) + 1
    out = {}
    for number, counts in votes.items():
        best = max(counts, key=counts.get)
        if counts[best] >= 0.8 * sum(counts.values()):
            out[number] = best
    return out


PLACEHOLDER = "frontend/mod30.bin"      # many old files hold this landscape, and only this folder still has its textures


def find_textures(disc, path, meshes):
    """{texture number in old terrain whose bank is gone: (folder, number)}, from versions of the same blocks that have a bank."""
    number = int(re.match(r"mod(\d+)", next(iter(meshes)))[1])
    same = terrain_files(disc).get(number, [])
    others = [p for p in same if ".zlb." in p][:1] + [p for p in same if folder_of(p) in OWN_NUMBERS and p != path]
    if PLACEHOLDER in disc:
        others.append(PLACEHOLDER)
    old, out = {name.split(".")[-1]: m for name, m in meshes.items()}, {}
    for other in others:
        new = {}
        for data in read_blocks(disc, other):
            block = block_name(data).split(".")[-1]
            if block in old:
                try:
                    new[block] = load(data, True)
                except (ValueError, IndexError, struct.error):
                    pass
        for a, b in translate_textures(old, new).items():
            if bank(disc).get(b, folder_of(other)):
                out.setdefault(a, (folder_of(other), b))
        if set(out) >= {t for m in meshes.values() for t in m.textures}:
            break
    return out


def terrain_files(disc):
    """{N of mod<N>: [paths]}, the ones that the game loads first, then other current ones, old ones, and copies in the root."""
    found = {}
    for path in disc.files:
        m = re.fullmatch(r"(?:.*/)?mod(\d+)\.(zlb\.|lzo\.)?bin", path)
        if m:
            found.setdefault(int(m[1]), []).append((m[2] != "zlb.", "/" not in path, m[2] == "lzo.", path))
    return {number: [p[-1] for p in sorted(paths)] for number, paths in found.items()}


def read_terrain(disc, path, blocks=None):
    """({block name: Mesh}, translation of the texture numbers if the file needs one, [problems])"""
    meshes, problems = {}, []
    for i, data in enumerate(read_blocks(disc, path) if blocks is None else blocks):
        name = block_name(data) or f"block {i}"
        try:
            meshes[name] = load(data, True)
        except (ValueError, IndexError, struct.error, TypeError) as e:
            problems.append(f"{name} failed: {e}")
            continue
        problems += [f"{name}: {n}" for n in sorted(meshes[name].notes)]
    numbers = None
    if folder_of(path) not in OWN_NUMBERS and any(m.layout.name != "current" for m in meshes.values()):
        numbers = find_textures(disc, path, meshes)
    return meshes, numbers, problems


def grids(disc):
    """[(map, name, width, {(x, z): (N of mod<N>, block)})]"""
    out = []
    for m in read_maps(disc):
        if m["width"] > 0 and m["depth"] > 0:
            cells = read_grid(disc, m["map"], m["width"], m["depth"])
            out.append((m["map"], m["name"], m["width"], {divmod(i, m["width"])[::-1]: (block_file(c[0]), c[1]) for i, c in enumerate(cells) if c}))
    return out


def add_block(out, name, mesh, at, folder, pictures, numbers):
    shape = add_geometry(out, mesh, folder, pictures, numbers=numbers)
    node = {"name": name, "translation": [at[0] * EDGE, block_height(mesh), at[1] * EDGE]}
    if shape is not None:
        node["mesh"] = shape
    out.doc["scenes"][0]["nodes"].append(out.add("nodes", node))


def lost_textures(meshes, numbers):
    lost = set().union(*(m.missing for m in meshes)) if meshes else ()
    if not lost:
        return []
    return [f"{len(lost)} textures " + ("are not on the disc" if numbers is None else "have a number from an older bank that is not on the disc")]


def write_terrain(disc, out, path, target, blocks=None):
    """One terrain file. Its blocks lie as in the map that has most of them, and those that it does not have in a row behind it."""
    meshes, numbers, problems = read_terrain(disc, path, blocks)
    if not meshes:
        raise ValueError("; ".join(problems) or "no terrain blocks")
    places, home, most = {}, None, 0
    for number, name, _, cells in grids(disc):
        spots = {f"mod{f}.{b}": spot for spot, (f, b) in cells.items()}
        count = sum(n in meshes for n in spots)
        if count > most:
            places, home, most = spots, f"{number} {name}", count
    glb = Gltf({"from": path, "map": home, "formats": sorted({m.layout.name for m in meshes.values()})})
    spare = 0
    for name, mesh in meshes.items():
        if name not in places:
            places[name] = spare, -2
            spare += 1
        add_block(glb, name, mesh, places[name], folder_of(path), bank(disc), numbers)
    problems += lost_textures(meshes.values(), numbers)
    return save(out, target, glb.bytes()), problems


def do_terrain(disc, out, path):
    name, problems = write_terrain(disc, out, path, f"terrain/{path[:-4]}.glb")
    return Result(CONVERTED, [name], "; ".join(problems))


def do_old_blocks(disc, out, number):
    """The part of BLOCKS.bin that belongs to one mod<N>."""
    blocks = [b for b in read_blocks(disc, "BLOCKS.bin") if block_name(b).startswith(f"mod{number}.")]
    name, problems = write_terrain(disc, out, "BLOCKS.bin", f"terrain/BLOCKS/mod{number}.glb", blocks)
    return Result(CONVERTED, [name], "; ".join(problems))


def map_name(number, name):
    return f"terrain/maps/{number:03}_{re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_')}.glb"


def do_map(disc, out, number):
    """All terrain blocks of a map in their places."""
    _, title, _, cells = next(g for g in grids(disc) if g[0] == number)
    files, glb, problems = terrain_files(disc), Gltf({"map": number, "name": title}), []
    for part in sorted({f for f, _ in cells.values()}):
        wanted = {f"mod{f}.{b}": spot for spot, (f, b) in cells.items() if f == part}
        if part not in files:
            problems.append(f"mod{part} is not on the disc")
            continue
        path = files[part][0]
        blocks = [b for b in read_blocks(disc, path) if block_name(b) in wanted]
        meshes, numbers, trouble = read_terrain(disc, path, blocks)
        problems += trouble + [f"{n} is not in {path}" for n in wanted if n not in meshes]
        for name, mesh in meshes.items():
            for spot in [s for s, (f, b) in cells.items() if f"mod{f}.{b}" == name]:
                add_block(glb, name, mesh, spot, folder_of(path), bank(disc), numbers)
        problems += lost_textures(meshes.values(), numbers)
    if not glb.doc["nodes"]:
        raise ValueError("; ".join(problems))
    return Result(CONVERTED, [save(out, map_name(number, title), glb.bytes())], "; ".join(problems))


def lonely_tabs(disc):
    """The mod<N>.tab files of folders that do not have the blocks."""
    return sorted(p for p in disc.files if re.fullmatch(r"(.*/)?mod\d+\.tab", p)
                  and not any(p[:-3] + kind in disc for kind in ("bin", "zlb.bin", "lzo.bin")))


def do_terrain_list(disc, out, same):
    """Which files are copies of which, which maps use them, .tab files without blocks, and the lists for the build tools."""
    users = {}
    for number, name, _, cells in grids(disc):
        for part in {f for f, _ in cells.values()}:
            users.setdefault(part, []).append(f"{number} {name}")
    listing = {}
    for paths in same:
        number = int(re.search(r"mod(\d+)\.[^/]*$", paths[0])[1])
        listing[f"terrain/{paths[0][:-4]}.glb"] = {"files": list(paths), "maps": users.get(number, [])}
    for path in lonely_tabs(disc):
        listing[path] = {"blocks_that_are_missing": [i for i, (v,) in enumerate(struct.iter_unpack(">I", disc.read(path))) if v >> 24 == 0x10]}
    made = [save(out, "terrain/terrain.json", listing)]
    for path in sorted(p for p in disc.files if re.fullmatch(r"(.*/)?mod\d+\.(blk|tex)", p)):
        made.append(save(out, f"terrain/{path}.txt", disc.read(path)))
    return Result(CONVERTED, made)


# ---------------------------------------------------------------- HITS.bin, MODLINES.bin

def read_lines(tab, data):
    """[[line, ...], ...]: x, y and z of both ends, two heights, two bytes of flags, a number (-1 for none) and 0."""
    starts = [v for v, in struct.iter_unpack(">I", tab)]
    if 0xFFFFFFFF in starts:
        starts = starts[:starts.index(0xFFFFFFFF)]
    out = []
    for start, end in zip(starts, starts[1:]):
        lines = []
        for p in range(start, end - 19, 20):
            x1, x2, y1, y2, z1, z2, h1, h2, a, b, number, last = struct.unpack_from(">6h4B2h", data, p)
            if any(data[p:p + 20]):
                lines.append({"from": [x1, y1, z1], "to": [x2, y2, z2], "heights": [h1, h2], "flags": [a, b], "number": number, "last": last})
        out.append(lines)
    return out


def do_lines(disc, out):
    """HITS: the lines in the terrain that stop things. MODLINES: the same for models."""
    starts = [v for v, in struct.iter_unpack(">H", disc.read("TRKBLK.tab"))]
    starts = starts[:starts.index(0xFFFF)]
    blocks, scenes, spots = {}, {}, {}
    for *_, cells in grids(disc):
        for spot, key in cells.items():
            spots.setdefault(key, spot)
    for i, lines in enumerate(read_lines(disc.read("HITS.tab"), disc.read("HITS.bin"))):
        file = max((k for k, s in enumerate(starts) if s <= i and i < starts[-1]), default=None)
        if not lines or file is None:
            continue
        key = block_file(file), i - starts[file]
        blocks["mod{}.{}".format(*key)] = lines
        x, z = spots.get(key, (key[1], -2))
        rows = [(p[0] + x * EDGE, p[1], p[2] + z * EDGE) for line in lines for p in (line["from"], line["to"])]
        scenes.setdefault(key[0], []).append(("mod{}.{}".format(*key), rows))
    data, owners = disc.read("OBJECTS.bin"), {}
    for d in read_defs(disc):       # a definition names its list
        owners.setdefault(struct.unpack_from(">h", data, d["offset"] + 0x6E)[0], []).append(d["name"])
    lists = [{"list": i, "objects": owners.get(i, []), "lines": lines}
             for i, lines in enumerate(read_lines(disc.read("MODLINES.tab"), disc.read("MODLINES.bin")))]
    made = [save(out, "terrain/HITS.json", blocks), save(out, "models/MODLINES.json", lists)]
    for number, parts in scenes.items():
        glb = Gltf({"from": "HITS.bin"})
        for name, rows in parts:
            mesh = glb.add("meshes", {"primitives": [{"mode": 1, "attributes": {"POSITION": glb.accessor(rows, limits=True)}}]})
            glb.doc["scenes"][0]["nodes"].append(glb.add("nodes", {"name": name, "mesh": mesh}))
        made.append(save(out, f"terrain/HITS/mod{number}.glb", glb.bytes()))
    return Result(CONVERTED, made)


# ---------------------------------------------------------------- jobs

MODELS_PER_JOB = 25


def animation_jobs(disc, models):
    uses = plan_animations(disc)
    parts = {}
    for path, number in uses:
        parts.setdefault(path, []).append(number)
    for path in animation_banks(disc):
        numbers = sorted(parts.get(path, []))
        sources = (path, path[:-3] + "TAB")
        for i in range(0, len(numbers), 200):
            yield Job("models", do_animations, (path, numbers[i:i + 200]), sources)
        if not numbers:         # nothing that is not in another file too
            yield Job("models", do_no_animations, (path,), sources)
    if not all(f"{name}.{end}" in disc for name in ("MODANIM", "AMAP") for end in ("BIN", "TAB")):
        return
    places = {}
    for path, number in uses:
        if folder_of(path) not in OWN_NUMBERS or path.startswith("gpshrine/"):
            places.setdefault(number, path)
    homes = {}
    for path, number in models:
        if folder_of(path) not in OWN_NUMBERS or path.startswith("gpshrine/"):
            homes.setdefault(number, []).append(path)
    for number, rows in model_animations(disc).items():
        for path in homes.get(number, []):
            joints = unpack(packed_model(disc.read(path), model_entries(disc, path)[number]))[0][0xF3]
            wanted = {a: places[a] for a, _ in rows if a in places}
            if joints > 1 and len(rows[0][1]) == (joints + 7) // 8 * 8 and wanted:
                tables = ("MODANIM.BIN", "MODANIM.TAB", "AMAP.BIN", "AMAP.TAB")
                yield Job("models", do_animated_model, (path, number, wanted), (path, *sorted(set(wanted.values())), *tables))
                break


def do_no_animations(disc, out, path):
    count = len(model_entries(disc, path))
    return Result(CONVERTED if count else EMPTY, [], f"{count} animations, all the same as in other folders" if count else "no animations")


def jobs(disc):
    uses = plan_models(disc)
    if uses:
        everywhere = {}
        for place, places in uses.items():
            everywhere.setdefault(place[0], []).append(place[1])
        files = sorted({p for places in uses.values() for p, _ in places})
        copies = {}         # MODELS.bin files -> job that writes the first of their models
        for path in files:
            copies.setdefault(next(k[0] for k, v in uses.items() if any(p == path for p, _ in v)), []).append(path)
        for path, numbers in everywhere.items():
            for i in range(0, len(numbers), MODELS_PER_JOB):
                sources = {path, path[:-3] + "tab"}
                if i == 0:
                    sources |= {q for p in copies.get(path, []) for q in (p, p[:-3] + "tab")}
                yield Job("models", do_models, (path, numbers[i:i + MODELS_PER_JOB]), tuple(sorted(sources)))
        yield from animation_jobs(disc, uses)
        yield Job("models", do_model_list, (), tuple(sorted({q for p in files for q in (p, p[:-3] + "tab")} | {
            p for p in disc.files if p.split("/")[-1] in ("MODELIND.bin", "ANIM.INDEX")})))
    if "MAPS.bin" not in disc:
        return
    same, files = {}, terrain_files(disc)
    for paths in files.values():
        for path in sorted(paths, key=lambda p: ("/" not in p, p)):
            same.setdefault(hashlib.sha1(disc.read(path)).digest(), []).append(path)
    same = list(same.values())
    for paths in same:
        tabs = {re.sub(r"\.(zlb\.|lzo\.)?bin$", ".tab", p) for p in paths}
        yield Job("terrain", do_terrain, (paths[0],), (*paths, *sorted(t for t in tabs if t in disc)))
    lists = [p for p in disc.files if re.fullmatch(r"(.*/)?mod\d+\.(blk|tex)", p)]
    yield Job("terrain", do_terrain_list, (same,), (*sorted(lists), *lonely_tabs(disc), "MAPS.bin", "TRKBLK.tab"))
    for number, _, _, cells in grids(disc):
        parts = sorted({files[f][0] for f, _ in cells.values() if f in files})
        if parts:
            yield Job("terrain", do_map, (number,), ("MAPS.bin", "MAPS.tab", *parts))
    if "BLOCKS.bin" in disc:
        numbers = sorted({int(re.match(r"mod(\d+)", block_name(b))[1]) for b in read_blocks(disc, "BLOCKS.bin")})
        for number in numbers:
            yield Job("terrain", do_old_blocks, (number,), ("BLOCKS.bin", "BLOCKS.tab"))
    if "HITS.bin" in disc:
        yield Job("terrain", do_lines, (), ("HITS.bin", "HITS.tab", "MODLINES.bin", "MODLINES.tab", "TRKBLK.tab"))
