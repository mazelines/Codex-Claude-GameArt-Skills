"""Conservative operations for a prepared Blender asset. Only save to a NEW scene file."""
import argparse
from pathlib import Path
import sys

import bpy


def select(active, *others):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in (active, *others):
        obj.select_set(True)
    bpy.context.view_layer.objects.active = active
    if set(bpy.context.selected_objects) != {active, *others}:
        raise ValueError("Selection is hidden or restricted")


def candidate(ob, ratio, faces):
    if ratio is not None and not 0 < ratio < 1:
        raise ValueError("Ratio must be between zero and one")
    if faces is not None and faces < 4:
        raise ValueError("Expected at least four target faces")
    if (ob.data.shape_keys or ob.modifiers or ob.vertex_groups or ob.animation_data
            or ob.constraints or ob.children or ob.parent_type == "BONE"):
        raise ValueError("Use a static, baked mesh without children, rig, groups, constraints or animation")
    new = ob.copy()
    new.data = ob.data.copy()
    new.name = ob.name + ("_Retopo" if faces else "_LOD1")
    collection = bpy.data.collections.new(new.name + "_Review")
    bpy.context.scene.collection.children.link(collection)
    collection.objects.link(new)
    select(new)
    if faces:
        result = bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=faces,
                                                 use_mesh_symmetry=False, use_preserve_boundary=True,
                                                 use_preserve_sharp=True, preserve_attributes=False, seed=0)
        if 'FINISHED' not in result or not new.data.polygons or not any(
                len(f.vertices) == 4 for f in new.data.polygons):
            raise ValueError("QuadriFlow did not produce a candidate")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(island_margin=.02, margin_method="FRACTION")
        bpy.ops.object.mode_set(mode="OBJECT")
        if not new.data.uv_layers:
            raise ValueError("UV projection failed")
        print(f"Inspect edge flow and redo seams before baking {new.name}")
        return
    mod = new.modifiers.new("Candidate", 'DECIMATE')
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    before = sum(len(f.vertices) - 2 for f in ob.data.polygons)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    after = sum(len(f.vertices) - 2 for f in new.data.polygons)
    if not 0 < after < before:
        raise ValueError(f"Decimation was ineffective: {before} -> {after}")
    print(f"Inspect {collection.name} in isolation: {before} -> {after} triangles")


def bind(ob, rig):
    if rig.type != "ARMATURE" or not any(b.use_deform for b in rig.data.bones):
        raise ValueError("A rig with deform bones is required")
    if ob.parent or ob.modifiers or ob.vertex_groups or ob.constraints or ob.animation_data:
        raise ValueError("Only bind a clean unparented mesh with no existing groups")
    select(rig, ob)
    matrix = ob.matrix_world.copy()
    if "FINISHED" not in bpy.ops.object.parent_set(type="ARMATURE_AUTO", keep_transform=True):
        raise RuntimeError("Automatic weighting failed")
    bpy.context.view_layer.update()
    if max(abs(v) for row in (ob.matrix_world - matrix) for v in row) > 1e-5:
        raise ValueError("Binding moved the mesh")
    if ob.find_armature() != rig:
        raise ValueError("Armature link failed")


def normalize(ob, limit):
    mods = [m for m in ob.modifiers if m.type == "ARMATURE"]
    if len(mods) != 1 or not mods[0].object or mods[0].vertex_group or mods[0].use_bone_envelopes:
        raise ValueError("Requires one unmasked vertex-group armature")
    rig = mods[0].object
    names = {b.name for b in rig.data.bones if b.use_deform}
    groups = {g.index: g for g in ob.vertex_groups if g.name in names}
    if any(g.lock_weight for g in groups.values()):
        raise ValueError("Locked deform group. Review by hand.")
    if not limit or limit < 1:
        raise ValueError("Specify a positive influence limit")
    for v in ob.data.vertices:
        ws = sorted(((g.weight, g.group) for g in v.groups if g.group in groups and g.weight > 0),
                    key=lambda item: (-item[0], item[1]))
        if not ws:
            raise ValueError(f"Unweighted vertex {v.index}. Repair locally first.")
        total = sum(w for w, i in ws[:limit])
        for w, i in ws[limit:]:
            groups[i].remove([v.index])
        for w, i in ws[:limit]:
            groups[i].add([v.index], w / total, 'REPLACE')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--bind")
    ap.add_argument("--limit", type=int)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--lod", type=float)
    group.add_argument("--retopo", type=int, help="QuadriFlow face count for a new draft mesh")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if (not bpy.data.filepath or a.out.suffix.lower() != ".blend" or a.out.exists()
            or a.out.is_symlink() or bpy.context.mode != 'OBJECT'):
        raise ValueError("Load a saved scene in object mode and supply a new .blend path")
    ob = bpy.context.scene.objects[a.mesh]
    if ob.type != 'MESH' or ob.library or ob.data.library or ob.data.users > 1:
        raise ValueError("Expected a local, single-user mesh")
    if a.lod is not None or a.retopo is not None:
        if a.bind or a.limit is not None:
            raise ValueError("Choose geometry or skin work")
        candidate(ob, a.lod, a.retopo)
    else:
        if a.bind:
            bind(ob, bpy.context.scene.objects[a.bind])
        normalize(ob, a.limit)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(a.out.resolve()), copy=True):
        raise RuntimeError("Copy failed")


if __name__ == "__main__":
    main()
