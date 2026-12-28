#!/usr/bin/env python3
"""Finds unused and leftover content on your own disc. Reproduces the lists in docs/unused_content.md and the two docs/leftovers_*.md.

    python3 tools/unused.py files        root files by name table, duplicates, one-byte files, REL test module
    python3 tools/unused.py maps         maps without a place in the world, without a folder, warp points, mod* file copies
    python3 tools/unused.py objects      object definitions that nothing on the disc places or creates, and object DLLs without a definition
    python3 tools/unused.py text         placeholder strings in the English text files, streams outside the stream table
    python3 tools/unused.py storyboard OUT       the 92 drawings of STORYBOARD.bin as PGM pictures
    python3 tools/unused.py default-dol [--names]    build stamps and source file names of the two executables
    python3 tools/unused.py dinosaur-planet --rom ROM    comparison with the Dinosaur Planet ROM of December 2000 (.z64)
    python3 tools/unused.py diddy-kong-racing [--rom ROM]     checks of the Diddy Kong Racing files; the ROM (us_v77) adds the comparison

Without --disc, the image in orig/GSAJ01_E3/ is used. Addresses are those of sys/main.dol of this one build.
"""
import argparse
import collections
import hashlib
import re
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sfa import gametext  # noqa: E402
from sfa.blocks import find_blocks, unpack  # noqa: E402
from sfa.disc import find_disc  # noqa: E402
from sfa.objects import read_defs, read_index, read_maps, text, words  # noqa: E402

FILE_TABLE, FILE_COUNT = 0x802BBABC, 88         # names of the root files, by file number
FILE_LOAD_SWITCH = 0x802BC52C                   # what the start-up loader does with each file number
FOLDER_TABLE, FOLDER_COUNT = 0x802BBDF0, 73     # folder names
MAP_FOLDERS = 0x802BBF14                        # map number -> folder number, 75 entries
DLL_TABLE, DLL_COUNT = 0x802B79C0, 782
NEW_SETUP = 0x8002DC0C                          # function (size, type) that prepares an object to be created
ACQUIRE_DLL = (0x800137FC, 0x80013760)
WARP = 0x800558EC                               # function (warp number, flag)
# Lists of object types that the code indexes at run time: address, entry size, entries
TYPE_TABLES = ((0x802FE648, 4, 8), (0x803C5150, 4, 2), (0x802B3738, 2, 6), (0x803CB768, 2, 8), (0x8030AC50, 4, 64),
               (0x803CC038, 2, 9), (0x803C5788, 2, 4), (0x802B38E8, 2, 16), (0x802B3B68, 2, 16), (0x803C5958, 2, 4),
               (0x803C4E8C, 2, 2))


class Dol:
    def __init__(self, data):
        self.data = data
        h = struct.unpack_from(">64I", data)
        self.sections = [(h[18 + i], h[36 + i], h[i], i < 7) for i in range(18) if h[36 + i]]

    def offset(self, address):
        for start, size, at, _ in self.sections:
            if start <= address < start + size:
                return address - start + at
        return None

    def value(self, address, size=4):
        at = self.offset(address)
        return None if at is None else int.from_bytes(self.data[at:at + size], "big")

    def string(self, address):
        at = self.offset(address)
        return None if at is None else text(self.data[at:at + 200])

    def calls(self, target):
        """(address, value of r3, value of r4) for each `bl target`; None where the value is not a constant."""
        out = []
        for start, size, at, code in self.sections:
            if not code:
                continue
            ops = struct.unpack_from(f">{size // 4}I", self.data, at)
            for i, op in enumerate(ops):
                if op >> 26 != 18 or op & 3 != 1:
                    continue
                jump = op & 0x3FFFFFC
                if (start + 4 * i + (jump - 0x4000000 if jump & 0x2000000 else jump)) & 0xFFFFFFFF != target:
                    continue
                found = {}
                for back in range(i - 1, max(i - 20, -1), -1):
                    o = ops[back]
                    if o >> 26 == 18 and o & 1:         # an earlier call destroys r3 and r4
                        break
                    kind, rd, ra = o >> 26, o >> 21 & 31, o >> 16 & 31
                    if kind == 14 and rd in (3, 4) and rd not in found:
                        found[rd] = (o & 0xFFFF) - (o >> 15 & 1) * 0x10000 if ra == 0 else None
                    elif kind == 31 and ra in (3, 4) and o >> 1 & 0x3FF in (444, 24, 28, 954, 922):
                        found.setdefault(ra, None)
                    elif kind in (20, 21, 24) and ra in (3, 4):
                        found.setdefault(ra, None)
                    elif kind in (15, 31, 32, 34, 40, 42) and rd in (3, 4):
                        found.setdefault(rd, None)
                out.append((start + 4 * i, found.get(3), found.get(4)))
        return out


def main_dol(disc):
    if "sys/main.dol" in disc.system:
        return Dol(disc.read("sys/main.dol"))
    return Dol((disc.base.parent / "sys" / "main.dol").read_bytes())


def heading(title):
    print(f"\n== {title}")


# ---------------------------------------------------------------- files

def named_in(name, code):
    """The whole name as a string of its own, with or without a folder in front."""
    return re.search(rb"(?<![\w. ])" + re.escape(name.encode()) + rb"\0", code)


def cmd_files(disc, args):
    dol = main_dol(disc)
    other = disc.read("default.dol").lower()
    table = [dol.string(dol.value(FILE_TABLE + 4 * i)) for i in range(FILE_COUNT)]
    skip = dol.value(FILE_LOAD_SWITCH)          # file 0 (AUDIO.tab) takes the "do not load" branch
    preload = {table[i].lower() for i in range(FILE_COUNT - 1) if dol.value(FILE_LOAD_SWITCH + 4 * i) != skip}
    named = {n.lower() for n in table}
    root = sorted(f for f in disc.files if "/" not in f)
    code = dol.data.lower()
    kinds = collections.defaultdict(list)
    for f in root:
        low = f.lower()
        if low.endswith(".changed"):
            kinds["*.changed marker files of the build tool"].append(f)
        elif re.match(r"mod\d+\.", low):
            kinds["mod* map files in the root folder (the game reads those in the level folders)"].append(f)
        elif low in preload:
            kinds["in the table, read when the game starts"].append(f)
        elif low in named:
            kinds["in the table, not read at the start"].append(f)
        elif named_in(low, code):
            kinds["named elsewhere in main.dol"].append(f)
        elif named_in(low, other):
            kinds["named only in the older default.dol"].append(f)
        else:
            kinds["no name in either executable"].append(f)
    for k, v in kinds.items():
        heading(f"{k}: {len(v)} files, {sum(disc.files[f][1] for f in v)} bytes")
        if k[0] != "*" and not k.startswith("mod*"):
            print(", ".join(v))
    heading("Folders")
    folders = {dol.string(dol.value(FOLDER_TABLE + 4 * i)) for i in range(FOLDER_COUNT)}
    top = {x for x in disc.dirs if "/" not in x.strip("/")}
    print("in the table but not on the disc:", sorted(folders - {x.strip("/") for x in top}))
    print("on the disc but not in the table:", sorted({x.strip("/") for x in top} - folders))
    heading("Same contents")
    same = collections.defaultdict(list)
    for f in root:
        if disc.files[f][1] > 16 and not re.match(r"mod\d+\.", f):
            same[hashlib.sha1(disc.read(f)).digest()].append(f)
    for v in same.values():
        if len(v) > 1:
            print(" = ".join(v))
    heading("Tiny files")
    print({f: disc.read(f).hex() for f in root if disc.files[f][1] <= 2 and not f.endswith(".changed")})
    heading("modules/testmod.rel")
    rel(disc.read("modules/testmod.rel"), dol, Dol(disc.read("default.dol")))


def rel(d, dol, other):
    """An early REL header. The order of its fields was found by matching each value with the rest of the file."""
    ident = struct.unpack_from(">I", d)[0]
    main_at, end_at, _, _, imports, import_size, sections, _, name_size, info = struct.unpack_from(">10I", d, 0x10)
    print(f"module {ident}, {sections} sections, module name of {name_size} bytes at the start of dino.str; "
          f"prolog at {main_at:#x}, epilog at {end_at:#x}")
    for i in range(sections):
        at, size = struct.unpack_from(">2I", d, info + 8 * i)
        if size:
            print(f"  section {i}: {size:#x} bytes at {at & ~1:#x}{' code' if at & 1 else ''}")
    at, size = imports, import_size
    targets = set()
    for i in range(size // 8):
        module, p = struct.unpack_from(">2I", d, at + 8 * i)
        while d[p + 2] != 203:                  # R_DOLPHIN_END
            _, kind, _, addend = struct.unpack_from(">HBBI", d, p)
            if module == 0 and kind == 10:
                targets.add(addend)
            p += 8
    for t in sorted(targets):
        where = [n for n, x in (("main.dol", dol), ("default.dol", other)) for s, z, _, c in x.sections if c and s <= t < s + z]
        print(f"  calls {t:#x} in the main program; inside the code of: {where or 'neither executable'}")
    print("  strings:", [m.decode() for m in re.findall(rb"[ -~]{6,}", d)])


# ---------------------------------------------------------------- maps

def cell_grid(disc, maps):
    """map number -> set of (track, block) used by its grid."""
    tab, data = words(disc.read("MAPS.tab")), disc.read("MAPS.bin")
    grids = {}
    for m in maps:
        at, count = tab[m["map"] * 7 + 1], m["width"] * m["depth"]
        cells = struct.unpack_from(f">{count}I", data, at) if count else ()
        grids[m["map"]] = {(v >> 23, v >> 17 & 63) for v in cells if v >> 23 != 0xFF}
    return grids


def cmd_maps(disc, args):
    dol, maps = main_dol(disc), read_maps(disc)
    world = {}
    w = words(disc.read("globalma.bin"), "h")
    for i in range(0, len(w) - 5, 6):
        if w[i + 3] < 0:
            break
        world[w[i + 3]] = w[i:i + 3]
    grids = cell_grid(disc, maps)
    have = collections.defaultdict(set)
    for f in disc.files:
        m = re.match(r"(.+)/mod(\d+)\.zlb\.bin$", f)
        if m:
            have[m[1]].add(int(m[2]))
    everywhere = set().union(*have.values())
    heading("Maps")
    print("The game asks for mod<n>.zlb.bin; the uncompressed mod<n>.bin beside it is never read.")
    print("| Map | Name | World position | Folder | mod files needed | .zlb.bin in that folder | only as .bin | Placed objects |")
    for m in maps[:75]:
        folder = dol.string(dol.value(FOLDER_TABLE + 4 * dol.value(MAP_FOLDERS + 4 * m["map"])))
        need = sorted({t + 1 if t >= 5 else t for t, _ in grids[m["map"]]})
        ok = [n for n in need if n in have[folder]]
        gone = [n for n in need if n not in everywhere]
        flag = " (no .zlb.bin at all: " + ",".join(map(str, gone)) + ")" if gone else ""
        raw = [f for n in gone for f in disc.files if re.search(rf"(^|/)mod{n}\.bin$", f)]
        if args.all or "Not Used" in m["name"] or m["map"] not in world or not ok:
            print(f"| {m['map']} | {m['name']} | {world.get(m['map'], '-')} | {folder} | {need}{flag} | {ok} | {', '.join(raw)} | {len(m['placements'])} |")
    heading("Warp points")
    called = {r3 for _, r3, _ in dol.calls(WARP) if r3 is not None}
    defs, index = read_defs(disc), read_index(disc)
    by_object = collections.defaultdict(set)
    for m in maps:
        for p in m["placements"]:
            d = defs[index[p["type"]]]
            raw = bytes.fromhex(p["params"])
            if d["dll"] in (0xF7, 0x136) and len(raw) > 2 and 0 <= raw[2] < 128:
                by_object[raw[2]].add(f"{d['name']} in {m['name']}")
    data = disc.read("WARPTAB.bin")
    for i in range(len(data) // 16):
        x, y, z, _, layer = struct.unpack_from(">3f2h", data, 16 * i)
        if (x, y, z) == (0, 0, 0):
            continue
        hits = []
        for ident, (ox, oz, level) in world.items():
            m = maps[ident]
            if level == layer and 0 <= x // 640 - ox + m["origin_x"] < m["width"] and 0 <= z // 640 - oz + m["origin_z"] < m["depth"]:
                hits.append(m["name"])
        by = (["code"] if i in called else []) + sorted(by_object[i])
        print(f"{i:3} {i:#04x}  {x:8.0f} {y:6.0f} {z:7.0f} layer {layer:2}  {' / '.join(hits) or 'no map there':50} "
              f"{'; '.join(by) or 'no constant and no warp object'}")
    heading("mod* files: root folder against the level folders")
    result = collections.Counter()
    for f in sorted(disc.files):
        m = re.match(r"mod(\d+)\.(zlb|lzo)\.bin$", f)
        if not m:
            continue
        a = blocks(disc.read(f))
        for folder in sorted(have):
            g = f"{folder}/mod{m[1]}.zlb.bin"
            if g in disc:
                b = blocks(disc.read(g))
                same = len(a & b)
                state = "same" if a == b else f"{same} of {len(b)} blocks the same"
                result[f"{m[2]} {'same' if a == b else 'different'}"] += 1
                print(f"{f:16} {len(a):3} blocks | {g}: {state}")
    print(dict(result))


def blocks(data):
    out = set()
    for at in find_blocks(data):
        try:
            out.add(hashlib.sha1(unpack(data, at)[0]).digest())
        except (ValueError, zlib.error, IndexError, struct.error):
            out.add(at)
    return out


# ---------------------------------------------------------------- objects

def cmd_objects(disc, args):
    dol, defs, index, maps = main_dol(disc), read_defs(disc), read_index(disc), read_maps(disc)
    placed, hinted = collections.defaultdict(set), collections.defaultdict(set)
    for m in maps:
        for p in m["placements"]:
            placed[p["type"]].add(m["map"])
            raw = bytes.fromhex(p["params"])
            for v in struct.unpack_from(f">{len(raw) // 2}H", raw):
                if v > 0xFF:
                    hinted[v].add(defs[index[p["type"]]]["name"])
    calls = dol.calls(NEW_SETUP)
    code = {r4 for _, _, r4 in calls if r4 is not None}
    tables = {dol.value(a + size * i, size) for a, size, n in TYPE_TABLES for i in range(n)}
    sequences = set()
    for _, _, flags, kind in struct.iter_unpack(">4H", disc.read("OBJSEQ.bin")):
        if kind < 0xFFFE and not flags & 0x4000:
            sequences.add(kind)
    reached = set(placed) | code | tables | sequences
    print(f"{len(defs)} definitions, {len(index)} type numbers; types placed in maps {len(placed)}, in code {len(code)} "
          f"({sum(r4 is None for *_, r4 in calls)} of {len(calls)} calls compute the type), in sequences {len(sequences)}")
    types = collections.defaultdict(list)
    for t, d in enumerate(index):
        if d >= 0:
            types[d].append(t)
    zmaps = {m["map"] for m in maps if "Not Used" in m["name"]}
    never, only = [], []        # `hinted` numbers may be chance, or the type an object creates; the list shows them
    for d in defs:
        mine = set(types[d["defno"]])
        if not mine & reached:
            never.append(d)
        elif not mine & (code | tables | sequences):
            where = set().union(*(placed[t] for t in mine if t in placed))
            if where <= zmaps:
                only.append((d, sorted(where)))
    dll_name = lambda d: "-" if d["dll"] < 0 else f"{d['dll']:#x}"  # noqa: E731
    heading(f"Never placed, no type number in code, tables or sequences: {len(never)}")
    for d in never:
        print(f"{d['defno']:5} {d['name']:16} DLL {dll_name(d):6} type {','.join(map(str, types[d['defno']]))}"
              + ("  number also in the parameters of: " + ", ".join(sorted(set().union(*(hinted[t] for t in types[d["defno"]])))[:4])
                 if any(t in hinted for t in types[d["defno"]]) else ""))
    heading(f"Placed only in maps named 'Not Used': {len(only)}")
    print(", ".join(f"{d['name']} ({'/'.join(map(str, w))})" for d, w in only))
    dead = {d["defno"] for d in never}
    users = collections.defaultdict(list)
    for d in defs:
        if d["dll"] >= 0:
            users[d["dll"]].append(d)
    heading("Object code (DLLs) used only by definitions of the first list")
    for n, who in sorted(users.items()):
        if all(d["defno"] in dead for d in who):
            print(f"{n:#x}", ", ".join(d["name"] for d in who))
    acquired = {r3 for t in ACQUIRE_DLL for _, r3, _ in dol.calls(t) if r3 is not None}
    owned = {d["dll"] for d in defs}
    spare = [i for i in range(DLL_COUNT) if dol.value(DLL_TABLE + 4 * i) and i not in owned and i not in acquired]
    heading(f"DLLs that no definition names and no constant in code asks for: {len(spare)}")
    print(" ".join(f"{i:#x}" for i in spare))


# ---------------------------------------------------------------- text

PLACEHOLDER = re.compile(r"not used|re-?write this|details here|if required|have absolutely no idea|making this up|work it out for"
                         r"|upgrade$|^spare|dummy|placeholder", re.I)


def cmd_text(disc, args):
    seen = {}
    counts = collections.Counter()
    for f in sorted(disc.files):
        m = re.match(r"gametext/(.*?)(?:_|/)(English|French|German|Italian|Japanese|Spanish)\.bin$", f)
        if not m:
            continue
        doc = gametext.parse(disc.read(f))
        counts[m[2]] += len(doc["texts"]) if doc else 0
        if m[2] == "English" and doc:
            for t in doc["texts"]:
                seen.setdefault(t["id"], (m[1], [gametext.plain(p) for p in t["phrases"]]))
    print("texts per language:", dict(counts), "different English ids:", len(seen))
    heading("Placeholder lines")
    for ident, (name, phrases) in sorted(seen.items()):
        for p in phrases:
            if PLACEHOLDER.search(p):
                print(f"{ident:5} {ident:#06x} {name:16} {p[:110]}")
    heading("Streams")
    names = [text(raw).lower() for _, raw in struct.iter_unpack(">I16s", disc.read("audio/data/Streams.bin"))]
    files = {f[8:].rsplit(".", 1)[0].lower(): f for f in disc.files if f.startswith("streams/")}
    absent = sorted(set(names) - set(files))
    extra = sorted(set(files) - set(names))
    print(f"{len(files)} files; {len(names)} entries in audio/data/Streams.bin; {len(set(names) & set(files))} files have an entry")
    print(f"entries without a file ({len(absent)}):", ", ".join(absent))
    print(f"files without an entry ({len(extra)}, {sum(disc.files[files[f]][1] for f in extra)} bytes):", ", ".join(extra))


# ---------------------------------------------------------------- Dinosaur Planet

DP_NAMES = """AUDIO.tab AUDIO.bin SFX.tab SFX.bin AMBIENT.tab AMBIENT.bin MUSIC.tab MUSIC.bin MPEG.tab MPEG.bin MUSICACTIONS.bin
CAMACTIONS.bin LACTIONS.bin ANIMCURVES.bin ANIMCURVES.tab OBJSEQ2CURVE.tab FONTS.bin CACHEFONTSTAB.bin CACHEFONTSTEX.bin
GAMETEXT.bin GAMETEXT.tab globalmap.bin TABLES.bin TABLES.tab SCREENS.bin SCREENS.tab SKYANIM.bin SKYANIM.tab VOXMAP.tab
VOXMAP.bin WARPTAB.bin MAPS.bin MAPS.tab MAPINFO.bin MAPSETUP.ind MAPSETUP.tab TEX1.bin TEX1.tab TEXTABLE.bin TEX0.bin TEX0.tab
BLOCKS.bin BLOCKS.tab TRKBLK.tab HITS.bin HITS.tab MODELS.tab MODELS.bin MODELIND.bin MODANIM.TAB MODANIM.BIN ANIM.TAB ANIM.BIN
AMAP.TAB AMAP.BIN BITTABLE.bin WEAPONDATA.bin VOXOBJ.tab VOXOBJ.bin MODLINES.bin MODLINES.tab SAVEGAMES.bin SAVEGAMES.tab
OBJSEQ.bin OBJSEQ.tab OBJECTS.tab OBJECTS.bin OBJINDEX.bin OBJEVENTS.bin OBJHITS.bin DLLS.bin DLLS.tab DLLSIMPORTTAB.bin
ENVFXACTIONS.bin""".split()
DP_TABLE = 0xA4970      # file count, offsets; the files follow


def dp_files(rom):
    count = struct.unpack_from(">I", rom, DP_TABLE)[0]
    if count != len(DP_NAMES):
        raise SystemExit("not the Dinosaur Planet ROM of December 2000 (.z64)")
    offsets = struct.unpack_from(f">{count + 1}I", rom, DP_TABLE + 4)
    base = DP_TABLE + 4 * (count + 2)
    base = (base + 15) & ~15
    return {n: rom[base + offsets[i]:base + offsets[i + 1]] for i, n in enumerate(DP_NAMES)}


def table(data):
    t = words(data[:len(data) // 4 * 4])
    return t[:t.index(0xFFFFFFFF)] if 0xFFFFFFFF in t else t


def pieces(tab, data):
    t = table(tab)
    return [data[a:b] for a, b in zip(t, t[1:]) if b > a]


def coverage(ours, theirs):
    """Share of the 16-byte lines of `ours` that occur in `theirs` at a 4-byte boundary; plain lines are left out."""
    known = {theirs[i:i + 16] for i in range(0, len(theirs) - 15, 4)}
    lines = [x for x in (ours[i:i + 16] for i in range(0, len(ours) - 15, 16)) if len(set(x)) > 3]
    return sum(x in known for x in lines) / len(lines) if lines else None


def n64_dlls(data):
    """N64 modules start on 16 bytes: header size, data and read-only data offsets (or FFFFFFFF), number of functions."""
    starts = []
    for i in range(0, len(data) - 31, 16):
        size, a, b, n, zero = struct.unpack_from(">3I2H", data, i)
        if zero == 0 and n < 200 and size == 0x20 + 4 * n and all(v == 0xFFFFFFFF or v < 0x40000 for v in (a, b)):
            starts.append((i, size, min(a, b), n))
    return [data[i + size:i + end] if end < 0x40000 else data[i + size:z]
            for (i, size, end, n), z in zip(starts, [s[0] for s in starts[1:]] + [len(data)])]


def without_addresses(code):
    out = []
    for v in words(code[:len(code) // 4 * 4]):
        kind = v >> 26
        out.append(v if kind == 0 else v & 0xFC000000 if kind in (2, 3) else v & 0xFFFF0000)
    return tuple(out)


def cmd_dinosaur_planet(disc, args):
    if not args.rom:
        raise SystemExit("--rom ROM is needed (Dinosaur Planet, .z64)")
    dp = dp_files(Path(args.rom).read_bytes())
    heading("Files with the same name")
    for n in DP_NAMES:
        a, b = dp[n], disc.read(n)
        if not a:
            state = "empty in the ROM"
        elif b[:len(a)] == a and not any(b[len(a):]):
            state = "IDENTICAL"
        elif max(len(a), len(b)) < 4_200_000:
            c = coverage(b, a)
            state = "no usable lines" if c is None else f"{100 * c:.0f} % of the disc file is in the ROM file"
        else:
            state = "compared below"
        print(f"{n:20} ROM {len(a):9} disc {len(b):9}  {state}")
    heading("Sound banks, piece by piece")
    for n in ("MPEG", "AUDIO", "SCREENS"):
        a, b = pieces(dp[n + ".tab"], dp[n + ".bin"]), pieces(disc.read(n + ".tab"), disc.read(n + ".bin"))
        sa, sb = set(a), set(b)
        print(f"{n}: ROM {len(a)}, disc {len(b)}; disc entries also in the ROM {sum(x in sa for x in b)}, only on the disc "
              f"{[i for i, x in enumerate(b) if x not in sa][:60]}, only in the ROM {[i for i, x in enumerate(a) if x not in sb][:60]}")
    a, b = pieces(dp["SFX.tab"], dp["SFX.bin"]), pieces(disc.read("SFX.tab"), disc.read("SFX.bin"))
    print("SFX:", [(len(x), len(y), f"{100 * coverage(y, x):.1f} %") for x, y in zip(a, b)])
    heading("N64 program modules (DLLS.bin)")
    a, b = n64_dlls(dp["DLLS.bin"]), n64_dlls(disc.read("DLLS.bin"))
    ia, ib = [without_addresses(x) for x in a], [without_addresses(x) for x in b]
    sa, sia, sib = set(a), set(ia), set(ib)
    print(f"ROM {len(a)}, disc {len(b)}; disc modules with byte-identical code {sum(x in sa for x in b)}, "
          f"identical apart from addresses {sum(x in sia for x in ib)}; ROM modules not found again {sum(x not in sib for x in ia)}")
    strings = lambda d: {x.decode() for x in re.findall(rb"[ -~]{8,}", d) if len(re.findall(rb"[A-Za-z]{3,}", x)) > 1}  # noqa: E731
    print("strings only in the disc's modules:", sorted(strings(disc.read("DLLS.bin")) - strings(dp["DLLS.bin"])))
    print("strings only in the ROM's modules:", sorted(strings(dp["DLLS.bin"]) - strings(disc.read("DLLS.bin")))[:60])
    heading("Object definitions")
    old = [(text(x[0x5F:0x6E]), struct.unpack_from(">H", x, 0x58)[0]) for x in pieces(dp["OBJECTS.tab"], dp["OBJECTS.bin"])]
    new = read_defs(disc)
    on, nn = {x for x, _ in old}, {x["name"] for x in new}
    print(f"ROM {len(old)} definitions, {len(on)} names; disc {len(new)}, {len(nn)} names; in both {len(on & nn)}")
    print("only in the ROM:", ", ".join(sorted(on - nn)))
    print("only on the disc:", ", ".join(sorted(nn - on)))
    heading("Maps by number")
    info = dp["MAPINFO.bin"]
    was = [text(info[i:i + 28]) for i in range(0, len(info), 32)]
    now = [m["name"] for m in read_maps(disc)]
    for i in range(75):
        print(f"{i:3} {was[i] if i < len(was) else '-':30} {now[i]}")
    heading("Text (GAMETEXT.bin)")
    lines = lambda d: {x.decode() for x in re.findall(rb"[ -~]{5,}(?=\0)", d) if re.search(rb"[A-Za-z]{3}", x)}  # noqa: E731
    a, b = lines(dp["GAMETEXT.bin"]), lines(disc.read("GAMETEXT.bin"))
    print(f"ROM {len(a)} different lines, disc {len(b)}, in both {len(a & b)}")
    print("only on the disc:", sorted(b - a)[:80])
    print("only in the ROM:", sorted(a - b)[:80])


# ---------------------------------------------------------------- Diddy Kong Racing

DKR_ASSETS = 0xECB60     # us_v77: count, count + 1 offsets, banks
PIXEL_BITS = (32, 16, 8, 4, 16, 8, 4, 4)


def dkr_banks(rom):
    """The asset banks of a version 7.7 USA ROM in either byte order."""
    if rom[:4] == b"\x37\x80\x40\x12":
        swapped = bytearray(rom)
        swapped[0::2], swapped[1::2] = rom[1::2], rom[0::2]
        rom = bytes(swapped)
    count = struct.unpack_from(">I", rom, DKR_ASSETS)[0]
    if count != 50:
        raise SystemExit("not a Diddy Kong Racing USA 7.7 ROM")
    base = DKR_ASSETS + 4 * (count + 2)
    offsets = struct.unpack_from(f">{count + 1}I", rom, DKR_ASSETS + 4)
    return [rom[base + x:base + y] for x, y in zip(offsets, offsets[1:])]


def rare_unzip(data):
    """Little-endian size, 09, raw deflate."""
    return zlib.decompressobj(-15).decompress(data[5:])


def dkr_texture(entry):
    """(width, height, format, pixels as stored) of the first frame."""
    if len(entry) > 0x25 and entry[0x24] == 9 and int.from_bytes(entry[0x20:0x24], "little") < 0x10000:
        try:
            entry = rare_unzip(entry[0x20:])
        except zlib.error:
            pass
    w, h, kind = entry[0], entry[1], entry[2] & 15
    size = (w * PIXEL_BITS[kind] + 63) // 64 * 8 * h if kind < 8 else 0
    return w, h, kind, entry[0x20:0x20 + size]


def cmd_diddy_kong_racing(disc, args):
    rom = dkr_banks(Path(args.rom).read_bytes()) if args.rom else None
    get = lambda n: disc.read(n)  # noqa: E731

    heading("TEX.bin")
    ours = [dkr_texture(x) for x in pieces(get("TEX.tab"), get("TEX.bin"))]
    good = sum(1 for w, h, k, p in ours if w and h and k < 8 and p)
    print(f"{len(ours)} textures, {good} with a complete header and pixels")
    if rom:
        theirs = [dkr_texture(x) for i in (2, 4) for x in pieces(rom[i + 1], rom[i])]
        known = set(theirs)
        same = [i for i, x in enumerate(ours) if x in known]
        print(f"ROM {len(theirs)}; stored pixels identical {len(same)}: 2D {sum(i < 452 for i in same)} of 452, "
              f"3D {sum(i >= 452 for i in same)} of {len(ours) - 452}")

    heading("FRONTTEXT.bin")
    tab, data = words(get("FRONTTEXT.tab")), get("FRONTTEXT.bin")
    count, starts = tab[0], [x for x in tab[1:] if x != 0xFFFFFFFF]

    def menu(tab, data, count):
        out = []
        for start in tab:
            rows = struct.unpack_from(f">{count}I", data, start) if start + 4 * count <= len(data) else ()
            out.append([data[start + r:data.index(b"\0", start + r)] if 0 < r < len(data) - start else None for r in rows])
        return out
    a = menu(starts, data, count)
    print(f"{count} strings each; stored per language {[sum(x is not None for x in lang) for lang in a]}")
    if rom:
        t = words(rom[9])
        b = menu([x for x in t[1:] if x != 0xFFFFFFFF], rom[8], t[0])
        for n, x, y in zip(("English", "French", "German"), a, b):
            print(f"{n}: different from the ROM {[i for i, (p, q) in enumerate(zip(x, y)) if p != q]}")

    heading("TRACKS.bin")
    models = [rare_unzip(x) for x in pieces(get("TRACKS.tab"), get("TRACKS.bin"))]
    levels = [rare_unzip(x) for x in pieces(rom[26], rom[27])] if rom else []
    for i, m in enumerate(models):
        count, parts = struct.unpack_from(">2h", m, 0x18)
        segments = struct.unpack_from(">I", m, 4)[0]
        runs, faces = [], 0
        for at in range(segments, segments + 0x64 * parts, 0x64):
            v, nv, nt = struct.unpack_from(">I", m, at)[0], *struct.unpack_from(">2h", m, at + 0x1C)
            runs.append(m[v:v + 10 * nv])
            faces += nt
        found = [n for n, x in enumerate(levels) if all(r in x for r in runs)]
        print(f"model {i}: {parts} segments, {sum(map(len, runs)) // 10} vertices, {faces} triangles, {count} textures"
              + (f"; all vertices found in level model {found or 'none'}" if rom else ""))

    heading("PARTICLES.bin, TRIGGERS.bin, WEATHERTEX.bin")
    for name, size, bank in (("PARTICLES", 24, 41), ("TRIGGERS", 160, 43)):
        x = get(name + ".bin")
        rows = [x[i:i + size] for i in range(0, len(x), size)]
        line = f"{name}: {len(x)} bytes, {len(rows)} entries of {size}"
        if rom:
            r = [rom[bank][i:i + size] for i in range(0, len(rom[bank]), size)]
            line += f"; ROM {len(r)}, identical at the same number {sum(p == q for p, q in zip(rows, r))}, anywhere {sum(p in r for p in rows)}"
        print(line)
    print("WEATHERTEX:", [v for v in words(get("WEATHERTEX.bin")) if v != 0xFFFFFFFF])


# ---------------------------------------------------------------- pictures

def cmd_storyboard(disc, args):
    """STORYBOARD.bin: size and 09, raw deflate; u16 width, u16 height, 3 bits per pixel, lowest bits first, 7 = white."""
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    entries = pieces(disc.read("STORYBOARD.tab"), disc.read("STORYBOARD.bin"))
    for i, raw in enumerate(entries):
        data = rare_unzip(raw)
        w, h = struct.unpack_from(">2H", data)
        groups = (int.from_bytes(data[p:p + 3], "little") for p in range(4, 4 + w * h * 3 // 8, 3))
        pixels = bytes((g >> 3 * k & 7) * 255 // 7 for g in groups for k in range(8))
        (out / f"{i:02d}.pgm").write_bytes(f"P5 {w} {h} 255\n".encode() + pixels)
    print(f"{len(entries)} pictures written to {out}")


def cmd_default_dol(disc, args):
    """What default.dol, the older program on the disc, says about itself; with --names its source file names."""
    old, new = disc.read("default.dol"), main_dol(disc).data
    stamp = rb"\d\d/\d\d/\d\d \d\d:\d\d"
    name = rb"(?<=\0)[A-Za-z][\w/]{2,40}\.c(?=\0)"
    for label, dol in (("default.dol", old), ("main.dol", new)):
        found = sorted({x.decode() for x in re.findall(name, dol)})
        print(label, "size", len(dol), "build stamp", re.search(stamp, dol)[0].decode(), "source file names", len(found))
        if args.names:
            print("  " + ", ".join(found))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--disc", help="disc image (.iso, .gcm) or extracted folder")
    sub = ap.add_subparsers(dest="command", required=True)
    commands = {"files": cmd_files, "maps": cmd_maps, "objects": cmd_objects, "text": cmd_text,
                "dinosaur-planet": cmd_dinosaur_planet, "diddy-kong-racing": cmd_diddy_kong_racing,
                "storyboard": cmd_storyboard, "default-dol": cmd_default_dol}
    for name in commands:
        p = sub.add_parser(name)
        if name == "maps":
            p.add_argument("--all", action="store_true", help="also list the maps without anything unusual")
        if name in ("dinosaur-planet", "diddy-kong-racing"):
            p.add_argument("--rom", help="your own ROM", required=name == "dinosaur-planet")
        if name == "storyboard":
            p.add_argument("out", help="folder for the pictures")
        if name == "default-dol":
            p.add_argument("--names", action="store_true", help="also list the source file names")
    args = ap.parse_args()
    commands[args.command](find_disc(args.disc), args)


if __name__ == "__main__":
    main()
