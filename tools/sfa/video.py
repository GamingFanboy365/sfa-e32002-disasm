"""Films: THP (motion JPEG with ADPCM sound) and HVQM4 to AVI."""
import os
import struct
from fractions import Fraction

from .job import CONVERTED, Job, Result

RIFF_LIMIT = 1 << 30        # a plain AVI should stay below this; longer films would need several files


def jobs(disc):
    for path in sorted(disc.files):
        ext = path.rsplit(".", 1)[-1].lower()
        if ext == "thp":
            yield Job("video", convert_thp, (path,), (path,))
        elif ext == "h4m":
            try:
                groups = read_hvqm_header(disc.read(path, 0, HVQM_HEADER))["groups"]
            except ValueError:
                groups = 1          # the job reports what is wrong
            for first in range(0, groups, HVQM_GROUPS_PER_JOB):
                yield Job("video", convert_hvqm, (path, first, HVQM_GROUPS_PER_JOB), (path,))


class Avi:
    """Writes an AVI file piece by piece. `video` is (four-character code, width, height, bits per pixel, bytes per frame or 0),
    `rate` the frames per second as a Fraction, `sound` (channels, samples per second) for 16-bit PCM or None."""

    def __init__(self, file, video, rate, sound=None):
        self.file, self.video, self.rate, self.sound = file, video, rate, sound
        self.index = []         # (chunk name, offset from the word "movi", size)
        self.frames = self.sound_bytes = self.largest = self.largest_sound = 0
        self.pos = 4
        file.write(self._header())

    def _chunk(self, name, data):
        size = len(data)
        self.index.append((name, self.pos, size))
        self.file.write(name + struct.pack("<I", size))
        self.file.write(data)
        if size & 1:
            self.file.write(b"\0")
        self.pos += 8 + size + (size & 1)
        if self.pos > RIFF_LIMIT:
            raise ValueError("the film is too long for one AVI file")

    def frame(self, data):
        self._chunk(b"00dc", data)
        self.frames += 1
        self.largest = max(self.largest, len(data))

    def samples(self, data):
        self._chunk(b"01wb", data)
        self.sound_bytes += len(data)
        self.largest_sound = max(self.largest_sound, len(data))

    def _header(self):
        return avi_header(self.video, self.rate, self.sound, self.frames, self.sound_bytes, self.pos, len(self.index),
                          self.largest, self.largest_sound)

    def close(self):
        """Adds the index and fills in the numbers that were not known at the start."""
        self.file.write(b"idx1" + struct.pack("<I", 16 * len(self.index)))
        self.file.write(b"".join(struct.pack("<4s3I", name, 0x10, offset, size) for name, offset, size in self.index))
        self.file.seek(0)
        self.file.write(self._header())


def avi_header(video, rate, sound, frames, sound_bytes, movi, chunks, largest, largest_sound=0):
    """Everything before the first chunk. `movi` is the size of the "movi" list, `chunks` the number of index entries."""
    code, width, height, bits, size = video
    rate, scale = rate.numerator, rate.denominator
    size = size or width * height * 3
    main = struct.pack("<14I", scale * 1000000 // rate, 0, 0, 0x110 if sound else 0x10, frames, 0, 2 if sound else 1,
                       largest + 8, width, height, 0, 0, 0, 0)
    lists = [riff(b"LIST", b"strl" + riff(b"strh", struct.pack(
        "<4s4sIHHIIIIIIII4H", b"vids", code, 0, 0, 0, 0, scale, rate, 0, frames, largest, 0xFFFFFFFF, 0, 0, 0, width, height))
        + riff(b"strf", struct.pack("<IiiHH4sIiiII", 40, width, height, 1, bits, code, size, 0, 0, 0, 0)))]
    if sound:
        channels, hz = sound
        unit = channels * 2
        lists.append(riff(b"LIST", b"strl" + riff(b"strh", struct.pack(
            "<4s4sIHHIIIIIIII4H", b"auds", b"\0" * 4, 0, 0, 0, 0, unit, hz * unit, 0, sound_bytes // unit, largest_sound,
            0xFFFFFFFF, unit, 0, 0, 0, 0)) + riff(b"strf", struct.pack("<HHIIHHH", 1, channels, hz, hz * unit, unit, 16, 0))))
    head = riff(b"LIST", b"hdrl" + riff(b"avih", main) + b"".join(lists))
    return (b"RIFF" + struct.pack("<I", 4 + len(head) + 8 + movi + 8 + 16 * chunks) + b"AVI " + head
            + b"LIST" + struct.pack("<I", movi) + b"movi")


def riff(name, data):
    return name + struct.pack("<I", len(data)) + data + b"\0" * (len(data) & 1)


def frame_rate(value):
    """29.97 in a header means 30000/1001."""
    for whole in (24, 30, 60):
        if abs(value - whole * 1000 / 1001) < 0.005:
            return Fraction(whole * 1000, 1001)
    return Fraction(value).limit_denominator(1000)


# ---- THP ----

JFIF = b"\xff\xe0\0\x10JFIF\0\1\1\0\0\1\0\1\0\0"


def read_thp_header(data):
    """`data` is the start of the file. Returns a dict; the sizes and offsets are those of the file."""
    if len(data) < 0x30 or data[:4] != b"THP\0":
        raise ValueError("not a THP film")
    version, _, _, rate, frames, first_size, _, parts, _, first, _ = struct.unpack_from(">3If7I", data, 4)
    if version not in (0x10000, 0x11000) or not 1 <= rate <= 120:
        raise ValueError(f"THP version {version:#x} at {rate} frames per second is not supported")
    if parts + 44 > len(data):
        raise ValueError("the THP header is cut off")
    count = struct.unpack_from(">I", data, parts)[0]
    kinds = data[parts + 4:parts + 20]
    film = {"rate": rate, "frames": frames, "first": first, "first_size": first_size, "sound": None, "parts": list(kinds[:count])}
    if film["parts"] not in ([0], [0, 1]):
        raise ValueError(f"unexpected THP parts {film['parts']}")
    p = parts + 20
    film["width"], film["height"] = struct.unpack_from(">2I", data, p)
    if count == 2:
        film["sound"] = struct.unpack_from(">3I", data, p + (8 if version == 0x10000 else 12))  # channels, samples per second, samples
        if film["sound"][0] not in (1, 2):
            raise ValueError(f"THP sound with {film['sound'][0]} channels")
    return film


def jpeg_from_thp(data):
    """A normal JPEG file from a THP picture, which has no zero byte after each FF of its compressed data and no JFIF header."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("a THP picture does not start like a JPEG")
    p = 2
    while True:
        if p + 4 > len(data) or data[p] != 0xFF:
            raise ValueError("a THP picture has a broken header")
        marker, size = data[p + 1], struct.unpack_from(">H", data, p + 2)[0]
        if marker == 0xDD and data[p + 4:p + 6] != b"\0\0":
            raise ValueError("a THP picture uses restart marks")
        p += 2 + size
        if marker == 0xDA:
            break
    end = data.rfind(b"\xff\xd9")
    if end < p:
        raise ValueError("a THP picture has no end mark")
    return b"\xff\xd8" + JFIF + data[2:p] + data[p:end].replace(b"\xff", b"\xff\0") + b"\xff\xd9"


def adpcm_channel(data, count, coefs, y1, y2):
    """DSP ADPCM: 8 bytes hold 14 samples. The first byte gives the pair of factors and the shift."""
    out = []
    add = out.append
    for p in range(0, (count + 13) // 14 * 8, 8):
        head = data[p]
        a, b, scale = coefs[head >> 3 & 14], coefs[(head >> 3 & 14) + 1], 2048 << (head & 15)
        for byte in data[p + 1:p + 8]:
            y = (((byte >> 4 ^ 8) - 8) * scale + a * y1 + b * y2 + 1024) >> 11
            y2, y1 = y1, 32767 if y > 32767 else -32768 if y < -32768 else y
            add(y1)
            y = (((byte & 15 ^ 8) - 8) * scale + a * y1 + b * y2 + 1024) >> 11
            y2, y1 = y1, 32767 if y > 32767 else -32768 if y < -32768 else y
            add(y1)
    del out[count:]
    return out


def sound_from_thp(data, channels):
    """One frame's sound as 16-bit little-endian PCM."""
    size, count = struct.unpack_from(">2I", data)
    if (count + 13) // 14 * 8 > size or 80 + channels * size > len(data):
        raise ValueError("the sound of a THP frame is cut off")
    out = [0] * (count * channels)
    for c in range(channels):
        coefs = struct.unpack_from(">16h", data, 8 + 32 * c)
        y1, y2 = struct.unpack_from(">2h", data, 72 + 4 * c)
        out[c::channels] = adpcm_channel(data[80 + c * size:80 + (c + 1) * size], count, coefs, y1, y2)
    return struct.pack(f"<{len(out)}h", *out)


def convert_thp(disc, out, path):
    """The pictures are copied without a new compression, the sound becomes PCM."""
    film = read_thp_header(disc.read(path, 0, 0x100))
    name = f"video/{path}.avi"
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    heads = 8 + 4 * len(film["parts"])      # next size, previous size, one size per part
    p, size, note = film["first"], film["first_size"], ""
    with target.open("wb") as f:
        avi = Avi(f, (b"MJPG", film["width"], film["height"], 24, 0), frame_rate(film["rate"]), film["sound"] and film["sound"][:2])
        for number in range(film["frames"]):
            try:
                data = disc.read(path, p, size)
                if len(data) < size or size < heads:
                    raise ValueError("the file ends early")
                following, _, *sizes = struct.unpack_from(f">{heads // 4}I", data)
                picture = jpeg_from_thp(data[heads:heads + sizes[0]])
                sound = film["sound"] and sound_from_thp(data[heads + sizes[0]:], film["sound"][0])
            except (ValueError, struct.error, IndexError) as e:
                note = f"stopped at frame {number} of {film['frames']}: {e}"
                break
            avi.frame(picture)
            if sound:
                avi.samples(sound)
            p, size = p + size, following
        avi.close()
    if not avi.frames:
        target.unlink()
        raise ValueError(f"{path}: {note or 'no frames'}")
    return Result(CONVERTED, [name], note)


# ---- HVQM4 ----
#
# A picture is cut into blocks of 4 x 4 pixels for each of Y, U and V; U and V have half the width and height of Y. Each block
# has a mean value ("DC") and a kind, 0 to 8, that says how the detail is made:
#   0     a smooth slope towards the means of the four neighbours
#   1-5   a sum of that many small patterns, each picked out of a "nest" of pixels and multiplied by a factor
#   6     16 plain pixels
#   8     flat
# In an I picture the nest is a 70 x 38 part of the picture's own Y means. A P picture is made of squares of 8 x 8 pixels that are
# either coded as above or moved from the picture before. A moved block may get a new mean and contrast and patterns, for which
# the nest is the part of the picture before around the place it came from.

HVQM_HEADER = 0x44
HVQM_GROUPS_PER_JOB = 10
NEST_WIDTH, NEST_HEIGHT = 70, 38
# in P pictures the four Y blocks of a square are stored as top left, bottom left, bottom right, top right
SQUARE = ((0, 0), (0, 1), (1, 1), (1, 0))


def read_hvqm_header(data):
    if len(data) < HVQM_HEADER or data[:5] != b"HVQM4":
        raise ValueError("not an HVQM4 film")
    head, body, groups, frames, sounds, micro = struct.unpack_from(">6I", data, 0x10)
    width, height, across, down = struct.unpack_from(">2H2B", data, 0x34)
    if data[5:9] != b" 1.3" or head != HVQM_HEADER:
        raise ValueError(f"HVQM4 version {data[5:16]!r} is not supported")
    if (across, down) != (2, 2) or width % 8 or height % 8 or width < 4 * NEST_WIDTH or height < 4 * NEST_HEIGHT:
        raise ValueError(f"HVQM4 pictures of {width} x {height} with colour sampling {across}, {down} are not supported")
    if not micro or not 0 < groups <= frames:
        raise ValueError("the HVQM4 film has no pictures or a broken header")
    if frames > RIFF_LIMIT // (width * height * 3 // 2 + 8):
        raise ValueError("the film is too long for one AVI file")
    return {"body": body, "groups": groups, "frames": frames, "sounds": sounds, "micro": micro, "width": width, "height": height}


class Bits:
    """One of the pieces of a picture: a byte count and a string of bits, highest first, that may begin with a Huffman tree."""

    def __init__(self, data, offset, signed=False):
        size = struct.unpack_from(">I", data, offset)[0]
        if offset + 4 + size > len(data):
            raise ValueError("a piece of an HVQM4 picture runs past its end")
        self.raw = data[offset + 4:offset + 4 + size]
        self.bits = format(int.from_bytes(b"\1" + self.raw, "big"), "b")[1:] + "0" * 64
        self.pos, self.signed = 0, signed

    def tree(self):
        """1 stands for a fork, with the branch for 0 first; 0 for a value of 8 bits. An empty piece has no tree."""
        if not self.raw:
            return 0
        self.pos += 1
        if self.bits[self.pos - 1] == "1":
            low = self.tree()
            return low, self.tree()
        value = int(self.bits[self.pos:self.pos + 8], 2)
        self.pos += 8
        return value - 256 if self.signed and value > 127 else value

    def number(self, count):
        self.pos += count
        return int(self.bits[self.pos - count:self.pos], 2)

    def symbol(self, tree):
        bits, p = self.bits, self.pos
        while type(tree) is tuple:
            tree = tree[bits[p] == "1"]
            p += 1
        self.pos = p
        return tree

    def total(self, tree, more=(255,)):
        """A number that may be split: after one of the values in `more` another one follows."""
        value = step = self.symbol(tree)
        while step in more:
            if type(tree) is int:
                raise ValueError("an HVQM4 number has no end")
            step = self.symbol(tree)
            value += step
        return value

    def signed_total(self, tree):
        return self.total(tree, (-128, 127))


class Kinds:
    """The kinds of the blocks. After a 0 comes the number of further zeros, from a second piece."""

    def __init__(self, kinds, runs, tree, run_tree):
        self.kinds, self.runs, self.tree, self.run_tree, self.zeros = kinds, runs, tree, run_tree, 0

    def next(self):
        if self.zeros:
            self.zeros -= 1
            return 0
        kind = self.kinds.symbol(self.tree)
        if not kind:
            self.zeros = self.runs.symbol(self.run_tree)
        return kind


def smooth_block(mean, top, bottom, left, right):
    c, t, b, l, r = 8 * mean + 4, 2 * top, 2 * bottom, 2 * left, 2 * right
    d = 2 * mean
    tl, tr, bl, br = c - top - left, c - top - right, c - bottom - left, c - bottom - right
    out = (br + t + l - d, br + t, bl + t, bl + t + r - d,
           br + l, br + d, bl + d, bl + r,
           tr + l, tr + d, tl + d, tl + r,
           tr + b + l - d, tr + b, tl + b, tl + b + r - d)
    if min(out) < 0 or max(out) > 2047:
        return bytes([0 if v < 0 else 255 if v > 2047 else v >> 3 for v in out])
    return bytes([v >> 3 for v in out])


class HvqmDecoder:
    def __init__(self, width, height):
        self.sizes = ((width, height), (width // 2, height // 2), (width // 2, height // 2))
        self.planes = None      # the last picture: Y, U and V as bytearrays
        self.nest = None

    def _open(self, data, count, start):
        """The pieces that I and P pictures share: kinds and zero runs for Y and for U with V; then means, factors and raw data
        for each of Y, U and V. The trees stand in the first piece that needs them."""
        offsets = [start + 4 * count + n for n in struct.unpack_from(f">{count}I", data, start)]
        self.mean_shift, self.shift = data[4], data[5]
        if self.mean_shift > 7 or self.shift > 16:
            raise ValueError("an HVQM4 picture has a broken header")
        kinds, runs, kinds2, runs2 = (Bits(data, n) for n in offsets[:4])
        tree, self.run_tree = kinds.tree(), runs.tree()
        self.kinds = [Kinds(kinds, runs, tree, self.run_tree), Kinds(kinds2, runs2, tree, self.run_tree)]
        self.means = [Bits(data, n, True) for n in offsets[4:13:3]]
        self.mean_tree = self.means[0].tree()
        self.factors = [Bits(data, n) for n in offsets[5:13:3]]
        self.factor_tree = self.factors[0].tree()
        self.raw = [Bits(data, n).raw for n in offsets[6:13:3]]
        self.at = [0, 0, 0]
        return offsets[13:]

    def _patterns(self, plane, count, nest, base, pitch):
        """The sum of `count` patterns times their factors. 16 bits describe one: column and row in the nest, steps of 1 or 2
        pixels, the two lowest bits of the factor, and its sign. Each factor is the one before plus the coded number."""
        raw, p = self.raw[plane], self.at[plane]
        if p + 2 * count > len(raw):
            raise ValueError("the patterns of an HVQM4 picture are cut off")
        self.at[plane] = p + 2 * count
        out, factor = [0] * 16, 0
        for p in range(p, p + 2 * count, 2):
            word = raw[p] << 8 | raw[p + 1]
            factor += 4 * self.factors[plane].symbol(self.factor_tree) + (word >> 13 & 3)
            step, line = (word >> 11 & 1) + 1, ((word >> 12 & 1) + 1) * pitch
            first = base + (word & 63) + (word >> 6 & 31) * pitch
            if first < 0 or first + 3 * (step + line) >= len(nest):
                raise ValueError("a pattern of an HVQM4 picture lies outside its nest")
            block = [v >> 4 for q in range(first, first + 4 * line, line) for v in nest[q:q + 3 * step + 1:step]]
            spread = max(block) - min(block)
            if spread:
                f = 256 // spread * 16 * factor
                if word & 0x8000:
                    f = -f
                out = [a + f * v for a, v in zip(out, block)]
        return out

    def _plain(self, plane):
        p = self.at[plane]
        self.at[plane] = p + 16
        block = self.raw[plane][p:p + 16]
        if len(block) < 16:
            raise ValueError("the pixels of an HVQM4 picture are cut off")
        return block

    def _still_block(self, plane, kind, mean, top, bottom, left, right):
        if kind == 0:
            if mean == top == bottom == left == right:
                return bytes((mean,)) * 16
            return smooth_block(mean, top, bottom, left, right)
        if kind < 6:
            block = self._patterns(plane, kind, self.nest, 0, NEST_WIDTH)
            add, shift = (mean << self.shift) - (sum(block) >> 4), self.shift
            return bytes([0 if v < 0 else 255 if v > 255 else v for v in [v + add >> shift for v in block]])
        if kind == 6:
            return self._plain(plane)
        if kind == 8:
            return bytes((mean,)) * 16
        raise ValueError(f"unknown kind {kind} of HVQM4 block")

    def _moved_block(self, plane, kind, rows, x, y, base):
        """Changes 4 x 4 pixels of `rows`: new mean, new contrast, and kind - 1 patterns from the picture before."""
        old = [v for row in rows[y:y + 4] for v in row[x:x + 4]]
        if kind == 6:
            block = self._plain(plane)
        elif kind < 6:
            add = self.means[plane].signed_total(self.mean_tree) << self.shift
            contrast = self.means[plane].signed_total(self.mean_tree)
            spread = max(old) - min(old)
            if spread:
                contrast *= 4096 // spread
            extra = self._patterns(plane, kind - 1, self.planes[0], base, self.sizes[0][0])
            add -= sum(extra) >> 4
            mean, shift = sum(old) + 8 >> 4, self.shift
            block = bytes([0 if v < 0 else 255 if v > 255 else v for v in
                           [v + (add + e + (v - mean) * contrast >> shift) for v, e in zip(old, extra)]])
        else:
            raise ValueError(f"unknown kind {kind} of moved HVQM4 block")
        for k in range(4):
            rows[y + k][x:x + 4] = block[4 * k:4 * k + 4]

    def i_picture(self, data):
        zero_runs = [Bits(data, n) for n in self._open(data, 16, 12)]
        nest_x, nest_y = struct.unpack_from(">2H", data, 8)
        planes = []
        for plane, (width, height) in enumerate(self.sizes):
            across, count, shift = width // 4, width * height // 16, self.mean_shift
            if plane < 2:
                pairs = [self.kinds[plane].next() for _ in range(count)]
            kinds = pairs if plane == 0 else [k & 15 for k in pairs] if plane == 1 else [k >> 4 for k in pairs]
            means, zeros = [], 0
            for k in range(count):
                if zeros:
                    zeros -= 1
                    change = 0
                else:
                    change = self.means[plane].signed_total(self.mean_tree)
                    if not change:
                        zeros = zero_runs[plane].total(self.run_tree)
                top = means[k - across] if k >= across else 127
                left = means[k - 1] if k % across else top
                means.append((top + left + 1 >> 1) + (change << shift) & 255)
            if plane == 0:
                if nest_x + NEST_WIDTH > across or (nest_y + NEST_HEIGHT) * across > count:
                    raise ValueError("the nest of an HVQM4 picture lies outside it")
                self.nest = [v for y in range(nest_y, nest_y + NEST_HEIGHT)
                             for v in means[y * across + nest_x:y * across + nest_x + NEST_WIDTH]]
            image = bytearray(width * height)
            for k, mean in enumerate(means):
                x = k % across
                block = self._still_block(plane, kinds[k], mean, means[k - across] if k >= across else mean,
                                          means[k + across] if k + across < count else mean,
                                          means[k - 1] if x else mean, means[k + 1] if x < across - 1 else mean)
                p = (k - x) * 16 + 4 * x
                for n in (0, 4, 8, 12):
                    image[p:p + 4] = block[n:n + 4]
                    p += width
            planes.append(image)
        self.planes = planes

    def _move(self, plane, size, x, y, half_x, half_y):
        """`size` rows of `size` pixels of the picture before; a half pixel is the rounded mean of its neighbours."""
        width, height = self.sizes[plane]
        old = self.planes[plane]
        if x < 0 or y < 0 or x + size + half_x > width or y + size + half_y > height:
            raise ValueError("an HVQM4 block comes from outside the picture")
        p = y * width + x
        starts = range(p, p + size * width, width)
        if half_x:
            if half_y:
                return [bytearray([a + b + c + d + 2 >> 2 for a, b, c, d in zip(
                    old[q:q + size], old[q + 1:q + size + 1], old[q + width:q + width + size], old[q + width + 1:q + width + size + 1])])
                    for q in starts]
            return [bytearray([a + b + 1 >> 1 for a, b in zip(old[q:q + size], old[q + 1:q + size + 1])]) for q in starts]
        if half_y:
            return [bytearray([a + b + 1 >> 1 for a, b in zip(old[q:q + size], old[q + width:q + width + size])]) for q in starts]
        return [old[q:q + size] for q in starts]

    def p_picture(self, data):
        if self.planes is None:
            raise ValueError("an HVQM4 film starts with a P picture")
        if any(data[8:12]):
            raise ValueError("long moves in HVQM4 pictures are not supported")
        across_o, down_o, coded_o, plain_o = self._open(data, 17, 12)
        move_x, move_y = Bits(data, across_o, True), Bits(data, down_o, True)
        move_tree = move_x.tree()
        width = self.sizes[0][0]
        across, count = width // 8, width * self.sizes[0][1] // 64
        moved = self._squares(Bits(data, coded_o), Bits(data, plain_o), count)
        # the kinds of all blocks, then the means of all still blocks
        kinds = [None if way == 2 else [self.kinds[0].next() for _ in SQUARE] + [self.kinds[1].next()] for way in moved]
        means, now, shift = ({}, {}, {}), [127] * 3, self.mean_shift
        for k, way in enumerate(moved):
            if way:              # the change is counted from the square before, also from one row to the next
                now = [127] * 3
            if not way:
                x, y = k % across, k // across
                for plane in range(3):
                    for dx, dy in SQUARE if plane == 0 else SQUARE[:1]:
                        now[plane] = now[plane] + (self.means[plane].signed_total(self.mean_tree) << shift) & 255
                        means[plane][(2 * x + dx, 2 * y + dy) if plane == 0 else (x, y)] = now[plane]
        planes = [bytearray(len(p)) for p in self.planes]
        mx = my = 0
        for k, way in enumerate(moved):
            x, y = k % across, k // across
            if way:
                mx = (mx + move_x.signed_total(move_tree) + 32 & 63) - 32       # in half pixels, as a change from the last move
                my = (my + move_y.signed_total(move_tree) + 32 & 63) - 32
                base = (8 * y + (my >> 1) - 16) * width + 8 * x + (mx >> 1) - 32
            for plane in range(3):
                size, pitch = 4 if plane else 8, self.sizes[plane][0]
                blocks = SQUARE[:1] if plane else SQUARE
                if way:
                    half = 2 if plane else 1
                    rows = self._move(plane, size, size * x + (mx >> half), size * y + (my >> half), mx & 1, my & 1)
                else:
                    rows = [bytearray(size) for _ in range(size)]
                if way < 2:
                    for n, (dx, dy) in enumerate(blocks):
                        kind = kinds[k][n] if plane == 0 else kinds[k][4] & 15 if plane == 1 else kinds[k][4] >> 4
                        if way:
                            if kind:
                                self._moved_block(plane, kind, rows, 4 * dx, 4 * dy, base)
                            continue
                        bx, by = (x, y) if plane else (2 * x + dx, 2 * y + dy)
                        near = means[plane].get
                        mean = near((bx, by))
                        block = self._still_block(plane, kind, mean, near((bx, by - 1), mean), near((bx, by + 1), mean),
                                                  near((bx - 1, by), mean), near((bx + 1, by), mean))
                        for j in range(4):
                            rows[4 * dy + j][4 * dx:4 * dx + 4] = block[4 * j:4 * j + 4]
                p, image = (y * pitch + x) * size, planes[plane]
                for row in rows:
                    image[p:p + size] = row
                    p += pitch
        self.planes = planes

    def _squares(self, ways, plain, count):
        """For each square 0 (coded as in an I picture), 1 (moved and changed) or 2 (only moved)."""
        tree = ways.tree()
        out, way = [], ways.number(2)
        while True:
            out += [way] * ways.total(tree)
            if len(out) >= count:
                break
            way = (way + 1 + ways.number(1)) % 3
        if len(out) > count or 2 in out:
            raise ValueError("the squares of an HVQM4 P picture are broken")
        left = sum(out)
        if left:
            only = plain.number(1)
            flags = []
            while True:
                flags += [only] * plain.total(tree)
                if len(flags) >= left:
                    break
                only ^= 1
                if len(plain.bits) < plain.pos or type(tree) is int:
                    raise ValueError("the squares of an HVQM4 P picture are broken")
            flags = iter(flags)
            out = [way and 1 + next(flags) for way in out]
        return out


def convert_hvqm(disc, out, path, first, count):
    """Decodes groups `first` to `first` + `count` - 1; each begins with an I picture. The film becomes an AVI with uncompressed
    pictures of a fixed size, so that several jobs can each fill in their part of the same file."""
    film = read_hvqm_header(disc.read(path, 0, HVQM_HEADER))
    width, height = film["width"], film["height"]
    size = width * height * 3 // 2
    name = f"video/{path}.avi"
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    rate = frame_rate(1000000 / film["micro"])
    movi = 4 + (8 + size) * film["frames"]
    head = avi_header((b"I420", width, height, 12, size), rate, None, film["frames"], 0, movi, film["frames"], size)
    notes, done, number = [], 0, 0
    p = HVQM_HEADER
    with os.fdopen(os.open(target, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o644), "r+b") as f:
        f.truncate(len(head) + movi - 4 + 8 + 16 * film["frames"])
        if first == 0:
            f.write(head)
            f.seek(len(head) + movi - 4)
            f.write(b"idx1" + struct.pack("<I", 16 * film["frames"]))
            for k in range(film["frames"]):
                f.write(struct.pack("<4s3I", b"00db", 0x10, 4 + (8 + size) * k, size))
            if film["sounds"]:
                notes.append(f"{film['sounds']} blocks of sound were left out")
        for group in range(min(first + count, film["groups"])):
            head_of_group = disc.read(path, p, 20)
            if len(head_of_group) < 20:
                notes.append(f"the file ends before group {group}")
                break
            _, length, pictures, _, _ = struct.unpack(">5I", head_of_group)
            pictures = min(pictures, film["frames"] - number)
            if group >= first:
                decoder, note = HvqmDecoder(width, height), ""
                shown = b"\x10" * (width * height) + b"\x80" * (width * height // 2)
                f.seek(len(head) + (8 + size) * number)
                parts = hvqm_pictures(disc.read(path, p + 20, length))
                for k in range(pictures):
                    if not note:
                        try:
                            kind, data = next(parts, (0, b""))
                            if kind == 0x10:
                                decoder.i_picture(data)
                            elif kind == 0x20:
                                decoder.p_picture(data)
                            else:
                                raise ValueError(f"no picture, or one of kind {kind:#x}")
                            if struct.unpack_from(">I", data)[0] != k:
                                raise ValueError("the pictures are out of order")
                            shown = b"".join(decoder.planes)
                            done += 1
                        except (ValueError, IndexError, struct.error, RecursionError) as e:
                            note = f"group {group}: picture {k} and later ones could not be decoded ({e}) and repeat the one before"
                            notes.append(note)
                    f.write(b"00db" + struct.pack("<I", size) + shown)
            number += pictures
            p += 20 + length
    if not done:
        raise ValueError(f"{path}: {'; '.join(notes) or 'no pictures'}")
    return Result(CONVERTED, [name], "; ".join(notes))


def hvqm_pictures(data):
    """The kind (0x10 for I, 0x20 for P, 0x30 for B) and data of each picture of a group."""
    p = 0
    while p + 8 <= len(data):
        what, kind, size = struct.unpack_from(">2HI", data, p)
        if p + 8 + size > len(data):
            raise ValueError("a picture is cut off")
        if what == 1:
            yield kind, data[p + 8:p + 8 + size]
        p += 8 + size
