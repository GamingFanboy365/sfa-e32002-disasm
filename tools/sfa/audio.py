"""Stream, music and sound effect lists, MusyX projects and the song archive."""
import re
import struct

STREAM_RATE = 48000


def stream_seconds(size):
    """GameCube disc streaming ADPCM: 32 bytes hold 28 stereo samples at 48 kHz."""
    return size // 32 * 28 / STREAM_RATE


def read_streams(data):
    return [{"id": ident, "volume": vol, "unk3": b, "name": raw.split(b"\0")[0].decode("latin-1")}
            for ident, vol, b, raw in struct.iter_unpack(">HBB16s", data)]


def read_sfx(data):
    """32-byte records: up to six MusyX sounds, one of which is picked by weight."""
    out = []
    for r in struct.iter_unpack(">H4B2H6H6BH2B", data):
        sounds = [(s, w) for s, w in zip(r[7:13], r[13:19]) if s]
        out.append({"id": r[0], "volume": r[1], "unk3": list(r[2:5]), "distance": [r[5], r[6]],
                    "sounds": [s for s, _ in sounds], "weights": [w for _, w in sounds], "total": r[19], "tail": list(r[20:])})
    return out


def read_music(data):
    """16-byte records: number, song number in midi.wad, then settings that are not decoded."""
    return [{"id": r[0], "song": r[1], "unk4": r[2]} for r in struct.iter_unpack(">3H10s", data)]


def read_wad(data):
    """midi.wad: a zero-terminated list of song sizes, then the songs, each on a 32-byte boundary. Returns (offset, size)."""
    sizes = []
    for (n,) in struct.iter_unpack(">I", data[:len(data) & ~3]):
        if not n:
            break
        sizes.append(n)
    songs, p = [], 4 * (len(sizes) + 1)
    for n in sizes:
        p = (p + 31) & ~31
        songs.append((p, n))
        p += n
    if p > len(data):
        raise ValueError("the songs run past the end of the archive")
    return songs


def read_project(data):
    """Groups of a MusyX .pro file. A sound effect group lists number, macro, priority, voices, velocity, pan, key."""
    groups, p = [], 0
    while p + 0x28 <= len(data):
        end, ident, kind = struct.unpack_from(">IHH", data, p)
        if end <= p or end > len(data):
            break
        g = {"id": ident, "kind": "sfx" if kind == 1 else "song", "sounds": []}
        if kind == 1:
            at = struct.unpack_from(">I", data, p + 0x1C)[0]
            for k in range(struct.unpack_from(">H", data, at)[0]):
                n, macro, prio, voices, vel, pan, key = struct.unpack_from(">2H5B", data, at + 4 + 10 * k)
                g["sounds"].append({"id": n, "macro": macro, "priority": prio, "voices": voices, "velocity": vel,
                                    "pan": pan, "key": key})
        groups.append(g)
        p = end
    return groups


def read_defines(text):
    """GRP/SNG/SFX names from a MusyX C header."""
    out = {"GRP": {}, "SNG": {}, "SFX": {}}
    for kind, name, value in re.findall(r"^#define\s+(GRP|SNG|SFX)(\S+)\s+(\d+)", text, re.M):
        out[kind][int(value)] = name
    return out
