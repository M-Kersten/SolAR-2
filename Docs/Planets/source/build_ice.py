"""Builds the three loose lumps of ice that drift past the deck at Saturn, with the same form and material as the painted ones.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_ice.py -- SIZE OUT
It writes OUT/Ice.fbx (IceA, IceB and IceC, each about 2 metres and around its own middle) and OUT/Ice_{Color,Surface,Normal}.png.
Surface: red = dark corners, green = roughness, blue = metal, like the props."""
import math
import os
import sys

import bpy
import numpy as np

SIZE, OUT = int(sys.argv[-2]), os.path.abspath(sys.argv[-1])
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_land.py")
TRIANGLES = 640


def tools():
    """The first part of build_land.py: the lumps and their material, without the landscape."""
    kept, sys.argv = sys.argv, ["blender", "--", "saturn", "64", "0", OUT]
    space = {"__file__": SOURCE, "__name__": "land"}
    exec(compile(open(SOURCE).read().split("\nbuild()\ncamera()")[0], SOURCE, "exec"), space)
    sys.argv = kept
    return space


def add(name, mesh):
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def choose(active, *others):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in (active, *others):
        thing.select_set(True)
    bpy.context.view_layer.objects.active = active


bpy.ops.wm.read_factory_settings(use_empty=True)
land = tools()
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("World")
skin = land["stone"]("ice")
pairs = []
for i, letter in enumerate("ABC"):
    fine, simple = add("Fine" + letter, land["rock"](i + 2, 6, "ice")), add("Ice" + letter, land["rock"](i + 2, 5, "ice"))
    fine.data.materials.append(skin)
    cut = simple.modifiers.new("Less", "DECIMATE")
    cut.ratio = TRIANGLES / len(simple.data.polygons)
    choose(simple)
    bpy.ops.object.modifier_apply(modifier="Less")
    fine.location.x = simple.location.x = i * 6
    pairs.append((fine, simple))

simples = [simple for _, simple in pairs]
choose(*simples)
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True, margin=.006, margin_method="FRACTION")
bpy.ops.object.mode_set(mode="OBJECT")

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
target = bpy.data.materials.new("Ice")
target.use_nodes = True
node = target.node_tree.nodes.new("ShaderNodeTexImage")
target.node_tree.nodes.active = node
for simple in simples:
    simple.data.materials.clear()
    simple.data.materials.append(target)

pictures = {}
for name, kind, samples in (("Color", "DIFFUSE", 4), ("Surface", "AO", 48), ("Normal", "NORMAL", 8)):
    picture = pictures[name] = bpy.data.images.new("Ice_" + name, SIZE, SIZE, alpha=False)
    if name != "Color":
        picture.colorspace_settings.name = "Non-Color"
    # Also between the pieces, or a lump gets dark seams when it is far away
    picture.generated_color = {"Color": (.89, .87, .84, 1), "Surface": (1, 1, 1, 1), "Normal": (.5, .5, 1, 1)}[name]
    node.image = picture
    scene.cycles.samples = samples
    for fine, simple in pairs:
        choose(simple, fine)
        bpy.ops.object.bake(type=kind, pass_filter={"COLOR"} if kind == "DIFFUSE" else set(), use_selected_to_active=True, cage_extrusion=.12, max_ray_distance=.3, margin=8, use_clear=False)

dots = np.empty(SIZE * SIZE * 4, np.float32)
pictures["Surface"].pixels.foreach_get(dots)
dots = dots.reshape(-1, 4)
dots[:, 1], dots[:, 2] = .55, 0
pictures["Surface"].pixels.foreach_set(dots.ravel())
for name, picture in pictures.items():
    picture.filepath_raw = os.path.join(OUT, f"Ice_{name}.png")
    picture.file_format = "PNG"
    picture.save()

for simple in simples:
    simple.location.x = 0
choose(*simples)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Ice.fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         apply_scale_options="FBX_SCALE_ALL", bake_anim=False, mesh_smooth_type="FACE")
for simple in simples:
    print("ICE", simple.name, len(simple.data.polygons), [round(v, 2) for v in simple.dimensions])
