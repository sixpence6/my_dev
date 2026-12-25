import base64
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


INSPECT = Path(__file__).resolve().parents[1] / "skills/modeler/scripts/inspect_gltf.gd"
GODOT = shutil.which("godot") or shutil.which("godot4")
if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    GODOT = str(Path(sys.argv.pop(1)).resolve())


@unittest.skipUnless(GODOT, "Godot 4 executable required")
class InspectGltf(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.path = self.folder / "测试 model.gltf"

    def inspect(self, data, success=True):
        self.path.write_text(json.dumps(data), encoding="utf-8")
        original = self.path.read_bytes()
        result = subprocess.run([GODOT, "--headless", "--script", str(INSPECT), "--", str(self.path)],
                                capture_output=True, encoding="utf-8", cwd=self.folder, timeout=30)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(list(self.folder.iterdir()), [self.path])
        self.assertNotIn("SCRIPT ERROR", result.stderr)
        if not success:
            self.assertNotEqual(result.returncode, 0)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("ERROR:", result.stderr)
        return json.loads(result.stdout.strip().splitlines()[-1])

    def test_transforms_and_instances(self):
        buffer = struct.pack("<9f3H", 0, 0, 0, 1, 0, 0, 0, 2, 0, 0, 1, 2)
        data = {
            "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [
                {"name": "Hinge", "translation": [4, 3, 0], "children": [1, 2]},
                {"name": "A", "mesh": 0},
                {"name": "B", "mesh": 0, "translation": [0, 0, 2], "scale": [2, 1, 1]},
            ],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
            "materials": [{"name": "Copper"}],
            "buffers": [{"byteLength": len(buffer), "uri": "data:application/octet-stream;base64,"
                         + base64.b64encode(buffer).decode("ascii")}],
            "bufferViews": [{"buffer": 0, "byteLength": 36}, {"buffer": 0, "byteLength": 6, "byteOffset": 36}],
            "accessors": [
                {"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                 "min": [0, 0, 0], "max": [1, 2, 0]},
                {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"},
            ],
        }
        report = self.inspect(data)
        self.assertEqual(Path(report["asset"]), self.path)
        self.assertEqual(report["instances"], 2)
        self.assertEqual(report["triangles"], 2)
        self.assertEqual(report["min"], [4, 3, 0])
        self.assertEqual(report["size"], [2, 2, 2])
        self.assertEqual([m["materials"] for m in report["meshes"]], [["Copper"], ["Copper"]])
        self.assertTrue(any(n["path"].endswith("Hinge") and n["origin"] == [4, 3, 0] for n in report["nodes"]))

    def test_embedded_texture(self):
        def chunk(kind, payload):
            return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", 1, 1, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(b"\0\xff\x99\0")) + chunk(b"IEND", b"")
        buffer = struct.pack("<15f", 0, 0, 0, 1, 0, 0, 0, 2, 0, 0, 0, 1, 0, 0, 1) + png
        report = self.inspect({
            "asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "Badge", "mesh": 0}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "material": 0}]}],
            "materials": [{"name": "Lacquer", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}],
            "textures": [{"source": 0}], "images": [{"bufferView": 2, "mimeType": "image/png"}],
            "buffers": [{"byteLength": len(buffer), "uri": "data:application/octet-stream;base64,"
                         + base64.b64encode(buffer).decode("ascii")}],
            "bufferViews": [{"buffer": 0, "byteLength": 36}, {"buffer": 0, "byteLength": 24, "byteOffset": 36},
                            {"buffer": 0, "byteLength": len(png), "byteOffset": 60}],
            "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                           "min": [0, 0, 0], "max": [1, 2, 0]},
                          {"bufferView": 1, "componentType": 5126, "count": 3, "type": "VEC2"}],
        })
        self.assertEqual(report["meshes"][0]["materials"], ["Lacquer"])
        self.assertEqual(report["triangles"], 1)

    def test_no_geometry(self):
        self.inspect({"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}],
                      "nodes": [{"name": "NoMeshes"}]}, success=False)

    def test_invalid_input(self):
        self.inspect({}, success=False)


if __name__ == "__main__":
    unittest.main()
