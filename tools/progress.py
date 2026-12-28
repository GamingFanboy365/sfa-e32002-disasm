#!/usr/bin/env python3
"""Measures disassembly and documentation progress and writes both to README.md and docs/progress.md.

    python3 tools/progress.py            print the numbers
    python3 tools/progress.py --write    also update README.md and docs/progress.md

Disassembly progress is measured on the generated assembly, so build each version first (configure.py, ninja).
Documentation progress only needs the files in the repository.

Disassembly, in bytes:
  code        of the code sections: decoded to instructions (zero words between functions are padding and count)
  data        of the data sections: with a known type (pointer, string, float, sized by the code that reads it, jump
              table, exception table) or a record layout in symbols/<version>/structs.tsv, not plain hexadecimal. Filler (an object of 256 bytes or more, named <something>Fill, that is
              one byte value all through) holds nothing to type, so it is left out of both the count and the total.
              Bytes that no code reads cannot be given a type either. They are left out in the same way, but only with a row
              in symbols/<version>/unread.tsv that says how that was found out, and the tables show how many they are
  source      of the code sections: assigned to a named source file in config/<version>/splits.txt
Disassembly progress is the mean of the three.

A function is
  identified  when its owner (engine module, source file, object or library) is known, even if its job is not:
              any name except fn_<address>
  named       when the name says what it does: identified, and not of the form <owner>_func<nn>
  described   when symbols/<version>/functions.tsv has a description that says more than the name does. "Draws <object>", known
              only from the slot in the DLL table, does not count
A global is named when it is not lbl_/jumptable_/gap_<address>. Jump tables are compiler output and are not counted.
"""
import argparse
import csv
import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSIONS = {
    "GSAJ01_E3": "E3 2002 kiosk (`sys/main.dol`)",
    "GSAJ01_E3_DBG": "Debug leftover (`files/default.dol`)",
}
SYMBOL = re.compile(r"^(\S+) = (\S+?):0x([0-9A-Fa-f]+); // type:(\w+)(?: size:0x([0-9A-Fa-f]+))?")
AUTO = re.compile(r"^(fn|lbl|jumptable|gap|pad|zero)_[0-9A-F_]+[0-9A-F]+")
PLACEHOLDER = re.compile(r"_func[0-9A-Fa-f]+(_[0-9A-Fa-f]{8})?$")
ROLE_ONLY = re.compile(r"(Draws|Runs the main per-frame logic of|Sets up a new|Releases what|Initialises|Shuts down) ")
BEGIN, END = "<!-- progress:begin -->", "<!-- progress:end -->"


def descriptions(version):
    path = ROOT / "symbols" / version / "functions.tsv"
    if not path.exists():
        return set()
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        return {int(r["address"], 16) for r in rows if (r.get("description") or "").strip()
                and not (r["evidence"].startswith("DLL table entry") and ROLE_ONLY.match(r["description"]))}


def measure(version):
    described = descriptions(version)
    c = dict.fromkeys(("fn", "ident", "named", "desc", "bytes", "bytes_ident", "bytes_named", "glob", "glob_named"), 0)
    for line in (ROOT / "config" / version / "symbols.txt").read_text(encoding="utf-8").splitlines():
        m = SYMBOL.match(line)
        if not m:
            continue
        name, address, kind, size = m[1], int(m[3], 16), m[4], int(m[5] or "0", 16)
        auto = bool(AUTO.match(name))
        if kind == "function":
            named = not auto and not PLACEHOLDER.search(name)
            c["fn"] += 1
            c["bytes"] += size
            c["ident"] += not auto
            c["bytes_ident"] += size * (not auto)
            c["named"] += named
            c["bytes_named"] += size * named
            c["desc"] += address in described
        elif kind == "object" and not name.startswith(("jumptable_", "gap_", "pad_", "zero_")):
            c["glob"] += 1
            c["glob_named"] += not auto
    return c


def split_ranges(version):
    """Code ranges that splits.txt assigns to a named source file."""
    ranges, unit = [], None
    for line in (ROOT / "config" / version / "splits.txt").read_text(encoding="utf-8").splitlines():
        if line and not line[0].isspace():
            unit = line.rstrip(":").strip()
        elif unit and unit != "Sections":
            m = re.match(r"\s+(?:\.text|\.init)\s+start:0x([0-9A-Fa-f]+)\s+end:0x([0-9A-Fa-f]+)", line)
            if m:
                ranges.append((int(m[1], 16), int(m[2], 16)))
    return ranges


def object_kinds(version):
    """Names of the data objects whose type is recorded in symbols.txt."""
    text = (ROOT / "config" / version / "symbols.txt").read_text(encoding="utf-8")
    return {line.split(" = ", 1)[0] for line in text.splitlines() if "type:object" in line and " data:" in line}


# "Metrowerks Target Resident Kernel for PowerPC": text between two functions, which dtk can only show as code
CODE_TEXT = {"GSAJ01_E3": range(0x80003514, 0x80003542), "GSAJ01_E3_DBG": range(0x800034E0, 0x8000350E)}
FIELD_SIZES = {"u8": 1, "s8": 1, "char": 1, "raw": 1, "pad": 1, "u16": 2, "s16": 2, "u32": 4, "s32": 4, "f32": 4, "ptr": 4, "f64": 8}


def layout_bytes(layout):
    """(size, bytes with a known type) of a record like "s16 x; s16 y; pad pad04[2]; raw raw06[2]; ptr next".

    "pad" is zero in every record and never read. "raw" holds something, but no code was found that reads it: it counts as unknown."""
    size = known = 0
    for field in layout.split(";"):
        m = re.fullmatch(r"\s*(\w+)\s+\w+((?:\[(?:0x)?[0-9A-Fa-f]+\])*)\s*", field)
        if not m or m[1] not in FIELD_SIZES:
            raise SystemExit(f"structs.tsv: cannot read the field {field.strip()!r}")
        n = FIELD_SIZES[m[1]]
        for count in re.findall(r"\[(\w+)\]", m[2]):
            n *= int(count, 0)
        size += n
        known += n * (m[1] != "raw")
    return size, known


def struct_tables(version):
    """name -> (bytes, bytes with a known type) of the tables whose record layout is written down in structs.tsv."""
    path, out = ROOT / "symbols" / version / "structs.tsv", {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            size, stride = int(r["size"], 0), int(r["stride"], 0)
            record, known = layout_bytes(r["layout"])
            if record != stride or size % stride:
                raise SystemExit(f"structs.tsv: {r['name']}: a layout of {record:#x} bytes does not fit {size:#x} bytes in steps of {stride:#x}")
            out[r["name"]] = size, size // stride * known
    return out


def unread_data(version):
    """name -> bytes of the object that no code reads, from unread.tsv."""
    path, out = ROOT / "symbols" / version / "unread.tsv", {}
    if path.exists():
        with path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                if not (r["content"] or "").strip() or len((r["evidence"] or "").strip()) < 20:
                    raise SystemExit(f"unread.tsv: {r['symbol']}: say what is there and how it is known that nothing reads it")
                out[r["symbol"]] = out.get(r["symbol"], 0) + int(r["size"], 0)
    return out


LOCAL = re.compile(r"(.+)_[0-9A-F]{8}$")
STRING_ESCAPE = re.compile(r'\\(?:[0-7]{1,3}|.)')


def directive_size(line):
    """(bytes, typed) of one data directive."""
    op, _, arg = line.strip().partition(" ")
    if op in (".4byte", ".2byte", ".byte"):
        values = arg.split(",")
        raw = all(re.match(r"\s*(0x[0-9A-Fa-f]+|\d+)\s*$", v) for v in values)
        return {".4byte": 4, ".2byte": 2, ".byte": 1}[op] * len(values), not raw
    if op == ".rel":
        return 4, True
    if op in (".float", ".double"):
        return (4 if op == ".float" else 8) * len(arg.split(",")), True
    if op in (".string", ".asciz", ".ascii"):
        body = STRING_ESCAPE.sub("x", arg[arg.index('"') + 1:arg.rindex('"')])
        return len(body.encode("utf-8")) + (op != ".ascii"), True
    if op == ".skip":
        return int(arg, 0), False
    return 0, False


def is_filler(directives):
    """True if a set of data directives holds a single byte value."""
    digits = "".join(v.partition(" ")[2] for v in directives)
    found = re.findall(r"0x([0-9A-Fa-f]+)", digits)
    return bool(found) and len({b for v in found for b in re.findall("..", v)}) == 1


def measure_disassembly(version):
    """Byte counts from the generated assembly, or None if this version has not been built."""
    build = ROOT / "build" / version
    if not (build / "config.json").exists():
        return None
    # Only the units of the current split: older splits leave their files behind in asm/.
    units = json.loads((build / "config.json").read_text(encoding="utf-8"))["units"]
    objects = [Path(u["object"]).relative_to(Path("build") / version / "obj") for u in units]
    files = [build / "asm" / o.with_suffix(".s") for o in objects]
    kinds, structs, ranges = object_kinds(version), struct_tables(version), split_ranges(version)
    unread, left = unread_data(version), set(unread_data(version))
    c = dict.fromkeys(("code", "code_done", "data", "data_done", "source", "filler", "unread"), 0)
    c["source"] = sum(b - a for a, b in ranges)
    text = CODE_TEXT.get(version, ())
    code_line = re.compile(r"^/\* ([0-9A-F]{8}) [0-9A-F]{8}  ((?:[0-9A-F]{2} ){4})\*/\t(\S+)")
    for path in files:
        bss, name, size, entries, values = False, None, 0, [], set()
        for line in path.read_text(encoding="utf-8").splitlines():
            m = code_line.match(line)
            if m:
                c["code"] += 4
                # "illegal: lmw" is decoded: the debugger stub uses a form of it that the assembler refuses to write.
                c["code_done"] += 4 * (m[3] != ".4byte" or m[2] == "00 00 00 00 " or "/* illegal: lmw " in line
                                        or int(m[1], 16) in text)
            elif line.startswith((".section", ".text", ".data", ".rodata", ".bss")):
                bss = "nobits" in line or line.startswith(".bss")
            elif line.startswith(".obj "):
                name, entries, values = line[5:].rsplit(",", 1)[0].strip().strip('"'), [], set()
                if name not in kinds and name not in structs:       # dtk adds the address to local names: Type_8031DF24
                    local = LOCAL.match(name)
                    name = local[1] if local and (local[1] in kinds or local[1] in structs) else name
            elif line.startswith(".endobj") and name is not None:
                size = sum(n for n, _ in entries)
                # A record layout with unknown fields says more than the kind of number in the symbol list.
                open_fields = name in structs and structs[name][1] < structs[name][0]
                known = name in kinds and not open_fields or name.startswith(("jumptable_", "@etb_", "@eti_", "gap_", "pad_"))
                if name.endswith("Fill") and size >= 256 and is_filler(values):
                    c["filler"] += size
                elif not bss:
                    c["data"] += size
                    done = sum(n for n, typed in entries if typed)
                    if name in structs:
                        if abs(structs[name][0] - size) > 7:        # the assembly rounds the end of an object
                            raise SystemExit(f"structs.tsv: {name} has {size:#x} bytes, not {structs[name][0]:#x}")
                        done = max(done, min(size, structs[name][1]))
                    done = size if known else done
                    c["data_done"] += done
                    if name in unread:
                        left.discard(name)
                        if unread[name] > size - done:
                            raise SystemExit(f"unread.tsv: {name}: {unread[name]} bytes are listed, but only {size - done} have no type")
                        c["data"] -= unread[name]
                        c["unread"] += unread[name]
                name = None
            elif name is not None and line.startswith("\t."):
                entries.append(directive_size(line))
                values.add(line.strip())
    if left:
        raise SystemExit(f"unread.tsv: no such object: {', '.join(sorted(left))}")
    code, data = dol_sizes(version)
    # Alignment between units is not in the assembly, so the counts are slightly below the sections, never above.
    # Objects in .init count as data here, so only the sum can be compared.
    if not 0.99 * (code + data) < c["code"] + c["data"] + c["unread"] + c["filler"] <= code + data:
        raise SystemExit(f"{version}: counted {c['code']}+{c['data'] + c['unread'] + c['filler']} bytes, but the executable has {code}+{data}")
    return c


def dol_sizes(version):
    """Bytes of code and data in the executable, from its header."""
    header = struct.unpack(">64I", (ROOT / "build" / version / "main.dol").read_bytes()[:256])
    return sum(header[36:43]), sum(header[43:54])


def dol_match(version):
    expected = (ROOT / "config" / version / "build.sha1").read_text(encoding="utf-8").split()[0]
    dol = ROOT / "build" / version / "main.dol"
    return dol.exists() and hashlib.sha1(dol.read_bytes()).hexdigest() == expected


def pct(part, whole):
    # Round down, so that 100.0% always means all of them.
    return int(1000 * part / whole) / 10 if whole else 100.0


def bar(value):
    return "█" * int(value / 5) + "░" * (20 - int(value / 5))


def disassembly_tables(data):
    head = ["| Version | Disassembly progress | DOL match | Code disassembled | Data typed | Code split into source files | Data that nothing reads |",
            "|---|---|---|---|---|---|---|"]
    detail = ["| Version | Code bytes disassembled | Data bytes typed | Code bytes split into source files | Data bytes that nothing reads | Filler bytes |",
              "|---|---|---|---|---|---|"]
    for v, c in data.items():
        parts = (c["code_done"] / c["code"], c["data_done"] / c["data"], c["source"] / c["code"])
        total = int(1000 * sum(parts) / 3) / 10
        head.append(f"| {VERSIONS[v]} | `{bar(total)}` **{total}%** | {'100%' if dol_match(v) else 'no'} | {pct(c['code_done'], c['code'])}% "
                    f"| {pct(c['data_done'], c['data'])}% | {pct(c['source'], c['code'])}% | {c['unread']:,} bytes |")
        detail.append(f"| `{v}` | {c['code_done']:,} / {c['code']:,} | {c['data_done']:,} / {c['data']:,} | {c['source']:,} / {c['code']:,} "
                      f"| {c['unread']:,} | {c['filler']:,} |")
    return "\n".join(head), "\n".join(detail)


def tables(data):
    head = ["| Version | Documentation progress | Functions identified | Functions named | Functions described | Globals named |",
            "|---|---|---|---|---|---|"]
    detail = ["| Version | Functions identified | Functions named | Functions described | Globals named | Code bytes identified | Code bytes in named functions |",
              "|---|---|---|---|---|---|---|"]
    for v, c in data.items():
        n, d, g = c["named"] / c["fn"], c["desc"] / c["fn"], c["glob_named"] / c["glob"]
        total = int(1000 * (n + d + g) / 3) / 10
        head.append(f"| {VERSIONS[v]} | `{bar(total)}` **{total}%** | {pct(c['ident'], c['fn'])}% | {pct(c['named'], c['fn'])}% "
                    f"| {pct(c['desc'], c['fn'])}% | {pct(c['glob_named'], c['glob'])}% |")
        detail.append(f"| `{v}` | {c['ident']:,} / {c['fn']:,} | {c['named']:,} / {c['fn']:,} | {c['desc']:,} / {c['fn']:,} "
                      f"| {c['glob_named']:,} / {c['glob']:,} | {c['bytes_ident']:,} / {c['bytes']:,} | {c['bytes_named']:,} / {c['bytes']:,} |")
    return "\n".join(head), "\n".join(detail)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    asm = {v: measure_disassembly(v) for v in VERSIONS}
    missing = [v for v, c in asm.items() if c is None]
    if missing:
        print(f"Not built, so no disassembly numbers: {', '.join(missing)}")
    dis_head, dis_detail = disassembly_tables({v: c for v, c in asm.items() if c})
    head, detail = tables({v: measure(v) for v in VERSIONS})
    print(dis_head, dis_detail, head, detail, sep="\n\n")
    if not args.write:
        return
    if missing:
        raise SystemExit("Build both versions before using --write")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    a, b = text.index(BEGIN) + len(BEGIN), text.index(END)
    readme.write_text(f"{text[:a]}\n{dis_head}\n{text[b:]}", encoding="utf-8")
    (ROOT / "docs" / "progress.md").write_text(f"""# Progress

Generated by `python3 tools/progress.py --write`; do not edit by hand.

## Disassembly

{dis_head}

- **DOL match**: the disassembly links back to the original executable, byte for byte (`ninja` checks the SHA-1).
- **Code disassembled**: bytes of the code sections decoded to instructions. What is left is data inside code.
- **Data typed**: bytes of the data sections known to be a pointer, string, number or table, instead of plain hexadecimal.
  The total leaves out what the next line counts.
- **Data that nothing reads**: bytes for which a look through the code found no reader, such as a field that the program never loads. Nothing shows
  what they mean, so they cannot be typed. Every one is listed with its content and the evidence in `symbols/<version>/unread.tsv`.
- **Filler bytes**: blocks of one repeated byte between parts of the executable; also left out of the total.
- **Code split into source files**: bytes of code assigned to a named source file in `config/<version>/splits.txt`.
- **Disassembly progress**: the mean of code disassembled, data typed and code split into source files.

{dis_detail}

## Documentation

{head}

- **Functions identified**: the owner is known (engine module, source file, game object or library), even if the job of the function is not.
- **Functions named**: has a name that says what it does, not `fn_<address>` or `<owner>_func<nn>`.
- **Functions described**: has a description in `symbols/<version>/functions.tsv` that says more than its name. Descriptions known only from the
  slot in the DLL table ("Draws <object>") are listed there but not counted.
- **Globals named**: data and bss objects with a real name instead of `lbl_<address>`.
- **Documentation progress**: the mean of the last three.

{detail}
""", encoding="utf-8")


if __name__ == "__main__":
    main()
