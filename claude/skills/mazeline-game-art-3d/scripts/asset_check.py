"""Run under a fresh Blender process. Never save the open scene."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contract
from inspect_mesh import audit


def fresh(p, suffixes):
    if p.suffix.lower() not in suffixes or p.exists() or p.is_symlink():
        raise ValueError(f"Expected unused output with extension {suffixes}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def exchange(path, importing, animate):
    if path.suffix.lower() == ".glb":
        if importing:
            return bpy.ops.import_scene.gltf(filepath=str(path), merge_vertices=False, disable_bone_shape=True)
        return bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_format="GLB",
                                         export_animations=animate, export_apply=False,
                                         export_all_influences=True, export_skins=True, export_morph=True)
    if path.suffix.lower() == ".fbx":
        if importing:
            return bpy.ops.wm.fbx_import(filepath=str(path))
        return bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, bake_anim=animate,
                                        bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                        use_mesh_modifiers=False, add_leaf_bones=False,
                                        object_types={"MESH", "ARMATURE", "EMPTY"},
                                        axis_forward="-Z", axis_up="Y", path_mode="RELATIVE")
    raise ValueError("Expected .glb or .fbx")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", type=Path, required=True)
    ap.add_argument("--contract", type=Path)
    ap.add_argument("--collection")
    ap.add_argument("--frame", type=int)
    ap.add_argument("--animation", action="store_true")
    ap.add_argument("--baseline", type=Path)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--export", type=Path)
    group.add_argument("--reopen", type=Path)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    fresh(args.report, [".json"])
    if args.reopen and (args.collection or bpy.data.filepath):
        raise ValueError("Reopen in factory startup without a blend or collection")
    if args.baseline and (not args.reopen or args.contract):
        raise ValueError("Use baseline only with reopen. It already includes the contract.")
    if args.animation and not args.export:
        raise ValueError("--animation requires --export")
    if not args.reopen and not bpy.data.filepath:
        raise ValueError("Load a saved .blend for audit or export")
    baseline = json.loads(args.baseline.read_text(encoding="utf-8")) if args.baseline else None
    cfg = baseline["contract"] if baseline is not None else contract.load(args.contract)
    stage = "reopen" if args.reopen else ("export" if args.export else "audit")
    if args.reopen:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if "FINISHED" not in exchange(args.reopen.resolve(), True, False):
            raise RuntimeError("Importer cancelled")
    if args.export:
        fresh(args.export, [".glb", ".fbx"])
    scene = bpy.context.scene
    if args.frame is not None:
        scene.frame_set(args.frame)
    bpy.context.view_layer.update()
    objects = set(scene.objects)
    if args.collection:
        source = bpy.data.collections.get(args.collection)
        if source is None or source not in scene.collection.children_recursive:
            raise ValueError(f"Collection outside active scene: {args.collection}")
        objects = set(source.all_objects)
    scope = {o for o in objects if o.type in ("MESH", "ARMATURE", "EMPTY")}
    result, fail, warn = audit(scope, cfg, stage)
    result["collection"] = args.collection
    for ob in objects:
        if ob.type not in {"MESH", "EMPTY", "ARMATURE", "LIGHT", "CAMERA"} or ob.is_instancer:
            (fail if args.export else warn)("convert_or_exclude", ob.name, ob.type)
    if args.export:
        for ob in scope:
            if ob.parent and ob.parent not in scope:
                fail("parent_outside_scope", ob.name, ob.parent.name)
        if not result["errors"]:
            bpy.ops.object.select_all(action="DESELECT")
            for ob in scope:
                if ob.name in bpy.context.view_layer.objects:
                    ob.select_set(True)
            selected = set(bpy.context.selected_objects)
            if scope != selected:
                fail("selection_mismatch", "asset", sorted(o.name for o in selected ^ scope))
        if not result["errors"]:
            bpy.context.view_layer.objects.active = next(o for o in scope if o.type == "MESH")
            result["animation_requested"] = args.animation
            if "FINISHED" not in exchange(args.export.resolve(), False, args.animation):
                fail("export_cancelled", "asset")
            else:
                result["sha256"] = sha(args.export)
    if args.reopen:
        result["sha256"] = sha(args.reopen)
        if baseline is not None:
            contract.compare(baseline, result, cfg.get("tolerance_m", 0.001), fail, warn)
    result["passed"] = not result["errors"]
    with args.report.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False, allow_nan=False)
    print(f"{stage}: {len(result['errors'])} errors, {len(result['warnings'])} warnings. {args.report}")
    if result["errors"]:
        raise RuntimeError(f"Check failed: {result['errors'][:3]}")


if __name__ == "__main__":
    main()
