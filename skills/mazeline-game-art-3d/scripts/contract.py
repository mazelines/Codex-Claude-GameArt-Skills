"""Strict, optional budgets. Inputs are project decisions, never inferred from a sample."""
import json
import math
from pathlib import Path

LIMITS = {"triangles", "material_slots", "influences", "texture_edge"}
FLAGS = {"require_uv", "require_material", "closed"}
LISTS = {"required_meshes", "skins", "bones"}


def names(items):
    return (isinstance(items, list) and all(isinstance(i, str) and i.strip() for i in items)
            and len(set(items)) == len(items))


def positive(v):
    return type(v) in (int, float) and math.isfinite(v) and v > 0


def unique(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("Duplicate key in contract")
    return obj


def load(path):
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError("Contract must be a JSON object")
    for k, v in data.items():
        if k in LIMITS:
            valid = type(v) is int and v >= (0 if k == "material_slots" else 1)
        elif k in FLAGS:
            valid = type(v) is bool
        elif k in LISTS:
            valid = names(v)
        elif k == "morphs":
            valid = isinstance(v, dict) and all(n.strip() and names(s) for n, s in v.items())
        elif k == "dimensions_m":
            valid = isinstance(v, list) and len(v) == 3 and all(i is None or positive(i) for i in v)
        elif k == "tolerance_m":
            valid = positive(v)
        else:
            raise ValueError(f"Unknown contract field {k}")
        if not valid:
            raise ValueError(f"Invalid contract field {k}")
    return data


def evaluate(result, cfg, fail):
    for key in ("triangles", "material_slots", "texture_edge"):
        if key in cfg and result[key] > cfg[key]:
            fail("over_" + key, "asset", f"{result[key]} > {cfg[key]}")
    for axis, actual, expected in zip("XYZ", result["dimensions_m"], cfg.get("dimensions_m", [])):
        if expected is not None and abs(actual - expected) > cfg.get("tolerance_m", 0.001):
            fail("dimension_m", axis, f"{actual} expected {expected}")
    mesh = result["meshes"]
    for name in sorted(set(cfg.get("required_meshes", [])) | set(cfg.get("skins", [])) | set(cfg.get("morphs", {}))):
        if name not in mesh:
            fail("missing_mesh", name)
            continue
        if name in cfg.get("skins", []) and not mesh[name]["rig"]:
            fail("missing_skin", name)
        for key in cfg.get("morphs", {}).get(name, []):
            if key not in mesh[name]["morphs"]:
                fail("missing_morph", name, key)
    for bone in sorted(set(cfg.get("bones", [])) - set(result["bones"])):
        fail("missing_bone", bone)


def compare(src, dst, tolerance, fail, warn):
    if not src.get("passed") or src.get("stage") != "export":
        raise ValueError("Expected a successful source export report")
    if src["sha256"] != dst["sha256"]:
        fail("file_changed", "asset")
    for axis, a, b in zip("XYZ", src["dimensions_m"], dst["dimensions_m"]):
        if abs(a - b) > tolerance:
            fail("extent_changed", axis, f"{a} -> {b} m")
    if src["triangles"] != dst["triangles"]:
        fail("triangle_count_changed", "asset", f"{src['triangles']} -> {dst['triangles']}")
    for bone, parent in src["bones"].items():
        if bone not in dst["bones"] or dst["bones"][bone] != parent:
            fail("bone_hierarchy_changed", bone, f"expected parent {parent}")
    for name, before in src["meshes"].items():
        after = dst["meshes"].get(name)
        if after is None:
            fail("mesh_lost_or_renamed", name)
            continue
        for field in ("triangles", "morphs", "materials"):
            if before[field] != after[field]:
                fail(field + "_changed", name, f"{before[field]} -> {after[field]}")
        if before["uv_layers"] > after["uv_layers"]:
            fail("uv_lost", name)
        if before["rig"] and not after["rig"]:
            fail("skin_lost", name)
        if before["used_bones"] != after["used_bones"]:
            fail("skin_bones_changed", name)
        if "morph_peak_m" not in before:
            raise ValueError("Older export report. Export again with this version before comparing.")
        for key, peak in before["morph_peak_m"].items():
            actual = after["morph_peak_m"].get(key)
            if actual is not None and abs(actual - peak) > min(tolerance, 1e-4):
                fail("morph_displacement_changed", name, f"{key}: {peak} -> {actual} m")
        if before["max_influences"] != after["max_influences"]:
            warn("influence_peak_changed", name, after["max_influences"])
        if before["vertices"] != after["vertices"]:
            warn("vertex_split_or_merge", name, f"{before['vertices']} -> {after['vertices']}")
