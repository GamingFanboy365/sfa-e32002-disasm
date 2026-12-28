"""Texture banks (TEX0, TEX1, TEXPRE), GameCube texture decoding and PNG output."""
import struct
import zlib

from .blocks import unpack

FORMATS = {0: "I4", 1: "I8", 2: "IA4", 3: "IA8", 4: "RGB565", 5: "RGB5A3", 6: "RGBA8", 14: "CMPR"}
# format -> tile width, tile height, bytes in a tile
TILES = {0: (8, 8, 32), 1: (8, 4, 32), 2: (8, 4, 32), 3: (4, 4, 32), 4: (4, 4, 32), 5: (4, 4, 32), 6: (4, 4, 64),
         14: (8, 8, 32)}


def rgb565(v):
    r, g, b = v >> 11, v >> 5 & 63, v & 31
    return bytes((r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2, 255))


def rgb5a3(v):
    if v & 0x8000:
        r, g, b = v >> 10 & 31, v >> 5 & 31, v & 31
        return bytes((r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2, 255))
    a = v >> 12 & 7
    return bytes(((v >> 8 & 15) * 17, (v >> 4 & 15) * 17, (v & 15) * 17, a << 5 | a << 2 | a >> 1))


def _dxt(tile, at):
    """One 4x4 block of a CMPR tile, as four rows of four pixels."""
    a, b, bits = struct.unpack_from(">HHI", tile, at)
    pa, pb = rgb565(a), rgb565(b)
    if a > b:
        pal = (pa, pb, bytes([(2 * x + y) // 3 for x, y in zip(pa, pb)]), bytes([(x + 2 * y) // 3 for x, y in zip(pa, pb)]))
    else:
        mid = bytes([(x + y) // 2 for x, y in zip(pa, pb)])
        pal = (pa, pb, mid, mid[:3] + b"\0")
    return [b"".join(pal[bits >> (30 - 2 * (r * 4 + c)) & 3] for c in range(4)) for r in range(4)]


def _tile(fmt, t):
    """Rows of RGBA bytes for one tile."""
    if fmt == 14:
        q = [_dxt(t, 8 * i) for i in range(4)]
        return [a + b for a, b in zip(q[0], q[1])] + [a + b for a, b in zip(q[2], q[3])]
    if fmt == 0:
        px = [bytes((v * 17,)) * 4 for b in t for v in (b >> 4, b & 15)]
        w = 8
    elif fmt == 1:
        px, w = [bytes((v,)) * 4 for v in t], 8
    elif fmt == 2:
        px, w = [bytes((v & 15,) * 3 + (v >> 4,)).translate(_NIBBLE) for v in t], 8
    elif fmt == 3:
        px, w = [bytes((t[i + 1],) * 3 + (t[i],)) for i in range(0, 32, 2)], 4
    elif fmt == 6:
        px, w = [bytes((t[i + 1], t[i + 32], t[i + 33], t[i])) for i in range(0, 32, 2)], 4
    else:
        conv = rgb565 if fmt == 4 else rgb5a3
        px, w = [conv(v) for v in struct.unpack(">16H", t)], 4
    return [b"".join(px[i:i + w]) for i in range(0, len(px), w)]


_NIBBLE = bytes((i & 15) * 17 for i in range(256))


def image_size(fmt, w, h):
    tw, th, n = TILES[fmt]
    return -(-w // tw) * -(-h // th) * n


def decode(fmt, w, h, data):
    """GameCube texture memory -> RGBA rows, top row first."""
    tw, th, n = TILES[fmt]
    if len(data) < image_size(fmt, w, h):
        raise ValueError(f"{w}x{h} {FORMATS[fmt]} needs {image_size(fmt, w, h)} bytes, got {len(data)}")
    out, p, cache = [], 0, {}
    for _ in range(-(-h // th)):
        rows = [[] for _ in range(th)]
        for _ in range(-(-w // tw)):
            raw = data[p:p + n]
            p += n
            tile = cache.get(raw)
            if tile is None:
                tile = cache[raw] = _tile(fmt, raw)
            for r, part in zip(rows, tile):
                r.append(part)
        out += [b"".join(r)[:w * 4] for r in rows]
    return b"".join(out[:h])


def png(w, h, rgba):
    raw = b"".join(b"\0" + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def mip_size(fmt, w, h, levels):
    """Bytes of an image with `levels` smaller copies after it."""
    return sum(image_size(fmt, max(1, w >> k), max(1, h >> k)) for k in range(levels + 1))


def split(data):
    """Header fields and pixels of a decompressed texture. The banks in frontend/ and
    swapcircle/ have a 32-byte header, all others 96."""
    w, h = struct.unpack_from(">2H", data, 0x0A)
    fmt, max_lod = data[0x16], data[0x1D]
    length = len(data) - mip_size(fmt, w, h, max_lod)
    if length == 0x40:      # texture 1634 (IA4, 256x256) lacks the smallest copy
        length = 0x60
    if length not in (0x20, 0x60):
        raise ValueError(f"{w}x{h} format {fmt}, {max_lod} mipmaps: {length} bytes left for the header")
    return {"width": w, "height": h, "format": fmt, "wrap_s": data[0x17], "wrap_t": data[0x18],
            "min_filter": data[0x19], "mag_filter": data[0x1A], "max_lod": max_lod, "header": length}, data[length:]


def read_bank(tab, data):
    """Yields (texture number, [(decompressed frame, "ZLB", "LZOn" or "DIRn"), ...]).

    Bit 31 of an entry marks a texture that is in this bank."""
    for i, (entry,) in enumerate(struct.iter_unpack(">I", tab)):
        if entry == 0xFFFFFFFF:
            return
        if not entry >> 31:
            continue
        start, count = (entry & 0xFFFFFF) * 2, entry >> 24 & 0x7F
        offsets = struct.unpack_from(f">{count}I", data, start) if count > 1 else (0,)
        yield i, [_frame(data, start + o) for o in offsets]


def _frame(data, at):
    if data[at:at + 4] == b"DIRn":      # stored block: a 32-byte header, then the contents
        size = struct.unpack_from(">I", data, at + 8)[0]
        inner = data[at + 0x20:at + 0x20 + size]
        return unpack(inner)[0] or inner, "DIRn"
    out = unpack(data, at)[0]
    if out is None:
        raise ValueError(f"no compressed block at {at:#x}")
    return out, data[at:at + 4].rstrip(b"\0").decode()
