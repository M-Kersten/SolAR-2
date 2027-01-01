"""The ice around the deck in the rings of Saturn, from the points that saturn_ice.py wrote: eight parts (45 degrees each) with the lumps
   that are close (Near) and eight with those further away (Far). Every corner knows the middle of its lump and how large that is, so the
   shader can let each lump drift and rock by itself.
   Blender -b --factory-startup -P build_ice_parts.py -- IN/saturn_ice_parts.npz OUT/Saturn_Ice"""
import sys

import bpy
import numpy as np

source, target = sys.argv[sys.argv.index("--") + 1:]
data = np.load(source)
for other in list(bpy.data.objects):
    bpy.data.objects.remove(other)
for name in sorted(key[:-2] for key in data.files if key.endswith("_v")):
    points, faces, lumps = data[name + "_v"], data[name + "_t"][:, [0, 2, 1]], data[name + "_c"]
    mesh = bpy.data.meshes.new(name)
    # Unity: x right, y up, z ahead. Blender: x right, y ahead, z up. The front goes round the other way
    mesh.from_pydata(points[:, [0, 2, 1]].tolist(), [], faces.tolist())
    corners = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", corners)
    # In metres from the eyes, in the axes of Unity: x and y, then z and the radius
    for layer, columns in (("Lump", (0, 1)), ("LumpToo", (2, 3))):
        mesh.uv_layers.new(name=layer).data.foreach_set("uv", lumps[corners][:, columns].astype(np.float32).ravel())
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.select_set(True)
bpy.ops.export_scene.fbx(filepath=target + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         bake_space_transform=True, axis_forward="-Z", axis_up="Y")
