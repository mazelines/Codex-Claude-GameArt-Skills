"""Usage: python tests/test_blender.py /path/to/blender [empty-output-dir]"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

tests = Path(__file__).resolve().parent
scripts = Path(os.environ.get("GAME_ART_SKILL", tests.parent / "codex/skills/mazeline-game-art-3d")).resolve() / "scripts"
out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(tempfile.mkdtemp())
out.mkdir(parents=True, exist_ok=True)
if any(out.iterdir()):
    raise ValueError("Choose a new empty output folder")


def run(script, args, blend=None, bad=False):
    cmd = [sys.argv[1], "-b", "--factory-startup", "--disable-autoexec", "-t", "4"]
    if blend:
        cmd.append(str(out / (blend + ".blend")))
    cmd += ["--python-exit-code", "7", "-P", str(script), "--", *map(str, args)]
    r = subprocess.run(cmd, cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       encoding="utf-8", errors="replace", timeout=150)
    if r.returncode != (7 if bad else 0):
        raise AssertionError(str(cmd) + "\n" + r.stdout[-3200:])
    print("OK", script.name, blend or "", *args, flush=True)


def check(label, args, blend=None, bad=False):
    path = out / (label + ".json")
    run(scripts / "asset_check.py", ["--report", path, *args], blend, bad)
    report = json.loads(path.read_text(encoding="utf-8"))
    assert report["passed"] != bad, report
    return report


run(tests / "build_fixture.py", [out])
requirements = dict(required_meshes=["Pod"], bones=["root", "tip"], skins=["Pod"],
                    morphs={"Pod": ["Pulse"]}, require_uv=True, require_material=True, closed=True,
                    dimensions_m=[1, 1, 1], triangles=288, influences=2, material_slots=1)
(out / "limits.json").write_text(json.dumps(requirements), encoding="utf-8")
base = ["--contract", "limits.json", "--collection", "Export"]
for ext in ("glb", "fbx"):
    file = "pod." + ext
    src = check(ext, [*base, "--export", file], "rig")
    dst = check(ext + "_back", ["--reopen", file, "--baseline", ext + ".json"])
    assert src["triangles"] == dst["triangles"] == 288
    assert dst["meshes"]["Pod"]["morphs"] == ["Pulse"]
    assert abs(dst["meshes"]["Pod"]["morph_peak_m"]["Pulse"] - .05) < 1e-6
    assert dst["bones"]["tip"] == "root"
    assert dst["meshes"]["Pod"]["max_influences"] == 2
broken = check("invalid", [*base, "--export", "bad.glb"], "broken", True)
assert {"missing_uv", "empty_morph", "unweighted"} <= {x["code"] for x in broken["errors"]}
assert not (out / "bad.glb").exists()
(out / "small.json").write_text('{"triangles":10,"influences":1,"bones":["absent"]}')
small = check("too_large", ["--contract", "small.json"], "rig", True)
assert {"over_triangles", "over_influences", "missing_bone"} <= {x["code"] for x in small["errors"]}
for name, source, args in [("reduced", "rig", ["--limit", 1]), ("bound", "clean", ["--bind", "Rig", "--limit", 2]),
                           ("lod", "prop", ["--lod", 0.5])]:
    run(scripts / "derive.py", ["--mesh", "Pod", "--out", name + ".blend", *args], source)
    data = check(name, [], name)["meshes"]
    if name == "lod":
        assert 0 < data["Pod_LOD1"]["triangles"] < data["Pod"]["triangles"]
    else:
        assert data["Pod"]["rig"] == "Rig" and 0 < data["Pod"]["max_influences"] <= args[-1]
run(scripts / "derive.py", ["--mesh", "Pod", "--out", "refused.blend", "--lod", 0.5], "rig", True)
assert not (out / "refused.blend").exists()
run(scripts / "derive.py", ["--mesh", "Pod", "--out", "quad.blend", "--retopo", 96], "prop")
quad = check("quad", ["--collection", "Pod_Retopo_Review"], "quad")
assert quad["meshes"]["Pod_Retopo"]["uv_layers"] > 0
run(scripts / "views.py", ["--collection", "Export", "--out", "views", "--size", 128], "rig")
run(scripts / "views.py", ["--collection", "Pod_LOD1_Review", "--out", "other", "--size", 128,
                           "--lock", "views/camera.json"], "lod")
assert len(list((out / "views").glob("*.png"))) == 4
assert (out / "views/camera.json").read_bytes() == (out / "other/camera.json").read_bytes()
result = subprocess.check_output([sys.executable, str(scripts / "silhouette.py"), "views/front.png",
                                  "other/front.png"], cwd=out)
assert .6 < json.loads(result)["iou"] <= 1
print("LOD front silhouette", result.decode().strip())
print(f"All Blender checks passed in {out}")
