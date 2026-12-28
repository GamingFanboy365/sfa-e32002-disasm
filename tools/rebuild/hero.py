"""Models of the Nintendo 64 ROM in the form of the 2002 program: Sabre on the skeleton and animations of the disc's player model 1.

The skeleton of model 1 is that of the ROM's Sabre: the same 36 joints with the same parents, 20 times smaller.  So the mesh,
the pictures and the lengths of the bones come from the ROM, everything else (animations, collision, blending) from the disc."""
import struct

from land import BitWriter
from sfa import models as M

SMALLER, HIDDEN = 20, 0x200000
TRIANGLES, FORM = 0x90, 6           # vertex format 6: positions with 8 fraction bits, coordinates with 10
MODEL, SABRE = 1, 7                 # number of the player model on the disc, number of Sabre in the ROM
BACKPACK = 127                      # the ROM's Sabre has none


def u32(data, at):
    return struct.unpack_from(">I", data, at)[0]


def joints_of(d):
    return [struct.unpack_from(">bB2x3f", d, u32(d, 0x20) + 16 * i) for i in range(d[0x6F])]


def normals_of(d):
    """{vertex: (joint, normal)} from the lighting data"""
    at, out = u32(d, 0x18), {}
    while at and struct.unpack_from(">H", d, at)[0]:
        count, joint = struct.unpack_from(">HB", d, at)
        at += 3
        for _ in range(count):
            vertices = (d[at + 6] >> 5) + 1
            bits = 3 + 12 * vertices
            size = (bits + 7) // 8
            word = int.from_bytes(d[at + 6:at + 6 + size], "big") >> size * 8 - bits
            for k in range(vertices):
                out[word >> 12 * k & 0xFFF] = joint, struct.unpack_from(">3b", d, at)
            at += 6 + size
    return out


def triangles_of(d):
    """Follows the display list: (shape, [(joint, vertex)] * 3)"""
    first_vertex, shapes_at, list_at = u32(d, 4), u32(d, 8), u32(d, 12)
    by_matrix = {m & 0x7F: i for i, (_, m, *_) in enumerate(joints_of(d))}
    starts = {struct.unpack_from(">H", d, shapes_at + 16 * i + 8)[0]: i for i in range(d[0x70])}
    slots, joint, shape = {}, 0, 0
    for c in range(struct.unpack_from(">h", d, 0x6C)[0]):
        a, b = struct.unpack_from(">2I", d, list_at + 8 * c)
        op, shape = a >> 24, starts.get(c, shape)
        if op == 0xDA:
            joint = by_matrix[(b & 0xFFFFFF) // 64]
        elif op == 0x01:
            count, end = a >> 12 & 0xFF, a >> 1 & 0x7F
            for k in range(count):
                slots[end - count + k] = joint, (b & 0xFFFFFF) // 16 + k
        elif op == 0xDF:
            return
        elif op in (0x05, 0x06):
            for word in (a, b)[:op - 4]:
                yield shape, [slots[(word >> s & 0xFF) // 2] for s in (16, 8, 0)]


def empty(model):
    """The same model, of which nothing is drawn"""
    out = bytearray(model)
    out[u32(model, 0xD4)] = 5
    return bytes(out)


def joint_sets(triangles, most=10):
    """Triangles in lists that need at most ten joints each"""
    rest = list(triangles)
    while rest:
        have = set()
        while True:
            now, later = [], []
            for t in rest:
                (now if {j for j, _ in t} <= have else later).append(t)
            best = min((t for t in later if len(have | {j for j, _ in t}) <= most),
                       key=lambda t: len({j for j, _ in t} - have), default=None)
            if best is None:
                break
            have |= {j for j, _ in best}
        yield sorted(have), now
        rest = later


def convert(like, d, numbers, sizes, holes):
    """like: unpacked model of the disc with the same skeleton; d: unpacked model of the ROM; numbers, sizes, holes: per
    picture of the model its new TEX1 number, (width, height) and whether it has transparent points."""
    joints, normals = joints_of(d), normals_of(d)
    out = bytearray(like)
    parents = [struct.unpack_from(">b", like, u32(like, 0x3C) + 28 * i)[0] for i in range(like[0xF3])]
    if parents != [j[0] for j in joints]:
        raise ValueError("another skeleton")
    rest = []
    for i, (parent, _, *place) in enumerate(joints):
        own = [v / SMALLER for v in place]
        rest.append([a + b for a, b in zip(own, rest[parent])] if parent >= 0 else own)
        struct.pack_into(">6f", out, u32(like, 0x3C) + 28 * i + 4, *own, *rest[i])

    def add(data):
        out.extend(bytes(-len(out) % 32))
        at = len(out)
        out.extend(data)
        return at

    tables, places = [[], [], []], [{}, {}, {}]

    def number(kind, value):
        if value not in places[kind]:
            places[kind][value] = len(tables[kind])
            tables[kind].append(value)
        return places[kind][value]

    shapes, vertices = {}, u32(d, 4)
    for shape, corners in triangles_of(d):
        at = u32(d, 8) + 16 * shape
        if not u32(d, at + 12) & HIDDEN:
            shapes.setdefault(d[at], []).append(corners)
    model = u32(like, 0x38)
    shader = bytearray(like[model + 0x44:model + 0x88])                     # one layer, no reflection
    shaders, stream, records, position = bytearray(), BitWriter(), bytearray(), 0
    boxes = [struct.unpack_from(">6h", like, u32(like, 0xD0) + 0x1C * i + 6) for i in range(like[0xF5])]
    box = [min(b[k] for b in boxes) for k in range(3)] + [max(b[k] for b in boxes) for k in range(3, 6)]

    def put(*fields):
        nonlocal position
        for value, size in fields:
            stream.put(value, size)
            position += size

    for index, (picture, corners) in enumerate(sorted(shapes.items())):
        record = bytearray(shader)
        struct.pack_into(">I", record, 0x10, 0xFFFFFFFF)
        struct.pack_into(">i", record, 0x24, picture if picture != 0xFF else -1)
        struct.pack_into(">I", record, 0x3C, 0x408 if picture != 0xFF and holes[picture] else 8)
        shaders += record
        start = position
        put((1, 4), (index, 6), (3, 4), (1, 1), (1, 1), (1, 1))
        w, h = sizes[picture] if picture != 0xFF else (32, 32)
        for have, triangles in joint_sets(corners):
            rows = bytearray()
            for a, b, c in triangles:
                for joint, v in (a, c, b):                                  # fronts are clockwise on the GameCube
                    x, y, z, _, s, t = struct.unpack_from(">3hH2h", d, vertices + 16 * v)
                    slot = 3 * have.index(joint)
                    rows += struct.pack(">3B3H", slot, slot + 30, slot,
                                        number(0, tuple(max(-32768, min(32767, round(p * 256 / SMALLER))) for p in (x, y, z))),
                                        number(1, normals[v][1] if v in normals else (0, 127, 0)),
                                        number(2, tuple(max(-32768, min(32767, round(p * 32 / q))) for p, q in ((s, w), (t, h)))))
            data = struct.pack(">BH", TRIANGLES | FORM, 3 * len(triangles)) + rows
            data += bytes(-len(data) % 32)
            records += struct.pack(">IH6h3HB3x", add(data), len(data), *box, index, start, position, 7)
            put((4, 4), (len(have), 4), *((j, 8) for j in have), (2, 4), (len(records) // 0x1C - 1, 8))
    put((5, 4))
    for pointer, count, table, form in ((0x28, 0xE4, tables[0], ">3h"), (0x2C, 0xE6, tables[1], ">3b"), (0x34, 0xEA, tables[2], ">2h")):
        struct.pack_into(">I", out, pointer, add(b"".join(struct.pack(form, *v) for v in table)))
        struct.pack_into(">H", out, count, len(table))
    data = stream.bytes()
    for pointer, value in ((0x20, add(struct.pack(f">{len(numbers)}I", *numbers))), (0x38, add(shaders)), (0xD0, add(records)),
                           (0xD4, add(data + bytes(8)))):
        struct.pack_into(">I", out, pointer, value)
    struct.pack_into(">H", out, 0xD8, len(data))
    out[0xF2], out[0xF8], out[0xF5] = len(numbers), len(shapes), len(records) // 0x1C
    struct.pack_into(">I", out, 0xDC, 0)                                    # shapes of the face: only for the disc's own mesh
    out[0xF6] = out[0xF9] = 0                                               # nor a second set of lists
    out.extend(bytes(-len(out) % 32))
    struct.pack_into(">I", out, 0x0C, len(out))
    return bytes(out)
