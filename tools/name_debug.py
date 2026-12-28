#!/usr/bin/env python3
"""Names functions, source files and data of the leftover debug executable (files/default.dol, GSAJ01_E3_DBG).

    python3 tools/name_debug.py [path/to/default.dol]     print a summary
    python3 tools/name_debug.py [path] --write            update config/ and symbols/ for GSAJ01_E3_DBG
    python3 tools/name_debug.py [path] --tree             print the recovered source tree as a Markdown table

Without a path the DOL is the one that the build extracts from the disc image. Everything is read from the DOL of the user;
only names that a person chose (the tables in name_debug_tables.txt) are stored here.

How a function gets a source file (nothing is assigned when these do not decide it):
  assert      it passes its file name to an assert, panic, allocation or sound call
  literal     it shares a floating point constant or string literal with such a function. The compiler keeps one pool of
              literals per source file and the linker keeps the pools in link order, so everything between two users of one
              literal is one source file
  dll         it is an entry of the same DLL descriptor (tables of init, release and exports)
  local       it lies after the last export of a DLL and before the first function of the next one, and is only called from
              that DLL. Nearly all DLLs start with their first descriptor entry, so it cannot belong to the next file
  library     hand-made ranges of the Dolphin SDK, from the order of its functions and the names in their messages
An existing name in symbols.txt is never changed unless it is automatic (fn_, lbl_) or was made by this script earlier.
"""
import argparse
import bisect
import collections
import csv
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "GSAJ01_E3_DBG"
CONFIG = ROOT / "config" / VERSION
TSV = ROOT / "symbols" / VERSION / "functions.tsv"
TABLES = Path(__file__).with_name("name_debug_tables.txt")
DLL_TABLE, DLL_COUNT = 0x802E8B60, 764
R13, R2 = 0x8039E700, 0x803A21A0
FIRST_OBJECT_DLL = 208
TEXT_START = 0x80006CC0  # code below this address is in .init
KEPT = "signature or hand name"  # evidence of the names that this script did not choose
AUTO = re.compile(r"^(fn|lbl)_[0-9A-F]{8}$")
SYMBOL = re.compile(r"^(\S+) = (\S+?):0x([0-9A-F]+); // type:(\w+)(?: size:0x([0-9A-F]+))?(.*)$")
FILE = re.compile(r"^(?:.*/)?([A-Za-z0-9_]+\.c)\s*$")
CALL_CLOBBERED = (0, *range(3, 13))
# One object file that holds the code of two source files: its functions share one literal pool, but assert under both names,
# so one of the files includes the other. Which one does is not known; the object is filed under the first name.
INCLUDED = {"track_dolphin.c": "track.c"}
OBJECT_EXPORTS = {
    3: ("setup", "Sets up a new {o} from its placement data; called when the object is created."),
    4: ("control", "Runs the main per-frame logic of {o}."),
    5: ("update", "Runs the second per-frame step of {o}, after all objects have had their main step."),
    6: ("draw", "Draws {o}."),
    7: ("free", "Releases what {o} holds; called when the object is removed."),
    8: ("getFlags", "Returns the setup flags of {o}, which the engine asks for before it creates the model."),
    9: ("getDataSize", "Returns the size of the private data block of {o}."),
}


def signed(x):
    return x - 0x10000 if x & 0x8000 else x


class Dol:
    def __init__(self, data):
        self.data = data
        h = struct.unpack(">64I", data[:256])
        self.sections = [(h[18 + i], h[36 + i], h[i], i < 7) for i in range(18) if h[36 + i]]
        self.bss = (h[54], h[54] + h[55])

    def offset(self, address):
        for base, size, start, _ in self.sections:
            if base <= address < base + size:
                return address - base + start
        return None

    def is_text(self, address):
        return any(t and b <= address < b + n for b, n, _, t in self.sections)

    def is_data(self, address):
        return self.offset(address) is not None and not self.is_text(address)

    def is_address(self, address):
        return self.offset(address) is not None or self.bss[0] <= address < self.bss[1]

    def u32(self, address):
        o = self.offset(address)
        return None if o is None or o + 4 > len(self.data) else struct.unpack_from(">I", self.data, o)[0]

    def string(self, address, minimum=1):
        if not self.is_data(address):
            return None
        o = self.offset(address)
        raw = self.data[o:self.data.find(b"\0", o)]
        if not minimum <= len(raw) <= 1000 or not all(32 <= c < 127 or c in (9, 10, 13) for c in raw):
            return None
        return raw.decode("ascii")


# Register dataflow: a straight pass over each function that follows constant addresses.
LOADS = {32: 4, 33: 4, 34: 1, 35: 1, 40: 2, 41: 2, 42: 2, 43: 2, 48: "f", 49: "f", 50: "d", 51: "d"}
STORES = {36: 4, 37: 4, 38: 1, 39: 1, 44: 2, 45: 2, 52: "f", 53: "f", 54: "d", 55: "d"}
INDEXED = {23: 4, 55: 4, 87: 1, 119: 1, 279: 2, 311: 2, 343: 2, 375: 2, 151: 4, 183: 4, 215: 1, 247: 1, 407: 2, 439: 2,
           535: "f", 567: "f", 599: "d", 631: "d", 663: "f", 695: "f", 727: "d", 759: "d"}
FORM_A = {24, 26, 28, 60, 124, 284, 316, 412, 476, 536, 792, 824, 922, 954}


def scan(dol, start, size):
    """Lists (pc, 'ref', address), (pc, 'mem', address, width), (pc, 'near', base, width), (pc, 'call', target, args) and
    (pc, 'escape', address): an address that is stored or returned, so that other code may use it."""
    r, near, out = {13: R13, 2: R2}, {}, []

    def kill(reg):
        r.pop(reg, None)
        near.pop(reg, None)

    for pc in range(start, start + size, 4):
        w = dol.u32(pc)
        op, rd, ra, rb, im = w >> 26, (w >> 21) & 31, (w >> 16) & 31, (w >> 11) & 31, w & 0xFFFF
        if op in (14, 15):
            add = signed(im) << (16 if op == 15 else 0)
            if ra == 0:
                kill(rd)
                r[rd] = add & 0xFFFFFFFF
            elif ra in r:
                value = (r[ra] + add) & 0xFFFFFFFF
                kill(rd)
                r[rd] = value
                if op == 14:
                    out.append((pc, "ref", value))
            elif ra in near and op == 14:
                base = near[ra]
                kill(rd)
                near[rd] = base
            else:
                kill(rd)
        elif op == 24 and w != 0x60000000:
            value = r[rd] | im if rd in r else None
            kill(ra)
            if value is not None:
                r[ra] = value
                out.append((pc, "ref", value))
        elif op in LOADS or op in STORES:
            width = LOADS.get(op) or STORES[op]
            if op == 36 and (rd in r or rd in near):
                out.append((pc, "escape", near[rd] if rd in near else r[rd]))
            if ra in r and ra:
                out.append((pc, "mem", (r[ra] + signed(im)) & 0xFFFFFFFF, width))
            elif ra in near:
                out.append((pc, "near", near[ra], width))
            if op in LOADS and op < 48:
                kill(rd)
            if op & 1:
                kill(ra)
        elif op in (46, 47):
            if op == 46:
                for k in range(rd, 32):
                    kill(k)
        elif op == 18:
            offset = w & 0x3FFFFFC
            offset -= 0x4000000 if offset & 0x2000000 else 0
            out.append((pc, "call" if w & 1 else "jump", (offset if w & 2 else pc + offset) & 0xFFFFFFFF,
                        {k: r[k] for k in range(3, 11) if k in r}))
            if w & 1:
                for k in CALL_CLOBBERED:
                    kill(k)
        elif w == 0x4E800020 and (3 in r or 3 in near):
            out.append((pc, "escape", near[3] if 3 in near else r[3]))
        elif op == 19 and w & 1:
            out.append((pc, "call", None, {k: r[k] for k in range(3, 11) if k in r}))
            for k in CALL_CLOBBERED:
                kill(k)
        elif op == 31:
            xo = (w >> 1) & 0x3FF
            if xo == 444:  # mr
                value, base = (r.get(rd), near.get(rd)) if rd == rb else (None, None)
                kill(ra)
                if value is not None:
                    r[ra] = value
                elif base is not None:
                    near[ra] = base
            elif xo in INDEXED:
                bases = [r[x] for x in (ra, rb) if x in r and dol.is_address(r[x])] + [near[x] for x in (ra, rb) if x in near]
                if len(bases) == 1:
                    out.append((pc, "near", bases[0], INDEXED[xo]))
                if xo == 151 and (rd in r or rd in near):
                    out.append((pc, "escape", near[rd] if rd in near else r[rd]))
                if xo < 512 and xo not in (151, 183, 215, 247, 407, 439):
                    kill(rd)
            elif xo & 0x1FF == 266:  # add
                bases = [r[x] for x in (ra, rb) if x in r and dol.is_address(r[x])] + [near[x] for x in (ra, rb) if x in near]
                kill(rd)
                if len(bases) == 1:
                    near[rd] = bases[0]
            elif xo in FORM_A:
                kill(ra)
            elif xo not in (0, 32, 467, 146, 598, 86, 54, 470, 982, 1014, 278, 246):
                kill(rd)
        elif op in (7, 8, 12, 13):
            kill(rd)
        elif op in (20, 21, 23, 25, 26, 27, 28, 29):
            kill(ra)
    return out


class Unit:
    def __init__(self, first, last):
        self.first, self.last, self.base = first, last, first
        self.file = None      # name of the source file
        self.original = False  # the name comes from the executable
        self.dll = None
        self.lines = []
        self.how = ""
        self.path = self.prefix = self.given_path = None
        self.included = []


class Program:
    def __init__(self, dol):
        self.dol = dol
        self.lines = (CONFIG / "symbols.txt").read_text(encoding="utf-8").splitlines()
        self.functions, self.sizes, self.names, self.objects = [], {}, {}, []
        for line in self.lines:
            m = SYMBOL.match(line)
            if not m:
                continue
            address = int(m[3], 16)
            if m[4] == "function":
                self.functions.append(address)
                self.sizes[address], self.names[address] = int(m[5] or "0", 16), m[1]
            elif m[4] == "object":
                self.objects.append((address, int(m[5] or "0", 16), m[1], m[2], m[6]))
        self.functions.sort()
        self.objects.sort()
        self.index = {a: i for i, a in enumerate(self.functions)}
        self.events = [scan(dol, a, self.sizes[a]) for a in self.functions]
        self.callers = [set() for _ in self.functions]
        for i, events in enumerate(self.events):
            for e in events:
                if e[1] in ("call", "jump") and e[2] in self.index:
                    self.callers[self.index[e[2]]].add(i)
        self.read_tables()
        self.read_dlls()
        self.read_evidence()
        self.find_units()

    def read_tables(self):
        self.library, self.known, self.aligned, self.merged, self.basis, self.wider = [], {}, {}, {}, {}, []
        section = None
        for line in TABLES.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                section = line.strip("[]")
            elif section == "library" and line.startswith("@"):
                p = line.split()
                self.library.append((p[1], int(p[2], 16), int(p[3], 16), len(p) < 5))
            elif section in ("library", "game"):
                address, rest = line.split(" ", 1)
                name, text, basis = (rest.split("|") + ["", ""])[:3]
                self.known[int(address, 16)] = (name, text, section)
                if basis:
                    self.basis[int(address, 16)] = basis
            elif section == "ranges":
                p = line.split()
                self.library.append((p[0], int(p[1], 16), int(p[2], 16), p[3] == "original"))
            elif section == "extend":
                p = line.split()
                self.wider.append((p[0], int(p[1], 16), int(p[2], 16)))
            elif section == "objects":
                p = line.split()
                self.merged[int(p[0], 16)] = (int(p[1]), p[2], p[3])
            elif section == "dlls":
                p = line.split("\t")
                self.aligned[int(p[0], 16)] = (int(p[1], 16), p[2], p[3])

    def read_dlls(self):
        """Descriptor: three zero words, u16 (number of entries after this one, minus one), u16 0, then init, release, 0, exports."""
        self.dlls = {}
        for i in range(DLL_COUNT):
            descriptor = self.dol.u32(DLL_TABLE + 4 * i)
            if not descriptor:
                continue
            count = self.dol.u32(descriptor + 12) >> 16
            entries = [self.dol.u32(descriptor + 16 + 4 * k) for k in range(count + 1)]
            self.dlls[i] = (descriptor, [e if e in self.index else None for e in entries])

    def read_evidence(self):
        self.file_of, self.assert_lines, self.strings = {}, collections.defaultdict(list), []
        for i, events in enumerate(self.events):
            strings = []
            for e in events:
                if e[1] in ("ref", "mem"):
                    s = self.dol.string(e[2], 4)
                    if s:
                        strings.append(s)
                if e[1] != "call":
                    continue
                for reg, value in sorted(e[3].items()):
                    s = self.dol.string(value, 4)
                    m = s and FILE.match(s)
                    if m:
                        self.file_of.setdefault(i, m[1])
                        if 0 < e[3].get(reg + 1, 0) < 20000:
                            self.assert_lines[i].append(e[3][reg + 1])
            self.strings.append(list(dict.fromkeys(strings)))

    def find_units(self):
        n = len(self.functions)
        join = [False] * n  # join[i]: function i and i + 1 are in one source file
        users = collections.defaultdict(set)
        for i, events in enumerate(self.events):
            if i < 12:
                continue
            for e in events:
                if e[1] in ("ref", "mem") and 0x8039A1A0 <= e[2] < 0x803A4180:
                    users[e[2]].add(i)
                elif e[1] == "ref" and 0x802D0D60 <= e[2] < 0x80325D20 and self.dol.string(e[2], 5):
                    users[e[2]].add(i)
        for address, u in users.items():
            if len(u) > 1 and max(u) - min(u) < 400:
                join[min(u):max(u)] = [True] * (max(u) - min(u))
        dll_at = {}
        for d, (_, entries) in self.dlls.items():
            ids = sorted(self.index[e] for e in entries if e)
            if ids and ids[-1] - ids[0] < 250:
                join[ids[0]:ids[-1]] = [True] * (ids[-1] - ids[0])
                for k in range(ids[0], ids[-1] + 1):
                    dll_at[k] = d
        # One message with the name of a file that no assert contradicts.
        message = re.compile(r"^\W*(?:ERROR:|Error: |\d+: )?\s*(?:track/|objects/|game/)?"
                             r"(audio|curves|track|intersect|gameplay|newshadows|objects|anim|objhits|expgfx)\.c\b")
        by_message = {}
        for i, strings in enumerate(self.strings):
            for s in strings:
                m = message.match(s)
                if m and i not in self.file_of:
                    by_message[i] = m[1] + ".c"
        units, i = [], 0
        while i < n:
            j = i
            while j < n - 1 and join[j]:
                j += 1
            u = Unit(i, j)
            names = [self.file_of[k] for k in range(i, j + 1) if k in self.file_of]
            u.included = sorted(set(names) & set(INCLUDED))
            names = [INCLUDED.get(x, x) for x in names]
            soft = [by_message[k] for k in range(i, j + 1) if k in by_message]
            assert len(set(names)) <= 1, (hex(self.functions[i]), set(names))
            u.dll = next((dll_at[k] for k in range(i, j + 1) if k in dll_at), None)
            u.how = "assert" if names else "message" if soft else "dll" if u.dll else ""
            u.file, u.original = (names or soft or [None])[0], bool(names or soft)
            units.append(u)
            i = j + 1
        # Hand-made ranges replace whatever they cover.
        for name, start, end, original in self.library:
            a, b = self.index[start], bisect.bisect_left(self.functions, end) - 1
            inside = [u for u in units if u.last >= a and u.first <= b]
            assert inside[0].first >= a and inside[-1].last <= b, (name, hex(start))
            path, name = name if "/" in name else None, name.rsplit("/", 1)[-1]
            assert all(u.file in (None, name) for u in inside), (name, [u.file for u in inside])
            assert not original or any(name in self.strings[i] for i in range(a, b + 1)), name
            new = Unit(a, b)
            new.file, new.original, new.how, new.given_path = name, original, "library", path
            units = [u for u in units if u not in inside] + [new]
        units.sort(key=lambda u: u.first)
        # Two parts of one file with nothing known in between.
        merged = []
        for u in units:
            if u.file or u.dll is not None:
                k = len(merged) - 1
                while k >= 0 and not merged[k].file and merged[k].dll is None:
                    k -= 1
                if k >= 0 and u.file and merged[k].file == u.file and None in (merged[k].dll, u.dll) and u.how != "library":
                    v = merged[k]
                    v.last, v.dll = u.last, v.dll if v.dll is not None else u.dll
                    v.original |= u.original
                    del merged[k + 1:]
                    continue
            merged.append(u)
        # Functions after the last export of a DLL.
        units = merged
        for k, u in enumerate(units):
            if u.dll is None or u.how == "library":
                continue
            m = k + 1
            while m < len(units) and units[m].dll is None and units[m].how != "library":
                m += 1
            if m < len(units) and (units[m].dll is None or self.dlls[units[m].dll][1][0] != self.functions[units[m].first]):
                continue
            rest = [i for v in units[k + 1:m] for i in range(v.first, v.last + 1)]
            names = {v.file for v in units[k + 1:m] if v.file}
            if len(names | ({u.file} if u.file else set())) > 1:
                continue
            end = u.last
            for i in rest:  # accepted up to the first function that something else calls, unless its file name decides
                later = any(x >= i and x in self.file_of for x in rest)
                if not later and any(not (u.first <= c <= end or c in rest) for c in self.callers[i]):
                    break
                end = i
            u.last = end
            if names and not u.file:
                u.file, u.original, u.how = names.pop(), True, "assert"
            for v in units[k + 1:m]:
                if v.first <= end:
                    v.first = max(v.first, end + 1)
        units = [u for u in units if u.first <= u.last]
        # Hand-made wider limits of files found above. The numbers in the names of their functions still count from the old start.
        for name, start, end in self.wider:
            a, b = self.index[start], bisect.bisect_left(self.functions, end) - 1
            u, = [u for u in units if u.last >= a - 1 and u.first <= b + 1 and name in (u.file, f"dll_{u.dll or 0:03X}.c")]
            u.first, u.last = min(u.first, a), max(u.last, b)
            for v in units[:]:
                if v is not u and v.first <= u.last and v.last >= u.first:
                    assert not v.file and v.dll is None, (name, v.file, v.dll)
                    rest = [Unit(x, y) for x, y in ((v.first, u.first - 1), (u.last + 1, v.last)) if x <= y]
                    k = units.index(v)
                    units[k:k + 1] = rest
        self.units = sorted(units, key=lambda u: u.first)
        counts = collections.Counter(u.file for u in self.units if u.file)
        for u in self.units:
            u.lines = [x for i in range(u.first, u.last + 1) if self.file_of.get(i) not in INCLUDED for x in self.assert_lines.get(i, ())]
            firsts = [min(self.assert_lines[i]) for i in range(u.first, u.last + 1) if self.assert_lines.get(i) and self.file_of.get(i) not in INCLUDED]
            if u.how != "library" and firsts != sorted(firsts):  # line numbers rise with the address inside a file
                print(f"line numbers fall in {u.file}: {firsts}", file=sys.stderr)
            if u.dll is not None:
                u.prefix = f"dll_{u.dll:03X}"
                if u.file:
                    u.path = f"dll/{u.dll:03X}/{u.file}"
                    u.prefix = u.file[:-2] + (f"_{u.dll:03X}" if counts[u.file] > 1 else "")
                else:
                    u.file = f"dll_{u.dll:03X}.c"
                    u.path = f"dll/{u.dll:03X}/{u.file}"
            elif u.file:
                stem = u.file[:-2]
                u.prefix = stem
                u.path = u.given_path or ("dolphin/" if u.how == "library" and u.first < 1000 else "musyx/" if 1000 <= u.first < 1247 else "") + u.file
        self.unit_of = {i: u for u in self.units if u.path for i in range(u.first, u.last + 1)}

    # Names and descriptions

    def trivial(self, i):
        """What a function of one or two instructions does, or None."""
        a, size = self.functions[i], self.sizes[self.functions[i]]
        w = [self.dol.u32(a + k) for k in range(0, min(size, 16), 4)]
        if not w or w[-1] != 0x4E800020 or size > 12:
            return None
        if size == 4:
            return "Does nothing."
        op, rd, ra, im = w[0] >> 26, (w[0] >> 21) & 31, (w[0] >> 16) & 31, w[0] & 0xFFFF
        base = {13: R13, 2: R2}.get(ra)
        kinds = {32: "32-bit value", 34: "byte", 40: "unsigned 16-bit value", 42: "signed 16-bit value", 48: "float",
                 36: "32-bit value", 38: "byte", 44: "16-bit value", 52: "float"}
        if size == 8:
            if op == 14 and ra == 0 and rd == 3:
                return f"Always returns {signed(im)}." if abs(signed(im)) < 10 else f"Always returns {signed(im)} (0x{im:X})."
            if op in kinds and base is not None:
                where = f"at 0x{(base + signed(im)) & 0xFFFFFFFF:08X}"
                if op in (32, 34, 40, 42) and rd == 3 or op == 48 and rd == 1:
                    return f"Returns the global {kinds[op]} {where}."
                if op in (36, 38, 44) and rd == 3 or op == 52 and rd == 1:
                    return f"Stores its argument in the global {kinds[op]} {where}."
            if op in (32, 34, 40, 42) and ra == 3 and rd == 3:
                return f"Returns the {kinds[op]} at offset 0x{im:X} of its argument."
            if op in (36, 38, 44) and ra == 3 and rd == 4:
                return f"Stores its second argument in the {kinds[op]} at offset 0x{im:X} of its first."
        elif op == 15 and ra == 0 and rd == 3 and w[1] >> 16 == 0x3863:
            return f"Returns the address 0x{((im << 16) + signed(w[1] & 0xFFFF)) & 0xFFFFFFFF:08X}."
        elif op == 14 and w[0] >> 16 in (0x3800, 0x3860):
            op2, rs, rb, im2 = w[1] >> 26, (w[1] >> 21) & 31, (w[1] >> 16) & 31, w[1] & 0xFFFF
            if op2 in (36, 38, 44) and rs == rd and rb == 13:
                return f"Sets the global {kinds[op2]} at 0x{(R13 + signed(im2)) & 0xFFFFFFFF:08X} to {signed(im)}."
        return None

    def spelled(self, name):
        """The string of the function at hand that spells a name."""
        plain = re.sub(r"_(OSExi|OSSerial|GXDraw|CARD\w+)$", "", name)
        return lambda i: next((s for s in self.strings[i] if re.search(rf"\b{re.escape(plain)}\b", s)), None)

    def owner(self, u):
        if u.dll in self.aligned:
            main, name, grade = self.aligned[u.dll]
            if name and grade != "position":
                return f"{name} (DLL 0x{u.dll:03X})"
        return f"DLL 0x{u.dll:03X}" + (f" ({u.file})" if u.original else "")

    def name_functions(self):
        self.new, self.text, self.proof = {}, {}, {}
        self.descriptor_names = {u.dll: f"{u.prefix}_dll" for u in self.units if u.dll is not None}
        own = self.own_names()
        fixed = {a: n for a, n in self.names.items() if not AUTO.match(n) and a not in own}  # never renamed here
        taken = set(fixed.values())
        gx = re.compile(r"^'(GX\w+)' is not allowed between")
        call = re.compile(r"^(?:Warning: )?((?:MTX|VEC|DVD|OS|SI|VI|PAD|AR|AI|GX|DSP|__\w)\w*)(?:\(\)|:)\s")
        gx_names = collections.defaultdict(set)
        for i, strings in enumerate(self.strings[:self.index[0x80041254]]):
            for s in strings:
                m = gx.match(s) or call.match(s)
                if m:
                    gx_names[m[1]].add(i)
        by_string = {}
        for name, ids in gx_names.items():
            free = [i for i in ids if self.functions[i] not in self.known]
            if len(ids) == 1 and free:
                by_string.setdefault(free[0], []).append(name)

        def put(i, name, text, proof):
            a = self.functions[i]
            if a in fixed:
                if fixed[a] == name and text:
                    self.text[a] = text
                    self.proof[a] = KEPT + (", " + proof if proof.startswith("string: ") else "")
                return
            if name in taken or a in self.new:
                return
            taken.add(name)
            self.new[a], self.proof[a] = name, proof
            if text:
                self.text[a] = text

        for a, (name, text, section) in self.known.items():
            if a not in self.index:
                continue
            i = self.index[a]
            s = self.spelled(name)(i)
            if a in self.basis:
                proof = self.basis[a]
            elif s:
                proof = "string: " + s.strip()
            elif section == "library":
                proof = "library code: behaviour and place in its source file"
            else:
                proof = "string"
            put(i, name, text, proof)
        for i, names in sorted(by_string.items()):
            if len(names) == 1:
                s = next(s for s in self.strings[i] if names[0] in s)
                text = "Graphics library function; may not be called between GXBegin and GXEnd." if gx.match(s) else ""
                put(i, names[0], text, "string: " + s.strip())
        for u in self.units:
            if u.dll is None:
                continue
            who = self.owner(u)
            entries = self.dlls[u.dll][1]
            if u.dll >= FIRST_OBJECT_DLL:
                for k, (role, text) in OBJECT_EXPORTS.items():
                    if k < len(entries) and entries[k]:
                        put(self.index[entries[k]], f"{u.prefix}_{role}", text.format(o=who), f"DLL table entry 0x{u.dll:03X}, export {k - 2}")
            for k, role, text in ((0, "init", "Initialises {o}; called when the DLL is loaded."),
                                  (1, "release", "Shuts down {o}; called when the last user of the DLL is gone.")):
                if entries[k]:
                    put(self.index[entries[k]], f"{u.prefix}_{role}", text.format(o=who), f"DLL table entry 0x{u.dll:03X}, {role} slot")
        for u in self.units:
            if not u.path:
                continue
            for i in range(u.first, u.last + 1):
                number = f"{i - u.base:02X}" if i >= u.base else ""
                put(i, f"{u.prefix}_func{number}_{self.functions[i]:08X}", None, {
                    "library": f"in {u.file}"}.get(u.how, f"in {u.path}"))
        for i, a in enumerate(self.functions):
            t = self.trivial(i)
            if t:
                name = self.new.get(a, "")
                role = next((r for r in ("init", "release", "control", "update", "draw", "free") if name.endswith("_" + r)), None)
                if role and t == "Does nothing.":
                    t = f"Empty {role} function of {self.owner(self.unit_of[i])}."
                elif name.endswith("_getDataSize") or name.endswith("_getFlags"):
                    what = "private data size" if name.endswith("Size") else "setup flags"
                    t = f"Returns the {what} of {self.owner(self.unit_of[i])}: " + t.replace("Always returns ", "")
                elif a in self.text:
                    continue
                self.text[a] = t
                if a in fixed:
                    self.proof.setdefault(a, KEPT)
                self.proof.setdefault(a, "whole function decoded")

    def own_names(self):
        """Addresses whose current name was written by an earlier run, going by the evidence column of functions.tsv."""
        if not TSV.exists():
            return set()
        with TSV.open(encoding="utf-8", newline="") as f:
            rows = {int(r["address"], 16): r["name"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
                    if r["evidence"] and not r["evidence"].startswith(KEPT) and not r["evidence"].startswith("whole function")}
        mine = {a for a, n in self.names.items() if rows.get(a) == n}
        return mine | {a for a, n in self.names.items() if re.search(r"_func[0-9A-F]*_[0-9A-F]{8}$", n)}

    # Data

    def pieces(self, address, size):
        """Splits a pool of string literals: [(address, size, is_string)], or None when it is not one."""
        out, a, end = [], address, address + size
        while a < end:
            s = self.dol.string(a, 1)
            if s is None or a + len(s) >= end:
                return None
            stop = a + len(s) + 1
            out.append((a, len(s) + 1, True))
            a = (stop + 3) & ~3
            if any(self.dol.data[self.dol.offset(b)] for b in range(stop, min(a, end))):
                return None
            while a < end and self.dol.u32(a) == 0:
                a += 4
        return out

    def type_data(self):
        """New lists of (address, size, kind, name) for untyped objects. A kind needs one of these:
        the object is a DLL descriptor; it is a pool of nothing but text; it holds nothing but pointers and zeros; or all code
        that can reach it is known and reads every element, or an indexed element, at one width."""
        starts = [o[0] for o in self.objects]
        widths, escaped = collections.defaultdict(set), set()
        read, indexed = collections.defaultdict(set), set()

        def owner(address):
            k = bisect.bisect_right(starts, address) - 1
            return starts[k] if k >= 0 and address < starts[k] + max(self.objects[k][1], 1) else None

        for events in self.events:
            for e in events:
                if e[1] in ("mem", "near"):
                    widths[owner(e[2])].add(e[3])
                    if e[1] == "mem":
                        read[owner(e[2])].add(e[2])
                    else:
                        indexed.add(owner(e[2]))
                elif e[1] == "escape":
                    escaped.add(owner(e[2]))
                elif e[1] in ("call", "jump"):
                    escaped |= {owner(v) for v in e[3].values()}
        pointed = set()
        for base, size, _, text in self.dol.sections:
            if not text:
                pointed |= {owner(v) for v in (self.dol.u32(a) for a in range(base, base + size, 4)) if v and v >> 24 == 0x80}
        descriptors = {d: (i, 16 + 4 * len(e)) for i, (d, e) in self.dlls.items()}
        self.typed = {}
        for address, size, name, section, rest in self.objects:
            if section not in (".data", ".rodata", ".sdata", ".sdata2") or " data:" in rest or name.startswith(("jumptable_", "gap_", "@")):
                continue
            if address in descriptors:
                i, wanted = descriptors[address]
                if wanted <= size:
                    rest = [(address + wanted, size - wanted, None, None)] if any(
                        self.dol.data[self.dol.offset(a)] for a in range(address + wanted, address + size)) else []
                    self.typed[address] = [(address, wanted, "4byte", self.descriptor_names.get(i))] + rest
                continue
            if address < DLL_TABLE < address + size:
                end = DLL_TABLE + 4 * DLL_COUNT
                self.typed[address] = [(address, DLL_TABLE - address, None, None), (DLL_TABLE, 4 * DLL_COUNT, "4byte", "gDllTable"),
                                       (end, address + size - end, None, None)]
                continue
            words = [self.dol.u32(a) for a in range(address, address + size - 3, 4)] if address % 4 == 0 else []
            strings = self.pieces(address, size) if address % 4 == 0 and size >= 5 else None
            if strings and all(n > 4 for _, n, _ in strings) or strings and len(strings) > 3 and sum(n for _, n, _ in strings) > 6 * len(strings):
                self.typed[address] = [(a, n, "string", None) for a, n, _ in strings]
            elif size % 4 == 0 and words and any(words) and all(v == 0 or v % 4 == 0 and self.dol.is_address(v) for v in words):
                self.typed[address] = [(address, size, "4byte", None)]
            else:
                w = widths.get(address, set())
                if len(w) == 1 and address not in escaped and address not in pointed:
                    width = next(iter(w))
                    unit = {1: 1, 2: 2, 4: 4, "f": 4, "d": 8}[width]
                    # Fields that are read one by one must all be read; an indexed object must be an array, not one field of a struct.
                    whole = {a for a in read[address]} >= set(range(address, address + size, unit))
                    if size % unit == 0 and (whole or address in indexed and self.is_array(address, size, width)):
                        kind = {1: "byte", 2: "2byte", 4: "4byte", "f": "float", "d": "double"}[width]
                        self.typed[address] = [(address, size, kind, None)]

    def is_array(self, address, size, width):
        """Whether the content does not contradict an array of this width."""
        if width == "d":
            return False
        if width == "f":
            for a in range(address, address + size, 4):
                v = self.dol.u32(a) & 0x7FFFFFFF
                if v and not 0x35000000 <= v < 0x4B800000:  # 5e-7 to 16.8 million
                    return False
            return True
        if width == 4:
            return True
        return False  # bytes and halves are often one field of a larger record

    # Output

    def write(self):
        own = self.own_names()
        out = []
        for line in self.lines:
            m = SYMBOL.match(line)
            address = int(m[3], 16) if m else None
            if m and m[4] == "function" and address in self.new and (AUTO.match(m[1]) or address in own):
                line = f"{self.new[address]} = " + line.split(" = ", 1)[1]
            elif m and m[4] == "object" and any(a <= address < a + n for a, (n, _, _) in self.merged.items()):
                if address in self.merged:
                    size, name, kind = self.merged[address]
                    out.append(f"{name} = {m[2]}:0x{address:08X}; // type:object size:0x{size:X} data:{kind}")
                continue
            elif m and m[4] == "object" and address in self.typed:
                for k, (a, size, kind, wanted) in enumerate(self.typed[address]):
                    name = m[1] if k == 0 else f"lbl_{a:08X}"
                    if wanted and AUTO.match(name):
                        name = wanted
                    out.append(f"{name} = {m[2]}:0x{a:08X}; // type:object size:0x{size:X}{m[6]}" + (f" data:{kind}" if kind else ""))
                continue
            out.append(line)
        (CONFIG / "symbols.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        TSV.parent.mkdir(parents=True, exist_ok=True)
        current = {}
        for line in out:
            m = SYMBOL.match(line)
            if m and m[4] == "function":
                current[int(m[3], 16)] = m[1]
        kept = {}
        if TSV.exists():
            with TSV.open(encoding="utf-8", newline="") as f:
                kept = {int(r["address"], 16): r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)}
        clean = lambda s: re.sub(r"\s+", " ", s).strip()
        with TSV.open("w", encoding="utf-8", newline="\n") as f:
            f.write("address\tname\tdescription\tevidence\n")
            for a, name in sorted(current.items()):
                if AUTO.match(name) and a not in self.text:
                    continue
                text, proof = self.text.get(a), self.proof.get(a)
                old = kept.get(a)
                if old and not proof:
                    text, proof = old["description"], old["evidence"]
                f.write(f"0x{a:08X}\t{name}\t{clean(text or '')}\t{clean(proof or KEPT)}\n")
        self.write_splits()

    def write_splits(self):
        text = (CONFIG / "splits.txt").read_text(encoding="utf-8")
        head = text.split("\n\n")[0].rstrip()
        extab = []
        for name, start, size in self.exceptions():
            extab.append((name, start, size))
        parts = [head]
        for u in self.units:
            if not u.path:
                continue
            start = self.functions[u.first]
            end = self.functions[u.last] + self.sizes[self.functions[u.last]]
            block = [f"{u.path}:"]
            entries = [(k, e) for k, e in enumerate(extab) if start <= e[0] < end]
            if entries:
                a, b = entries[0][1], entries[-1][1]
                block.append(f"\textab       start:0x{a[1]:08X} end:0x{b[1] + b[2]:08X}")
                block.append(f"\textabindex  start:0x{self.index_base + 12 * entries[0][0]:08X} end:0x{self.index_base + 12 * (entries[-1][0] + 1):08X}")
            block.append(f"\t{'.init' if start < TEXT_START else '.text'}       start:0x{start:08X} end:0x{end:08X}")
            parts.append("\n".join(block))
        (CONFIG / "splits.txt").write_text("\n\n".join(parts) + "\n", encoding="utf-8")

    def exceptions(self):
        """(function, exception table address, size) for each entry of extabindex."""
        self.index_base = 0x80005E60
        rows = []
        for a in range(self.index_base, self.index_base + 0xE60, 12):
            function, _, table = (self.dol.u32(a + k) for k in (0, 4, 8))
            if function not in self.index:
                break
            rows.append((function, table))
        ends = sorted({t for _, t in rows}) + [0x80005E60]
        return [(f, t, ends[bisect.bisect_right(ends, t)] - t) for f, t in rows]

    def tree(self):
        print("| File | Code | Size | Assert lines | DLL | Counterpart in the shipped build |\n|---|---|---|---|---|---|")
        for u in self.units:
            if not u.path:
                continue
            start = self.functions[u.first]
            end = self.functions[u.last] + self.sizes[self.functions[u.last]]
            lines = f"{min(u.lines)}-{max(u.lines)}" if u.lines else ""
            name = f"`{u.file}`" + ("" if u.original else " (ours)") + "".join(f" with `{x}`" for x in u.included)
            other = ""
            if u.dll is not None:
                other = "no counterpart identified"
                if u.dll in self.aligned:
                    main, obj, grade = self.aligned[u.dll]
                    other = f"0x{main:03X}" + (f" `{obj}`" if obj else "") + {"matched": "", "name": " (by name)"}.get(grade, " (by position)")
            print(f"| {name} | 0x{start:08X}-0x{end:08X} | {end - start:,} | {lines} | {'' if u.dll is None else f'0x{u.dll:03X}'} | {other} |")


def load(path):
    if path:
        return Path(path).read_bytes()
    for candidate in sorted((ROOT / "orig" / "GSAJ01_E3").rglob("default.dol")) + [ROOT / "build" / VERSION / "main.dol"]:
        if candidate.exists():
            return candidate.read_bytes()
    sys.exit("default.dol not found; pass its path")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dol", nargs="?")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--tree", action="store_true")
    args = parser.parse_args()
    program = Program(Dol(load(args.dol)))
    program.name_functions()
    program.type_data()
    if args.tree:
        program.tree()
        return
    files = [u for u in program.units if u.path]
    covered = sum(program.sizes[program.functions[i]] for u in files for i in range(u.first, u.last + 1))
    print(f"{len(files)} source files ({sum(u.original for u in files)} with their original name), {covered:,} bytes of code")
    print(f"{len(program.new):,} functions with a name or owner, {len(program.text):,} described")
    print(f"{len(program.typed):,} data objects typed")
    if args.write:
        program.write()


if __name__ == "__main__":
    main()
