"""OBJECTS.bin/.tab (object definitions), OBJINDEX.bin (placement type -> definition), MAPS.bin (placements)."""
import struct

from .blocks import unpack


def words(data, fmt="I"):
    return list(struct.unpack(f">{len(data) // struct.calcsize(fmt)}{fmt}", data))


def text(raw):
    return raw.split(b"\0")[0].decode("latin-1")


def read_defs(disc):
    data = disc.read("OBJECTS.bin")
    tab = words(disc.read("OBJECTS.tab"))
    tab = tab[:tab.index(0xFFFFFFFF)] if 0xFFFFFFFF in tab else tab
    defs = []
    for i, (start, end) in enumerate(zip(tab, tab[1:])):
        d = data[start:end]
        model_at, texture_at = struct.unpack_from(">2I", d, 8)
        models = [struct.unpack_from(">I", d, model_at + 4 * k)[0] for k in range(d[0x55])
                  if model_at + 4 * k + 4 <= len(d)] if model_at else []
        defs.append({
            "defno": i, "name": text(d[0x58:0x68]), "dll": struct.unpack_from(">h", d, 0x50)[0],
            "class": struct.unpack_from(">h", d, 0x52)[0], "scale": round(struct.unpack_from(">f", d, 4)[0], 5),
            "models": models, "offset": start, "size": end - start,
        })
    return defs


def read_index(disc):
    """Type number in a placement -> definition number, or -1."""
    return words(disc.read("OBJINDEX.bin"), "h")


def read_maps(disc):
    info = disc.read("MAPINFO.bin")
    tab = words(disc.read("MAPS.tab"))
    data = disc.read("MAPS.bin")
    maps = []
    for i in range(len(info) // 32):
        entry = info[i * 32:i * 32 + 32]
        part = tab[i * 7:i * 7 + 8]
        header = data[part[0]:part[1]]
        m = {"map": i, "name": text(entry[:28]), "type": entry[28], "unk1D": entry[29],
             "object": struct.unpack_from(">H", entry, 30)[0],
             "width": 0, "depth": 0, "origin_x": 0, "origin_z": 0}
        if header:
            m["width"], m["depth"], m["origin_x"], m["origin_z"] = struct.unpack_from(">4h", header)
        m["placements"] = read_placements(unpack(data, part[6])[0] or b"")
        maps.append(m)
    return maps


def read_placements(data):
    """Splits a decompressed placement list. Byte 2 of an entry is its length in words."""
    out, p = [], 0
    while p + 0x18 <= len(data) and data[p + 2]:
        size = data[p + 2] * 4
        if p + size > len(data):
            raise ValueError(f"placement at {p:#x} runs past the end")
        kind = struct.unpack_from(">h", data, p)[0]
        x, y, z = struct.unpack_from(">3f", data, p + 8)
        out.append({"type": kind, "flags": data[p + 3:p + 8].hex(), "pos": [round(v, 2) for v in (x, y, z)],
                    "uid": struct.unpack_from(">I", data, p + 0x14)[0], "params": data[p + 0x18:p + size].hex()})
        p += size
    if p != len(data):
        raise ValueError(f"placement list ends at {p:#x} of {len(data):#x}")
    return out
