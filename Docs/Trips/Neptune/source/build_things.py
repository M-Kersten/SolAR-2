"""Builds the things on the deck at Neptune: the ring that the rope runs through, a wind meter with loose cups and a needle, a reel for the rope with
its drum, the loop around the robot, and a hand lantern. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- OUT [size] [samples] [look]
It writes OUT/NeptuneThings.fbx with NeptuneThings_{Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The rail goes along X, and its middle is the origin of Ring and Meter. The player stands
at -Y. The middle of the ring is EYE above the rail and LEANS towards the player. The origin of Needle is its axle, DIAL above the rail and FRONT towards the
player. The origin of Cups is the top of the pole, AXLE above the rail. The origin of Drum is its axle, REEL above the rail. Belt has it in the middle, for a robot that looks along -Y. The
origin of Lantern is the top of the handle, so that it hangs from a hand; the flame is FLAME below that."""
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 1024, int(ARGS[2]) if len(ARGS) > 2 else 32
random.seed(8)

kit.KINDS["iron"] = lambda n: kit.metal(n, "5c5852", "2b2623", .5)
kit.KINDS["grip"] = lambda n: kit.wood(n, "X", "9c6232", "4e2b14", rough=(.24, .38))
kit.KINDS["ink"] = lambda n: kit.plain(n, "1d2a29", .7)
kit.KINDS["cup"] = lambda n: kit.enamel(n, "e9713f", .62)
kit.KINDS["pane"] = lambda n: kit.plain(n, "ffe2ae", .16)
RAIL = .0245
EYE, LEANS, HOLE = .205, .070, .0300
DIAL, FRONT, AXLE = .118, .0405, .335
BELT = (.0335, .0345)  # half as wide and half as deep as his waist, below the light on his belly
FLAME = .158
REEL = .086   # The axle of the drum, above the rail


def ring_x(radius, x, count=30):
    return [(x, radius * math.sin(a), radius * math.cos(a)) for a in (math.tau * i / count for i in range(count))]


def straps(k, places):
    for x in places:
        k.wire(ring_x(RAIL + .0008, x), .0024, "brass", 6, True)
        k.screw(x, -.0005, -RAIL - .0020, .0045)


def torus(k, centre, radius, thick, kind, tip=0., count=40, sides=10):
    """A hoop around Y, that leans back by tip."""
    c, s = math.cos(tip), math.sin(tip)
    k.wire([(centre[0] + radius * math.cos(a), centre[1] - radius * math.sin(a) * s, centre[2] + radius * math.sin(a) * c) for a in (math.tau * i / count for i in range(count))], thick, kind, sides, True)


def ring():
    """The rope runs through this. It gets hard pulls, so it stands on two legs and has a wide mouth on both sides."""
    k = Shape()
    straps(k, (-.0560, -.0330, .0330, .0560))
    k.box(-.0700, .0700, -.0210, .0210, RAIL + .0005, RAIL + .0065, "enamelTeal", .0016)
    eye = (0, -LEANS, EYE)
    for side in (-1, 1):
        k.wire([(side * .0560, .0040, RAIL + .004), (side * .0545, .0020, .060), (side * .0480, -.0180, .110), (side * .0415, -LEANS + .012, EYE - .028), (side * .0385, -LEANS, EYE - .004)], .0072, "enamelTeal", 12)
        k.lathe([(.0205, .0010), (.0205, .0130), (.0225, .0145), (.0300, .0145), (.0330, .0105), (.0330, .0010)], "brass", (side * .0560, .0030, 0), "Z", 18)
    k.wire([(-.0500, -.0120, .092), (0, -.0160, .098), (.0500, -.0120, .092)], .0050, "enamelTeal", 10)
    torus(k, eye, HOLE + .0085, .0090, "brass", 0, 44, 12)
    for y in (-.0100, .0100):   # The mouths, worn blank by the rope
        torus(k, (0, -LEANS + y, EYE), HOLE + .0115, .0052, "brass", 0, 44, 8)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        k.ball(((HOLE + .0165) * math.cos(a), -LEANS, EYE + (HOLE + .0165) * math.sin(a)), .0040, "iron", "Y", 10, .8)
    return k.finish("Ring")


def meter():
    """A pole with a round dial. The dial ends long before the wind here does."""
    k = Shape()
    straps(k, (-.0300, .0300))
    k.box(-.0420, .0420, -.0200, .0200, RAIL + .0005, RAIL + .0055, "brass", .0014)
    k.lathe([(RAIL + .004, .0010), (RAIL + .004, .0150), (RAIL + .012, .0125), (.060, .0085), (.250, .0070), (AXLE - .030, .0066), (AXLE - .028, .0098), (AXLE - .010, .0098), (AXLE - .006, .0060), (AXLE - .002, .0010)], "enamelTeal", (0, 0, 0), "Z", 20)
    k.lathe([(AXLE - .034, .0010), (AXLE - .034, .0112), (AXLE - .029, .0112), (AXLE - .029, .0010)], "brass", (0, 0, 0), "Z", 20)
    # The housing
    k.lathe([(.0150, .0010), (.0150, .0440), (.0120, .0500), (-.0260, .0500), (-.0290, .0480), (-.0290, .0010)], "enamelTeal", (0, 0, DIAL), "Y", 44)
    k.lathe([(-.0270, .0440), (-.0270, .0525), (-.0320, .0540), (-.0365, .0530), (-.0385, .0490), (-.0365, .0455), (-.0300, .0445)], "brass", (0, 0, DIAL), "Y", 44)
    k.lathe([(-.0285, .0010), (-.0285, .0460), (-.0300, .0462), (-.0302, .0010)], "keyCream", (0, 0, DIAL), "Y", 44)
    # From calm, at the lower left, over the top to the lower right. The last part is red
    way = lambda part: math.radians(225 - 270 * part)
    for i in range(28):
        a, large = way(i / 27), i % 3 == 0
        c, s = math.cos(a), math.sin(a)
        r0, r1, w = (.0300 if large else .0340), .0385, (.0010 if large else .0006)
        k.slab([(r0 * c - w * s, DIAL + r0 * s + w * c), (r0 * c + w * s, DIAL + r0 * s - w * c), (r1 * c + w * s, DIAL + r1 * s - w * c), (r1 * c - w * s, DIAL + r1 * s + w * c)], -.0300, -.0307, "ink", .0002, 1, False)
    outer = [(.0428 * math.cos(way(.80 + .20 * i / 12)), DIAL + .0428 * math.sin(way(.80 + .20 * i / 12))) for i in range(13)]
    inner = [(.0396 * math.cos(way(.80 + .20 * i / 12)), DIAL + .0396 * math.sin(way(.80 + .20 * i / 12))) for i in range(13)]
    k.slab(outer + inner[::-1], -.0300, -.0308, "keyCoral", .0002, 1, False)
    a = way(1.055)
    k.ball((.0370 * math.cos(a), -.0325, DIAL + .0370 * math.sin(a)), .0024, "iron", "Y", 10)   # Here the needle has to stop
    for i in range(3):
        a = math.tau * i / 3 + .5
        k.ball((.0505 * math.cos(a), -.0345, DIAL + .0505 * math.sin(a)), .0028, "iron", "Y", 10, .5)
    # A wing nut under the dial
    k.lathe([(-.0210, .0010), (-.0210, .0068), (.0210, .0068), (.0210, .0010)], "brass", (0, 0, .052), "X", 16)
    return k.finish("Meter")


def needle():
    """Points up. The axle is the origin."""
    k = Shape()
    k.slab(kit.soften([(-.0022, -.0100), (.0022, -.0100), (.0007, .0375), (-.0007, .0375)], .0005), .0008, -.0006, "keyCoral", .0004, 2)
    k.lathe([(.0012, .0010), (.0012, .0052), (-.0024, .0052), (-.0036, .0034), (-.0038, .0010)], "brass", (0, 0, 0), "Y", 20)
    return k.finish("Needle")


def cups():
    """Four half balls that catch the wind."""
    k = Shape()
    k.lathe([(-.0060, .0010), (-.0060, .0112), (.0080, .0112), (.0110, .0085), (.0165, .0050), (.0190, .0010)], "brass", (0, 0, 0), "Z", 24)
    for i in range(4):
        turn = Matrix.Rotation(math.tau * i / 4, 4, "Z")
        before = set(k.mesh.verts)
        k.wire([(.0080, 0, .0010), (.0640, 0, .0010)], .0026, "brass", 8)
        # Open towards -Y, with a thick lip
        steps = 7
        out = [(.0245 * math.sin(math.pi / 2 * j / steps), .0245 * math.cos(math.pi / 2 * j / steps)) for j in range(steps + 1)]
        inside = [(.0228 * math.sin(math.pi / 2 * j / steps), .0228 * math.cos(math.pi / 2 * j / steps)) for j in range(steps + 1)]
        rows = [(y, max(r, .0004)) for y, r in inside[::-1]] + [(-.0012, .0236)] + [(y, max(r, .0004)) for y, r in out]
        k.lathe(rows, "cup", (.0850, 0, .0010), "Y", 22)
        k.lathe([(-.0010, .0232), (-.0022, .0244), (-.0010, .0256), (.0006, .0250)], "brass", (.0850, 0, .0010), "Y", 22)
        for vert in set(k.mesh.verts) - before:
            vert.co = turn @ vert.co
    return k.finish("Cups")


def reel():
    """On the rail behind the player. It winds up what they pull in, and never lets go of it."""
    k = Shape()
    straps(k, (-.0480, .0480))
    k.box(-.0600, .0600, -.0200, .0200, RAIL + .0005, RAIL + .0060, "brass", .0014)
    for side in (-1, 1):
        k.slab(kit.soften([(side * .0480, RAIL + .004), (side * .0560, RAIL + .004), (side * .0555, REEL + .014), (side * .0485, REEL + .014)][::side], .003), .0150, -.0150, "enamelTeal", .0016)
        k.lathe([(side * .0555, .0010), (side * .0555, .0120), (side * .0600, .0120), (side * .0615, .0100), (side * .0615, .0010)][::side], "brass", (0, 0, REEL), "X", 20)
    # The catch that lies on the teeth
    k.wire([(.0400, -.0190, RAIL + .006), (.0400, -.0420, REEL - .036), (.0400, -.0520, REEL - .020)], .0036, "brass", 8)
    return k.finish("Reel")


def drum():
    """What turns: the axle is the origin. Rope lies around it in neat turns, and one side has the teeth of a saw."""
    k = Shape()
    k.lathe([(-.0470, .0010), (-.0470, .0090), (.0470, .0090), (.0470, .0010)], "brass", (0, 0, 0), "X", 18)
    k.lathe([(-.0440, .0020), (-.0440, .0500), (-.0430, .0512), (-.0390, .0512), (-.0380, .0500), (-.0380, .0240), (.0340, .0240), (.0340, .0020)], "enamelTeal", (0, 0, 0), "X", 40)
    rows = []
    for x in (.0340, .0430):
        rows.append([(x, r * math.cos(a), r * math.sin(a)) for i in range(18) for a, r in ((math.tau * i / 18, .0540), (math.tau * (i + .86) / 18, .0470))])
    k.rings(rows, "brass")
    points = []
    for layer, radius in enumerate((.0290, .0385)):
        turns = 4
        for i in range(turns * 20 + 1):
            a = math.tau * i / 20
            along = -.0325 + .0610 * i / (turns * 20)
            points.append(((along if layer == 0 else -along) - .002, radius * math.cos(a), radius * math.sin(a)))
    k.wire(points, .0082, "twine", 8)
    return k.finish("Drum")


def belt():
    """Twice around the robot, with a good knot on its belly."""
    k = Shape()
    wide, deep = BELT
    points = []
    for i in range(65):
        a = -math.pi / 2 + math.tau * 2 * i / 64
        points.append(((wide + .006) * math.cos(a), (deep + .006) * math.sin(a), -.0058 + .0116 * i / 64 + .0010 * math.sin(3 * a)))
    k.wire(points, .0056, "twine", 8)
    y = -deep - .0118
    k.wire([(-.0140, y + .008, .0044), (-.0074, y - .001, .0096), (.0030, y - .006, .0030), (.0082, y - .003, -.0066), (.0000, y - .003, -.0110), (-.0082, y - .004, -.0044), (-.0030, y - .009, .0044), (.0074, y - .004, .0096), (.0140, y + .008, .0037)], .0053, "twine", 8)
    k.wire([(-.0044, y, -.0074), (-.0096, y - .001, -.0190), (-.0082, y + .001, -.0325)], .0050, "twine", 8)
    return k.finish("Belt")


def lantern():
    """A storm lantern. The panes are a part of their own, because they light up."""
    k = Shape()
    base = -.2450
    k.lathe([(base, .0010), (base, .0420), (base + .004, .0440), (base + .020, .0440), (base + .026, .0400), (base + .034, .0300), (base + .044, .0285), (base + .044, .0010)], "enamelTeal", (0, 0, 0), "Z", 36)
    k.lathe([(base + .042, .0010), (base + .042, .0340), (base + .046, .0355), (base + .050, .0340), (base + .050, .0010)], "brass", (0, 0, 0), "Z", 36)
    top = base + .135
    k.lathe([(top - .004, .0010), (top - .004, .0340), (top, .0355), (top + .004, .0340), (top + .008, .0300), (top + .016, .0330), (top + .024, .0220), (top + .036, .0200), (top + .040, .0250), (top + .048, .0170), (top + .053, .0010)], "enamelTeal", (0, 0, 0), "Z", 36)
    for i in range(4):
        a = math.tau * (i + .5) / 4
        c, s = math.cos(a), math.sin(a)
        k.wire([(.0400 * c, .0400 * s, base + .040), (.0425 * c, .0425 * s, base + .070), (.0425 * c, .0425 * s, top - .024), (.0350 * c, .0350 * s, top + .002)], .0024, "brass", 8)
    for z in (base + .074, top - .030):
        k.wire([(.0428 * math.cos(math.tau * i / 36), .0428 * math.sin(math.tau * i / 36), z) for i in range(36)], .0018, "brass", 6, True)
    # The handle
    k.wire([(-.0330, 0, top + .012), (-.0480, 0, top + .036), (-.0420, 0, top + .078), (-.0230, 0, -.0090), (0, 0, -.0020), (.0230, 0, -.0090), (.0420, 0, top + .078), (.0480, 0, top + .036), (.0330, 0, top + .012)], .0026, "brass", 8)
    k.lathe([(-.0190, .0010), (-.0190, .0062), (-.0150, .0074), (.0150, .0074), (.0190, .0062), (.0190, .0010)], "grip", (0, 0, -.0030), "X", 18)
    return k.finish("Lantern")


def panes():
    k = Shape()
    k.lathe([(-.1945, .0010), (-.1945, .0270), (-.1840, .0330), (-.1500, .0355), (-.1200, .0310), (-.1145, .0260), (-.1145, .0010)], "pane", (0, 0, 0), "Z", 36)
    return k.finish("Panes")


for old in list(bpy.data.objects):
    bpy.data.objects.remove(old)
baked = [ring(), meter(), needle(), cups(), reel(), drum(), belt(), lantern(), panes()]
kit.unwrap(baked, [(baked[2:3], 1.8), (baked[6:7], .9)])
kit.bake(baked, "NeptuneThings", OUT, SIZE, SAMPLES)
kit.one_material(baked, "NeptuneThings")
kit.export(baked, "NeptuneThings", OUT)
print("faces", [(made.name, len(made.data.polygons)) for made in baked])
if "look" in ARGS:  # A picture to check it
    where = {"Ring": (-.34, 0, 0), "Meter": (0, 0, 0), "Needle": (0, -FRONT + .008, DIAL), "Cups": (0, 0, AXLE), "Reel": (.33, 0, 0), "Drum": (.33, 0, REEL), "Belt": (-.62, 0, .12), "Lantern": (.62, 0, .27), "Panes": (.62, 0, .27)}
    skin = bpy.data.materials["NeptuneThings"]
    skin.use_nodes = True
    tree = skin.node_tree
    shade = tree.nodes["Principled BSDF"]
    for name, socket in (("Color", "Base Color"), ("Surface", None), ("Normal", "Normal")):
        picture = tree.nodes.new("ShaderNodeTexImage")
        picture.image = bpy.data.images["NeptuneThings_" + name]
        if name == "Color":
            tree.links.new(picture.outputs[0], shade.inputs[socket])
        elif name == "Surface":
            split = tree.nodes.new("ShaderNodeSeparateColor")
            tree.links.new(picture.outputs[0], split.inputs[0])
            tree.links.new(split.outputs[1], shade.inputs["Roughness"])
            tree.links.new(split.outputs[2], shade.inputs["Metallic"])
        else:
            bump = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(picture.outputs[0], bump.inputs["Color"])
            tree.links.new(bump.outputs[0], shade.inputs["Normal"])
    for made in baked:
        made.location = where[made.name]
    import bmesh
    rail = bpy.data.meshes.new("Rail")
    shape = bmesh.new()
    bmesh.ops.create_cone(shape, segments=24, radius1=.022, radius2=.022, depth=1.6)
    shape.to_mesh(rail)
    bar = bpy.data.objects.new("Rail", rail)
    bar.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(bar)
    for energy, way in ((3.0, (-.5, -.7, 1)), (.9, (.9, -.3, .3))):
        light = bpy.data.lights.new("Sun", "SUN")
        light.energy = energy
        made = bpy.data.objects.new("Sun", light)
        made.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)
    bpy.context.scene.world.use_nodes = True
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.40, .44, .46, 1)
    eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    eye.location = (0, -1.55, .62)
    eye.rotation_euler = (Vector((0, 0, .15)) - eye.location).to_track_quat("-Z", "Y").to_euler()
    eye.data.lens = 40
    bpy.context.scene.collection.objects.link(eye)
    scene = bpy.context.scene
    scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples = eye, 1600, 900, 32
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.filepath = os.path.join(OUT, "look.jpg")
    bpy.ops.render.render(write_still=True)
