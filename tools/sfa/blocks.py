"""Compressed blocks: "ZLB" (zlib), "LZOn" (LZO1X) and the FACEFEED wrapper."""
import struct
import zlib


def lzo1x(data):
    """Decompresses an LZO1X stream."""
    out = bytearray()
    ip, state = 0, 0

    def run(base):
        nonlocal ip
        n = 0
        while data[ip] == 0:
            n += 255
            ip += 1
        n += base + data[ip]
        ip += 1
        return n

    def copy(distance, length):
        if distance > len(out):
            raise ValueError("LZO match before the start of the output")
        for _ in range(length):
            out.append(out[-distance])

    if data[0] > 17:
        n = data[0] - 17
        out += data[1:1 + n]
        ip, state = 1 + n, min(n, 4)
    while True:
        t = data[ip]
        ip += 1
        if t < 16:
            if state == 0:
                n = 3 + (t if t else run(15))
                out += data[ip:ip + n]
                ip += n
                state = 4
                continue
            b = data[ip]
            ip += 1
            if state < 4:
                copy(1 + (t >> 2) + (b << 2), 2)
            else:
                copy(2049 + (t >> 2) + (b << 2), 3)
            state = t & 3
        elif t < 64:
            base = 31 if t >= 32 else 7
            n = 2 + (t & base or run(base))
            low = data[ip] | data[ip + 1] << 8
            ip += 2
            if t >= 32:
                copy(1 + (low >> 2), n)
            else:
                distance = ((t & 8) << 11) + (low >> 2)
                if distance == 0:
                    break
                copy(0x4000 + distance, n)
            state = low & 3
        else:
            b = data[ip]
            ip += 1
            if t < 128:
                copy(1 + (t >> 2 & 7) + (b << 3), 3 + (t >> 5 & 1))
            else:
                copy(1 + (t >> 2 & 7) + (b << 3), 5 + (t >> 5 & 3))
            state = t & 3
        out += data[ip:ip + state]
        ip += state
    return bytes(out)


def unpack(data, offset=0):
    """Decompresses the block at `offset`; returns (contents, bytes used). Other data gives (None, 0)."""
    magic = data[offset:offset + 4]
    if magic == b"\xFA\xCE\xFE\xED":
        start = 0x18 + struct.unpack_from(">I", data, offset + 8)[0]
        out, used = unpack(data, offset + start)
        return out, used and used + start
    if magic == b"ZLB\0":
        _, size, packed = struct.unpack_from(">3I", data, offset + 4)
        out = zlib.decompress(data[offset + 16:offset + 16 + packed])
        if len(out) != size:
            raise ValueError(f"ZLB output is {len(out)} bytes, not {size}")
        return out, 16 + packed
    if magic == b"LZOn":
        size, packed = struct.unpack_from(">2I", data, offset + 8)
        out = lzo1x(data[offset + 16:offset + 16 + packed])
        if len(out) not in (size, size - 0x80):     # the texture banks give 128 bytes too many
            raise ValueError(f"LZO output is {len(out)} bytes, not {size}")
        return out, 16 + packed
    return None, 0


def find_blocks(data):
    """Offsets of all ZLB and LZOn blocks in a file."""
    found = []
    for magic in (b"ZLB\0", b"LZOn"):
        p = data.find(magic)
        while p >= 0:
            found.append(p)
            p = data.find(magic, p + 4)
    return sorted(found)
