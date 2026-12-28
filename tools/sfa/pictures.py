"""Extractor jobs for all pictures: texture banks, full screens, icons, storyboards and the TPL file."""
import collections
import hashlib
import struct
import zlib

from .job import CONVERTED, Job, Result, save
from .objects import words
from .textures import FORMATS, decode, mip_size, png, read_bank, split

BANKS = ("TEX0", "TEX1", "TEXPRE")
PER_JOB = 60            # textures in one job


def folders(disc):
    """Every folder with texture banks, as a prefix: "" for the root, "warlock/" and so on."""
    return sorted({p.rpartition("/")[0] + "/" * ("/" in p) for p in disc.files if p.rpartition("/")[2] in ("TEX0.tab", "TEX1.tab")})


def plan(disc):
    """name -> {"at": (folder, bank, number, frame), "head", "packed", "folders"} for every different texture.

    The same picture under several numbers is one entry, named after its first place; different pictures with the same number get _v2, _v3."""
    names, versions, found = {}, collections.Counter(), {}
    for folder in folders(disc):
        for bank in BANKS:
            if f"{folder}{bank}.tab" not in disc or f"{folder}{bank}.bin" not in disc:
                continue
            for number, frames in read_bank(disc.read(f"{folder}{bank}.tab"), disc.read(f"{folder}{bank}.bin")):
                for k, (data, packed) in enumerate(frames):
                    head, pixels = split(data)
                    key = hashlib.sha1(struct.pack(">3I", head["width"], head["height"], head["format"]) + pixels).digest()
                    if key not in names:
                        base = f"{bank}_{number:04}" + (f"_{k:02}" if len(frames) > 1 else "")
                        versions[base] += 1
                        names[key] = base + (f"_v{versions[base]}" if versions[base] > 1 else "")
                        found[names[key]] = {"at": (folder, bank, number, k), "head": head, "packed": packed, "uses": []}
                    found[names[key]]["uses"].append((folder, bank, number))
    return found


def do_textures(disc, out, wanted):
    """Writes the textures of [(folder, bank, number, frame, name), ...], which is sorted by folder and bank."""
    made, bank_at, bank = [], None, {}
    for folder, kind, number, frame, name in wanted:
        if bank_at != (folder, kind):
            bank_at, bank = (folder, kind), dict(read_bank(disc.read(f"{folder}{kind}.tab"), disc.read(f"{folder}{kind}.bin")))
        head, pixels = split(bank[number][frame][0])
        w, h = head["width"], head["height"]
        made.append(save(out, f"textures/{name}.png", png(w, h, decode(head["format"], w, h, pixels))))
    return Result(CONVERTED, made)


def do_texture_list(disc, out):
    listing = {}
    for name, t in plan(disc).items():
        listing[name] = {**t["head"], "format": FORMATS[t["head"]["format"]], "packed": t["packed"], "uses": sorted(
            {f"{folder}{bank} {number}" for folder, bank, number in t["uses"]})}
    table = words(disc.read("TEXTABLE.bin"), "H")
    return Result(CONVERTED, [save(out, "textures/textures.json", listing), save(out, "textures/texture_table.json", table)])


def do_screens(disc, out):
    offsets, data, made = words(disc.read("SCREENS.tab")), disc.read("SCREENS.bin"), []
    for i, start in enumerate(offsets[:offsets.index(0xFFFFFFFF) - 1]):
        w, h = struct.unpack_from(">2H", data, start)
        made.append(save(out, f"pictures/screen_{i}.png", png(w, h, decode(5, w, h, data[start + 16:]))))
    return Result(CONVERTED, made)


def ycbcr_rows(data):
    """Y'CbCr 4:2:2 as in the frame buffer (Y0 Cb Y1 Cr) -> RGBA."""
    out = bytearray()
    clamp = lambda v: 0 if v < 0 else 255 if v > 255 else int(v + 0.5)  # noqa: E731
    cache = {}
    for i in range(0, len(data) - 3, 4):
        four = data[i:i + 4]
        two = cache.get(four)
        if two is None:
            cb, cr, two = four[1] - 128, four[3] - 128, b""
            for y in (four[0], four[2]):
                y = 1.164 * (y - 16)
                two += bytes((clamp(y + 1.596 * cr), clamp(y - 0.392 * cb - 0.813 * cr), clamp(y + 2.017 * cb), 255))
            cache[four] = two
        out += two
    return bytes(out)


def do_splash(disc, out, path):
    data = disc.read(path)
    if len(data) != 640 * 480 * 2:
        raise ValueError(f"{path}: {len(data)} bytes, not 640 x 480 pixels")
    return Result(CONVERTED, [save(out, "pictures/splashScreen.png", png(640, 480, ycbcr_rows(data)))])


def do_icons(disc, out, paths):
    return Result(CONVERTED, [save(out, f"pictures/{p}.png", png(32, 32, decode(5, 32, 32, disc.read(p)))) for p in paths])


def do_tpl(disc, out, path):
    """TPL, the texture file of the GameCube SDK: magic, count, offset of a list of (picture header, palette header)."""
    data, made, skipped = disc.read(path), [], []
    magic, count, at = struct.unpack_from(">3I", data)
    if magic != 0x0020AF30:
        raise ValueError(f"{path}: not a TPL file")
    for i in range(count):
        head = struct.unpack_from(">I", data, at + 8 * i)[0]
        h, w, fmt, start = struct.unpack_from(">2H2I", data, head)
        if fmt not in FORMATS:
            skipped.append(f"picture {i}: format {fmt}")
            continue
        made.append(save(out, f"pictures/{path}_{i}.png", png(w, h, decode(fmt, w, h, data[start:start + mip_size(fmt, w, h, 0)]))))
    return Result(CONVERTED, made, "; ".join(skipped))


def grey_png(w, h, pixels):
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    raw = b"".join(b"\0" + pixels[y * w:(y + 1) * w] for y in range(h))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


def storyboard(raw):
    """One entry of STORYBOARD.bin: u32 size (little-endian), 09, raw deflate. Unpacked: u16 width, u16 height, 3 bits per pixel, lowest
    bits first, 7 = white. Returns width, height and one byte per pixel."""
    size = int.from_bytes(raw[:4], "little")
    data = zlib.decompress(raw[5:], -15)
    if len(data) != size:
        raise ValueError(f"unpacked to {len(data)} bytes, not {size}")
    w, h = struct.unpack_from(">2H", data)
    shades = bytes(v * 255 // 7 for v in range(8))
    packed = data[4:4 + w * h * 3 // 8]
    groups = (int.from_bytes(packed[p:p + 3], "little") for p in range(0, len(packed), 3))
    return w, h, bytes(shades[g >> 3 * k & 7] for g in groups for k in range(8))


def do_storyboard(disc, out, first, last):
    tab, data, made = words(disc.read("STORYBOARD.tab")), disc.read("STORYBOARD.bin"), []
    for i in range(first, last):
        made.append(save(out, f"storyboard/{i:02}.png", grey_png(*storyboard(data[tab[i]:tab[i + 1]]))))
    return Result(CONVERTED, made)


def jobs(disc):
    # Textures that occur in the same folders go together, so that the sources of a job are exactly the files its pictures are in.
    groups = collections.defaultdict(list)
    for name, t in plan(disc).items():
        groups[tuple(sorted({f"{folder}{bank}" for folder, bank, _ in t["uses"]}))].append((*t["at"], name))
    for places, wanted in groups.items():
        sources = tuple(p + e for p in places for e in (".bin", ".tab"))
        wanted.sort()
        for i in range(0, len(wanted), PER_JOB):
            yield Job("textures", do_textures, (wanted[i:i + PER_JOB],), sources)
    banks = tuple(f"{f}{b}{e}" for f in folders(disc) for b in BANKS for e in (".tab", ".bin") if f"{f}{b}{e}" in disc)
    yield Job("textures", do_texture_list, (), (*banks, "TEXTABLE.bin"))
    yield Job("pictures", do_screens, (), ("SCREENS.bin", "SCREENS.tab"))
    if "splashScreen.bin" in disc:
        yield Job("pictures", do_splash, ("splashScreen.bin",), ("splashScreen.bin",))
    icons = tuple(sorted(p for p in disc.files if p.startswith("card/foxicon")))
    if icons:
        yield Job("pictures", do_icons, (icons,), icons)
    for path in sorted(disc.files):
        if path.lower().endswith(".tpl"):
            yield Job("pictures", do_tpl, (path,), (path,))
    if "STORYBOARD.tab" in disc:
        count = words(disc.read("STORYBOARD.tab")).index(0xFFFFFFFF) - 1
        for i in range(0, count, 12):
            yield Job("pictures", do_storyboard, (i, min(count, i + 12)), ("STORYBOARD.bin", "STORYBOARD.tab", "STORYBOARD.ind"))
