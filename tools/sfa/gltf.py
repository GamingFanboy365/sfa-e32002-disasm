"""A small writer for binary glTF 2.0 (.glb) files."""
import json
import struct

FLOAT, U8, S16, U16, U32 = 5126, 5121, 5122, 5123, 5125
SIZES = {FLOAT: "f", U8: "B", S16: "h", U16: "H", U32: "I"}
KINDS = {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}
ARRAY_BUFFER, ELEMENT_BUFFER = 34962, 34963


class Gltf:
    """Collects the parts of a scene. Rows are tuples of numbers, all of the same length."""

    def __init__(self, extras=None):
        self.doc = {"asset": {"version": "2.0", "generator": "sfa-e32002-disasm tools/extract.py"}, "scene": 0,
                    "scenes": [{"nodes": []}], "nodes": [], "meshes": [], "accessors": [], "bufferViews": [], "buffers": []}
        if extras:
            self.doc["asset"]["extras"] = extras
        self.data = bytearray()
        self.images = {}

    def add(self, key, item):
        """Appends to a list of the document and returns the number of the new entry."""
        items = self.doc.setdefault(key, [])
        items.append(item)
        return len(items) - 1

    def blob(self, data, target=None):
        view = {"buffer": 0, "byteOffset": len(self.data), "byteLength": len(data)}
        if target:
            view["target"] = target
        self.data += data
        self.data += bytes(-len(self.data) % 4)
        return self.add("bufferViews", view)

    def accessor(self, rows, component=FLOAT, limits=False, normalized=False, target=ARRAY_BUFFER):
        n = len(rows[0])
        pack = struct.Struct(f"<{n}{SIZES[component]}").pack
        item = {"bufferView": self.blob(b"".join([pack(*r) for r in rows]), target), "componentType": component,
                "count": len(rows), "type": KINDS[n]}
        if normalized:
            item["normalized"] = True
        if limits:
            # the limits must be the values as stored, which are 32-bit
            columns = list(zip(*rows))
            item["min"] = list(struct.unpack(f"<{n}f", struct.pack(f"<{n}f", *map(min, columns))))
            item["max"] = list(struct.unpack(f"<{n}f", struct.pack(f"<{n}f", *map(max, columns))))
        return self.add("accessors", item)

    def indices(self, numbers, vertices):
        big = vertices >= 0xFFFF      # 0xFFFF itself is not allowed as an index
        data = struct.pack(f"<{len(numbers)}{'I' if big else 'H'}", *numbers)
        return self.add("accessors", {"bufferView": self.blob(data, ELEMENT_BUFFER), "componentType": U32 if big else U16,
                                      "count": len(numbers), "type": "SCALAR"})

    def texture(self, name, png, wrap=(1, 1)):
        """`wrap` holds the GX values: 0 clamp, 1 repeat, 2 mirror. The same picture is stored once."""
        if name not in self.images:
            self.images[name] = self.add("images", {"name": name, "mimeType": "image/png", "bufferView": self.blob(png)})
        key = (name, wrap)
        if key not in self.images:
            mode = {0: 33071, 1: 10497, 2: 33648}
            sampler = self.add("samplers", {"wrapS": mode[wrap[0]], "wrapT": mode[wrap[1]], "magFilter": 9729, "minFilter": 9987})
            self.images[key] = self.add("textures", {"source": self.images[name], "sampler": sampler, "name": name})
        return self.images[key]

    def bytes(self):
        if self.data:
            self.doc["buffers"] = [{"byteLength": len(self.data)}]
        doc = {k: v for k, v in self.doc.items() if v or k in ("scene", "scenes")}
        text = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
        text += b" " * (-len(text) % 4)
        body = struct.pack("<2I", len(text), 0x4E4F534A) + text
        if self.data:
            body += struct.pack("<2I", len(self.data), 0x004E4942) + bytes(self.data)
        return struct.pack("<3I", 0x46546C67, 2, 12 + len(body)) + body
