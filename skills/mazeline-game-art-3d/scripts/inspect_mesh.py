"""Blender data inspection. Base vertices for skin/morph checks, evaluated mesh for costs."""
import math
from collections import Counter
from pathlib import Path

import bpy
import bmesh

import contract


def textures(tree, seen):
    if not tree or tree in seen:
        return
    seen.add(tree)
    for node in tree.nodes:
        if node.type in {"TEX_IMAGE", "TEX_ENVIRONMENT"} and node.image:
            yield node.image
        if node.type == "GROUP":
            yield from textures(node.node_tree, seen)


def check_skin(ob, scope, cfg, fail, warn):
    mods = [m for m in ob.modifiers if m.type == "ARMATURE"]
    if not mods:
        return None, [], 0
    if len(mods) != 1:
        fail("multiple_armatures", ob.name)
    mod = mods[0]
    rig = mod.object
    if not rig or rig.type != "ARMATURE" or rig not in scope:
        fail("invalid_armature_target", ob.name)
        return None, [], 0
    if not mod.show_viewport or not mod.show_render or not mod.use_vertex_groups:
        fail("inactive_skin", ob.name)
    if mod.vertex_group or mod.use_bone_envelopes:
        warn("manual_skin_review", ob.name, "modifier mask or envelopes")
    deform = {b.name for b in rig.data.bones if b.use_deform}
    groups = {g.index: g.name for g in ob.vertex_groups if g.name in deform}
    used, issues, peak = set(), Counter(), 0
    for v in ob.data.vertices:
        ws = [g for g in v.groups if g.group in groups and g.weight > 0]
        used.update(groups[g.group] for g in ws)
        peak = max(peak, len(ws))
        if not ws:
            issues["unweighted"] += 1
        elif abs(sum(g.weight for g in ws) - 1) > 0.001:
            issues["weight_sum"] += 1
        if "influences" in cfg and len(ws) > cfg["influences"]:
            issues["over_influences"] += 1
    for code, count in issues.items():
        fail(code, ob.name, count)
    return rig.name, sorted(used), peak


def morphs(ob, unit, fail, warn):
    keys = ob.data.shape_keys
    if not keys:
        return {}
    if not keys.use_relative:
        warn("absolute_shapes", ob.name)
    result = {}
    basis = ob.matrix_world.to_3x3()
    for key in keys.key_blocks:
        if key == keys.reference_key:
            continue
        result[key.name] = 0.0
        if len(key.data) != len(ob.data.vertices):
            fail("morph_vertex_count", ob.name, key.name)
        elif any(not math.isfinite(c) for v in key.data for c in v.co):
            fail("invalid_morph", ob.name, key.name)
        else:
            peak = max(((basis @ (a.co - b.co)).length for a, b in
                        zip(key.data, key.relative_key.data)), default=0.0)
            result[key.name] = round(peak * unit, 8)
            if peak <= 1e-8:
                fail("empty_morph", ob.name, key.name)
        if abs(key.value) > 1e-6:
            warn("active_morph", ob.name, key.name)
    return result


def geometry(mesh, ob, cfg, stage, fail, warn):
    mesh.calc_loop_triangles()
    tag = ob.name
    if not mesh.loop_triangles:
        fail("no_triangles", tag)
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        # Exchange formats split vertex records at UV and shading seams. Only the
        # disposable topology copy is welded, never the source or imported data.
        if stage == "reopen" and any(e.is_boundary for e in bm.edges):
            count = len(bm.verts)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-7)
            if len(bm.verts) != count:
                warn("seam_topology_weld", tag, count - len(bm.verts))
        issues = Counter()
        for edge in bm.edges:
            if edge.is_wire:
                issues["loose_edge"] += 1
            elif edge.is_boundary:
                issues["boundary_edge"] += 1
            elif not edge.is_manifold:
                issues["multiple_face_edge"] += 1
            elif not edge.is_contiguous:
                issues["inconsistent_winding"] += 1
        issues["loose_vertex"] = sum(not v.link_edges for v in bm.verts)
    finally:
        bm.free()
    layer = next((l for l in mesh.uv_layers if l.active_render), mesh.uv_layers.active)
    if not layer and cfg.get("require_uv"):
        fail("missing_uv", tag)
    for tri in mesh.loop_triangles:
        if not math.isfinite(tri.area) or tri.area <= 1e-14:
            issues["degenerate_triangle"] += 1
        if layer:
            a, b, c = (layer.uv[i].vector for i in tri.loops)
            area = (b - a).cross(c - a)
            if not math.isfinite(area) or abs(area) < 1e-12:
                issues["degenerate_uv"] += 1
    for code, count in issues.items():
        if not count:
            continue
        soft = ((code == "boundary_edge" and not cfg.get("closed"))
                or (code == "degenerate_uv" and not cfg.get("require_uv")))
        (warn if soft else fail)(code, tag, count)
    return len(mesh.loop_triangles)


def audit(scope, cfg, stage):
    errors, warnings = [], []

    def fail(code, obj, detail=None):
        errors.append(dict(code=code, object=obj, detail=detail))

    def warn(code, obj, detail=None):
        warnings.append(dict(code=code, object=obj, detail=detail))

    scene = bpy.context.scene
    unit = scene.unit_settings.scale_length if scene.unit_settings.system != 'NONE' else 1.0
    lo, hi = [math.inf] * 3, [-math.inf] * 3
    meshes, bones, images = {}, {}, {}
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in sorted(scope, key=lambda x: x.name):
        if ob.type == "ARMATURE":
            for bone in ob.data.bones:
                if bone.name in bones:
                    fail("ambiguous_bone", ob.name, bone.name)
                bones[bone.name] = bone.parent.name if bone.parent else None
        if ob.type != "MESH":
            continue
        name = ob.name
        if ob.matrix_world.to_3x3().determinant() <= 0:
            fail("negative_or_zero_transform", name)
        if any(abs(s - 1) > 1e-4 for s in ob.scale):
            warn("object_scale", name, list(ob.scale))
        if not ob.visible_get() or ob.hide_render:
            warn("hidden_mesh", name)
        mods = [m.name for m in ob.modifiers if m.type != "ARMATURE" and (m.show_render or m.show_viewport)]
        if mods:
            (fail if stage == "export" else warn)("live_modifiers", name, mods)
        rig, used, peak = check_skin(ob, scope, cfg, fail, warn)
        keys = morphs(ob, unit, fail, warn)
        ev = ob.evaluated_get(dg)
        mesh = ev.to_mesh(preserve_all_data_layers=True, depsgraph=dg)
        try:
            tris = geometry(mesh, ob, cfg, stage, fail, warn)
            for vert in mesh.vertices:
                co = ev.matrix_world @ vert.co
                if not all(math.isfinite(x) for x in co):
                    fail("non_finite_vertex", name)
                    break
                for i, x in enumerate(co):
                    lo[i] = min(lo[i], x * unit)
                    hi[i] = max(hi[i], x * unit)
            mats = [slot.material for slot in ev.material_slots]
            if not mats or any(m is None for m in mats):
                (fail if cfg.get("require_material") else warn)("missing_material", name)
            for mat in mats:
                if not mat:
                    continue
                for img in textures(mat.node_tree, set()):
                    if img.name in images:
                        continue
                    size = list(img.size)
                    images[img.name] = size
                    if img.source == "FILE" and not img.packed_file:
                        path = bpy.path.abspath(img.filepath, library=img.library)
                        if not Path(path).is_file():
                            fail("missing_texture", mat.name, img.name)
                    elif img.source not in ("FILE", "GENERATED"):
                        warn("check_texture_sequence", mat.name, img.name)
                    if min(size) <= 0:
                        fail("unreadable_texture", mat.name, img.name)
            meshes[name] = dict(triangles=tris, vertices=len(mesh.vertices), uv_layers=len(mesh.uv_layers),
                                materials=[m.name if m else None for m in mats], rig=rig,
                                used_bones=used, max_influences=peak, morphs=sorted(keys), morph_peak_m=keys)
        finally:
            ev.to_mesh_clear()
    if not meshes:
        fail("no_meshes", "asset")
    bounds = [round(b - a, 6) if math.isfinite(b - a) else 0 for a, b in zip(lo, hi)]
    result = dict(stage=stage, blender=bpy.app.version_string, frame=scene.frame_current, contract=cfg,
                  meshes=meshes, bones=bones, textures=images, dimensions_m=bounds,
                  triangles=sum(m["triangles"] for m in meshes.values()),
                  material_slots=sum(len(m["materials"]) for m in meshes.values()),
                  texture_edge=max((max(s) for s in images.values()), default=0),
                  errors=errors, warnings=warnings)
    contract.evaluate(result, cfg, fail)
    return result, fail, warn
