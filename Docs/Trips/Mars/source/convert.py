"""Turns models of the game into .glb files for the try-out page. The page has no Unity, but it shows the same Curiosity and the same Wubbo.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P convert.py -- OUT"""
import os
import sys

import bpy

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "Assets", "Art")
OUT = sys.argv[sys.argv.index("--") + 1]
for path, name in (("Planets/Curiosity/Models/Curiosity.fbx", "curiosity"), ("Mascot/Models/Mascot.fbx", "mascot"), ("Props/Models/Screen.fbx", "screen")):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ART, path))
    for o in bpy.data.objects:
        print("OBJ", name, o.name, o.type, tuple(round(v, 3) for v in o.dimensions), len(o.data.polygons) if o.type == "MESH" else "")
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", export_yup=True, export_materials="NONE" if name == "curiosity" else "PLACEHOLDER", export_morph=True, export_animations=False)
