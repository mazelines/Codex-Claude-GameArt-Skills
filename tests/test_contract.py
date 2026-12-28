"""Standard Python tests. Run with python -m unittest discover -s tests -p test_contract.py"""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

default_skill = Path(__file__).resolve().parents[1] / "codex/skills/mazeline-game-art-3d"
skill = Path(os.environ.get("GAME_ART_SKILL", default_skill)).resolve()
sys.path.insert(0, str(skill / "scripts"))
import contract
import silhouette


class AssetChecks(unittest.TestCase):
    def test_profiles(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            for sample in (skill / "assets").glob("*.json"):
                self.assertEqual(contract.load(sample), json.loads(sample.read_text(encoding="utf-8")))
            for value in ['{"triangels":4}', '{"closed":1}', '{"triangles":true}', '{"bones":["a","a"]}',
                          '{"closed":false,"closed":true}', '{"tolerance_m":NaN}', '{"morphs":{"Head":"Blink"}}']:
                path.write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    contract.load(path)

    def test_contract(self):
        errors = []
        contract.evaluate(dict(triangles=42, material_slots=1, dimensions_m=[1, 2, 3], bones=[], meshes={}),
                          dict(triangles=42, material_slots=0, required_meshes=["Head"],
                               dimensions_m=[None, 2.03, 3], tolerance_m=.02),
                          lambda code, *args: errors.append(code))
        self.assertCountEqual(errors, ["over_material_slots", "missing_mesh", "dimension_m"])

    def test_roundtrip_differences(self):
        mesh = dict(triangles=1, morphs=["Smile"], morph_peak_m={"Smile":.01}, materials=["Skin"],
                    vertices=3, uv_layers=1, rig="Rig", used_bones=["head"], max_influences=1)
        src = dict(passed=True, stage="export", triangles=1, meshes={"Face":mesh},
                   dimensions_m=[1, 1, 1], bones={"head":"root"}, sha256="abc")
        dst = dict(src, sha256="def", bones={"head":None}, meshes={"Face":dict(
            mesh, rig=None, uv_layers=0, morph_peak_m={"Smile":.03})})
        errors = []
        contract.compare(src, dst, .001, lambda code, *args: errors.append(code), self.fail)
        self.assertCountEqual(errors, ["file_changed", "bone_hierarchy_changed", "skin_lost",
                                      "uv_lost", "morph_displacement_changed"])

    def test_silhouette(self):
        ref, candidate = (Image.new("L", (5, 2)) for _ in range(2))
        ref.paste(255, (0, 0, 2, 1))
        candidate.paste(255, (1, 0, 3, 1))
        diff = silhouette.compare(ref, candidate)
        self.assertAlmostEqual(diff["iou"], 1/3)
        self.assertEqual((diff["missing_pixels"], diff["excess_pixels"]), (1, 1))
        with self.assertRaises(ValueError):
            silhouette.compare(ref, Image.new("L", (4, 2)))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mask.png"
            ref.save(path)
            with self.assertRaises(ValueError):
                silhouette.mask(path, "alpha")
            self.assertEqual(silhouette.mask(path, "luma").getbbox(), ref.getbbox())
            Image.new("RGBA", (5, 2)).save(path)
            with self.assertRaises(ValueError):
                silhouette.mask(path, "alpha")


if __name__ == "__main__":
    unittest.main()
