"""The marker over a locked target. In 2002 it is a heart that shows how much life the target has left. In the recordings of 2001 it is a
white glassy point that turns. The folders `insidegal` and `linklevel` still have it: a pyramid upside down with a coloured core,
as models 1117 to 1123 in seven colours. This module writes these models in the form of the 2002 program."""
import struct
import zlib

import land
from sfa import models as M

FOLDERS, SOURCE = ("gamefront", "worldmap"), "insidegal"  # the marker is read in the menu, from the folder that is loaded there
OLD = {1117: 1117, 1120: 1118, 1121: 1119}      # model of 2002: old model in the same place of the object's list
TRIANGLES, FORM, BLEND = 0x90, 6, 0x40000000
CALLS = 0x800FF210, 0x800FF260                  # camcontrolCreateMarker: from here to there it sets the heart's way of drawing


def u32(data, at):
    return struct.unpack_from(">I", data, at)[0]


def convert(like, old, numbers):
    """like: unpacked heart; old: loaded pyramid; numbers: new TEX1 numbers of its pictures"""
    out = bytearray(like)

    def add(data):
        out.extend(bytes(-len(out) % 32))
        out.extend(data)
        return len(out) - len(data)

    template, record = u32(like, 0x38), u32(like, 0xD0)
    shaders, lists, stream = bytearray(), bytearray(), land.BitWriter()
    low, high = ([f(p[k] for p in old.positions) for k in range(3)] for f in (min, max))
    groups = sorted(old.groups.items())
    for index, ((_, number), corners) in enumerate(groups):
        shader = bytearray(like[template:template + 0x44])
        struct.pack_into(">I", shader, 4, 0xFFFFFFFF)
        struct.pack_into(">I", shader, 0x10, 0xFFFFFFFF)
        struct.pack_into(">iBB", shader, 0x24, old.shaders[number].layers[0][0], 0x80, 0)
        struct.pack_into(">I", shader, 0x3C, 8 | (BLEND if index else 0))   # the core first, then the glass around it
        shader[0x40] = 6                                                    # colours and coordinates: not lit by the level
        shaders += shader
        data = struct.pack(">BH", TRIANGLES | FORM, len(corners))
        for a, b, c in zip(*[iter(corners)] * 3):
            for v in (a, c, b):                                             # fronts are clockwise on the GameCube
                data += bytes((0, v[2], v[4], v[5]))
        data += bytes(-len(data) % 32)
        lists += struct.pack(">IH6h", add(data), len(data), *low, *high) + like[record + 0x12:record + 0x1C]
        for value, size in ((1, 4), (index, 6), (3, 4), (0, 3), (4, 4), (1, 4), (0, 8), (2, 4), (index, 8)):
            stream.put(value, size)
        struct.pack_into(">B", lists, 0x1C * index + 0x13, index)
        struct.pack_into(">H", lists, 0x1C * index + 0x16, stream.at)
    stream.put(5, 4)
    for pointer, count, data, form in ((0x28, 0xE4, old.positions, ">3h"), (0x30, 0xE8, old.colors, ">H"),
                                       (0x34, 0xEA, old.coords, ">2h")):
        struct.pack_into(">I", out, pointer, add(b"".join(struct.pack(form, *v) for v in data)))
        struct.pack_into(">H", out, count, len(data))
    data = stream.bytes()
    for pointer, value in ((0x20, struct.pack(f">{len(numbers)}I", *numbers)), (0x38, shaders), (0xD0, lists),
                           (0xD4, data + bytes(8))):
        struct.pack_into(">I", out, pointer, add(value))
    struct.pack_into(">H", out, 0xD8, len(data))
    out[0x24] = 6                                                           # arrays of the whole model, as in the shaders
    struct.pack_into(">H", out, 0xE2, struct.unpack_from(">H", out, 0xE2)[0] | 2)   # its colours are the light
    out[0xF2], out[0xF8], out[0xF5], out[0xF6], out[0xF9] = len(numbers), len(groups), len(groups), 0, 0
    out.extend(bytes(-len(out) % 32))
    struct.pack_into(">I", out, 0x0C, len(out))
    return bytes(out)


def files(disc, before):
    """{path: contents} with the old marker. before: the files that other parts have already changed"""
    out = {}
    for folder in FOLDERS:
        out.update(level(disc, folder, {**before, **out}))
    return out


def level(disc, folder, before):
    """the same for one folder"""
    disc = land.Changed(disc, before)
    bank, source = land.Bank(disc, folder), land.Bank(disc, SOURCE)
    free = bank.free_numbers(land.current_banks(disc), before)
    tab, data = bytearray(disc.read(folder + "/MODELS.tab")), disc.read(folder + "/MODELS.bin")
    old_tab, old_data = disc.read(SOURCE + "/MODELS.tab"), disc.read(SOURCE + "/MODELS.bin")
    heart = u32(tab, 4 * 1117) & 0xFFFFFF
    like = M.unpack(M.packed_model(data, heart))[0]
    for number, before in OLD.items():
        old = M.load(M.unpack(M.packed_model(old_data, u32(old_tab, 4 * before) & 0xFFFFFF))[0])
        for t in old.textures:
            if (SOURCE, t) not in bank.added:
                bank.add((SOURCE, t), source.frames(t), next(free))
        new = convert(like, old, [bank.added[SOURCE, t] for t in old.textures])
        packed = zlib.compress(new, 9)
        data += bytes(-len(data) % 32)
        struct.pack_into(">I", tab, 4 * number, 0x10000000 | len(data))
        data += struct.pack(">4I", 0xFACEFEED, len(new), u32(data, heart + 8), len(packed) + 0x10) + data[heart + 0x10:heart + 0x24]
        data += struct.pack(">4s3I", b"ZLB\0", 1, len(new), len(packed)) + packed
    return {folder + "/MODELS.tab": bytes(tab), folder + "/MODELS.bin": data + bytes(-len(data) % 32), **bank.files()}
