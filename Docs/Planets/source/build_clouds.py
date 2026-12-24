"""The shape of the clouds around the deck at Jupiter, from the points that prep_clouds.py wrote.
   Blender -b --factory-startup -P build_clouds.py -- IN/jupiter_shape.npz OUT/jupiter"""
import sys

import bpy
import numpy as np

source, target = sys.argv[sys.argv.index("--") + 1:]
data = np.load(source)
for other in list(bpy.data.objects):
    bpy.data.objects.remove(other)
for name in ("CloudsSolid", "CloudsEdge"):
    used, faces = np.unique(data[name], return_inverse=True)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(data["points"][used].tolist(), [], faces.reshape(-1, 4).tolist())  # The front is on the inside
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(thing)
    thing.select_set(True)
bpy.ops.export_scene.gltf(filepath=target + ".glb", use_selection=True, export_materials="NONE", export_normals=False)
bpy.ops.export_scene.fbx(filepath=target + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")
