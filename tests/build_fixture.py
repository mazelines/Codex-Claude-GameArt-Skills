"""Create original tiny rigs and props without external assets."""
from pathlib import Path
import sys

import bpy

out = Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.5)
ob = bpy.context.object
ob.name = ob.data.name = "Pod"
mat = bpy.data.materials.new("Enamel")
mat.diffuse_color = (0.02, 0.4, 0.55, 1)
mat.use_nodes = True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = mat.diffuse_color
ob.data.materials.append(mat)
col = bpy.data.collections.new("Export")
scene.collection.children.link(col)
scene.collection.objects.unlink(ob)
col.objects.link(ob)


def save(name):
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (name + ".blend")), copy=True)


save("prop")
bpy.ops.object.armature_add(enter_editmode=True)
arm = bpy.context.object
arm.name = "Rig"
root = arm.data.edit_bones[0]
root.name = "root"
root.head, root.tail = (0, 0, -0.46), (0, 0, 0)
tip = arm.data.edit_bones.new("tip")
tip.head, tip.tail = (0, 0, 0), (0, 0, 0.46)
tip.parent = root
tip.use_connect = True
bpy.ops.object.mode_set(mode='OBJECT')
scene.collection.objects.unlink(arm)
col.objects.link(arm)
save("clean")
ob.parent = arm
ob.modifiers.new("Skin", 'ARMATURE').object = arm
a, b = (ob.vertex_groups.new(name=name) for name in ["root", "tip"])
for v in ob.data.vertices:
    t = max(0, min(1, v.co.z * 2 + .5))
    if t < 1:
        a.add([v.index], 1 - t, 'REPLACE')
    if t > 0:
        b.add([v.index], t, 'REPLACE')
ob.shape_key_add(name="Basis")
key = ob.shape_key_add(name="Pulse")
key.value = 0.0
for v in key.data:
    v.co.x *= 1.1
save("rig")
a.remove([0])
b.remove([0])
ob.vertex_groups.new(name="Mask").add([0], 1.0, 'REPLACE')
ob.shape_key_add(name="Unused")
ob.data.uv_layers.remove(ob.data.uv_layers[0])
save("broken")
