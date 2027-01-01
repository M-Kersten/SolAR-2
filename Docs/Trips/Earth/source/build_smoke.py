"""Four clouds of smoke, each lit from six sides, so that the game can light them from wherever the flame of the rocket is.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_smoke.py -- OUT [size] [samples]
It writes OUT/Smoke_1.png (red = light from the right, green = from above, blue = from behind, alpha = how thick it is) and
OUT/Smoke_2.png (red = light from the left, green = from below, blue = from the front), two by two, as a square root."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 512, int(ARGS[2]) if len(ARGS) > 2 else 96
WAYS = {"right": (1, 0, 0), "above": (0, 0, 1), "behind": (0, 1, 0), "left": (-1, 0, 0), "below": (0, 0, -1), "front": (0, -1, 0)}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
found = bpy.context.preferences.addons["cycles"].preferences
found.compute_device_type = "METAL"
found.get_devices()
for device in found.devices:
    device.use = device.type == "METAL"
c = scene.cycles
c.device, c.samples, c.use_denoising, c.volume_bounces, c.max_bounces = "GPU", SAMPLES, True, 10, 12
c.volume_step_rate, c.volume_max_steps = .8, 512
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = SIZE
scene.view_settings.view_transform = "Raw"
scene.render.image_settings.file_format, scene.render.image_settings.color_mode, scene.render.image_settings.color_depth = "OPEN_EXR", "RGBA", "32"

eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
eye.data.type, eye.data.ortho_scale = "ORTHO", 2.3
eye.location, eye.rotation_euler = (0, -6, 0), (math.pi / 2, 0, 0)
scene.collection.objects.link(eye)
scene.camera = eye
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy, sun.data.angle = 3.14159, math.radians(50)
scene.collection.objects.link(sun)
bpy.ops.mesh.primitive_cube_add(size=2.3)
box = bpy.context.object

smoke = bpy.data.materials.new("Smoke")
smoke.use_nodes = True
tree = smoke.node_tree
tree.nodes.clear()
new, link = tree.nodes.new, tree.links.new


def math_node(how, a, b=0., clamp=False):
    n = new("ShaderNodeMath")
    n.operation, n.use_clamp = how, clamp
    for socket, value in zip(n.inputs, (a, b)):
        if hasattr(value, "links"):
            link(socket, value)
        else:
            socket.default_value = value
    return n.outputs[0]


place = new("ShaderNodeTexCoord").outputs["Object"]
moved = new("ShaderNodeVectorMath")
link(moved.inputs[0], place)
squash = new("ShaderNodeVectorMath")
squash.operation = "MULTIPLY"
link(squash.inputs[0], place)
length = new("ShaderNodeVectorMath")
length.operation = "LENGTH"
link(length.inputs[0], squash.outputs[0])


def bumps(scale, soft):
    """Round lumps, like a cauliflower."""
    n = new("ShaderNodeTexVoronoi")
    n.feature, n.inputs["Scale"].default_value, n.inputs["Smoothness"].default_value = "SMOOTH_F1", scale, soft
    link(n.inputs["Vector"], moved.outputs[0])
    return n.outputs["Distance"]


wide = new("ShaderNodeTexNoise")
wide.inputs["Scale"].default_value, wide.inputs["Detail"].default_value = 1.5, 3
link(wide.inputs["Vector"], moved.outputs[0])
fine = new("ShaderNodeTexNoise")
fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value, fine.inputs["Roughness"].default_value = 7.5, 6, .62
link(fine.inputs["Vector"], moved.outputs[0])
edge = math_node("ADD", length.outputs["Value"], math_node("MULTIPLY", bumps(2.4, .35), .50))
edge = math_node("ADD", edge, math_node("MULTIPLY", bumps(5.2, .25), .30))
edge = math_node("ADD", edge, math_node("MULTIPLY", wide.outputs[0], .42))
edge = math_node("ADD", edge, math_node("MULTIPLY", fine.outputs[0], .20))
density = math_node("MULTIPLY", math_node("DIVIDE", math_node("SUBTRACT", 1.60, edge), .15, True), 14.)
scatter = new("ShaderNodeVolumeScatter")
scatter.inputs["Color"].default_value, scatter.inputs["Anisotropy"].default_value = (.985, .985, .985, 1), .0
link(scatter.inputs["Density"], density)
link(new("ShaderNodeOutputMaterial").inputs["Volume"], scatter.outputs[0])
box.data.materials.append(smoke)


def shot():
    path = os.path.join(OUT, "_smoke.exr")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    picture = bpy.data.images.load(path)
    data = np.empty(SIZE * SIZE * 4, np.float32)
    picture.pixels.foreach_get(data)
    bpy.data.images.remove(picture)
    os.remove(path)
    return data.reshape(SIZE, SIZE, 4)


os.makedirs(OUT, exist_ok=True)
sheets = np.zeros((2, SIZE * 2, SIZE * 2, 4), np.float32)
for k, (seed, shape) in enumerate((((3.1, 0, 7.7), (1., 1., 1.12)), ((11.4, 5.2, 0), (.94, 1., 1.05)), ((0, 21.3, 2.6), (1.1, 1., .98)), ((7.9, 1.4, 31.), (1.02, 1., 1.16)))):
    moved.inputs[1].default_value, squash.inputs[1].default_value = seed, shape
    y, x = (k // 2) * SIZE, (k % 2) * SIZE
    for j, (name, way) in enumerate(WAYS.items()):
        sun.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
        data = shot()
        part = sheets[j // 3, y:y + SIZE, x:x + SIZE]
        part[..., j % 3] = data[..., 0] / np.maximum(data[..., 3], .02)  # The light itself, without how thick it is
        if j % 3 == 0:
            part[..., 3] = data[..., 3]
        print(f"[smoke] {k} {name}: brightest {np.percentile(part[..., j % 3][data[..., 3] > .5], 99):.2f}", flush=True)
for number, sheet in enumerate(sheets):
    light = np.sqrt(np.clip(sheet[..., :3] / 1.05, 0, 1))
    picture = bpy.data.images.new(f"Smoke_{number + 1}", SIZE * 2, SIZE * 2, alpha=True)
    picture.colorspace_settings.name = "Non-Color"
    picture.alpha_mode = "CHANNEL_PACKED"
    picture.pixels.foreach_set(np.concatenate([light, sheet[..., 3:]], -1).ravel())
    picture.filepath_raw, picture.file_format = os.path.join(OUT, f"Smoke_{number + 1}.png"), "PNG"
    picture.save()
