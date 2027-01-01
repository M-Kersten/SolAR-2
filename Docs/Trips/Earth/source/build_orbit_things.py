"""What floats in the orbit around the Earth: the space station with its sunlight and shadows baked in, and the things that an astronaut lost.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_orbit_things.py -- OUT [WHICH]
It reads Station25.fbx, and writes Station_Lit.fbx and Station_Light.png (1024), LostTools.fbx and LostTools.png (1024).
The station is 170 m away: too far for the shadows of the game, and without shadows its modules were flat white.
In November 2008 the bag of astronaut Heidemarie Stefanyshyn-Piper floated away while she cleaned a grease gun. It flew around the Earth for
eight months, and people saw it from the ground.
Metres. x = right, y = ahead, z = up."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, WHICH = ARGS[0], ARGS[1:] or ["station", "bag"]
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "..", "..", "..", "..", "Assets", "Art", "Places")
# How the station hangs in Earth_Orbit.prefab (x, y, z, w), and where the Sun is in that picture: yaw and height
TURNED = (.27313688, .20046897, -.0026829578, .94085133)
SUN = (38, 24)


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 128, False
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
    return scene


def bake(made, name, size, margin=4):
    """All light and colour of a thing in one picture. The first UV map goes away: the new one is the only one."""
    bpy.context.view_layer.objects.active = made
    for other in bpy.context.scene.objects:
        other.select_set(other == made)
    layers = made.data.uv_layers
    layers.new(name="Light")
    layers.active = layers["Light"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.003, area_weight=.4)
    bpy.ops.object.mode_set(mode="OBJECT")
    picture = bpy.data.images.new(name, size, size)
    for material in made.data.materials:
        node = material.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = picture
        material.node_tree.nodes.active = node
    render = bpy.context.scene.render.bake
    render.use_pass_direct = render.use_pass_indirect = render.use_pass_color = True
    bpy.ops.object.bake(type="DIFFUSE", margin=margin)
    picture.filepath_raw, picture.file_format = os.path.join(OUT, name + ".png"), "PNG"
    picture.save()
    # One picture, so one material. With more of them Unity makes a part of each, and draws only the first
    made.data.polygons.foreach_set("material_index", np.zeros(len(made.data.polygons), np.int32))
    first = made.data.materials[0]
    made.data.materials.clear()
    made.data.materials.append(first)
    for layer in [l.name for l in layers if l.name != "Light"]:
        layers.remove(layers[layer])


def export(made, name):
    for other in bpy.context.scene.objects:
        other.select_set(other in made)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")
    print(name, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in made])


def world(down, below, above):
    """Light from the bright Earth on one side, and almost none from the other."""
    made = bpy.data.worlds.new("World")
    bpy.context.scene.world = made
    made.use_nodes = True
    n, link = made.node_tree.nodes, made.node_tree.links
    n.clear()
    place, dot, ramp, mix, back, out = (n.new(f"ShaderNode{k}") for k in ("TexCoord", "VectorMath", "MapRange", "Mix", "Background", "OutputWorld"))
    dot.operation, mix.data_type = "DOT_PRODUCT", "RGBA"
    link.new(place.outputs["Generated"], dot.inputs[0])
    dot.inputs[1].default_value = down
    link.new(dot.outputs["Value"], ramp.inputs[0])
    ramp.inputs[1].default_value, ramp.inputs[2].default_value = .1, .45
    link.new(ramp.outputs[0], mix.inputs[0])
    mix.inputs[6].default_value, mix.inputs[7].default_value = (*above, 1), (*below, 1)
    link.new(mix.outputs[2], back.inputs[0])
    link.new(back.outputs[0], out.inputs[0])


def sunlight(toward, power, tint=(1, .965, .92), size=.5):
    light = bpy.data.lights.new("Sun", "SUN")
    light.energy, light.color, light.angle = power, tint, math.radians(size)
    made = bpy.data.objects.new("Sun", light)
    made.rotation_euler = Vector(toward).to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(made)


# --- The station ------------------------------------------------------------------------------------------------------------
def station():
    start()
    bpy.ops.import_scene.fbx(filepath=os.path.join(MODELS, "Models", "Station25.fbx"))
    made = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    made.data.transform(made.matrix_world)
    made.matrix_world = Matrix()
    colours = bpy.data.images.load(os.path.abspath(os.path.join(MODELS, "Textures", "Craft_Color.png")))
    own = bpy.data.materials.new("Own")
    own.use_nodes = True
    n = own.node_tree
    picture, first = n.nodes.new("ShaderNodeTexImage"), n.nodes.new("ShaderNodeUVMap")
    picture.image, first.uv_map = colours, made.data.uv_layers[0].name
    n.links.new(first.outputs[0], picture.inputs[0])
    n.links.new(picture.outputs[0], n.nodes["Principled BSDF"].inputs["Base Color"])
    n.nodes["Principled BSDF"].inputs["Roughness"].default_value = .8
    made.data.materials.clear()
    made.data.materials.append(own)
    turn = Quaternion((TURNED[3], *TURNED[:3])).inverted()
    yaw, up = (math.radians(v) for v in SUN)
    local = lambda x, y, z: (lambda v: (v.x, v.z, v.y))(turn @ Vector((x, y, z)))  # From Unity to Blender
    sunlight(local(math.sin(yaw) * math.cos(up), math.sin(up), math.cos(yaw) * math.cos(up)), 4.1)
    world(local(0, -1, 0), (.30, .38, .46), (.012, .014, .02))
    bake(made, "Station_Light", 1024, 3)
    made.name = "Station"
    export([made], "Station_Lit.fbx")


# --- What an astronaut lost ------------------------------------------------------------------------------------------------
def cloth(name, colour, other, scale, rough=.8):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    n, links = made.node_tree.nodes, made.node_tree.links
    skin, dirt, ramp = n["Principled BSDF"], n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    dirt.inputs["Scale"].default_value, dirt.inputs["Detail"].default_value = scale, 8
    linear = lambda code: [((int(code[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)] + [1]
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = linear(other), linear(colour)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .34, .6
    place = n.new("ShaderNodeTexCoord")
    links.new(place.outputs["Object"], dirt.inputs[0])
    links.new(dirt.outputs[0], ramp.inputs[0])
    links.new(ramp.outputs[0], skin.inputs["Base Color"])
    skin.inputs["Roughness"].default_value = rough
    return made


def tube(points, wide, n=6):
    points, rings, last = [Vector(p) for p in points], [], None
    for i, p in enumerate(points):
        along = (points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]).normalized()
        side = (last - along * last.dot(along)) if last else along.orthogonal()
        last = side.normalized()
        w, up = wide if np.isscalar(wide) else wide[i], along.cross(last)
        rings += [p + (last * math.cos(k / n * 6.2832) + up * math.sin(k / n * 6.2832)) * w for k in range(n)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(points) - 1) for k in range(n)]
    return rings, faces + [tuple(range(n))[::-1], tuple((len(points) - 1) * n + k for k in range(n))]


def strap(points, side, wide, thick=.004):
    """A flat band along a row of points."""
    corners, side = [], Vector(side)
    for i, p in enumerate(points):
        along = (Vector(points[min(len(points) - 1, i + 1)]) - Vector(points[max(0, i - 1)])).normalized()
        up = along.cross(side).normalized() * thick
        corners += [Vector(p) + side * a * wide + up * c for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    n = len(points)
    return corners, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(n - 1) for k in range(4)] + [(3, 2, 1, 0), tuple((n - 1) * 4 + k for k in range(4))]


def pillow(w, d, h, seed, detail=22, puff=.35):
    """A soft box: full of things, so its sides bulge and its seams stay."""
    points, faces = [], []
    for axis in range(3):
        for s in (-1, 1):
            start = len(points)
            for i in range(detail + 1):
                for j in range(detail + 1):
                    a, c = i / detail * 2 - 1, j / detail * 2 - 1
                    p = [0, 0, 0]
                    p[axis], p[(axis + 1) % 3], p[(axis + 2) % 3] = s, a, c
                    v = Vector(p)
                    round_ = v.normalized() * 1.12
                    v = v.lerp(round_, .30)
                    bulge = 1 + puff * .22 * (1 - a * a) * (1 - c * c)
                    v[axis] *= bulge
                    fold = .030 * noise.fractal(v * 1.9 + Vector((seed, 0, 0)), .8, 2.1, 4) + .012 * math.sin((v.x + v.y * .8 + v.z * .6) * 7 + 5 * noise.noise(v * 1.4 + Vector((0, seed, 0))))
                    v *= 1 + fold
                    points.append(Vector((v.x * w / 2, v.y * d / 2, v.z * h / 2)))
            row = detail + 1
            for i in range(detail):
                for j in range(detail):
                    q = (start + i * row + j, start + (i + 1) * row + j, start + (i + 1) * row + j + 1, start + i * row + j + 1)
                    faces.append(q if s > 0 else q[::-1])
    return points, faces


def thing(name, parts):
    mesh = bpy.data.meshes.new(name)
    corners, faces, which, kinds = [], [], [], []
    for (points, quads), material in parts:
        if material not in kinds:
            kinds.append(material)
        middle = sum((Vector(p) for p in points), Vector()) / len(points)
        inside_out = sum((Vector(points[f[0]]) - middle).dot((Vector(points[f[k]]) - middle).cross(Vector(points[f[k + 1]]) - middle)) for f in quads for k in range(1, len(f) - 1)) < 0
        faces += [tuple(i + len(corners) for i in (f[::-1] if inside_out else f)) for f in quads]
        which += [kinds.index(material)] * len(quads)
        corners += [tuple(p) for p in points]
    mesh.from_pydata(corners, [], faces)
    for material in kinds:
        mesh.materials.append(material)
    mesh.polygons.foreach_set("material_index", np.array(which, np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    bpy.context.view_layer.objects.active = made
    weld = made.modifiers.new("Weld", "WELD")
    weld.merge_threshold = .0004
    sharp = made.modifiers.new("Sharp", "EDGE_SPLIT")
    sharp.split_angle = math.radians(48)
    for m in ("Weld", "Sharp"):
        bpy.ops.object.modifier_apply(modifier=m)
    return made


def around(body, x, first, last, above=.006, n=30):
    """A row of points on the outside of the bag, at this x. The angles go from the front (0) over the bottom (-90 degrees or 270) or the top (90)."""
    tree, out = BVHTree.FromPolygons(*body), []
    for a in np.linspace(math.radians(first), math.radians(last), n):
        way = Vector((0, -math.cos(a), math.sin(a)))
        hit = tree.ray_cast(Vector((x, 0, 0)) + way * 2, -way)[0]
        out.append(hit + way * above)
    return out


def bag():
    start()
    white, band, steel = cloth("Beta", "e9e6dd", "c9c4b7", 5), cloth("Webbing", "3a4048", "2c3138", 22), cloth("Steel", "c4c8cd", "8f959c", 14, .4)
    grease, blue, dark = cloth("Grease", "5a5145", "a49b8a", 7), cloth("Strap", "2f62b0", "27508f", 18), cloth("Rubber", "2a2c30", "3b3e44", 9)
    lining = cloth("Lining", "63676e", "585c63", 3)
    body = pillow(.62, .36, .36, 3)
    parts = [(body, white)]
    # It is open: a dark mouth with a thick seam around it, and in there the things that stick out
    mouth = pillow(.50, .235, .10, 5, 10, .1)
    parts.append((([p + Vector((0, 0, .155)) for p in mouth[0]], mouth[1]), lining))
    seam = [Vector((.262 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .6, .128 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .6, .190 + .012 * math.cos(2 * a))) for a in np.linspace(0, 6.2832, 41)]
    parts.append((tube(seam, .013, 8), blue))
    # The lid starts in the seam at the back, so there is no gap. It has a lining of one colour
    def leaf(inside):
        rows = []
        for j in range(11):
            t = j / 10
            lean = .25 + .75 * t
            for i in range(15):
                u = i / 14 * 2 - 1
                rows.append(Vector((.275 * u * (1 - .10 * t ** 4), .115 + .13 * lean * t + .02 * math.sin(3 * t), .165 + .30 * t - .035 * (abs(u) ** 4) * t + .008 * math.sin(u * 5 + t * 3))) + Vector((0, -.011, .004)) * inside)
        return rows, [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(10) for i in range(14)]
    for part, skin_ in ((0, white), (1, lining)):
        rows, quads = leaf(part)
        thick = [p + Vector((0, .010, -.002)) for p in rows]
        edge = [k for k in range(14)] + [k * 15 + 14 for k in range(10)] + [150 + k for k in range(14, 0, -1)] + [k * 15 for k in range(10, 0, -1)]
        sides = [(edge[k], edge[(k + 1) % len(edge)], edge[(k + 1) % len(edge)] + 165, edge[k] + 165) for k in range(len(edge))]
        parts.append(((rows + thick, quads + [tuple(165 + k for k in q[::-1]) for q in quads] + sides), skin_))
    rows = leaf(.5)[0]
    parts.append((tube([rows[k] for k in [k * 15 for k in range(11)] + [150 + k for k in range(1, 15)] + [k * 15 + 14 for k in range(9, -1, -1)]], .010, 6), blue))
    pocket = pillow(.27, .07, .19, 9, 12, .6)
    parts.append((([p + Vector((0, -.200, -.045)) for p in pocket[0]], pocket[1]), white))
    parts.append((strap([p + Vector((0, -.012, 0)) for p in [Vector((x, -.232, .045)) for x in np.linspace(-.13, .13, 9)]], (0, .1, 1), .013), band))
    for x in (-.205, .205):  # Two straps around it, close to the cloth, with a buckle in front
        parts.append((strap(around(body, x, 38, -205), (1, 0, 0), .021, .005), band))
        at = around(body, x, 12, 6, .013, 2)[0]
        parts.append((tube([at + Vector((.031 * sx, 0, .024 * sz)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .0050, 6), steel))
    # The handle at the front, from strap to strap
    parts.append((strap([(-.205 + .41 * t, -.205 - .085 * math.sin(math.pi * t), .115 + .06 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 17)], (0, .55, .83), .019, .006), blue))
    ring = lambda at, size, turn: tube([Vector(at) + turn @ Vector((size * math.cos(a), size * 1.5 * math.sin(a), 0)) for a in np.linspace(0, 6.283, 17)], .0055, 6)
    parts.append((ring((.335, .02, .06), .024, Matrix.Rotation(1.3, 3, "Y")), steel))
    # The line that should have held it, with its hook. Nothing pulls at it, so it curls
    line, p, way = [], Vector((.35, .02, .06)), Vector((1, -.3, .35))
    for k in range(46):
        t = k / 45
        way = Matrix.Rotation(-.23 - .05 * math.sin(k * .5), 3, "Y") @ Matrix.Rotation(-.035, 3, "Z") @ way
        p = p + way.normalized() * .034
        line.append(p.copy())
    parts.append((tube(line, .0060, 6), blue))
    end = line[-1]
    parts += [(tube([end + Vector((0, 0, .03 * math.cos(a))) + Vector((.018 * math.sin(a), 0, -.03)) for a in np.linspace(0, 6.283, 15)], .006, 6), steel), (tube([end, end + Vector((0, 0, .03))], .011, 8), steel)]
    # A grease gun, with its handle and its lever, that made everything dirty
    foot, up = Vector((-.13, -.02, .10)), Vector((-.24, -.20, 1)).normalized()
    side = (Vector((-1, 0, 0)) - up * -up.x).normalized()
    spot = lambda high, out=0.: foot + up * high + side * out
    parts += [(tube([spot(0), spot(.27)], .033, 14), steel), (tube([spot(.27), spot(.285), spot(.33), spot(.40)], [.036, .030, .014, .010], 14), dark), (tube([spot(.40), spot(.425)], [.015, .006], 10), steel),
              (tube([spot(.15), spot(.20)], .0365, 14), blue), (tube([spot(.262, .02), spot(.27, .09), spot(.24, .17)], [.016, .017, .014], 8), dark), (tube([spot(.305, .012), spot(.325, .09), spot(.315, .19)], .008, 6), steel),
              (tube([spot(.205), spot(.222)], .0345, 14), grease)]
    # And the scraper: a broad thin blade on a handle
    foot, up = Vector((.10, -.01, .10)), Vector((.20, -.14, 1)).normalized()
    wide = (Vector((1, 0, 0)) - up * up.x).normalized()
    parts += [(tube([foot, foot + up * .15, foot + up * .17], [.021, .019, .012], 10), blue), (tube([foot + up * .16, foot + up * .20], .009, 8), steel),
              (strap([foot + up * .195, foot + up * .23, foot + up * .235], wide, .020, .0030), steel), (strap([foot + up * .23, foot + up * .34], wide, .058, .0028), steel), (strap([foot + up * .322, foot + up * .342], wide, .058, .0040), grease)]
    parts.append((tube([Vector((.205, -.05, .215)) + Vector((.045 * math.cos(a), .02 * math.sin(a), .045 * math.sin(a))) for a in np.linspace(0, 6.283, 21)], .016, 8), white))
    kit = thing("ToolBag", parts)
    # A pair of pliers, a bit further away
    jaw = lambda s: [((s * .004, 0, -.02)), (s * .022, 0, -.05), (s * .034, 0, -.10), (s * .032, 0, -.15), (s * .024, 0, -.185)]
    pliers = []
    for s in (-1, 1):
        pliers += [(tube(jaw(s), [.008, .009, .010, .010, .009], 8), blue), (tube([(-s * .003, 0, -.02), (-s * .013, 0, .01), (-s * .011, 0, .045), (-s * .003, 0, .078)], [.010, .011, .009, .004], 8), steel)]
    pliers.append((tube([(0, -.012, -.01), (0, .012, -.01)], .011, 10), steel))
    pliers.append((tube([Vector((.024, 0, -.19)) + Vector((.05 * math.sin(a) * a * .3, .03 * math.sin(a * 1.7), -.03 * a)) for a in np.linspace(0, 4.2, 18)], .0028, 5), blue))
    tool = thing("Pliers", pliers)
    tool.location = (2, 0, 0)
    world((0, 0, -1), (.95, .97, 1.0), (1.05, 1.04, 1.02))
    both = [kit, tool]
    bpy.context.view_layer.objects.active = kit
    for made in both:
        made.data.transform(made.matrix_basis)
        made.matrix_basis = Matrix()
        made["group"] = 1
    # One picture for both: joined for the bake, and apart again
    count = len(kit.data.polygons)
    for other in bpy.context.scene.objects:
        other.select_set(other in both)
    bpy.ops.object.join()
    bake(kit, "LostTools", 1024, 4)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    kit.data.polygons.foreach_set("select", np.arange(len(kit.data.polygons)) >= count)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    tool = next(o for o in bpy.context.scene.objects if o.type == "MESH" and o != kit)
    tool.name = "Pliers"
    tool.data.transform(Matrix.Translation((-2, 0, 0)))
    export([kit, tool], "LostTools.fbx")
    if os.environ.get("LOOK"):  # A small picture, to see what it has become
        eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
        bpy.context.scene.collection.objects.link(eye)
        bpy.context.scene.camera, eye.data.angle = eye, .42
        tool.location = (-.45, -.1, -.15)
        sunlight((-.4, -.5, .7), 2.)
        eye.location = (-1.0, -2.4, 1.0)
        eye.rotation_euler = (eye.location - Vector((0, 0, .1))).to_track_quat("Z", "Y").to_euler()
        render = bpy.context.scene.render
        render.resolution_x, render.resolution_y, render.filepath = 800, 640, os.path.join(OUT, "look.png")
        bpy.context.scene.cycles.samples = 32
        bpy.ops.render.render(write_still=True)


if "station" in WHICH:
    station()
if "bag" in WHICH:
    bag()
