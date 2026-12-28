"""Small tables: warps, world map, game bits, map folders, level names, map blocks."""
import math
import struct

BLOCK = 640     # edge of a map block in world units
NO_BLOCK = 0xFF


class Dol:
    """Just enough of a GameCube executable to read data by address."""

    def __init__(self, data):
        h = struct.unpack_from(">64I", data)
        self.data = data
        self.sections = [(h[18 + i], h[36 + i], h[i]) for i in range(18) if h[36 + i]]

    def at(self, address):
        for start, size, offset in self.sections:
            if start <= address < start + size:
                return offset + address - start
        raise ValueError(f"{address:08X} is in no section")

    def words(self, address, count, fmt="I"):
        return list(struct.unpack_from(f">{count}{fmt}", self.data, self.at(address)))

    def string(self, address):
        start = self.at(address)
        return self.data[start:self.data.index(b"\0", start)].decode("latin-1")


# Addresses in sys/main.dol of this build
FOLDER_NAMES, FOLDER_COUNT = 0x802BBDF0, 73
MAP_TO_FOLDER, MAPPED_MAPS = 0x802BBF14, 75
FOLDER_PARENT = 0x802BC040
DEFAULT_FOLDER = 5
TEXT_SETS, TEXT_SET_COUNT = 0x802B8A70, 64


def read_folders(dol):
    """[(folder name, parent folder number or -1)] and the folder number of every map below 75."""
    names = [dol.string(a) for a in dol.words(FOLDER_NAMES, FOLDER_COUNT)]
    return list(zip(names, dol.words(FOLDER_PARENT, FOLDER_COUNT, "h"))), dol.words(MAP_TO_FOLDER, MAPPED_MAPS)


def block_file(index):
    """Number in the name of the mod<N> files for a TRKBLK entry: 5 is left out."""
    return index + 1 if index > 4 else index


def read_grid(disc, number, width, depth):
    """Block table of a map: (file index, block in the file, low 17 bits) for each cell, or None for an empty one."""
    start = struct.unpack(">I", disc.read("MAPS.tab", (number * 7 + 1) * 4, 4))[0]
    cells = struct.unpack(f">{width * depth}I", disc.read("MAPS.bin", start, 4 * width * depth))
    return [None if c >> 23 == NO_BLOCK else (c >> 23, c >> 17 & 0x3F, c & 0x1FFFF) for c in cells]


def read_world(data):
    """globalma.bin: where each map lies in the world, in blocks. Ends with map -1."""
    out = []
    for x, z, layer, number, near1, near2 in struct.iter_unpack(">6h", data[:len(data) // 12 * 12]):
        if number < 0:
            break
        out.append({"map": number, "x": x, "z": z, "layer": layer, "near": [n for n in (near1, near2) if n >= 0]})
    return out


def read_warps(data):
    return [{"warp": i, "pos": [round(v, 1) for v in (x, y, z)], "layer": layer}
            for i, (x, y, z, layer) in enumerate(struct.iter_unpack(">3fi", data)) if x or y or z]


def maps_at(x, z, layer, world, maps, grids):
    """Numbers of the maps that have a block at a world position on a layer."""
    found = []
    for w in world:
        m = maps[w["map"]]
        cx = math.floor(x / BLOCK) - w["x"] + m["origin_x"]
        cz = math.floor(z / BLOCK) - w["z"] + m["origin_z"]
        if w["layer"] == layer and 0 <= cx < m["width"] and 0 <= cz < m["depth"] and grids[w["map"]][cz * m["width"] + cx]:
            found.append(w["map"])
    return found


def read_bits(data):
    """BITTABLE.bin: game progress variables of 1 to 32 bits in one of four areas of the save data."""
    return [{"bit": i, "area": f >> 6, "start": start, "size": (f & 31) + 1, "flag": f >> 5 & 1, "extra": extra}
            for i, (start, f, extra) in enumerate(struct.iter_unpack(">H2B", data))]


def read_level_names(tab, data):
    """LEVELNAMES: English, French, German and Japanese name of each of the old levels."""
    offsets = [o for o, in struct.iter_unpack(">I", tab)]
    return [[s.decode("latin-1") for s in data[a:b].split(b"\0")[:-1]] for a, b in zip(offsets, offsets[1:]) if b != 0xFFFFFFFF]
