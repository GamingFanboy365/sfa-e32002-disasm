#!/usr/bin/env python3
"""Finds out how the code reads each data object, and records the types that are certain.

    python3 tools/type_data.py report GSAJ01_E3 [symbol ...]   how the code reads the untyped (or the named) objects
    python3 tools/type_data.py write GSAJ01_E3                 add data: to objects whose elements all have one size
    python3 tools/type_data.py check                           check the sums in symbols/<version>/structs.tsv

report and write need build/<version>/main.dol. They follow the registers of every function and note each load and store
that lands in a data section: its offset in the object, its size, integer ("signed" for lha) or float, and the stride of the index.

A value is kept as "base + n * stride", so an index scaled by 0x20, or a pointer that a loop moves on by 0x20, gives stride 0x20.
Pointers are followed through calls (also calls to a slot of a DLL that a global holds), through pointer tables in the data, through
globals, and through a copy on the stack. A pointer stored in a field of an object's own memory is followed only into functions of the same
source file that load a pointer from the same field offset; report marks these reads with "field". What then remains is work by hand:
report prints where each pointer was stored.

write only touches an object if every byte that is not zero is read, all reads have the same size and all are aligned to it.
Four-byte elements become float only if the code reads every one that is not zero as a float; otherwise the object becomes 4byte. Reads by string and memory copy functions prove nothing and are left out.
"""
import argparse
import bisect
import collections
import csv
import re
import struct
import sys
from math import gcd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYMBOL = re.compile(r"^(\S+) = (\S+?):0x([0-9A-Fa-f]+); // type:(\w+)(?: size:0x([0-9A-Fa-f]+))?(.*)$")
Symbol = collections.namedtuple("Symbol", "address name section kind size attributes")
Access = collections.namedtuple("Access", "offset stride size kind write functions")
NO_TYPE = {"memcpy", "memset", "memmove", "memcmp", "__fill_mem", "strlen", "strchr", "strcpy", "strncpy", "strcat", "strcmp", "strncmp",
           "__pformatter", "OSReport", "DVDConvertPathToEntrynum"}
FIELD_SIZES = {"u8": 1, "s8": 1, "pad": 1, "u16": 2, "s16": 2, "u32": 4, "s32": 4, "f32": 4, "ptr": 4, "f64": 8, "char": 1, "raw": 1}

# A value is a set of (origin, base, stride). Origin None is a plain number or address. ("p", i) is parameter i, ("sp",) the stack,
# ("d", origin, base, stride) a word loaded from there, ("cell", a) a loaded DLL, ("w", a) a word copied from the data at a.
ANY = (None, 0, 1)
UNKNOWN = frozenset([ANY])
MAX_VALUES = 6

LOADS = {32: ("int", 4), 34: ("int", 1), 40: ("int", 2), 42: ("signed", 2), 48: ("float", 4), 50: ("float", 8)}
STORES = {36: ("int", 4), 38: ("int", 1), 44: ("int", 2), 52: ("float", 4), 54: ("float", 8)}
INDEXED_LOADS = {23: ("int", 4), 87: ("int", 1), 279: ("int", 2), 343: ("signed", 2), 535: ("float", 4), 599: ("float", 8)}
INDEXED_STORES = {151: ("int", 4), 215: ("int", 1), 407: ("int", 2), 663: ("float", 4), 727: ("float", 8), 983: ("float", 4)}
UPDATE = 32  # extended opcode bit of the indexed forms that write the address back
WRITES_RA = {28, 444, 316, 24, 536, 792, 824, 954, 922, 26, 124, 476, 60, 284, 412}
PSQ_SIZES = {4: 1, 6: 1, 5: 2, 7: 2}


def signed16(v):
    return v - 0x10000 if v & 0x8000 else v


class Program:
    """The executable, its symbols and the tracer."""

    def __init__(self, version):
        self.version = version
        self.raw = (ROOT / "build" / version / "main.dol").read_bytes()
        header = struct.unpack(">64I", self.raw[:256])
        self.sections = [(header[18 + i], header[36 + i], header[i], i < 7) for i in range(18) if header[36 + i]]
        self.symbols = []
        for line in (ROOT / "config" / version / "symbols.txt").read_text(encoding="utf-8").splitlines():
            m = SYMBOL.match(line)
            if m:
                self.symbols.append(Symbol(int(m[3], 16), m[1], m[2], m[4], int(m[5] or "0", 16), m[6]))
        self.functions = {s.address: s for s in self.symbols if s.kind == "function"}
        self.objects = sorted(s for s in self.symbols if s.kind == "object" and not s.section.startswith("extab"))
        self.object_addresses = [s.address for s in self.objects]
        by_name = {s.name: s.address for s in self.symbols}
        self.dll_load, self.dll_table = by_name.get("dllLoad"), by_name.get("gDllTable")
        self.register_helpers = {s.address for s in self.symbols if re.match(r"_*(save|rest)_?(gpr|fpr)", s.name)}
        data = [(b, b + n) for b, n, _, text in self.sections if not text]
        self.low = min(a for a, _ in data)
        self.high = max(max(b for _, b in data), header[54] + header[55])
        words = [self.word(by_name["__init_registers"] + 4 * i) & 0xFFFF for i in range(6)]
        self.sda = {2: words[2] << 16 | words[3], 13: words[4] << 16 | words[5]}
        self.jump_targets = collections.defaultdict(set)
        order = sorted(self.functions)
        for s in self.symbols:
            if s.name.startswith("jumptable_"):
                targets = [self.word(a) for a in range(s.address, s.address + s.size, 4)]
                f = order[bisect.bisect_right(order, targets[0]) - 1]
                self.jump_targets[f] |= {t for t in targets if f <= t < f + self.functions[f].size}
        self.globals, self.returns, self.fields = {}, {}, collections.defaultdict(set)
        self.files, name = [], None
        for line in (ROOT / "config" / version / "splits.txt").read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s+\.text\s+start:0x([0-9A-Fa-f]+)\s+end:0x([0-9A-Fa-f]+)", line)
            if m:
                self.files.append((int(m[1], 16), int(m[2], 16), name))
            elif line and not line[0].isspace():
                name = line.rstrip(": ")
        self.files.sort()

    def offset(self, a):
        for base, size, off, _ in self.sections:
            if base <= a < base + size:
                return a - base + off
        return None

    def word(self, a):
        o = self.offset(a)
        return None if o is None or o + 4 > len(self.raw) else struct.unpack_from(">I", self.raw, o)[0]

    def bytes(self, s):
        o = self.offset(s.address)
        return b"" if o is None else self.raw[o:o + s.size]

    def is_text(self, a):
        return any(text and b <= a < b + n for b, n, _, text in self.sections)

    def is_data(self, a):
        return self.low <= a < self.high and not self.is_text(a)

    def object_at(self, a):
        i = bisect.bisect_right(self.object_addresses, a) - 1
        s = self.objects[i] if i >= 0 else None
        return s if s and a < s.address + max(s.size, 1) else None

    def file_of(self, function):
        i = bisect.bisect_right(self.files, (function, 1 << 32, "")) - 1
        return self.files[i][2] if i >= 0 and function < self.files[i][1] else None

    # Arithmetic on values

    def norm(self, origin, base, stride):
        if origin is None:
            base &= 0xFFFFFFFF
            if stride and base < 0x80000000:
                base %= stride
            if stride == 1 and not self.is_data(base):
                return ANY
        return origin, base, stride

    def widen(self, values):
        groups = {}
        for origin, base, stride in values:
            key = origin
            if origin is None:
                s = self.object_at(base) if self.is_data(base) else None
                key = ("number",) if not self.is_data(base) else ("address", s.address if s else base)
            if key in groups:
                _, base2, stride2 = groups[key]
                groups[key] = (origin, min(base, base2), gcd(gcd(stride, stride2), abs(base - base2)))
            else:
                groups[key] = (origin, base, stride)
        r = frozenset(self.norm(*v) for v in groups.values())
        return r if len(r) <= 8 else frozenset(sorted(r, key=repr)[:8])

    def join(self, a, b):
        r = a if a == b else a | b
        return self.widen(r) if len(r) > MAX_VALUES else r

    def add1(self, x, y):
        if x[0] and x[0][0] == "w":
            x = ANY
        if y[0] and y[0][0] == "w":
            y = ANY
        x_pointer, y_pointer = (v[0] is not None or self.is_data(v[1]) for v in (x, y))
        if x[0] is not None and y[0] is not None:
            return ANY
        if y_pointer and (y[0] is not None or not x_pointer):
            x, y = y, x
        if x[0] is not None and self.is_data(y[1]):  # address + parameter: the parameter is the index
            x, y = y, ANY
        if x[0] is None and self.is_data(x[1]) and self.is_data(y[1]):
            return ANY
        step = y[1] - (1 << 32) if y[1] >= 0x80000000 else y[1]
        return self.norm(x[0], x[1] + step, gcd(x[2], y[2]))

    def add(self, a, b):
        r = frozenset(self.add1(x, y) for x in a for y in b)
        return self.widen(r) if len(r) > 8 else r

    def scale(self, a, k):
        return frozenset(self.norm(None, 0, k) if o is not None else self.norm(None, b * k & 0xFFFFFFFF, s * k) for o, b, s in a)

    @staticmethod
    def number(v):
        return frozenset([(None, v & 0xFFFFFFFF, 0)])

    @staticmethod
    def constant(v):
        if len(v) == 1:
            (origin, base, stride), = v
            if origin is None and not stride:
                return base
        return None

    def rotate_mask(self, values, shift, first, last):
        a, b = 0xFFFFFFFF >> first, 0xFFFFFFFF << (31 - last) & 0xFFFFFFFF
        mask = a & b if first <= last else a | b
        r = set()
        for origin, base, stride in values:
            if origin is None and not stride:
                r.add(self.norm(None, (base << shift | base >> (32 - shift)) & mask, 0))
            elif origin is None and first <= last == 31 - shift and not self.is_data(base):
                r.add(self.norm(None, base << shift, stride << shift))
            else:
                r.add(self.norm(None, 0, mask & -mask))
        return frozenset(r)

    def load_word(self, address):
        """The value of a word loaded from an address."""
        r = set()
        for origin, base, stride in address:
            depth, inner = 0, origin
            while inner and inner[0] == "d":
                depth, inner = depth + 1, inner[1]
            if origin == ("sp",):
                continue
            if origin is None and self.is_data(base):
                w = self.word(base)
                if stride:
                    r.add((("d", None, base, stride), 0, 0))
                elif w is not None:
                    r.add((None, w, 0) if self.is_data(w) or self.is_text(w) else (("w", base), 0, 0))
                elif base in self.globals:
                    r |= self.globals[base]
                else:
                    r.add((("d", None, base, 0), 0, 0))
            elif origin and origin[0] == "cell":
                r.add((None, origin[1], 0))
            elif origin and origin[0] != "w" and depth < 3:
                r.add((("d", origin, base, stride), 0, 0))
            else:
                r.add(ANY)
        return frozenset(r) or UNKNOWN if len(r) <= 8 else self.widen(r)

    # One function

    def run(self, start, size):
        """Follows the registers through one function. Returns its accesses, calls, stores of pointers and returned values."""
        end, o = start + size, self.offset(start)
        code = struct.unpack(f">{size // 4}I", self.raw[o:o + size])
        jumps = self.jump_targets.get(start, set())
        leaders = {start} | jumps
        for i, w in enumerate(code):
            pc, op = start + 4 * i, w >> 26
            if op in (16, 18) and not w & 1:
                leaders |= {pc + 4, pc + self.branch(w)}
            elif op == 19 and (w >> 1 & 0x3FF) in (16, 528) and not w & 1:
                leaders.add(pc + 4)
        regs = [UNKNOWN] * 32
        for r in range(3, 11):
            regs[r] = frozenset([(("p", r - 3), 0, 0)])
        regs[1] = frozenset([(("sp",), 0, 0)])
        for r, v in self.sda.items():
            regs[r] = self.number(v)
        states, work, visits = {start: (tuple(regs), {}, None)}, [start], collections.Counter()
        accesses, calls, stores, returned = {}, {}, {}, set()

        while work:
            pc = work.pop()
            visits[pc] += 1
            if visits[pc] > 14:
                continue
            regs, stack, ctr = list(states[pc][0]), dict(states[pc][1]), states[pc][2]
            following = []

            def access(address, kind, width, write, value=None):
                accesses[pc, 0] = (address, kind, width, write)
                for origin, base, stride in address:
                    if origin == ("sp",) and not stride:
                        if write and value is not None:
                            stack[base] = value
                        elif not write:
                            # A read of a copy on the stack also types the data it was copied from.
                            for d in range(4 if width < 4 else 1):
                                for v in stack.get(base - d, ()):
                                    if v[0] and v[0][0] == "w":
                                        accesses[pc, v[0][1] + d] = (self.number(v[0][1] + d), kind, width, False)
                    elif write and value is not None:
                        pointers = frozenset(v for v in value if (v[0] is None and (self.is_data(v[1]) or self.is_text(v[1])))
                                             or (v[0] and v[0][0] in ("p", "d", "cell")))
                        if pointers:
                            stores[pc, origin, base, stride] = pointers

            def load(address, kind, width):
                access(address, kind, width, False)
                if kind == "float" or width != 4:
                    return UNKNOWN
                if len(address) == 1:
                    (origin, base, stride), = address
                    if origin == ("sp",):
                        return UNKNOWN if stride else stack.get(base, UNKNOWN)
                return self.load_word(address)

            while pc < end:
                w = code[(pc - start) // 4]
                op, rd, ra, rb, imm = w >> 26, w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, signed16(w & 0xFFFF)
                sub = w >> 1 & 0x3FF
                base = self.number(0) if ra == 0 else regs[ra]
                if op in (14, 15):
                    regs[rd] = self.add(base, self.number(imm << 16 * (op == 15)))
                elif op in (12, 13):
                    regs[rd] = self.add(regs[ra], self.number(imm))
                elif op == 7:
                    regs[rd] = self.scale(regs[ra], imm) if imm > 0 else UNKNOWN
                elif op in (24, 25):
                    k = (w & 0xFFFF) << 16 * (op == 25)
                    regs[ra] = regs[rd] if not k else frozenset(
                        self.norm(None, b | k, 0) if origin is None and not s else ANY for origin, b, s in regs[rd])
                elif op == 21:
                    regs[ra] = self.rotate_mask(regs[rd], rb, w >> 6 & 31, w >> 1 & 31)
                elif op in (20, 23, 26, 27, 28, 29):
                    regs[ra] = UNKNOWN
                elif op == 8:
                    regs[rd] = UNKNOWN
                elif op == 31:
                    address = self.add(base, regs[rb])
                    update = sub not in INDEXED_LOADS and sub not in INDEXED_STORES
                    plain = sub ^ UPDATE if update else sub
                    if plain in INDEXED_LOADS:
                        kind, width = INDEXED_LOADS[plain]
                        value = load(address, kind, width)
                        if kind != "float":
                            regs[rd] = value
                        if update:
                            regs[ra] = address
                    elif plain in INDEXED_STORES:
                        kind, width = INDEXED_STORES[plain]
                        access(address, kind, width, True, regs[rd] if width == 4 and kind == "int" else None)
                        if update:
                            regs[ra] = address
                    elif sub == 444:
                        regs[ra] = regs[rd] if rd == rb else UNKNOWN
                    elif sub in (922, 954):
                        regs[ra] = frozenset(v if v[0] is None and not self.is_data(v[1]) and (v[2] or v[1] < 0x80) else ANY for v in regs[rd])
                    elif sub in WRITES_RA:
                        regs[ra] = UNKNOWN
                    elif sub & 0x1FF == 266:
                        regs[rd] = self.add(regs[ra], regs[rb])
                    elif sub & 0x1FF == 40:
                        k = self.constant(regs[ra])
                        regs[rd] = self.add(regs[rb], self.number(-k)) if k is not None and k < 0x8000 else UNKNOWN
                    elif sub & 0x1FF == 235:
                        a, b = self.constant(regs[ra]), self.constant(regs[rb])
                        if a is not None and 0 < a < 0x100000:
                            regs[rd] = self.scale(regs[rb], a)
                        else:
                            regs[rd] = self.scale(regs[ra], b) if b is not None and 0 < b < 0x100000 else UNKNOWN
                    elif sub == 467:
                        ctr = regs[rd] if (w >> 11 & 0x3FF) == 0x120 else ctr
                    elif sub not in (0, 32, 4, 144, 146, 150, 210, 246, 278, 306, 566, 470, 54, 86, 598, 854, 982, 1014):
                        regs[rd] = UNKNOWN
                elif op & ~1 in LOADS:
                    kind, width = LOADS[op & ~1]
                    address = self.add(base, self.number(imm))
                    value = load(address, kind, width)
                    if kind != "float":
                        regs[rd] = value
                    if op & 1:
                        regs[ra] = address
                elif op & ~1 in STORES:
                    kind, width = STORES[op & ~1]
                    address = self.add(base, self.number(imm))
                    access(address, kind, width, True, regs[rd] if op & ~1 == 36 else None)
                    if op & 1:
                        regs[ra] = address
                elif op in (46, 47):
                    for r in range(rd, 32):
                        accesses[pc, r] = (self.add(base, self.number(imm + 4 * (r - rd))), "int", 4, op == 47)
                        if op == 46:
                            regs[r] = UNKNOWN
                elif op in (56, 57, 60, 61):
                    off = (w & 0xFFF) - ((w & 0x800) << 1)
                    address, width = self.add(base, self.number(off)), PSQ_SIZES.get(w >> 12 & 7, 4)
                    for i in range(1 if w >> 15 & 1 else 2):
                        accesses[pc, i] = (self.add(address, self.number(i * width)), "float" if width == 4 else "int", width, op >= 60)
                    if op & 1:
                        regs[ra] = address
                elif op in (16, 18) or op == 19 and sub in (16, 528):
                    conditional = op != 18 and rd & 0x14 != 0x14
                    target = pc + self.branch(w) if op != 19 else None
                    if w & 1 or target is not None and not start <= target < end:
                        if target not in self.register_helpers:
                            targets = [target] if op != 19 else [v[1] for v in ctr or () if v[0] is None and not v[2] and self.is_text(v[1])]
                            arguments = []
                            for v in regs[3:11]:
                                copies = {(None, c[0][1], 0) for origin, b, s in v if origin == ("sp",) and not s
                                          for c in stack.get(b, ()) if c[0] and c[0][0] == "w"}
                                arguments.append(v | copies if copies else v)
                            calls[pc] = (targets, arguments)
                            result = self.call_result(target, targets, regs[3])
                            for r in (0, *range(3, 13)):
                                regs[r] = UNKNOWN
                            regs[3], ctr = result, None
                        if not w & 1:
                            following = [pc + 4] if conditional else []
                            break
                    elif op == 19:
                        if sub == 16:
                            returned |= {v for v in regs[3] if v[0] is None and self.is_data(v[1])}
                        following = (list(jumps) if sub == 528 else []) + ([pc + 4] if conditional else [])
                        break
                    else:
                        following = [target] + ([pc + 4] if conditional else [])
                        break
                pc += 4
                if pc in leaders:
                    following = [pc]
                    break
            for s in following:
                if not start <= s < end:
                    continue
                new = (tuple(regs), stack, ctr)
                if s in states:
                    old = states[s]
                    new = (tuple(self.join(a, b) for a, b in zip(old[0], regs)),
                           {k: self.join(v, stack[k]) for k, v in old[1].items() if k in stack},
                           self.join(old[2], ctr) if old[2] and ctr else None)
                    if new == old:
                        continue
                states[s] = new
                work.append(s)
        return accesses, calls, stores, returned

    @staticmethod
    def branch(w):
        if w >> 26 == 18:
            return (w & 0x3FFFFFC) - ((w & 0x2000000) << 1)
        return signed16(w & 0xFFFC)

    def call_result(self, target, targets, first):
        if target == self.dll_load and self.dll_table:
            k = self.constant(first)
            descriptor = self.word(self.dll_table + 4 * k) if k is not None and k < 0x400 else None
            return frozenset([(("cell", descriptor + 0x18), 0, 0)]) if descriptor else UNKNOWN
        r = frozenset().union(*(self.returns.get(t, frozenset()) for t in targets))
        return (self.widen(r) if len(r) > 8 else r) or UNKNOWN

    # The whole program

    def trace(self):
        """Fills self.accesses: address -> {(stride, kind, size, write, function)}, and self.passed: address -> places a pointer goes to."""
        for _ in range(3):  # each round knows the globals and results of the one before
            found, new_globals, new_returns = {}, collections.defaultdict(set), {}
            for a, s in sorted(self.functions.items()):
                if s.section not in (".text", ".init") or s.size < 4:
                    continue
                found[a] = self.run(a, s.size)
                for (_, origin, base, stride), value in found[a][2].items():
                    if origin is None and self.is_data(base) and not stride:
                        new_globals[base] |= {v for v in value if v[0] is None or v[0][0] == "cell"}
                if found[a][3]:
                    new_returns[a] = self.widen(found[a][3])
            self.globals = {a: self.widen(v) for a, v in new_globals.items() if v}
            self.returns = new_returns
        self.accesses, self.passed = collections.defaultdict(set), collections.defaultdict(set)
        by_param, calls_by_param, stores_by_param = (collections.defaultdict(list) for _ in range(3))
        queue, seen = collections.deque(), set()

        def push(targets, i, value, pc):
            for t in targets or [0]:
                if (t, i, value) not in seen:
                    seen.add((t, i, value))
                    queue.append((t, i, value, pc))

        for f, (accesses, calls, stores, _) in found.items():
            for address, kind, width, write in accesses.values():
                for origin, base, stride in address:
                    root = self.root(origin)
                    if root and root[0] == "p":
                        by_param[f, root[1]].append((origin, base, stride, kind, width, write))
                    elif root is None:
                        for pointer, step in self.resolve(origin, base, stride, None):
                            self.note(pointer, step, kind, width, write, f, origin and pointer - base)
            for pc, (targets, arguments) in calls.items():
                for i, v in enumerate(arguments):
                    for origin, base, stride in v:
                        root = self.root(origin)
                        if root and root[0] == "p":
                            calls_by_param[f, root[1]].append((origin, base, stride, targets, i, pc))
                        elif root is None:
                            for pointer, step in self.resolve(origin, base, stride, None):
                                push(targets, i, (pointer, step), pc)
            for (pc, origin, base, _), value in stores.items():
                for o, b, s in value:
                    root = self.root(o)
                    if root and root[0] == "p":
                        stores_by_param[f, root[1]].append((o, b, s, origin, base, pc))
                    elif o is None and self.is_data(b):
                        self.passed[b].add(f"stored at {self.place(origin, base)} by {self.functions[f].name} ({pc:08X})")
                        self.keep(f, origin, base, (b, s))
        self.drain(queue, push, by_param, calls_by_param, stores_by_param)
        # Second step: loads of a pointer from a field that a function of the same file has stored one in.
        for f, _ in list(by_param):
            for i in range(8):
                for origin, base, stride, kind, width, write in by_param.get((f, i), ()):
                    for pointer, step in self.resolve(origin, base, stride, None, self.file_of(f)):
                        self.note(pointer, step, kind, width, write, f, pointer - base, True)
                for origin, base, stride, targets, j, at in calls_by_param.get((f, i), ()):
                    for v in self.resolve(origin, base, stride, None, self.file_of(f)):
                        push(targets, j, v, at)
        self.drain(queue, push, by_param, calls_by_param, stores_by_param)

    def drain(self, queue, push, by_param, calls_by_param, stores_by_param):
        """Carries the pointers in the queue into the functions they are passed to."""
        while queue:
            f, i, value, pc = queue.popleft()
            name = self.functions[f].name if f in self.functions else "unknown code"
            self.passed[value[0]].add(f"argument r{i + 3} of {name} ({pc:08X})")
            for origin, base, stride, kind, width, write in by_param.get((f, i), ()):
                for pointer, step in self.resolve(origin, base, stride, value):
                    self.note(pointer, step, kind, width, write, f, pointer - base)
            for origin, base, stride, targets, j, at in calls_by_param.get((f, i), ()):
                for v in self.resolve(origin, base, stride, value):
                    push(targets, j, v, at)
            for o, b, s, origin, base, at in stores_by_param.get((f, i), ()):
                for pointer, step in self.resolve(o, b, s, value):
                    self.passed[pointer].add(f"stored at {self.place(origin, base)} by {name} ({at:08X})")
                    self.keep(f, origin, base, (pointer, step))

    def keep(self, f, origin, base, value):
        root = self.root(origin)
        if root and root[0] == "p" and self.file_of(f):
            self.fields[self.file_of(f), base].add(value)

    @staticmethod
    def root(origin):
        while origin and origin[0] == "d":
            origin = origin[1]
        return origin

    @staticmethod
    def place(origin, base):
        text = ""
        while origin and origin[0] == "d":
            text, base, origin = f"->0x{base:X}{text}", origin[2], origin[1]
        first = {None: "global", "p": "parameter", "sp": "stack", "cell": "DLL", "w": "copy"}[origin and origin[0]]
        return f"{first}{origin[1] if origin and origin[0] == 'p' else ''}+0x{base:X}{text}"

    def resolve(self, origin, base, stride, parameter, file=None):
        """All data addresses (pointer, stride) that a value stands for, with the parameter replaced by a known pointer.
        With a file, a word loaded from unknown memory stands for the pointers that this file stores at the same field offset."""
        if origin is None:
            start = [(0, 0)]
        elif origin[0] == "p":
            start = [parameter] if parameter else []
        elif origin[0] == "d":
            start = []
            if file and not origin[3]:
                start = list(self.fields.get((file, origin[2]), ()))
            for table, step in self.resolve(origin[1], origin[2], origin[3], parameter, file):
                start += [(p, 0) for p in self.pointers(table, step)]
                if len(start) > 3000:
                    break
        else:
            start = []
        return [(p + base, gcd(s, stride)) for p, s in dict.fromkeys(start) if self.is_data(p + base)]

    def pointers(self, table, step):
        s = self.object_at(table)
        if s is None or self.word(table) is None:
            return [v[1] for v in self.globals.get(table, ()) if v[0] is None and self.is_data(v[1])]
        step = max(step, 4) if step else 1 << 30
        words = (self.word(a) for a in range(table, s.address + s.size - 3, step))
        return [w for w in words if w and self.is_data(w)]

    def note(self, address, stride, kind, width, write, function, base=None, field=False):
        # Without a direct reference, an access past the end of the object the pointer belongs to is a loop with too wide a range.
        if self.is_data(address) and (base is None or self.object_at(address) is self.object_at(base)):
            self.accesses[address].add((stride, kind, width, write, function, field))

    def reads(self, s):
        """The accesses to one object, without those that prove no type."""
        r = collections.defaultdict(set)
        for a in range(s.address, s.address + s.size):
            for stride, kind, width, write, f, field in self.accesses.get(a, ()):
                if self.functions[f].name not in NO_TYPE:
                    r[a - s.address, stride, width, kind, write].add(self.functions[f].name + " (field)" * field)
        return [Access(*k, sorted(v)) for k, v in sorted(r.items())]

    def element_type(self, s):
        """data: value for an object whose elements all have one size, or None."""
        reads, raw = self.reads(s), self.bytes(s)
        sizes = {r.size for r in reads}
        if len(sizes) != 1 or not raw:
            return None
        size, = sizes
        covered, floats, integers = bytearray(len(raw)), set(), set()
        for r in reads:
            if r.stride and r.stride < size or (s.address + r.offset) % size:
                return None
            for o in range(r.offset, len(raw) - size + 1, r.stride or len(raw)):
                covered[o:o + size] = b"\1" * size
                (floats if r.kind == "float" else integers).add(o)
        if sum(covered) * 5 < len(raw) * 2 or any(b and not c for b, c in zip(raw, covered)):
            return None
        if size == 8:
            return "double"
        if size == 4:
            # A loop with too wide a range can read integers behind an array of floats, so the values have to fit as well.
            words = {o: int.from_bytes(raw[o:o + 4], "big") for o in range(0, len(raw) - 3, 4)}
            fits = all(not w or 0x18000000 <= w & 0x7FFFFFFF < 0x60000000 for w in words.values())
            return "float" if floats and fits and not any(words.get(o) for o in integers - floats) else "4byte"
        return {1: "byte", 2: "2byte"}[size]


def report(version, names):
    p = Program(version)
    p.trace()
    todo = [s for s in p.objects if s.name in names or not names and " data:" not in s.attributes and p.offset(s.address) is not None
            and not s.name.startswith("jumptable_")]
    for s in sorted(todo, key=lambda s: -s.size):
        print(f"\n{s.name} {s.section} {s.address:08X} size 0x{s.size:X}, elements: {p.element_type(s) or 'not of one size'}")
        print("   ", p.bytes(s)[:48].hex(" ", 4))
        for r in p.reads(s):
            step = f" + n*0x{r.stride:X}" if r.stride else ""
            print(f"    {'write' if r.write else 'read'} 0x{r.offset:X}{step}: {r.size} bytes, {r.kind}, {', '.join(r.functions[:5])}")
        for a in range(s.address, s.address + s.size):
            for text in sorted(p.passed.get(a, ()))[:6]:
                print(f"    +0x{a - s.address:X} {text}")


def write(version):
    p = Program(version)
    p.trace()
    path = ROOT / "config" / version / "symbols.txt"
    lines, count, size = path.read_text(encoding="utf-8").split("\n"), 0, 0
    for i, line in enumerate(lines):
        m = SYMBOL.match(line)
        if m and m[4] == "object" and " data:" not in line and not m[1].startswith("jumptable_") and m[2].startswith((".data", ".rodata", ".sdata")):
            s = Symbol(int(m[3], 16), m[1], m[2], m[4], int(m[5] or "0", 16), m[6])
            kind = p.element_type(s)
            if kind:
                lines[i], count, size = f"{line} data:{kind}", count + 1, size + s.size
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"{version}: typed {count} objects, {size} bytes")


def layout_fields(layout):
    """Fields (type, offset, bytes) and size of a layout such as "u16 id; u8 flags[3]; pad pad05[3]; f32 scale; ptr name"."""
    fields, total, names = [], 0, set()
    for field in layout.split(";"):
        m = re.fullmatch(r"\s*(\w+) (\w+)((?:\[\d+\])*)\s*", field)
        if not m or m[1] not in FIELD_SIZES:
            raise ValueError(f"bad field {field!r}")
        if m[2] in names:
            raise ValueError(f"two fields are called {m[2]}")
        names.add(m[2])
        n = FIELD_SIZES[m[1]]
        if total % n:
            raise ValueError(f"field {field.strip()!r} is not aligned")
        for k in re.findall(r"\d+", m[3]):
            n *= int(k)
        fields.append((m[1], total, n))
        total += n
    return fields, total


def check(version):
    """Compares structs.tsv with symbols.txt, adds up the layouts and, if main.dol is there, tests that every pad is zero.

    Returns the number of rows, or exits with the errors."""
    path = ROOT / "symbols" / version / "structs.tsv"
    if not path.exists():
        return 0
    dol = ROOT / "build" / version / "main.dol"
    program = Program(version) if dol.exists() else None
    symbols = {}
    for line in (ROOT / "config" / version / "symbols.txt").read_text(encoding="utf-8").splitlines():
        m = SYMBOL.match(line)
        if m and m[4] == "object":
            symbols[int(m[3], 16)] = (m[1], int(m[5] or "0", 16))
    errors, rows = [], 0
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            rows += 1
            size, stride = int(r["size"], 16), int(r["stride"], 16)
            try:
                fields, total = layout_fields(r["layout"])
            except ValueError as e:
                errors.append(f"{r['address']}: {e}")
                continue
            if total != stride:
                errors.append(f"{r['address']}: the layout has 0x{total:X} bytes, the stride is 0x{stride:X}")
            if size % stride:
                errors.append(f"{r['address']}: 0x{size:X} bytes are not a whole number of 0x{stride:X}")
            if symbols.get(int(r["address"], 16)) != (r["name"], size):
                errors.append(f"{r['address']}: {r['name']} with size 0x{size:X} is not in symbols.txt")
            start = program.offset(int(r["address"], 16)) if program else None
            if start is not None and total == stride:
                data = program.raw[start : start + size]
                for kind, offset, length in fields:
                    if kind == "pad" and any(any(data[i + offset : i + offset + length]) for i in range(0, size, stride)):
                        errors.append(f"{r['address']}: the pad at 0x{offset:X} is not zero")
            if not r["evidence"].strip():
                errors.append(f"{r['address']}: no evidence")
    if errors:
        raise SystemExit("\n".join(errors))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("report", "write", "check"))
    parser.add_argument("version", nargs="?")
    parser.add_argument("symbols", nargs="*")
    args = parser.parse_args()
    if args.command == "check":
        for v in [args.version] if args.version else sorted(p.name for p in (ROOT / "symbols").iterdir()):
            print(f"{v}: {check(v)} layouts add up")
    elif not args.version:
        parser.error("name a version")
    elif args.command == "report":
        report(args.version, set(args.symbols))
    else:
        write(args.version)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(1)
