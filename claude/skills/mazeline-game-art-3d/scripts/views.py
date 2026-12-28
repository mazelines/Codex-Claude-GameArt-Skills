"""Isolated clay turnarounds from evaluated world-space meshes. No scene save."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

VIEWS = {"front": (0, -1, 0), "side": (1, 0, 0), "back": (0, 1, 0), "three_quarter": (1, -1.8, .55)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--collection", required=True)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--frame", type=int)
    ap.add_argument("--lock", type=Path, help="Camera JSON from a previous set")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if not 32 <= args.size <= 4096 or not bpy.data.filepath:
        raise ValueError("Expected .blend and size 32..4096")
    src = bpy.context.scene
    if args.frame is not None:
        src.frame_set(args.frame)
    col = bpy.data.collections[args.collection]
    if col not in src.collection.children_recursive:
        raise ValueError("Missing source collection in current scene")
    dg = bpy.context.evaluated_depsgraph_get()
    scene = bpy.data.scenes.new("Review")
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 4
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False
    scene.render.resolution_x = scene.render.resolution_y = args.size
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.world = bpy.data.worlds.new("ReviewWorld")
    scene.world.color = (.4, .4, .4)
    clay = bpy.data.materials.new("ReviewClay")
    clay.diffuse_color = (.65, .65, .65, 1)
    corners = []
    for ob in col.all_objects:
        if ob.type != "MESH":
            continue
        if ob.name not in bpy.context.view_layer.objects:
            raise ValueError(f"Excluded from view layer: {ob.name}")
        evaluated = ob.evaluated_get(dg)
        geo = bpy.data.meshes.new_from_object(evaluated, depsgraph=dg)
        geo.transform(evaluated.matrix_world)
        geo.materials.clear()
        geo.materials.append(clay)
        copy = bpy.data.objects.new("Review_" + ob.name, geo)
        scene.collection.objects.link(copy)
        corners.extend(evaluated.matrix_world @ Vector(c) for c in evaluated.bound_box)
    if not corners:
        raise ValueError("No meshes to render")
    low, high = (Vector(fn(c[i] for c in corners) for i in range(3)) for fn in (min, max))
    center = (low + high) * .5
    scale = (high - low).length * 1.08
    if args.lock:
        saved = json.loads(args.lock.read_text(encoding="utf-8"))
        center, scale = Vector(saved["center"]), saved["scale"]
    if not scale > 0:
        raise ValueError("Invalid bounds")
    args.out.mkdir(parents=True, exist_ok=False)
    data = bpy.data.cameras.new("ReviewCam")
    data.type, data.ortho_scale = "ORTHO", scale
    data.clip_start, data.clip_end = scale * .01, scale * 10
    cam = scene.camera = bpy.data.objects.new("ReviewCam", data)
    scene.collection.objects.link(cam)
    sun = bpy.data.lights.new("ReviewKey", "SUN")
    sun.energy = 3
    lamp = bpy.data.objects.new("ReviewKey", sun)
    scene.collection.objects.link(lamp)
    for name, direction in VIEWS.items():
        offset = Vector(direction).normalized()
        cam.location = center + offset * scale * 3
        rot = (-offset).to_track_quat("-Z", "Y")
        cam.rotation_euler = rot.to_euler()
        lamp.rotation_euler = (rot @ Vector((.6, -.8, -1))).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str((args.out / (name + ".png")).resolve())
        if 'FINISHED' not in bpy.ops.render.render(write_still=True, scene=scene.name):
            raise RuntimeError(f"Render failed on {name}")
    framing = {"center": list(center), "scale": scale, "frame": src.frame_current, "size": args.size}
    (args.out / "camera.json").write_text(json.dumps(framing), encoding="utf-8")


if __name__ == "__main__":
    main()
