"""Builds the things on the rail of the deck at Jupiter: the cup with the little Io, the winch with the anchor, and a shelf for a clock. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- OUT [size] [samples] [look]
It writes OUT/JupiterThings.fbx with JupiterThings_{Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The rail goes along X and its middle is the origin of Cup and Winch. The player
stands at -Y, and outside the deck is +Y. Drum turns around X, and so does Lever. The origin of Anchor is the ring where the chain holds it. Links are
two links of the chain, one after the other in Z: PITCH further down comes the same again."""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 1024, int(ARGS[2]) if len(ARGS) > 2 else 32

kit.KINDS["grip"] = lambda n: kit.wood(n, "X", "9c6232", "4e2b14", rough=(.24, .38))
kit.KINDS["iron"] = lambda n: kit.metal(n, "5c5852", "2b2623", .5)
RAIL = .0245   # The wooden rail, with room for paint
MOON = .034    # The little Io
LIFT = .062    # The middle of the moon above the middle of the rail
SHELF = .040   # The top of the plate for the clock, above the middle of the rail
AXLE = (.030, .092)    # Of the drum: outside the rail, and above it
DRUM, HALF = .043, .046
ARM = (.330, .150)     # The wheel at the end of the arm, over which the chain goes down
WHEEL = .026
LINK, WIRE = .0165, .0030   # Half as long as a link, and how thick
PITCH = 4 * (LINK - WIRE)


def ring_x(radius, x, count=30):
    return [(x, radius * math.sin(a), radius * math.cos(a)) for a in (math.tau * i / count for i in range(count))]


def straps(k, places):
    for x in places:
        k.wire(ring_x(RAIL + .0008, x), .0024, "brass", 6, True)
        k.screw(x, -.0005, -RAIL - .0020, .0045)


def cup():
    """A foot on the rail, a round stem and a cup of three claws."""
    k = Shape()
    straps(k, (-.0150, .0150))
    k.box(-.0230, .0230, -.0170, .0170, RAIL + .0005, RAIL + .0050, "brass", .0014)
    bottom = LIFT - MOON
    k.lathe([(RAIL + .0045, .0165), (RAIL + .0062, .0168), (RAIL + .0070, .0120), (bottom - .0010, .0100), (bottom + .0010, .0150), (bottom + .0040, .0212), (bottom + .0072, .0258), (bottom + .0090, .0268),
             (bottom + .0098, .0258), (bottom + .0080, .0236), (bottom + .0040, .0180), (bottom + .0022, .0010)], "enamelTeal", (0, 0, 0), "Z", 40)
    k.wire([(.0264 * math.cos(a), .0264 * math.sin(a), bottom + .0094) for a in (math.tau * i / 44 for i in range(44))], .0019, "brass", 6, True)
    for turn in (90, 210, 330):
        a, claw = math.radians(turn), []
        for i in range(12):
            up = math.radians(-46 + 66 * i / 11)
            reach = (MOON + .0030) * math.cos(up) + .0045 * (i / 11) ** 4
            claw.append((reach * math.cos(a), reach * math.sin(a), LIFT + (MOON + .0030) * math.sin(up)))
        k.wire(claw, .0024, "brass", 8)
        k.ball(claw[-1], .0044, "brass", "Z", 14)
    return k.finish("Cup")


def shelf():
    """A foot on the rail with a round plate, for a clock."""
    k = Shape()
    straps(k, (-.0170, .0170))
    k.box(-.0260, .0260, -.0180, .0180, RAIL + .0005, RAIL + .0050, "brass", .0014)
    top = SHELF
    k.lathe([(RAIL + .0045, .0190), (RAIL + .0064, .0186), (top - .0052, .0150), (top - .0040, .0300), (top - .0030, .0540), (top - .0016, .0566), (top + .0012, .0572), (top + .0022, .0562), (top + .0018, .0550), (top, .0540), (top, .0010)],
            "enamelTeal", (0, 0, 0), "Z", 44)
    k.wire([(.0570 * math.cos(a), .0570 * math.sin(a), top - .0010) for a in (math.tau * i / 60 for i in range(60))], .0016, "brass", 6, True)
    return k.finish("Shelf")


def winch():
    """Two teal cheeks on the rail with the axle between them, and an arm that sticks out over the side."""
    k = Shape()
    y, z = AXLE
    straps(k, (-HALF - .0080, HALF + .0080))
    for side in (-1, 1):
        x0 = side * (HALF + .0050)
        x1 = side * (HALF + .0110)
        a, b = min(x0, x1), max(x0, x1)
        outline = [(-.030, RAIL + .001), (.046, RAIL + .001), (.066, .058), (y + .026, z + .006), (y + .014, z + .024), (y - .014, z + .024), (y - .028, z + .004), (-.034, .052)]
        ring = [[(x, p, q) for p, q in kit.soften(outline, .010)] for x in (a, a + .0012, b - .0012, b)]
        k.rings(ring if side > 0 else ring, "enamelTeal")
        k.lathe([(x1, .0010), (x1, .0098), (x1 + side * .0035, .0098), (x1 + side * .0052, .0078), (x1 + side * .0055, .0008)] if side > 0 else
                [(x1 + side * .0055, .0008), (x1 + side * .0052, .0078), (x1 + side * .0035, .0098), (x1, .0098), (x1, .0010)], "brass", (0, y, z), "X", 20)
    for p, q in ((.050, .044), (-.020, .046)):  # Two bars keep them apart
        k.lathe([(-HALF - .012, .0010), (-HALF - .012, .0052), (HALF + .012, .0052), (HALF + .012, .0010)], "brass", (0, p, q), "X", 14)
    # The arm: two brass tubes that come together at a wheel
    ay, az = ARM
    for side in (-1, 1):
        k.wire([(side * (HALF + .004), .046, .050), (side * .034, .130, .094), (side * .0185, .240, .134), (side * .0135, ay - .020, az - .004), (side * .0135, ay + .010, az)], .0052, "brass", 10)
        k.wire([(side * (HALF + .004), .058, .040), (side * .036, .150, .076), (side * .0190, .230, .124)], .0036, "iron", 8)
        k.lathe([(side * .0100, .0010), (side * .0100, .0105), (side * .0165, .0105), (side * .0185, .0080), (side * .0190, .0008)] if side > 0 else
                [(side * .0190, .0008), (side * .0185, .0080), (side * .0165, .0105), (side * .0100, .0105), (side * .0100, .0010)], "brass", (0, ay, az), "X", 18)
    k.wire([(-.0225, .205, .124), (.0225, .205, .124)], .0036, "brass", 8)
    return k.finish("Winch")


def wheel():
    """At the end of the arm. The chain lies in its groove."""
    k = Shape()
    k.lathe([(-.0092, .0040), (-.0092, WHEEL + .006), (-.0076, WHEEL + .0075), (-.0050, WHEEL + .0040), (-.0030, WHEEL - .0010), (.0030, WHEEL - .0010), (.0050, WHEEL + .0040), (.0076, WHEEL + .0075), (.0092, WHEEL + .006),
             (.0092, .0040)], "brass", (0, 0, 0), "X", 36)
    for i in range(5):
        a = math.tau * i / 5
        for side in (-1, 1):
            k.ball((side * .0094, .0165 * math.cos(a), .0165 * math.sin(a)), .0030, "iron", "X", 10, .5)
    return k.finish("Wheel")


def drum():
    """With turns of chain on it."""
    k = Shape()
    for side in (-1, 1):
        x = side * (HALF - .002)
        rows = [(x - .003, .008), (x - .003, DRUM + .014), (x - .0015, DRUM + .016), (x + .0015, DRUM + .016), (x + .003, DRUM + .014), (x + .003, .008)]
        k.lathe(rows, "enamelTeal", (0, 0, 0), "X", 48)
        for i in range(6):
            a = math.tau * i / 6 + .2
            k.lathe([(x + side * .0030, .0002), (x + side * .0036, .0052), (x + side * .0042, .0050), (x + side * .0046, .0004)] if side > 0 else
                    [(x + side * .0046, .0004), (x + side * .0042, .0050), (x + side * .0036, .0052), (x + side * .0030, .0002)], "brass", (0, .034 * math.cos(a), .034 * math.sin(a)), "X", 10)
    k.lathe([(-HALF + .001, .0010), (-HALF + .001, DRUM - .008), (HALF - .001, DRUM - .008), (HALF - .001, .0010)], "iron", (0, 0, 0), "X", 32)
    # The chain on it: links along a screw line, by turns flat and on their side
    turns, count = 8, 176
    for i in range(count):
        t = i / count
        a, x = t * turns * math.tau, (-.5 + t) * (HALF * 2 - .018)
        out = Vector((0, math.cos(a), math.sin(a)))
        along = Vector((0, -math.sin(a), math.cos(a)))
        aside = Vector((1, 0, 0)) if i % 2 else (out * .55 + Vector((.83, 0, 0))).normalized()
        link(k, Vector((x, 0, 0)) + out * (DRUM - .004), along, aside, 6, 4)
    # The end of the axle, square for the lever
    k.lathe([(HALF, .0062), (HALF + .0205, .0062), (HALF + .0215, .0050), (HALF + .0220, .0004)], "iron", (0, 0, 0), "X", 16)
    return k.finish("Drum")


def link(k, middle, along, aside, around=9, sides=6):
    """One link of a chain: a stretched ring."""
    half, wide = LINK - WIRE, .0092
    points = []
    for end in (1, -1):
        for i in range(around):
            a = math.pi * i / (around - 1)
            points.append(middle + along * (end * (half - wide + math.sin(a) * wide)) + aside * (end * math.cos(a) * wide))
    k.wire([tuple(p) for p in points], WIRE, "iron", sides, True)


def links():
    k = Shape()
    link(k, Vector((0, 0, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)))
    link(k, Vector((0, 0, -PITCH / 2)), Vector((0, 0, 1)), Vector((0, 1, 0)))
    return k.finish("Links")


def lever():
    """The brake: a brass arm with a wooden grip and a coral ball. Its origin is the axle."""
    k = Shape()
    x = HALF + .0175
    k.lathe([(x - .0050, .0062), (x - .0050, .0125), (x - .0035, .0140), (x + .0035, .0140), (x + .0050, .0125), (x + .0050, .0062)], "brass", (0, 0, 0), "X", 24)
    k.wire([(x, 0, .010), (x, -.004, .045), (x + .004, -.016, .085), (x + .010, -.030, .112)], .0052, "brass", 10)
    a, b = Vector((x + .010, -.030, .112)), Vector((x + .024, -.062, .176))
    way = (b - a)
    for i, (t, r) in enumerate(((0, .0080), (.10, .0098), (.45, .0118), (.85, .0104), (1, .0078))):
        if i:
            k.wire([tuple(a + way * last[0]), tuple(a + way * t)], (last[1] + r) / 2, "grip", 16)
        last = (t, r)
    k.ball(tuple(b + way.normalized() * .010), .0145, "keyCoral", "Z", 24)
    return k.finish("Lever")


def anchor():
    """An old ship's anchor, as long as an arm. The ring is the origin, and it hangs down."""
    k = Shape()
    k.wire([(0, .0155 * math.cos(a), .0155 * math.sin(a) - .0155) for a in (math.tau * i / 26 for i in range(26))], .0036, "iron", 8, True)
    k.lathe([(-.034, .0008), (-.031, .0060), (-.026, .0088), (-.040, .0092), (-.090, .0080), (-.250, .0112), (-.318, .0150), (-.336, .0150), (-.348, .0090), (-.350, .0006)], "iron", (0, 0, 0), "Z", 16)
    # The wooden stock goes across the arms
    k.lathe([(-.112, .0008), (-.111, .0072), (-.090, .0098), (-.020, .0125), (.020, .0125), (.090, .0098), (.111, .0072), (.112, .0008)], "grip", (0, 0, -.052), "Y", 16)
    for y in (-.060, -.018, .018, .060):
        k.lathe([(y - .003, .0100), (y - .003, .0136), (y + .003, .0136), (y + .003, .0100)], "brass", (0, 0, -.052), "Y", 16)
    for side in (-1, 1):
        arm = []
        for i in range(12):
            a = math.radians(4 + 62 * i / 11)
            arm.append((side * .150 * math.sin(a) * 1.05, 0, -.186 - .150 * math.cos(a)))
        thick = [.0145 - .0062 * i / 11 for i in range(12)]
        for i in range(11):
            k.wire(arm[i:i + 2], (thick[i] + thick[i + 1]) / 2, "iron", 12)
            k.ball(arm[i + 1], thick[i + 1], "iron", "Z", 12)
        # The hand of the anchor: a flat shovel with a point
        tip, last = Vector(arm[-1]), Vector(arm[-3])
        way = (tip - last).normalized()
        out = Vector((way.z, 0, -way.x)) * -side
        rows = []
        for along, wide, thick_ in ((-.052, .006, .0034), (-.036, .030, .0036), (-.014, .036, .0036), (.010, .022, .0032), (.032, .002, .0020)):
            middle = tip + way * along - out * .009
            rows.append([tuple(middle + Vector((0, 1, 0)) * w + out * h) for w, h in ((-wide, -thick_), (wide, -thick_), (wide, thick_), (-wide, thick_))])
        k.rings(rows, "iron")
    return k.finish("Anchor")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(12)
baked = [cup(), winch(), wheel(), drum(), links(), lever(), anchor(), shelf()]
kit.unwrap(baked, [(baked[:1], 1.5), (baked[5:6], 1.3), (baked[3:4], .55)])
kit.bake(baked, "JupiterThings", OUT, SIZE, SAMPLES)
kit.one_material(baked, "JupiterThings")
kit.export(baked, "JupiterThings", OUT)
print("faces", [(made.name, len(made.data.polygons)) for made in baked])
if "look" in ARGS:  # A picture to check it
    import mathutils
    where = {"Winch": (0, 0, 0), "Drum": (0, *AXLE), "Lever": (0, *AXLE), "Wheel": (0, *ARM), "Anchor": (0, ARM[0] + WHEEL, ARM[1] - .06), "Links": (0, ARM[0] + WHEEL, ARM[1] - .02), "Cup": (-.22, 0, 0), "Shelf": (.24, 0, 0)}
    for made in baked:
        made.location = where[made.name]
    ball = bpy.data.meshes.new("Moon")
    import bmesh
    shape = bmesh.new()
    bmesh.ops.create_uvsphere(shape, u_segments=48, v_segments=24, radius=MOON)
    shape.to_mesh(ball)
    ball.polygons.foreach_set("use_smooth", [True] * len(ball.polygons))
    moon = bpy.data.objects.new("Moon", ball)
    moon.location = (-.22, 0, LIFT)
    bpy.context.scene.collection.objects.link(moon)
    rail = bpy.data.meshes.new("Rail")
    shape = bmesh.new()
    bmesh.ops.create_cone(shape, segments=24, radius1=.022, radius2=.022, depth=.8)
    shape.to_mesh(rail)
    bar = bpy.data.objects.new("Rail", rail)
    bar.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(bar)
    for energy, way in ((3.2, (-.5, -.7, 1)), (.9, (.9, .3, .3))):
        light = bpy.data.lights.new("Sun", "SUN")
        light.energy = energy
        made = bpy.data.objects.new("Sun", light)
        made.rotation_euler = mathutils.Vector(way).to_track_quat("Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)
    bpy.context.scene.world.use_nodes = True
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.32, .30, .28, 1)
    eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    eye.location = (.46, -.72, .50)
    eye.rotation_euler = (Vector((-.02, .10, .02)) - eye.location).to_track_quat("-Z", "Y").to_euler()
    eye.data.lens = 38
    bpy.context.scene.collection.objects.link(eye)
    scene = bpy.context.scene
    scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples = eye, 1200, 900, 48
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(OUT, "look.png")
    bpy.ops.render.render(write_still=True)
