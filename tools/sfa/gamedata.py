"""The small tables of the disc: cutscenes, effects, collision grids, old versions, Nintendo 64 modules, Diddy Kong Racing leftovers.

Everything goes to data/. A field called raw, or named after its offset (u16_10), is not understood; nothing is left out. The layouts and
how sure they are: docs/formats.md.
"""
import collections
import datetime
import hashlib
import json
import re
import struct
import zlib

from .blocks import unpack
from .gltf import FLOAT, U8, Gltf
from .job import CONVERTED, EMPTY, UNPACKED, Job, Result, save
from .objects import read_defs, read_index, text, words
from .tables import read_level_names, read_world
from .textures import png

KIND = "data"
END = 0xFFFFFFFF


# ---------------------------------------------------------------- helpers

def f32(v):
    """A 32-bit float with as few digits as identify it; JSON has no infinity or NaN."""
    if v != v or v in (float("inf"), float("-inf")):
        return str(v)
    for digits in (6, 7, 8):
        short = float(f"%.{digits}g" % v)
        if struct.pack(">f", short) == struct.pack(">f", v):
            return short
    return v


def lines(rows, head=None):
    """JSON with one record per line, so that long tables stay readable. `head` turns it into an object with these fields first."""
    dump = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731
    if isinstance(rows, dict):
        body = "{\n" + ",\n".join(f" {dump(str(k))}: {dump(v)}" for k, v in rows.items()) + "\n}"
    else:
        body = "[\n" + ",\n".join(" " + dump(r) for r in rows) + "\n]"
    if head is None:
        return body + "\n"
    return "{\n" + "".join(f"{dump(k)}: {dump(v)},\n" for k, v in head.items()) + f'"entries": {body}\n}}\n'


def target(path, ending=".json"):
    """data/<folder>/<name>.json for a disc file. A name that is there with two endings (.bin, .tab, .bin2) keeps the ending."""
    base = re.sub(r"\.(bin|tab|ind)$", "", path, flags=re.I)
    return f"{KIND}/{base}{ending}"


def list_of(data, fmt="I", stop=None):
    """The numbers of a file. `stop` ends the list."""
    values = words(data[:len(data) // struct.calcsize(fmt) * struct.calcsize(fmt)], fmt)
    return values[:values.index(stop)] if stop in values else values


def cut(tab, data):
    """The pieces of a file whose .tab holds byte offsets up to FFFFFFFF. The last offset is the end, or the file goes on to its end."""
    out = list(zip(tab, tab[1:]))
    if tab and tab[-1] < len(data) and any(data[tab[-1]:]):
        out.append((tab[-1], len(data)))
    for i, (a, b) in enumerate(out):
        if not 0 <= a <= b <= len(data):
            raise ValueError(f"entry {i} of the table is {a:#x} to {b:#x}, the file has {len(data):#x} bytes")
    return [data[a:b] for a, b in out]


def rare_block(data):
    """Rare's Nintendo 64 container: little-endian size, 9 and raw deflate, or 8 and the data as it is."""
    size, method = struct.unpack_from("<IB", data)
    if method == 9:
        out = zlib.decompressobj(-15).decompress(data[5:])
    elif method == 8:
        out = data[5:5 + size]
    else:
        raise ValueError(f"unknown method {method}")
    if len(out) != size:
        raise ValueError(f"{len(out)} bytes instead of {size}")
    return out


def fields(layout, data, at=0):
    """Reads (name, format) pairs one after the other. A format for several values gives a list."""
    out, p = {}, at
    for name, fmt in layout:
        v = struct.unpack_from(">" + fmt, data, p)
        p += struct.calcsize(">" + fmt)
        v = [f32(x) for x in v] if fmt[-1] == "f" else [x.hex() if isinstance(x, bytes) else x for x in v]
        out[name] = v[0] if len(v) == 1 else v
    return out


def type_names(disc):
    """Object type number -> name of its definition."""
    defs, index = read_defs(disc), read_index(disc)
    return {t: defs[n]["name"] for t, n in enumerate(index) if 0 <= n < len(defs)}


# ---------------------------------------------------------------- cutscenes: OBJSEQ, ANIMCURV

SELF, CAMERA = 0xFFFF, 0xFFFE
SEQ_FLAGS = {0x4000: "use_existing_object", 0x8000: "placement_bytes_0"}
CHANNELS = {0: "head_roll", 1: "head_yaw", 2: "head_pitch", 3: "opacity", 4: "time_of_day", 5: "scale", 6: "rotation_z", 7: "rotation_y",
            8: "rotation_x", 9: "animation_speed", 10: "blend_frames", 11: "z", 12: "y", 13: "x", 14: "field_of_view", 15: "eye_x",
            16: "eye_y", 17: "joint_2", 18: "sound_volume"}
MODES = {0: "smooth", 1: "linear", 2: "step"}
EVENTS = {0: "set_time", 1: "toggle_speed_from_movement", 2: "animation", 3: "take_over_object", 4: "morph_shape", 6: "sound",
          7: "toggle_7", 9: "mark", 0xB: "conditions", 0xD: "action", 0xF: "sound_for", 0x7F: "end_mark", 0xFF: "length"}
ACTIONS = {0: "music", 2: "effect", 6: "warp", 7: "nothing", 8: "both_eye_textures", 0xE: "eye_texture_1", 0xF: "eye_texture_2"}
COMMANDS = {0: "none", 1: "jump_if", 2: "set", 3: "add_to_counter", 4: "hold", 5: "stop_block_if", 6: "command", 7: "send_message",
            8: "jump_to_label_when", 9: "label", 10: "jump_to_label_if"}


def read_sequences(tab, data, names):
    """OBJSEQ: the actors of every object sequence."""
    starts = list_of(tab, "H")
    total = len(data) // 8
    out = []
    for i, a in enumerate(starts):
        b = starts[i + 1] if i + 1 < len(starts) else a
        if a >= total or b < a:         # zeros after the last entry
            break
        actors = []
        for k in range(a, min(b, total)):
            unknown, flags, kind = struct.unpack_from(">I2H", data, 8 * k)
            who = {SELF: "(the object that starts it)", CAMERA: "(camera)"}.get(kind, names.get(kind, "?"))
            actor = {"type": kind, "name": who, "flags": f"{flags:04x}"}
            actor.update({n: True for bit, n in SEQ_FLAGS.items() if flags & bit and kind != SELF})
            if flags >> 8 & 15:
                actor["placement_24"] = flags >> 8 & 15
            if unknown:
                actor["u32_00"] = unknown
            actors.append(actor)
        out.append({"sequence": i, "actors": actors})
    while out and not out[-1]["actors"]:
        out.pop()
    return out


def curve_owners(sequences, first):
    """Curve number -> (sequence, actor number, name). `first` is OBJSEQ2C: the curve of the first actor of each sequence."""
    owners = {}
    for s, curve in zip(sequences, first):
        for k, actor in enumerate(s["actors"]):
            owners.setdefault(curve + k, (s["sequence"], k, actor["name"]))
    return owners


def read_event(data, at, left):
    """One event of a curve and the number of 4-byte words it takes."""
    kind, delay, param = struct.unpack_from(">2Bh", data, at)
    out = {"event": EVENTS.get(kind, f"event_{kind}"), "delay": delay}
    if kind == 2:
        out.update(animation=param & 0xFFF, blend=param >> 12 & 15)
    elif kind == 4:
        out.update(frames=param >> 8 & 0xFF, shape=param & 0xFF)
    elif kind == 6:
        out.update(sound=param & 0xFFF, voice=param >> 12 & 15)
    elif kind == 0xD:
        code = param >> 12 & 15
        out.update(action=ACTIONS.get(code, f"action_{code}"), number=(param & 0xFFF) + (code == 0))
    elif kind == 0xF and left > 1:
        out.update(sound=param & 0xFFF, voice=param >> 12 & 15, frames=struct.unpack_from(">4xI", data, at)[0] & 0xFFFF,
                   second=data[at + 4:at + 8].hex())
        return out, 2
    elif kind == 0xB:
        n = max(0, min(param, left - 1))
        out["words"] = []
        for w in struct.unpack_from(f">{n}I", data, at + 4):
            op = w & 63
            out["words"].append({"do": COMMANDS.get(op, f"op_{op}"), "arg": w >> 6 & 0x3FF, "value": w >> 16})
        if n != param:
            out["count"] = param
        return out, n + 1
    else:
        out["param"] = param
    return out, 1


def read_curve(data, count):
    """The events and keys of one actor: `count` 4-byte events, then 8-byte keys."""
    out = {"events": [], "channels": {}}
    i = 0
    while i < count and 4 * i + 4 <= len(data):
        event, size = read_event(data, 4 * i, count - i)
        out["events"].append(event)
        i += size
    for p in range(4 * count, len(data) - 7, 8):
        value, mode, channel, frame = struct.unpack_from(">f2Bh", data, p)
        key = [frame, f32(value), MODES.get(mode & 3, "mode_3"), mode >> 2]
        if channel >> 5:
            key.append(channel >> 5)
        channel &= 31
        out["channels"].setdefault(CHANNELS.get(channel, f"channel_{channel}"), []).append(key)
    rest = (len(data) - 4 * count) % 8 if len(data) > 4 * count else 0
    if rest:
        out["raw"] = data[-rest:].hex()
    return out


def read_curves(tab, data):
    """({curve number: curve}, [problems]) of ANIMCURV in the format of the game (SEQA/SEQB) or the older one (ANIMCURVES)."""
    t = list_of(tab)
    out, bad = {}, []
    old = not any(data[(v & 0x7FFFFFFF):][:3] == b"SEQ" for v in t if v >> 31 and v != END)
    if old:
        for i in range(0, len(t) - 1, 2):
            size, count, at = t[i] >> 16, t[i] & 0xFFFF, t[i + 1]
            if t[i] == END:
                break
            if not size:
                continue
            if at + size > len(data) or 4 * count > size:
                bad.append(f"curve {i // 2} runs past its end")
                continue
            out[i // 2] = read_curve(data[at:at + size], count)
        return out, bad
    t = t[:t.index(END)] if END in t else t
    for i, v in enumerate(t):
        at = v & 0x7FFFFFFF
        if not v >> 31:             # the curve is not in the file of this folder
            continue
        magic, size, count = struct.unpack_from(">4s2H", data, at)
        if magic not in (b"SEQA", b"SEQB"):
            bad.append(f"curve {i} has no SEQA or SEQB header")
            continue
        room = (t[i + 1] & 0x7FFFFFFF if i + 1 < len(t) else len(data)) - at - 8
        curve = {"kind": magic.decode()}
        if size > room:
            curve["size_field"] = size
            bad.append(f"curve {i} says {size} bytes but has {room}")
            size = room
        curve.update(read_curve(data[at + 8:at + 8 + size], count))
        out[i] = curve
    return out, bad


def convert_sequences(disc, out, folder, same):
    base = folder + "/" if folder else ""
    rows = read_sequences(disc.read(base + "OBJSEQ.tab"), disc.read(base + "OBJSEQ.bin"), type_names(disc))
    old = "" if len(disc.read(base + "OBJSEQ.bin")) == disc.files["OBJSEQ.bin"][1] else "old version; the names come from the newer object index"
    name = save(out, target(base + "OBJSEQ.bin"), lines(rows))
    note = [f"{len(rows)} sequences, {sum(len(r['actors']) for r in rows)} actors", old, "same file in: " + ", ".join(same) if same else ""]
    return Result(CONVERTED, [name], "; ".join(n for n in note if n))


def convert_curves(disc, out, path, links, folder):
    base = folder + "/" if folder else ""
    curves, bad = read_curves(disc.read(path + ".tab"), disc.read(path + ".bin"))
    rows = read_sequences(disc.read(base + "OBJSEQ.tab"), disc.read(base + "OBJSEQ.bin"), type_names(disc))
    owners = curve_owners(rows, list_of(disc.read(links), "H"))
    entries = []
    for n, curve in curves.items():
        head = {"curve": n}
        if n in owners:
            head.update(zip(("sequence", "actor", "name"), owners[n]))
        entries.append({**head, **curve})
    name = save(out, target(path + ".bin"), lines(entries, {"key": ["frame", "value", "mode", "tension", "(flags)"]}))
    return Result(CONVERTED, [name], "; ".join([f"{len(curves)} curves"] + bad[:4] + ([f"and {len(bad) - 4} more"] if len(bad) > 4 else [])))


def convert_curve_links(disc, out, path, same):
    first = list_of(disc.read(path), "H")
    name = save(out, target(path), lines({"first_curve_of_sequence": first}))
    return Result(CONVERTED, [name], "same file in: " + ", ".join(same) if same else "")


# ---------------------------------------------------------------- tables of equal records

LIGHT = [("u16_00", "H"), ("u16_02", "H"), ("s16_04", "5h"), ("number", "H"), ("u16_10", "H"), ("raw", "22s")]
CAMERA_ACTION = [("mode", "b"), ("raw", "15s")]
EFFECT_KINDS = {0: "clouds", 2: "clouds", 4: "clouds", 3: "sky_3", 5: "sky_5", 6: "objects"}
LEVEL = [("f32_00", "f"), ("map", "h"), ("raw", "58s")]


def read_music_actions(data):
    out = []
    for i in range(len(data) // 32):
        r = data[32 * i:32 * i + 32]
        if any(r):
            number, volume, tempo, u16_14 = struct.unpack_from(">H2BH", r, 16)
            out.append({"action": i, "raw_00": r[:16].hex(), "music": number, "volume": volume, "tempo": tempo, "u16_14": u16_14, "raw_16": r[22:].hex()})
    return out


def read_effects(data):
    out = []
    for i in range(len(data) // 0x60):
        r = data[0x60 * i:0x60 * i + 0x60]
        floats = [f32(v) for v in struct.unpack_from(">3f", r)]
        head = struct.unpack_from(">5H", r, 0x24)
        out.append({"effect": i, "type": r[0x5C], "kind": EFFECT_KINDS.get(r[0x5C], "?"), "floats_00": floats,
                    "red": list(r[0x0C:0x14]), "green": list(r[0x14:0x1C]), "blue": list(r[0x1C:0x24]),
                    **dict(zip(("number", "slot", "u16_28", "time_1", "time_2"), head)),
                    "u16_2E": list(struct.unpack_from(">8H", r, 0x2E)), "u16_3E": list(struct.unpack_from(">8H", r, 0x3E)),
                    "u16_4E": list(struct.unpack_from(">5H", r, 0x4E)), "u8_58": list(r[0x58:0x60])})
    return out


def read_records(data, layout, key):
    size = struct.calcsize(">" + "".join(f for _, f in layout))
    return [{key: i, **fields(layout, data, size * i)} for i in range(len(data) // size)]


def read_fonts(data):
    """FONTS.bin: pictures and glyphs of the fonts, as in Diddy Kong Racing but with 64 pictures and 256 characters."""
    count, out = struct.unpack_from(">I", data)[0], []
    for p in range(4, 4 + 0x8C0 * count, 0x8C0):
        f = data[p:p + 0x8C0]
        if len(f) < 0x8C0:
            raise ValueError("a font is cut off")
        glyphs = {}
        for c in range(256):
            g = f[0xC0 + 8 * c:0xC8 + 8 * c]
            if any(g):
                glyphs[f"{c:02x}"] = dict(zip(("picture", "advance", "x", "y", "u", "v", "width", "height"), g))
        out.append({"name": text(f[:0x20]), **dict(zip(("fixed_width", "line_height", "space_width", "tab_width"), struct.unpack_from(">4h", f, 0x20))),
                    "raw_28": f[0x28:0x40].hex(), "pictures": [t for t in struct.unpack_from(">64H", f, 0x40) if t != 0xFFFF], "glyphs": glyphs})
    return out


INCLUDE_KINDS = {"OBJ_": "objects", "CNT_": "controls", "DLL_": "modules", "BIT_": "bits", "TXT_": "texts", "FSA_": "state machines",
                 "LEV_": "levels", "TAB_": "tables"}


def read_include(tab, data):
    """INCLUDE: names and numbers in alphabetical order, one list per kind."""
    starts = [v for v in list_of(tab, "H") if v != 0xFFFF]
    return [{"list": i, "entries": [{"number": struct.unpack_from(">i", part, p)[0], "name": text(part[p + 4:p + 32])}
                                    for p in range(0, len(part) - 31, 32)]}
            for i, part in enumerate(cut(starts + [len(data)] if starts[-1] != len(data) else starts, data))]


def include_names(disc, start):
    return {e["number"]: e["name"] for part in read_include(disc.read("INCLUDE.tab"), disc.read("INCLUDE.bin")) for e in part["entries"]
            if e["name"].startswith(start)}


def read_state_machine(d):
    """OBJFSAS entry: counts, start of each state and of each second list in words, floats, two programs."""
    size, states, floats, second = struct.unpack_from(">4H", d)
    starts = struct.unpack_from(f">{states}H", d, 8)
    lists = struct.unpack_from(f">{second}H", d, 8 + 2 * states)
    p = (8 + 2 * (states + second) + 3) & ~3
    code = p + 4 * floats
    if code + 4 * size > len(d):
        raise ValueError("the program is longer than the entry")
    dump = lambda a, b: [f"{v:08x}" for v in struct.unpack_from(f">{(b - a) // 4}I", d, a)]  # noqa: E731
    return {"states": list(starts), "lists": list(lists), "floats": [f32(v) for v in struct.unpack_from(f">{floats}f", d, p)],
            "program": dump(code, code + 4 * size), "list_program": dump(code + 4 * size, len(d))}


def read_camera_paths(tab, data):
    out = []
    for i, d in enumerate(cut(tab, data)):
        n = d[0]
        if len(d) < 4 + 24 * n:
            raise ValueError(f"path {i} is cut off")
        columns = [[f32(v) for v in struct.unpack_from(f">{n}f", d, 4 + 4 * n * k)] for k in range(6)]
        out.append({"path": i, "raw_01": d[1:4].hex(), "values": [list(row) for row in zip(*columns)], "raw": d[4 + 24 * n:].hex()})
    return out


LANGUAGES = ("English", "French", "German", "Spanish", "Italian", "Japanese")


def decode_text(raw, language):
    """Japanese is Shift-JIS with an extra byte 81 before every byte from A0 on."""
    if language != "Japanese":
        return raw.decode("latin-1")
    return re.sub(rb"\x81([\xA0-\xFF])", rb"\1", raw).decode("cp932", "backslashreplace")


def read_n64_text(tab, data):
    """GAMETEXT.tab/.bin. Per language: base, then count, size and start (in 2 bytes) of each text. A text: one u16 per string, the strings."""
    languages, texts = struct.unpack_from(">2H", tab)
    step = 4 + 5 * texts
    if 4 + languages * step > len(tab):
        raise ValueError("the table is too short")
    out = []
    for n in range(languages):
        p = 4 + n * step
        base = struct.unpack_from(">I", tab, p)[0]
        counts = tab[p + 4:p + 4 + texts]
        sizes = struct.unpack_from(f">{texts}H", tab, p + 4 + texts)
        starts = struct.unpack_from(f">{texts}H", tab, p + 4 + 3 * texts)
        language, rows = LANGUAGES[n] if n < len(LANGUAGES) else f"language_{n}", []
        for i in range(texts):
            if not counts[i]:
                continue
            d = data[base + 2 * starts[i]:base + 2 * starts[i] + sizes[i]]
            codes = struct.unpack_from(f">{counts[i]}H", d)
            strings = d[2 * counts[i]:].split(b"\0")
            if len(strings) < counts[i]:
                raise ValueError(f"text {i} of language {n} is cut off")
            rows.append({"text": i, "strings": [decode_text(s, language) for s in strings[:counts[i]]], "codes": list(codes)})
        out.append({"language": language, "texts": rows})
    return out


def music(disc, out, path):
    return Result(CONVERTED, [save(out, target(path), lines(read_music_actions(disc.read(path))))], "meaning of the fields Probable, not read by the game")


def effects(disc, out, path):
    return Result(CONVERTED, [save(out, target(path), lines(read_effects(disc.read(path))))])


def records(disc, out, path, key, layout, note):
    data = disc.read(path)
    rows = read_records(data, layout, key)
    return Result(CONVERTED, [save(out, target(path), lines(rows))], note)


def fonts(disc, out):
    return Result(CONVERTED, [save(out, target("FONTS.bin"), lines(read_fonts(disc.read("FONTS.bin"))))])


def include(disc, out):
    rows = read_include(disc.read("INCLUDE.tab"), disc.read("INCLUDE.bin"))
    for r in rows:
        r["kind"] = INCLUDE_KINDS.get(r["entries"][0]["name"][:4], "?") if r["entries"] else "?"
    return Result(CONVERTED, [save(out, target("INCLUDE.bin"), rows)])


def state_machines(disc, out):
    names = include_names(disc, "FSA_")
    rows = [{"entry": i, "name": names.get(i, "?"), **read_state_machine(d)}
            for i, d in enumerate(cut(list_of(disc.read("OBJFSAS.tab"), stop=END), disc.read("OBJFSAS.bin")))]
    return Result(CONVERTED, [save(out, target("OBJFSAS.bin"), lines(rows))], "the program words are not decoded")


def camera_paths(disc, out):
    rows = read_camera_paths(list_of(disc.read("CAMANIMS.tab"), stop=END), disc.read("CAMANIMS.bin"))
    return Result(CONVERTED, [save(out, target("CAMANIMS.bin"), lines(rows))], "six values per frame; which is which is not certain")


def n64_text(disc, out):
    rows = read_n64_text(disc.read("GAMETEXT.tab"), disc.read("GAMETEXT.bin"))
    names = [save(out, f"{KIND}/GAMETEXT/{r['language']}.json", lines(r["texts"])) for r in rows]
    return Result(CONVERTED, names, f"{sum(len(r['texts']) for r in rows)} texts")


def sky_colours(disc, out):
    """SKYANIM.bin: eleven rows of 256 colours."""
    data = disc.read("SKYANIM.bin")
    rows = len(data) // 768
    rgba = b"".join(data[p:p + 3] + b"\xFF" for p in range(0, 768 * rows, 3))
    return Result(CONVERTED, [save(out, target("SKYANIM.bin", ".png"), png(256, rows, rgba)),
                              save(out, target("SKYANIM.bin"), {"tab": list_of(disc.read("SKYANIM.tab"), "H"), "rows": rows, "colours_per_row": 256})])


def levels(disc, out):
    data, to_level = disc.read("LEVELS.bin"), list_of(disc.read("MAPTOLEV.tab"), "h")
    names = read_level_names(disc.read("LEVELNAMES.tab"), disc.read("LEVELNAMES.bin"))
    rows = []
    for i, d in enumerate(cut(list_of(disc.read("LEVELS.tab"), stop=END), data)):
        rows.append({"level": i, "names": names[i] if i < len(names) else [], **fields(LEVEL, d)})
    return Result(CONVERTED, [save(out, target("LEVELS.bin"), lines(rows)), save(out, target("MAPTOLEV.tab"), lines({"level_of_map": to_level})),
                              save(out, target("LEVELNAMES.bin"), lines([{"level": i, "names": n} for i, n in enumerate(names)]))])


def map_points(disc, out):
    first, data = list_of(disc.read("MAPSETUP.ind"), "H"), disc.read("MAPSETUP.tab")
    points = [[f32(v) for v in p] for p in struct.iter_unpack(">3f", data[:len(data) // 12 * 12])]
    used = max(i for i, v in enumerate(first) if v) + 1
    if max(first) > len(points):
        raise ValueError("the index points past the last point")
    rows = [{"map": i, "points": points[a:b]} for i, (a, b) in enumerate(zip(first[:used], first[1:used]))]
    rest = points[first[used - 1]:]
    return Result(CONVERTED, [save(out, target("MAPSETUP.tab"), lines(rows, {"after_the_last": rest if any(map(any, rest)) else []}))])


def world(disc, out):
    return Result(CONVERTED, [save(out, target("globalmap.bin"), lines(read_world(disc.read("globalmap.bin"))))], "old version of globalma.bin")


def number_tables(disc, out):
    """TABLES: lists of numbers, by the number of the table."""
    data = disc.read("TABLES.bin")
    rows = [{"table": i, "values": list(struct.unpack(f">{len(d) // 4}i", d)), "raw": d.hex(" ", 4)}
            for i, d in enumerate(cut([4 * v for v in list_of(disc.read("TABLES.tab"), stop=END)], data))]
    return Result(CONVERTED, [save(out, target("TABLES.bin"), lines(rows))])


def numbers(disc, out, path, fmt, stop, note, state=CONVERTED):
    """A file that is one list of numbers."""
    data = disc.read(path)
    size = struct.calcsize(fmt)
    values = list_of(data, fmt)
    if stop is not None and stop in values:
        values = values[:values.index(stop)]
    result = {"values": values}
    if len(data) % size:
        result["raw"] = data[-(len(data) % size):].hex()
    return Result(state, [save(out, target(path, ".tab.json" if path.endswith(".tab") else ".json"), lines(result))], note)


def hex_rows(disc, out, path, width, note):
    """Data that is not understood: rows of hex with their offset. Rows of zeros are left out, and the note says so."""
    data = disc.read(path)
    rows = {f"{p:05x}": data[p:p + width].hex(" ", 4) for p in range(0, len(data), width) if any(data[p:p + width])}
    return Result(UNPACKED, [save(out, target(path), lines(rows, {"size": len(data)}))], note)


def light_actions(disc, out):
    return records(disc, out, "LACTIONS.bin", "action", LIGHT, "settings for lights (Probable); only the number is certain")


def camera_actions(disc, out, path):
    return records(disc, out, path, "action", CAMERA_ACTION, "the game counts from 1; mode 1 selects another camera module")


# ---------------------------------------------------------------- data of object definitions: events, hits, weapon trails

def definition_lists(tab, data, at):
    """(definition, name, animation, offset, size) from the lists that start at the pointer `at` of every definition."""
    out = []
    for i, (a, b) in enumerate(zip(tab, tab[1:])):
        d = data[a:b]
        p = struct.unpack_from(">I", d, at)[0] if len(d) >= 0x68 else 0
        while p and p + 6 <= len(d):
            animation, offset, size = struct.unpack_from(">hHh", d, p)
            if animation == -1:
                break
            out.append((i, text(d[0x58:0x68]), animation, offset, size))
            p += 6
    return out


def read_animation_events(d):
    """u16 values: 7 bits event, 9 bits time in 1/512 of the animation. FFFF is padding."""
    return [{"event": v >> 9, "time": round((v & 511) / 512, 4)} for v in list_of(d, "H") if v != 0xFFFF]


def read_points(d):
    return [list(p) for p in struct.iter_unpack(">3h", d[:len(d) // 6 * 6])]


DEFINITION_DATA = {
    "OBJEVENT.bin": (0x20, "events", read_animation_events),
    "OBJHITS.bin": (0x24, "hit_spheres", lambda d: [f"{v:x}" for v in list_of(d)]),
    "WEAPONDA.bin": (0x28, "points", read_points),
}


def definition_data(disc, out, path):
    at, name, read = DEFINITION_DATA[path]
    data = disc.read(path)
    covered = bytearray(len(data))
    rows, bad = [], []
    for defno, who, animation, offset, size in definition_lists(list_of(disc.read("OBJECTS.tab"), stop=END), disc.read("OBJECTS.bin"), at):
        if size < 0 or offset + size > len(data):
            bad.append(f"definition {defno} animation {animation} is outside the file")
            continue
        covered[offset:offset + size] = b"\1" * size
        rows.append({"definition": defno, "name": who, "animation": animation, "offset": offset, name: read(data[offset:offset + size])})
    loose = unclaimed(data, covered)
    note = [f"{len(rows)} lists"] + bad + ([f"{len(loose)} pieces that no definition uses"] if loose else [])
    return Result(CONVERTED, [save(out, target(path), lines(rows, {"unclaimed": loose}))], "; ".join(note))


def unclaimed(data, covered):
    """Pieces outside every list that hold more than zeros and FF."""
    out, p = [], 0
    while p < len(data):
        if covered[p]:
            p += 1
            continue
        a = p
        while p < len(data) and not covered[p]:
            p += 1
        if any(v not in (0, 0xFF) for v in data[a:p]):
            out.append({"offset": a, "raw": data[a:p].hex()})
    return out


def old_definitions(data):
    """OBJECTS.bin2 has no .tab. A definition starts on 16 bytes: a scale at 4, the offset of the models (always A0) at 8, a name at 58."""
    starts = [p for p in range(0, len(data) - 0x9F, 16) if struct.unpack_from(">I", data, p + 8)[0] == 0xA0
              and re.match(rb"[A-Za-z][\w /.-]*\0", data[p + 0x58:p + 0x68] + b"\0")]
    return starts


def old_objects(disc, out):
    data = disc.read("OBJECTS.bin2")
    starts = old_definitions(data)
    rows = []
    for i, (a, b) in enumerate(zip(starts, starts[1:] + [len(data)])):
        d = data[a:b]
        models, textures = struct.unpack_from(">2I", d, 8)
        rows.append({"entry": i, "offset": a, "size": b - a, "name": text(d[0x58:0x68]), "dll": struct.unpack_from(">h", d, 0x50)[0],
                     "class": struct.unpack_from(">h", d, 0x52)[0], "scale": f32(struct.unpack_from(">f", d, 4)[0]),
                     "models": [f"{v:x}" for v in struct.unpack_from(f">{d[0x55]}I", d, models)] if models + 4 * d[0x55] <= len(d) else [],
                     "raw": d.hex()})
    note = f"older object definitions, {len(rows)} found, cut off at 48 KB; the .tab is missing"
    return Result(CONVERTED, [save(out, target("OBJECTS.bin2"), lines(rows))], note)


def old_events(disc, out):
    """OBJEVENTS.bin: older version of OBJEVENT.bin. Its lists are named by the old object definitions."""
    rows, data = [], disc.read("OBJEVENTS.bin")
    lists = definition_lists_old(disc, 0x20)
    if not lists:
        raise ValueError("no lists in OBJECTS.bin2")
    covered = bytearray(len(data))
    for name, animation, offset, size in lists:
        if offset + size <= len(data) and size > 0:
            covered[offset:offset + size] = b"\1" * size
            rows.append({"name": name, "animation": animation, "offset": offset, "events": read_animation_events(data[offset:offset + size])})
    loose = [{"offset": u["offset"], "events": read_animation_events(bytes.fromhex(u["raw"]))} for u in unclaimed(data, covered)]
    return Result(CONVERTED, [save(out, target("OBJEVENTS.bin"), lines(rows, {"unclaimed": loose}))],
                  f"{len(rows)} lists named by OBJECTS.bin2, which is cut off; {len(loose)} pieces without a name")


def definition_lists_old(disc, at):
    data = disc.read("OBJECTS.bin2")
    starts = old_definitions(data)
    return [row[1:] for row in definition_lists(starts + [len(data)], data, at)]


def old_weapons(disc, out):
    data = disc.read("WEAPONDATA.bin")
    covered, rows = bytearray(len(data)), []
    for name, animation, offset, size in definition_lists_old(disc, 0x28):
        if offset + size <= len(data) and size > 0:
            covered[offset:offset + size] = b"\1" * size
            rows.append({"name": name, "animation": animation, "offset": offset, "points": read_points(data[offset:offset + size])})
    loose = unclaimed(data, covered)
    return Result(CONVERTED, [save(out, target("WEAPONDATA.bin"), lines(rows, {"unclaimed": loose}))],
                  f"{len(rows)} lists named by OBJECTS.bin2, {len(loose)} pieces without a name")


# ---------------------------------------------------------------- VOXMAP

def read_voxels(d):
    """One grid: layers of 64 x 64 cells with 2 bits each. Per layer 16 x 16 bits say which 4 x 4 groups are stored."""
    low, high = struct.unpack_from(">i4xi", d, 4)
    groups, rows, masks = (struct.unpack_from(">I", d, at)[0] for at in (0x14, 0x1C, 0x24))
    if not 0 <= high - low <= 0x400 or masks + 32 * (high - low) > len(d):
        raise ValueError("not a grid")
    layers = {}
    for y in range(high - low):
        at = rows + 3 * y
        first = d[at] | (d[at + 1] & 15) << 8
        half = d[at + 1] >> 4 | d[at + 2] << 4
        cells = [[0] * 64 for _ in range(64)]
        some = False
        for n, base in ((0, first), (1, half)):
            seen = 0
            for k in range(128):
                if not d[masks + 32 * y + 16 * n + k // 8] >> (k & 7) & 1:
                    continue
                part = groups + 4 * (base + seen)
                seen += 1
                if part + 4 > len(d):
                    raise ValueError("a group is outside the grid")
                gz, gx = 8 * n + k // 16, k % 16
                for r in range(4):
                    for c in range(4):
                        v = d[part + r] >> 2 * c & 3
                        cells[4 * gz + r][4 * gx + c] = v
                        some = some or v
        if some:
            layers[y + low] = {z: "".join(".123"[v] for v in row) for z, row in enumerate(cells) if any(row)}
    return {"low": low, "high": high, "layers": layers}


def voxel_blocks(tab, data):
    """(number, unpacked grid or an error) of a VOXMAP file, new (ZLB, bit 31 = present) or old (Nintendo 64 container)."""
    t = list_of(tab, stop=END)
    if any(v >> 31 for v in t):
        for i, v in enumerate(t):
            if v >> 31:
                yield i, unpack(data, v & 0xFFFFFF)[0]
        return
    starts = [(i, a) for i, (a, b) in enumerate(zip(t, t[1:])) if b > a]
    if not starts:              # insidegal: the table is empty, the blocks follow each other on 16 bytes
        p = 0
        while p + 5 < len(data) and data[p + 4] in (8, 9):
            starts.append((len(starts), p))
            if data[p + 4] == 8:
                p = p + 5 + struct.unpack_from("<I", data, p)[0]
            else:
                inflate = zlib.decompressobj(-15)
                inflate.decompress(data[p + 5:])
                p = len(data) - len(inflate.unused_data)
            p = (p + 15) & ~15
    for i, a in starts:
        yield i, rare_block(data[a:])


def voxmap(disc, out, folder):
    path = folder + "/VOXMAP"
    rows, bad = [], []
    for i, d in voxel_blocks(disc.read(path + ".tab"), disc.read(path + ".bin")):
        try:
            if d is None:
                raise ValueError("cannot be unpacked")
            rows.append({"grid": i, **read_voxels(d)})
        except (ValueError, struct.error, IndexError) as e:
            bad.append(f"grid {i}: {e}")
            rows.append({"grid": i, "raw": (d or b"").hex()})
    note = [f"{len(rows)} grids"] + ([f"{len(bad)} not decoded, e.g. {bad[0]}"] if bad else [])
    return Result(CONVERTED, [save(out, target(path + ".bin"), lines(rows, {"cell": 10, "size": [64, 64]}))], "; ".join(note))


# ---------------------------------------------------------------- Nintendo 64 program modules

def split_modules(data):
    """[(offset, header size, data, constants, [constructor, destructor, exports...], end)] of DLLS.bin."""
    found = []
    for i in range(0, len(data) - 31, 16):
        size, at, constants, n, zero = struct.unpack_from(">3I2H", data, i)
        if zero == 0 and n < 200 and size == 0x20 + 4 * n and all(v == END or v < 0x40000 for v in (at, constants)):
            found.append((i, size, at, constants, struct.unpack_from(f">{n + 4}I", data, i + 16)))
    return [f + (e,) for f, e in zip(found, [f[0] for f in found[1:]] + [len(data)])]


def modules(disc, out, part, parts):
    data = disc.read("DLLS.bin")
    found = split_modules(data)
    if not found or found[0][0]:
        raise ValueError("DLLS.bin does not start with a module")
    names, rows = [], []
    for n, (a, size, at, constants, code, b) in enumerate(found):
        if n * parts // len(found) != part:
            continue
        d = data[a:b]
        names.append(save(out, f"{KIND}/DLLS/{n:03}.bin", d))
        rows.append({"module": n, "offset": a, "size": b - a, "code": size, "constants": None if constants == END else constants,
                     "data": None if at == END else at, "constructor": code[0], "destructor": code[1], "exports": list(code[3:-1]),
                     "strings": [s.decode() for s in re.findall(rb"[ -~]{6,}(?=\0)", d) if re.search(rb"[A-Za-z]{3}", s)]})
    names.append(save(out, f"{KIND}/DLLS/index_{part}.json", lines(rows)))
    return Result(UNPACKED, names, f"{len(rows)} MIPS modules; the addresses in the lists count from the start of the module's code (constructor, "
                                   "destructor, exports) or of its file (code, constants, data)")


def test_module(disc, out):
    """modules/testmod.rel: a GameCube module with an early header."""
    d = disc.read("modules/testmod.rel")
    main, end, _, _, imports, import_size, sections, _, name_size, info = struct.unpack_from(">10I", d, 0x10)
    rows, links = [], []
    for i in range(sections):
        at, size = struct.unpack_from(">2I", d, info + 8 * i)
        rows.append({"section": i, "offset": at & ~1, "size": size, "code": bool(at & 1)})
    for i in range(import_size // 8):
        module, p = struct.unpack_from(">2I", d, imports + 8 * i)
        while p + 8 <= len(d):
            skip, kind, section, addend = struct.unpack_from(">H2BI", d, p)
            links.append({"module": module, "skip": skip, "type": kind, "section": section, "address": f"{addend:08x}"})
            p += 8
            if kind == 203:         # end of the list
                break
    result = {"module": struct.unpack_from(">I", d)[0], "name": text(disc.read("modules/dino.str")), "prolog": main, "epilog": end,
              "sections": rows, "relocations": links, "strings": [s.decode() for s in re.findall(rb"[ -~]{6,}", d)], "raw": d.hex()}
    return Result(CONVERTED, [save(out, f"{KIND}/modules/testmod.json", result)], "PowerPC code, not disassembled")


# ---------------------------------------------------------------- Diddy Kong Racing

N64_BITS = {0: 32, 1: 16, 2: 8, 3: 4, 4: 16, 5: 8, 6: 4}
N64_NAMES = {0: "RGBA32", 1: "RGBA16", 2: "I8", 3: "I4", 4: "IA16", 5: "IA8", 6: "IA4"}
FIRST_3D = 452          # TEX.bin: textures of models from here on; they are stored bottom row first


def n64_pixels(kind, w, h, data, interlaced=False, flip=False):
    """Decodes a Nintendo 64 picture to RGBA. The rows fill whole 8-byte words."""
    if kind not in N64_BITS:
        raise ValueError(f"picture format {kind} is not known")
    row = (w * N64_BITS[kind] + 63) // 64 * 8
    if len(data) < row * h:
        raise ValueError(f"{len(data)} bytes of pixels instead of {row * h}")
    out = []
    for y in range(h):
        d = data[row * y:row * y + row]
        if interlaced and y & 1:
            half = 8 if kind == 0 else 4
            d = b"".join(d[p + half:p + 2 * half] + d[p:p + half] for p in range(0, row, 2 * half))
        px = bytearray()
        for x in range(w):
            if kind == 0:
                px += d[4 * x:4 * x + 4]
            elif kind == 1:
                v = d[2 * x] << 8 | d[2 * x + 1]
                px += bytes([(v >> s & 31) * 255 // 31 for s in (11, 6, 1)] + [255 * (v & 1)])
            elif kind == 2:
                px += bytes([d[x]] * 3 + [255])
            elif kind == 4:
                px += bytes([d[2 * x]] * 3 + [d[2 * x + 1]])
            elif kind == 5:
                px += bytes([(d[x] >> 4) * 17] * 3 + [(d[x] & 15) * 17])
            else:
                v = d[x >> 1] >> (0 if x & 1 else 4) & 15
                px += bytes([v * 17] * 3 + [255]) if kind == 3 else bytes([(v >> 1) * 255 // 7] * 3 + [255 * (v & 1)])
        out.append(bytes(px))
    return b"".join(reversed(out) if flip else out)


def dkr_frames(d, flip):
    """[(header, RGBA)] of one entry of TEX.bin: a 32-byte header and the pixels, once per frame."""
    if len(d) > 0x25 and d[0x1D] == 1:
        d = rare_block(d[0x20:])
    out, p = [], 0
    for _ in range(max(1, d[0x12])):
        w, h, kind, x, y = struct.unpack_from(">3B2b", d, p)
        flags, frames, _, delay, size = struct.unpack_from(">H10x2B2H", d, p + 6)
        rgba = n64_pixels(kind & 15, w, h, d[p + 0x20:], bool(flags & 0x400), flip)
        out.append(({"width": w, "height": h, "format": N64_NAMES[kind & 15], "render_mode": kind >> 4, "x": x, "y": y, "flags": flags,
                     "frames": frames, "delay": delay}, rgba))
        if not size or p + size >= len(d):
            break
        p += size
    return out


def dkr_textures(disc, out, first, last):
    t = list_of(disc.read("TEX.tab"), stop=END)
    names, rows, bad = [], [], []
    for n in range(first, min(last, len(t) - 1)):
        folder = "3d" if n >= FIRST_3D else "2d"
        try:
            frames = dkr_frames(disc.read("TEX.bin", t[n], t[n + 1] - t[n]), n >= FIRST_3D)
        except (ValueError, IndexError, struct.error, zlib.error) as e:
            bad.append(f"texture {n}: {e}")
            continue
        for f, (head, rgba) in enumerate(frames):
            names.append(save(out, f"{KIND}/TEX/{folder}/{n:03}{f'_{f:02}' if len(frames) > 1 else ''}.png", png(head["width"], head["height"], rgba)))
        rows.append({"texture": n, "folder": folder, **frames[0][0]})
    names.append(save(out, f"{KIND}/TEX/index_{first:03}.json", lines(rows)))
    if bad and not rows:
        raise ValueError(bad[0])
    return Result(CONVERTED, names, "; ".join(bad))


def dkr_menu(disc, out):
    """FRONTTEXT.tab: number of strings, then the start of each language. A language starts with the offsets of its strings, -1 = none."""
    count, *starts = list_of(disc.read("FRONTTEXT.tab"))
    data = disc.read("FRONTTEXT.bin")
    result = {}
    for language, a in zip(("English", "French", "German", "Japanese"), starts):
        if a + 4 * count > len(data):
            continue
        rows = struct.unpack_from(f">{count}I", data, a)
        strings = {i: data[a + r:data.index(b"\0", a + r)].decode("latin-1") for i, r in enumerate(rows) if 0 < r < len(data) - a}
        if strings:
            result[language] = strings
    return Result(CONVERTED, [save(out, target("FRONTTEXT.bin"), result)])


# Field names as in the documentation of our Diddy Kong Racing project
PARTICLE = (">2BH4h2Bhf4B", """kind movement flags texture frame_step life life_range opacity opacity_change opacity_delay scale red green blue
    alpha""".split())
BEHAVIOUR = (">I4f3hh3h3hh3h4f2h3h3h3f2i3h3hi3i3h3h3i4Bi", """flags x y z distance source_rx source_ry source_rz max_same_source
    source_vx source_vy source_vz emit_rx emit_ry emit_rz max_same_direction emit_vx emit_vy emit_vz mod_x mod_y mod_z speed
    interval burst rx ry rz vx vy vz scale scale_change movement random_flags random_distance random_source_rx
    random_source_ry random_source_rz random_emit_rx random_emit_ry random_emit_rz random_speed random_mod_x random_mod_y
    random_mod_z random_rx random_ry random_rz random_vx random_vy random_vz random_scale random_scale_change
    random_movement random_red random_green random_blue random_alpha color_loop""".split())


def dkr_particles(disc, out, name, key):
    fmt, names = {"PARTICLES": PARTICLE, "TRIGGERS": BEHAVIOUR}[name]
    rows = []
    for i, d in enumerate(cut(list_of(disc.read(name + ".tab"), stop=END), disc.read(name + ".bin"))):
        values = struct.unpack(fmt, d[:struct.calcsize(fmt)])
        rows.append({key: i, **{n: f32(v) if isinstance(v, float) else v for n, v in zip(names, values)}})
    return Result(CONVERTED, [save(out, target(name + ".bin"), lines(rows))])


def read_sprites(tab, data):
    """Number of the first texture, frames, position of the centre, then the first texture of each frame counted from the first one."""
    rows = []
    for i, d in enumerate(cut(tab, data)):
        first, frames, x, y, zero = struct.unpack_from(">4hi", d)
        rows.append({"sprite": i, "first_texture": first, "x": x, "y": y, "frame_starts": list(d[12:13 + frames]), "raw_08": zero})
    return rows


def sprites(disc, out, data, tab, note):
    rows = read_sprites(list_of(disc.read(tab), stop=END), disc.read(data))
    return Result(CONVERTED, [save(out, target(data), lines(rows))], note)


def dkr_tracks(disc, out, n):
    """TRACKS.bin: a level model with a 0x30-byte header."""
    d = rare_block(cut(list_of(disc.read("TRACKS.tab"), stop=END), disc.read("TRACKS.bin"))[n])
    textures, segments = struct.unpack_from(">2I", d)
    count, parts = struct.unpack_from(">2h", d, 0x18)
    refs = [dict(zip(("texture", "width", "height", "format", "surface"), struct.unpack_from(">i4B", d, textures + 8 * i))) for i in range(count)]
    scene, rows = Gltf({"file": "TRACKS.bin", "track": n}), []
    material = scene.add("materials", {"doubleSided": True, "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1}})
    for i in range(parts):
        s = segments + 0x64 * i
        v, t = struct.unpack_from(">2I", d, s)
        batches = struct.unpack_from(">I", d, s + 0x0C)[0]
        nv, nt, nb = struct.unpack_from(">3h", d, s + 0x1C)
        points = [struct.unpack_from(">3h4B", d, v + 10 * k) for k in range(nv)]
        starts = [struct.unpack_from(">B5x2H", d, batches + 0x10 * k) for k in range(nb + 1)]
        faces = []
        for (_, base, first), (_, _, stop) in zip(starts, starts[1:]):
            for k in range(first, min(stop, nt)):
                corners = [base + c for c in d[t + 16 * k + 1:t + 16 * k + 4]]
                if max(corners) >= nv:
                    raise ValueError(f"track {n} segment {i}: vertex {max(corners)} of {nv}")
                faces += corners
        batch = [dict(zip(("texture", "first_vertex", "first_triangle"), b)) for b in starts[:-1]]
        rows.append({"segment": i, "vertices": nv, "triangles": len(faces) // 3, "batches": batch, "raw": d[s:s + 0x64].hex()})
        if faces:
            mesh = scene.add("meshes", {"name": f"segment_{i}", "primitives": [{
                "attributes": {"POSITION": scene.accessor([p[:3] for p in points], FLOAT, limits=True),
                               "COLOR_0": scene.accessor([p[3:] for p in points], U8, normalized=True)},
                "indices": scene.indices(faces, nv), "material": material}]})
            scene.doc["scenes"][0]["nodes"].append(scene.add("nodes", {"name": f"segment_{i}", "mesh": mesh}))
    names = [save(out, f"{KIND}/TRACKS/{n}.glb", scene.bytes()), save(out, f"{KIND}/TRACKS/{n}.bin", d),
             save(out, f"{KIND}/TRACKS/{n}.json", lines(rows, {"header": d[:0x30].hex(), "textures": refs}))]
    return Result(CONVERTED, names, f"{parts} segments; .bin is the unpacked model; the numbers of the textures belong to a bank that is not on the disc")


def db_pictures(disc, out):
    """DB_TEXTURES: count, start and end of each picture. A picture has 8 bytes of header: width, height, format."""
    d = disc.read("DB_TEXTURES")
    count, *starts = struct.unpack_from(f">{struct.unpack_from('>I', d)[0] + 2}I", d)
    names, rows = [], []
    for i, (a, b) in enumerate(zip(starts, starts[1:])):
        w, h, kind = d[a:a + 3]
        kinds = {1: 1, 3: 2}
        if kind not in kinds:
            raise ValueError(f"picture {i} has format {kind}")
        names.append(save(out, f"{KIND}/DB_TEXTURES/{i:02}.png", png(w, h, n64_pixels(kinds[kind], w, h, d[a + 8:b]))))
        rows.append({"picture": i, "width": w, "height": h, "format": N64_NAMES[kinds[kind]], "raw": d[a:a + 8].hex()})
    names.append(save(out, f"{KIND}/DB_TEXTURES/index.json", lines(rows, {"count": count, "DB_TEXTAB": list_of(disc.read("DB_TEXTAB"), stop=END)})))
    return Result(CONVERTED, names, "DB_TEXTAB lists 28 other offsets and belongs to another version")


def db_palettes(disc, out):
    v = list_of(disc.read("DB_PALETTES"), "H")
    rgba = b"".join(bytes([(c >> s & 31) * 255 // 31 for s in (11, 6, 1)] + [255 * (c & 1)]) for c in v)
    return Result(CONVERTED, [save(out, f"{KIND}/DB_PALETTES.png", png(16, len(v) // 16, rgba)),
                              save(out, f"{KIND}/DB_PALETTES.json", lines([[f"{c:04x}" for c in v[p:p + 16]] for p in range(0, len(v), 16)]))])


# ---------------------------------------------------------------- texts, markers, odd files

def plain_text(disc, out, path, note):
    data = disc.read(path)
    return Result(CONVERTED, [save(out, f"{KIND}/{path}.txt", data.decode("latin-1").replace("\r\n", "\n"))], note)


def markers(disc, out, paths):
    """*.changed: the time of the last build of a file, in seconds since 1970."""
    rows = {}
    for p in paths:
        d = disc.read(p)
        rows[p] = str(datetime.datetime.fromtimestamp(int.from_bytes(d, "big"), datetime.timezone.utc)) if len(d) == 4 and any(d) else d.hex()
    return Result(CONVERTED, [save(out, f"{KIND}/changed.json", lines(rows))], f"{len(rows)} files")


def damaged_copy(disc, out, path):
    """All .tab files of an old level folder, joined by a text-mode copy: each one ends before its first byte 1A."""
    data = disc.read(path)
    marks, parts = [*JOINED_TABS[path], (len(data) - 1, "")], []
    for (a, name), (b, _) in zip(marks, marks[1:]):
        d = data[a:b]
        fmt = "H" if name.startswith("OBJSEQ") else "I"
        size = struct.calcsize(fmt)
        rest = len(d) % size
        parts.append({"table": name, "offset": a, "size": b - a, "cut_at_1A": bool((b - a) % 32),
                      "values": [f"{v:0{2 * size}x}" for v in struct.unpack(f">{len(d) // size}{fmt}", d[:len(d) - rest])],
                      **({"rest": d[-rest:].hex()} if rest else {})})
    return Result(CONVERTED, [save(out, target(path), lines(parts))], "the .tab files of an old level folder, joined and cut at the first byte 1A")


def ready_made_save(disc, out, path):
    """SAVEGAME.bin: the save data that a new game starts from, in the layout of the Nintendo 64 game."""
    d = disc.read(path)
    heroes = {}
    for k, name in enumerate(("krystal", "sabre")):
        x, y, z, rotation, layer = struct.unpack_from(">3f2b", d, 0x16D4 + 16 * k)
        heroes[name] = {"health": d[12 * k + 1], "highest_health": d[12 * k + 2], "raw": d[12 * k:12 * k + 12].hex(" ", 4),
                        "settings": d[0x20 + 0xB4 * k:0xD4 + 0xB4 * k].hex(), "position": [f32(v) for v in (x, y, z)],
                        "rotation": rotation, "layer": layer}
    banks = {}
    for bank, a, b in ((2, 0x12D4, 0x13D4), (1, 0x13D4, 0x15D4), (3, 0x15D4, 0x16D4), (0, 0x17AC, 0x17F0)):
        banks[bank] = [8 * p + bit for p in range(b - a) for bit in range(8) if d[a + p] >> bit & 1]
    result = {**heroes, "character": d[0x2F7], "raw_2f8": d[0x2F8:0x2FC].hex(), "time": f32(struct.unpack_from(">f", d, 0x2FC)[0]),
              "name": text(d[0x300:0x310]), "bits_set_in_flag_bank": banks, "checksum": d[0x17F0:0x17F8].hex(),
              "raw_16f4": d[0x16F4:0x17AC].hex(" ", 4)}
    return Result(CONVERTED, [save(out, target(path), lines(result))],
                  "the flags are those of an older BITTABLE.bin, which is not on the disc")


def older_tables(disc, out):
    """TABLES.bin2: the first bytes of TABLES.bin, cut in the middle of a number."""
    d, now = disc.read("TABLES.bin2"), disc.read("TABLES.bin")
    size = len(d) // 4 * 4
    return Result(CONVERTED, [save(out, target("TABLES.bin2"), lines({
        "same_as_the_start_of_TABLES.bin": now.startswith(d), "values": list(struct.unpack(f">{size // 4}i", d[:size])), "rest": d[size:].hex()}))])


def nothing(disc, out, path, note):
    """Files without contents; the size is checked here again."""
    data = disc.read(path)
    if any(v not in (0, 0x1A, 0xFF) for v in data) or len(data) > 64:
        raise ValueError(f"{path} is not empty")
    return Result(EMPTY, [], note)


# ---------------------------------------------------------------- jobs

def _groups(disc, paths):
    """Equal files together: [(first, others)]. The root comes first."""
    found = collections.OrderedDict()
    for p in sorted(paths, key=lambda p: ("/" in p, p)):
        found.setdefault((disc.files[p][1], hashlib.sha1(disc.read(p)).digest()), []).append(p)
    return [(v[0], v[1:]) for v in found.values()]


LISTS = {       # file: format, end mark, note
    "OBJINDEX.bin": ("h", None, "type number in a placement -> object definition, -1 = none"),
    "TEXTABLE.bin": ("H", None, "texture number of the objects -> texture"),
    "TRKBLK.tab": ("H", 0xFFFF, "first block of each track in the old block files"),
    "BLKEXTRA.bin": ("H", None, "24 multiples of 16, meaning unknown"),
    "OBJMAPS.tab": ("H", None, "meaning unknown; there is no OBJMAPS.bin"),
    "WEATHERTEX.bin": ("i", -1, "Diddy Kong Racing: texture numbers of the weather effects"),
    "SPRTABLE.bin": ("H", 0xFFFF, "sprite number -> entry of SPRITES (Probable)"),
    "ANIM.INDEX": ("H", None, "old index of animations, meaning unknown"),
    "NEWANIM.INDEX": ("I", None, "old index of animations, meaning unknown"),
    "DLLSIMPORTTAB.bin": ("I", None, "Nintendo 64 addresses of the functions that the modules import"),
    "DLLS.tab": ("I", END, "four numbers, meaning unknown"),
}
TEXTS = {"changed.bat": "commands that rename the files to short names", "out": "directory listing of a developer",
         "NEWANIM.BIN": "text list of animation sections", "animtest.sqs": "names of sequences"}
SCRAPS = {"CHAPBITS.bin": (32, "almost only zeros; rows of zeros are left out")}
# where each table begins; the first bytes, the byte 1A in the tables of cloudtreasure and frontend, and the sizes agree
JOINED_TABS = {
    "thefront": [(0, "ANIM"), (1262, "ANIMCURV and mod<N>"), (6692, "MODELS"), (11204, "OBJSEQ"), (12527, "OBJSEQ2C"), (13164, "TEX0"),
                 (14378, "TEX1"), (20132, "VOXMAP")],
    "swaphollow": [(0, "ANIM"), (1458, "ANIMCURV and mod<N>"), (3296, "MODELS"), (7840, "OBJSEQ"), (7911, "OBJSEQ2C"), (12039, "TEX0"),
                   (16295, "TEX1"), (26933, "VOXMAP")],
    "dfpbot": [(0, "OBJSEQ"), (1895, "VOXMAP")],
    "cfrace": [(0, "ANIMCURV"), (1051, "OBJSEQ2C")]}


def jobs(disc):
    files = disc.files

    def job(func, args, *sources):
        have = tuple(s for s in sources if s in files)
        return [Job(KIND, func, args, have)] if len(have) == len(sources) else []

    out = []
    folder_of = lambda p: p.rpartition("/")[0]  # noqa: E731
    # cutscenes
    trios = [p for p in files if p.rpartition("/")[2] == "OBJSEQ.bin" and p[:-3] + "tab" in files]
    for first, others in _groups(disc, trios):
        same = [folder_of(p) for p in others]
        out += job(convert_sequences, (folder_of(first), same), *(q for p in [first] + others for q in (p, p[:-3] + "tab")))
    for first, others in _groups(disc, [p for p in files if p.rpartition("/")[2] in ("OBJSEQ2C.tab", "OBJSEQ2CURVE.tab")]):
        out += job(convert_curve_links, (first, [folder_of(p) or p for p in others]), first, *others)
    for p in sorted(files):
        folder, _, name = p.rpartition("/")
        if name == "ANIMCURV.tab" and files[p][1]:
            base = folder + "/" if folder else ""
            out += job(convert_curves, (p[:-4], base + "OBJSEQ2C.tab", folder), p[:-3] + "bin", p,
                       base + "OBJSEQ2C.tab", base + "OBJSEQ.bin", base + "OBJSEQ.tab")
    out += job(convert_curves, ("ANIMCURVES", "OBJSEQ2CURVE.tab", ""), "ANIMCURVES.bin", "ANIMCURVES.tab", "OBJSEQ2CURVE.tab", "OBJSEQ.bin", "OBJSEQ.tab")
    # actions and effects
    for names, func in ((("MUSICACT.bin", "MUSICACTIONS.bin"), music), (("ENVFXACT.bin", "ENVFXACTIONS.bin"), effects),
                        (("CAMACTIO.bin", "CAMACTIONS.bin"), camera_actions)):
        for p in names:
            out += job(func, (p,), p)
    out += job(light_actions, (), "LACTIONS.bin")
    for p in DEFINITION_DATA:
        out += job(definition_data, (p,), p, "OBJECTS.bin", "OBJECTS.tab")
    out += job(old_objects, (), "OBJECTS.bin2")
    out += job(old_events, (), "OBJEVENTS.bin", "OBJECTS.bin2")
    out += job(old_weapons, (), "WEAPONDATA.bin", "OBJECTS.bin2")
    # collision grids: many folders have a table without grids
    bare = []
    for p in sorted(files):
        if p.rpartition("/")[2] == "VOXMAP.tab" and p[:-3] + "bin" in files:
            if files[p[:-3] + "bin"][1]:
                out += job(voxmap, (folder_of(p),), p[:-3] + "bin", p)
            else:
                bare.append(p)
    for p in bare:
        out += job(empty_pair, (p[:-4],), p[:-3] + "bin", p)
    # single tables
    for func, sources in ((fonts, ("FONTS.bin",)), (include, ("INCLUDE.bin", "INCLUDE.tab")), (state_machines, ("OBJFSAS.bin", "OBJFSAS.tab")),
                          (camera_paths, ("CAMANIMS.bin", "CAMANIMS.tab")), (n64_text, ("GAMETEXT.bin", "GAMETEXT.tab")),
                          (sky_colours, ("SKYANIM.bin", "SKYANIM.tab")), (map_points, ("MAPSETUP.ind", "MAPSETUP.tab")), (world, ("globalmap.bin",)),
                          (levels, ("LEVELS.bin", "LEVELS.tab", "LEVELNAMES.bin", "LEVELNAMES.tab", "MAPTOLEV.tab")),
                          (number_tables, ("TABLES.bin", "TABLES.tab")), (test_module, ("modules/testmod.rel", "modules/dino.str")),
                          (dkr_menu, ("FRONTTEXT.bin", "FRONTTEXT.tab")), (db_pictures, ("DB_TEXTURES", "DB_TEXTAB")), (db_palettes, ("DB_PALETTES",))):
        out += job(func, (), *sources)
    for p, (fmt, stop, note) in LISTS.items():
        out += job(numbers, (p, fmt, stop, note), p)
    for first, others in _groups(disc, [p for p in files if p.rpartition("/")[2] == "MODELIND.bin"]):
        same = ", ".join(folder_of(p) for p in others)
        out += job(numbers, (first, "H", None, "model number of the objects -> model" + (f"; same file in: {same}" if same else "")), first, *others)
    for p, (width, note) in SCRAPS.items():
        out += job(hex_rows, (p, width, note), p)
    for p in ("SAVEGAME.bin", "SAVEGAMES.bin"):
        out += job(ready_made_save, (p,), p)
    out += job(older_tables, (), "TABLES.bin2", "TABLES.bin")
    # Nintendo 64
    for part in range(4):
        out += job(modules, (part, 4), "DLLS.bin")
    for first in range(0, 850, 50):
        out += job(dkr_textures, (first, first + 50), "TEX.bin", "TEX.tab")
    out += job(dkr_particles, ("PARTICLES", "particle"), "PARTICLES.bin", "PARTICLES.tab")
    out += job(dkr_particles, ("TRIGGERS", "behaviour"), "TRIGGERS.bin", "TRIGGERS.tab")
    out += job(sprites, ("SPRITES.bin", "SPRITES.tab", "format of Diddy Kong Racing"), "SPRITES.bin", "SPRITES.tab")
    out += job(sprites, ("DB_SPRITES", "DB_SPRTAB", "format of Diddy Kong Racing"), "DB_SPRITES", "DB_SPRTAB")
    if "TRACKS.tab" in files:
        for n in range(len(list_of(disc.read("TRACKS.tab"), stop=END)) - 1):
            out += job(dkr_tracks, (n,), "TRACKS.bin", "TRACKS.tab")
    # texts and leftovers
    for p in sorted(files):
        if p.rpartition("/")[2] in TEXTS:
            out += job(plain_text, (p, TEXTS[p.rpartition("/")[2]]), p)
        elif re.search(r"(^|/)mod\d+\.(blk|tex)$", p):
            out += job(plain_text, (p, "input of the map builder: block and texture lists"), p)
    changed = sorted(p for p in files if p.endswith(".changed"))
    if changed:
        out += job(markers, (changed,), *changed)
    for p in JOINED_TABS:
        out += job(damaged_copy, (p,), p)
    for p in sorted(files):
        if "/" in p or p.endswith((".changed", ".tab")) and p not in ("SAVEGAME.tab", "SAVEGAMES.tab", "LEMMINGDLLS.tab", "PAL.tab", "OBJGROUPS.tab"):
            continue
        size = files[p][1]
        if size == 0:
            out += job(nothing, (p, "no contents"), p)
        elif size == 1:
            out += job(nothing, (p, "one byte 1A, the end mark of a DOS text copy of an empty file"), p)
        elif p in ("PARTSPRITES.bin", "FRONT.bin"):
            out += job(nothing, (p, "only the end mark FFFF"), p)
        elif p in ("DLLSIMPO.bin", "LEMMINGDLLS.tab", "ANIMCURVES.map", "PAL.tab", "OBJGROUPS.tab"):
            out += job(only, (p, "only zeros or FF"), p)
        elif p in ("SAVEGAME.tab", "SAVEGAMES.tab"):
            out += job(numbers, (p, "I", END, "start and end of the only entry"), p)
    return out + job(empty_pair, ("VOXOBJ",), "VOXOBJ.bin", "VOXOBJ.tab")


def only(disc, out, path, note):
    """A file of one repeated value."""
    if set(disc.read(path)) - {0, 0xFF}:
        raise ValueError(f"{path} holds other values")
    return Result(EMPTY, [], note)


def empty_pair(disc, out, path):
    """An empty .bin whose table has no entry in this file."""
    present = [v for v in list_of(disc.read(path + ".tab")) if v not in (0, END)]
    if len(disc.read(path + ".bin")) or any(v >> 31 for v in present):
        raise ValueError(f"{path}.bin is empty but its table has entries")
    return Result(EMPTY, [], "no grids; the table has no entry for this file")
