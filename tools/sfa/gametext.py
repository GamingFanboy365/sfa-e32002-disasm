"""gametext/<set>/<Language>.bin: strings, character table and font bitmaps in one file."""
import struct

LANGUAGES = ("English", "French", "German", "Italian", "Japanese", "Spanish")
LANGUAGE_IDS = {0: "English", 1: "French", 2: "German", 3: "Italian", 4: "Japanese", 5: "Spanish"}
# Names for the control characters whose use was read from the text drawing code
CONTROL_NAMES = {0xF8F4: "scale", 0xF8F7: "font"}
# Control characters and the number of 16-bit arguments after each, as in the table at 0x802B9E70 of sys/main.dol
CONTROL_ARGS = {0xF8F2: 2, 0xF8F3: 0, 0xF8F4: 1, 0xF8F5: 1, 0xF8F6: 1, 0xF8F7: 1, 0xF8F8: 0, 0xF8F9: 0, 0xF8FA: 0,
                0xF8FB: 0, 0xF8FC: 0, 0xF8FD: 0, 0xF8FE: 0, 0xF8FF: 4, 0xE000: 1, 0xE018: 3, 0xE020: 1}


def decode_string(data, start):
    """Returns (list of str and (code, args), next offset). A zero byte inside arguments does not end the string."""
    parts, plain, p = [], bytearray(), start
    while data[p]:
        n = 1 if data[p] < 0x80 else 2 if data[p] < 0xE0 else 3 if data[p] < 0xF0 else 4
        ch = data[p:p + n]
        code = ord(ch.decode("utf-8"))
        p += n
        if code in CONTROL_ARGS:
            if plain:
                parts.append(plain.decode("utf-8"))
                plain = bytearray()
            count = CONTROL_ARGS[code]
            parts.append((code, struct.unpack_from(f">{count}H", data, p)))
            p += 2 * count
        else:
            plain += ch
    if plain:
        parts.append(plain.decode("utf-8"))
    return parts, p + 1


def markup(parts):
    return "".join(x if isinstance(x, str) else "{" + ":".join([f"{x[0]:04X}", *map(str, x[1])]) + "}" for x in parts)


def plain(parts):
    return "".join(x for x in parts if isinstance(x, str))


def parse(data):
    if not data:
        return None
    count = struct.unpack_from(">I", data)[0]
    chars = []
    for i in range(count):
        code, x, y, left, right, top, bottom, w, h, font, tex = struct.unpack_from(">I2H4b4B", data, 4 + 16 * i)
        chars.append({"code": code, "x": x, "y": y, "left": left, "right": right, "top": top, "bottom": bottom,
                      "width": w, "height": h, "font": font, "texture": tex})
    p = 4 + 16 * count
    n_texts, n_chars = struct.unpack_from(">2H", data, p)
    p += 4
    heads = [struct.unpack_from(">2H4BI", data, p + 12 * i) for i in range(n_texts)]
    p += 12 * n_texts
    n_phrases = struct.unpack_from(">I", data, p)[0]
    offsets = struct.unpack_from(f">{n_phrases}I", data, p + 4)
    p += 4 + 4 * n_phrases
    strings = data[p:p + n_chars]
    p += n_chars
    phrases = [decode_string(strings, o)[0] for o in offsets]
    texts, first = [], 0
    for ident, n, window, h_align, v_align, language, _ in heads:
        texts.append({"id": ident, "window": window, "h_align": h_align, "v_align": v_align, "language": language,
                      "phrases": phrases[first:first + n]})
        first += n
    if first != n_phrases:
        raise ValueError(f"{first} phrases used, {n_phrases} stored")
    reserved = struct.unpack_from(">I", data, p)[0]
    p += 4 + reserved
    textures = []
    while True:
        fmt, bpp, w, h = struct.unpack_from(">4H", data, p)
        p += 8
        if not w:
            break
        size = w * h * bpp // 8
        textures.append({"format": fmt, "bpp": bpp, "width": w, "height": h, "data": data[p:p + size]})
        p += size
    return {"chars": chars, "texts": texts, "reserved": reserved, "textures": textures, "end": p}
