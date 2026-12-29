"""Banner and icon of a rebuilt GameCube image, and the length in its header.

The kiosk disc has no opening.bnr. Its program reads one all the same when it makes a save file on a memory card,
for the banner of that file, and card/foxicon1.img to 4.img and card/foxicon.pal for the icon (savecard.c, 0x8007E0DC).
None of them is on the disc, only eight pictures of the same head in another format, card/foxicon1 to 8. With the files
in place the program of 2002 uses them without a change."""
import struct

BANNER, ICON = (96, 32), (32, 32)
LOGO = ("cloudtreasure", 457)           # "StarFox Adventures: Dinosaur Planet", 128 x 64
PART = (3, 3, 122, 46)                  # of the logo: x, y, width, height; the tip of the lower wings is cut off
WIDTH = 86                              # of the logo in the banner
TOP, BOTTOM = (28, 62, 116), (6, 14, 36)  # background
USER_AREA = 0x434                       # disc header: start and length of the area with the files


def rgb5a3(colour):
    r, g, b, a = colour
    if a > 240:
        return 0x8000 | r >> 3 << 10 | g >> 3 << 5 | b >> 3
    return (a + 18) // 36 << 12 | r >> 4 << 8 | g >> 4 << 4 | b >> 4


def shrink(pixels, stride, part, width, height):
    """Average of the area that each new pixel covers; colours count by their opacity."""
    left, top, w, h = part
    out = []
    for y in range(height):
        for x in range(width):
            x0, x1, y0, y1 = left + x * w / width, left + (x + 1) * w / width, top + y * h / height, top + (y + 1) * h / height
            total, area = [0.0] * 4, 0.0
            for v in range(int(y0), min(int(y1) + 1, top + h)):
                for u in range(int(x0), min(int(x1) + 1, left + w)):
                    share = max(0, min(x1, u + 1) - max(x0, u)) * max(0, min(y1, v + 1) - max(y0, v))
                    r, g, b, a = pixels[v * stride + u]
                    total = [t + share * c for t, c in zip(total, (r * a, g * a, b * a, a))]
                    area += share
            a = total[3]
            out.append(tuple(round(c / a) for c in total[:3]) + (round(a / area),) if a else (0, 0, 0, 0))
    return out


def tiles(width, height, tw, th):
    for y in range(0, height, th):
        for x in range(0, width, tw):
            for v in range(y, y + th):
                for u in range(x, x + tw):
                    yield v * width + u


def banner(bank, title, long_title, about):
    """opening.bnr: a picture of 96 x 32 pixels and the texts that loaders show."""
    stride, _, pixels = bank.pixels(*LOGO)
    width, height = BANNER
    logo = shrink(pixels, stride, PART, WIDTH, height)
    picture = []
    for y in range(height):
        ground = [t + (b - t) * y / (height - 1) for t, b in zip(TOP, BOTTOM)]
        for x in range(width):
            u = x - (width - WIDTH) // 2
            r, g, b, a = logo[y * WIDTH + u] if 0 <= u < WIDTH else (0, 0, 0, 0)
            picture.append(tuple(round((c * a + s * (255 - a)) / 255) for c, s in zip((r, g, b), ground)) + (255,))
    data = b"BNR1" + bytes(28) + b"".join(struct.pack(">H", rgb5a3(picture[i])) for i in tiles(width, height, 4, 4))
    for text, size in ((title, 32), ("Rare / Nintendo", 32), (long_title, 64), ("Rare / Nintendo", 64), (about, 128)):
        text = text.encode("ascii")
        if len(text) >= size:
            raise ValueError(f"banner: {text} is longer than {size - 1} letters")
        data += text.ljust(size, b"\0")
    return data


def icon(disc):
    """The upright head, with the 256 colours that the program expects. The picture has 533: rare ones take the nearest kept."""
    raw = struct.unpack(">1024H", disc.read("card/foxicon2"))
    pixels = [0] * 1024
    for value, at in zip(raw, tiles(*ICON, 4, 4)):
        pixels[at] = value

    def split(c):
        if c & 0x8000:
            return tuple((c >> s & 31) * 255 / 31 for s in (10, 5, 0)) + (255,)
        return tuple((c >> s & 15) * 17 for s in (8, 4, 0)) + ((c >> 12 & 7) * 255 / 7,)

    count = {c: pixels.count(c) for c in set(pixels)}
    kept = []
    # from the most used colour on, first those that differ clearly from all kept ones, then closer and closer ones
    for limit in (1200, 600, 300, 150, 75, 30, 0):
        for c in sorted(count, key=lambda c: (-count[c], c)):
            if len(kept) < 256 and c not in kept and all(distance(split(c), split(k)) >= limit for k in kept):
                kept.append(c)
    nearest = {c: min(range(len(kept)), key=lambda i: distance(split(c), split(kept[i]))) for c in count}
    kept += [0] * (256 - len(kept))
    return bytes(nearest[pixels[at]] for at in tiles(*ICON, 8, 4)), struct.pack(">256H", *kept)


def distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def files(disc, bank, title, long_title, about):
    picture, palette = icon(disc)
    new = {f"card/foxicon{i}.img": picture for i in range(1, 5)}
    return {"opening.bnr": banner(bank, title, long_title, about), "card/foxicon.pal": palette, **new}


def set_length(image):
    """Let the header give the true length. The kiosk disc has the number of the finished Japanese game, GSAJ01, so a loader
    that knows that game expects its size. Swiss accepts a shorter image if this field fits, and otherwise refuses it."""
    size = image.seek(0, 2)
    image.seek(USER_AREA)
    start = struct.unpack(">I", image.read(4))[0]
    image.write(struct.pack(">I", size - start))
