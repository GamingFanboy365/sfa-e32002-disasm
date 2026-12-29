"""Message files of the 2002 program, for the scripts that rebuild earlier versions."""
import struct


class Messages:
    """gametext/<folder>/English.bin, read and written again. Layout: docs/formats.md, Gametext."""

    def __init__(self, data):
        count = struct.unpack_from(">I", data)[0]
        self.letters = [list(struct.unpack_from(">I2H4b4B", data, 4 + 16 * i)) for i in range(count)]
        at = 4 + 16 * count
        n_texts, n_bytes = struct.unpack_from(">2H", data, at)
        heads = [struct.unpack_from(">2H4BI", data, at + 4 + 12 * i) for i in range(n_texts)]
        at += 4 + 12 * n_texts
        n_strings = struct.unpack_from(">I", data, at)[0]
        starts = struct.unpack_from(f">{n_strings}I", data, at + 4)
        at += 4 + 4 * n_strings
        raw = data[at:at + n_bytes]
        ends = sorted(set(starts)) + [n_bytes]
        pieces = {a: raw[a:b] for a, b in zip(ends, ends[1:])}
        self.texts, first = [], 0
        for head in heads:  # [number, window and so on, strings with their final 0]
            self.texts.append([head[0], head[2:], [pieces[o] for o in starts[first:first + head[1]]]])
            first += head[1]
        at += n_bytes
        filler = struct.unpack_from(">I", data, at)[0]
        self.pictures = data[at + 4 + filler:]

    def heading(self, number):
        """First word of a text."""
        return next((t[2][0].rstrip(b"\0").split(b" ")[0].upper() for t in self.texts if t[0] == number), None)

    def replace(self, number, strings):
        done = False
        for text in self.texts:
            if text[0] == number:
                text[2], done = [s + b"\0" for s in strings], True
        return done

    def reword(self, number, before, after):
        """Other words in a text; what stands around them, such as the colour, stays."""
        for text in self.texts:
            if text[0] == number and any(before in part for part in text[2]):
                text[2] = [part.replace(before, after) for part in text[2]]
                return
        raise ValueError(f"text {number} is not as expected")

    def bytes(self):
        strings, starts = bytearray(), []
        for _, _, parts in self.texts:
            for part in parts:
                starts.append(len(strings))
                strings += part
        strings += bytes(-len(strings) & 3)
        if len(strings) > 0xFFFF:
            raise ValueError("too much text for one file")
        out = struct.pack(">I", len(self.letters)) + b"".join(struct.pack(">I2H4b4B", *c) for c in self.letters)
        out += struct.pack(">2H", len(self.texts), len(strings))
        out += b"".join(struct.pack(">2H4BI", n, len(p), *rest) for n, rest, p in self.texts)
        out += struct.pack(f">I{len(starts)}I", len(starts), *starts) + strings
        out += struct.pack(">I", 0)
        return out + self.pictures
