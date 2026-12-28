"""Tests of the model, terrain and animation readers with made-up data; no disc image is needed.

    python3 -m unittest tests.test_models
"""
import json
import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from sfa import gltf, models  # noqa: E402

PICTURES = type("NoPictures", (), {"get": lambda self, number, folder: None})()


def bits(*fields):
    """(number of bits, value), ... with the lowest bit first."""
    value = at = 0
    for n, v in fields:
        value |= v << at
        at += n
    return value.to_bytes((at + 7) // 8, "little")


def current_model():
    """A square of two triangles with normals and texture coordinates, and one joint too few for a skeleton."""
    out = bytearray(0x100)

    def part(data):
        out.extend(bytes(-len(out) % 32))
        at = len(out)
        out.extend(data)
        return at

    points = part(struct.pack(">12h", 0, 0, 0, 256, 0, 0, 0, 256, 0, 256, 256, 0))
    normals = part(struct.pack("3b", 0, 0, 127))
    coords = part(struct.pack(">4h", 0, 0, 1024, 512))
    shader = bytearray(0x44)
    shader[4:8] = bytes((255, 128, 0, 255))
    struct.pack_into(">iBB", shader, 0x24, -1, 0, 0)
    struct.pack_into(">i", shader, 0x34, -1)
    struct.pack_into(">I2B", shader, 0x3C, 8, 1, 1)
    shaders = part(shader)
    # a strip in vertex format 3: position, normal, texture coordinate, one byte each
    drawing = part(bytes([0x9B, 0, 4]) + bytes((0, 0, 0, 1, 0, 1, 2, 0, 0, 3, 0, 1)))
    size = len(out) - drawing
    lists = part(struct.pack(">IH22x", drawing, size))
    stream = bits((4, 1), (6, 0), (4, 3), (3, 0), (4, 4), (4, 1), (8, 0), (4, 2), (8, 0), (4, 5))
    commands = part(stream)
    out.extend(bytes(-len(out) % 32))
    for at, value in ((0x0C, len(out)), (0x20, points), (0x28, points), (0x2C, normals), (0x34, coords), (0x38, shaders), (0xD0, lists), (0xD4, commands)):
        struct.pack_into(">I", out, at, value)
    for at, value in ((0xD8, len(stream)), (0xE4, 4), (0xE6, 1), (0xEA, 2)):
        struct.pack_into(">H", out, at, value)
    out[0xF5], out[0xF8] = 1, 1
    return bytes(out)


def parts_of(glb):
    size = struct.unpack_from("<I", glb, 12)[0]
    return json.loads(glb[20:20 + size]), glb[28 + size:]


class Geometry(unittest.TestCase):
    def test_model(self):
        mesh = models.load(current_model())
        self.assertEqual((mesh.layout.name, mesh.notes), ("current", set()))
        corners = mesh.groups[0, 0]
        self.assertEqual([v[2] for v in corners], [0, 2, 1, 1, 2, 3])       # the winding is turned
        self.assertEqual(models.place(mesh, corners[2]), (1.0, 0.0, 0.0))

    def test_glb(self):
        glb = models.model_glb(models.load(current_model()), "", PICTURES, {"name": "square"})
        self.assertEqual(struct.unpack_from("<3I", glb), (0x46546C67, 2, len(glb)))
        doc, data = parts_of(glb)
        attributes = doc["meshes"][0]["primitives"][0]["attributes"]
        self.assertEqual(sorted(attributes), ["NORMAL", "POSITION", "TEXCOORD_0"])
        view = doc["bufferViews"][doc["accessors"][attributes["TEXCOORD_0"]]["bufferView"]]
        self.assertEqual(struct.unpack_from("<4f", data, view["byteOffset"]), (0.0, 0.0, 0.0, 0.0))
        color = doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"]
        self.assertEqual((color[0], color[2]), (1.0, 0.0))
        self.assertFalse(doc["materials"][0]["doubleSided"])

    def test_broken_list(self):
        data = bytearray(current_model())
        at = data.index(bytes([0x9B, 0, 4]))
        data[at] = 0x13
        with self.assertRaises(ValueError):
            models.load(bytes(data))
        for junk in (b"", bytes(64), bytes(0x200), b"\xFF" * 0x200):
            with self.assertRaises(ValueError):
                models.load(junk)
            with self.assertRaises(ValueError):
                models.load(junk, True)

    def test_triangles(self):
        self.assertEqual(models.triangles(models.TRIANGLES, 3), [(0, 2, 1)])
        self.assertEqual(models.triangles(models.STRIP, 4), [(0, 2, 1), (1, 2, 3)])
        self.assertEqual(models.triangles(models.FAN, 4), [(0, 2, 1), (0, 3, 2)])
        self.assertEqual(models.triangles(models.QUADS, 4), [(0, 2, 1), (0, 3, 2)])

    def test_bits(self):
        stream = models.Bits(bits((4, 9), (6, 33), (8, 200)), 0, 3)
        self.assertEqual([stream.get(n) for n in (4, 6, 8)], [9, 33, 200])
        with self.assertRaises(ValueError):
            stream.get(8)

    def test_nintendo_64_block(self):
        data = bytearray(0x80)
        points = b"".join(struct.pack(">3hH2h4B", x, 5, z, 0, 32 * 32, 0, 255, 0, 0, 255) for x, z in ((0, 0), (640, 0), (0, 640)))
        faces, shapes = 0x80 + len(points), 0x80 + len(points) + 8
        shape = struct.pack(">I2h", 0, 0, 0) + bytes(10) + b"\0" + bytes(5) + struct.pack(">I2h", 0, 3, 1) + bytes(16)
        texture = shapes + len(shape)
        struct.pack_into(">4I", data, 0, texture, 0x80, faces, shapes)
        struct.pack_into(">3H", data, 0x32, 3, 1, 1)
        data[0x4C] = 1
        data[models.N64_NAME:models.N64_NAME + 6] = b"mod1.7"
        block = bytes(data) + points + bytes((0, 0, 1, 2, 0, 0, 0, 0)) + shape + struct.pack(">2I2H4x", 77, 0, 32, 32)
        mesh = models.load(block, True)
        self.assertEqual((models.block_name(block), mesh.textures, mesh.coords[0]), ("mod1.7", [77], (1.0, 0.0)))
        self.assertEqual([v[2] for v in mesh.groups[0, 0]], [0, 1, 2])


class OldTextures(unittest.TestCase):
    def test_vote(self):
        def mesh(texture):
            m = models.load(current_model())
            m.textures = [texture]
            m.shaders = [m.shaders[0]._replace(layers=[(0, 0)])]
            return m
        self.assertEqual(models.translate_textures({"3": mesh(500), "4": mesh(501)}, {"3": mesh(42)}), {500: 42})


class Animations(unittest.TestCase):
    def test_channels(self):
        # one track: x turns by 3 bits per frame, y stands still, z has a scale and a position
        words = struct.pack(">6H", 0x4003, 0x1000, 0x0010, 0x0430, 0x0202, 0)[:10]
        frames = bytes([0b001_01_000, 0b010_10_000])
        data = struct.pack(">BBhhBBBB", 0, 0x13, 10 + len(words), 0, 1, 2, 1, 0) + words + frames
        a = models.read_animation(data, 0)
        self.assertEqual((a.loops, a.blend, a.frames, a.root, a.size), (True, 3, 2, None, len(data)))
        x, y, z = a.tracks[0]
        self.assertEqual((x, y), ({"rotation": [0x4004, 0x4008]}, {"rotation": 0x1000}))
        self.assertEqual(z, {"rotation": 0x10, "scale": 0x400, "position": [0x201, 0x202]})

    def test_wrong_size(self):
        with self.assertRaises(ValueError):
            models.read_animation(struct.pack(">BBhhBBBB3H", 0, 0, 14, 0, 1, 1, 0, 0, 0, 0, 0), 0)

    def test_quaternion(self):
        for got, want in zip(models.quaternion(0x4000, 0, 0), (0.5 ** 0.5, 0, 0, 0.5 ** 0.5)):
            self.assertAlmostEqual(got, want)


class Lines(unittest.TestCase):
    def test_lines(self):
        line = struct.pack(">6h4B2h", 1, 2, 3, 4, 5, 6, 40, 41, 14, 5, -1, 0)
        got = models.read_lines(struct.pack(">4I", 0, 0, 32, 0xFFFFFFFF), line + bytes(12))
        self.assertEqual(got[0], [])
        self.assertEqual(got[1], [{"from": [1, 3, 5], "to": [2, 4, 6], "heights": [40, 41], "flags": [14, 5], "number": -1, "last": 0}])


class Writer(unittest.TestCase):
    def test_same_picture_once(self):
        out = gltf.Gltf()
        self.assertEqual([out.texture("a", b"png", w) for w in ((1, 1), (0, 0), (1, 1))], [0, 1, 0])
        self.assertEqual(len(out.doc["images"]), 1)


if __name__ == "__main__":
    unittest.main()
