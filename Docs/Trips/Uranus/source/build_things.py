"""Builds the things on the rail of the deck at Uranus: the wheel of the year with its counter, the easel for the map of Miranda with a pencil, and a dish for
diamonds. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- OUT [size] [samples] [look]
It writes OUT/UranusThings.fbx with UranusThings_{Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The rail goes along X, and its middle is the origin of Foot, Easel and Dish. The
player stands at -Y. The origin of Stand is the hinge in the foot (HINGE above the rail): in the game all of it leans back a little. The origin of
Wheel and Marker is the axle, AXLE above the hinge. The middle of the drums with the digits is COUNTER above the axle."""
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

kit.KINDS["grip"] = lambda n: kit.wood(n, "X", "9c6232", "4e2b14", rough=(.24, .38))
kit.KINDS["rim"] = lambda n: kit.wood(n, "Z", "a8683a", "5a3218", rough=(.28, .44))
kit.KINDS["iron"] = lambda n: kit.metal(n, "5c5852", "2b2623", .5)
kit.KINDS["felt"] = lambda n: kit.plain(n, "123f47", .95)
RAIL = .0245
HINGE, AXLE, COUNTER = .052, .212, .282
RIM = (.1255, .1840)
HANDS = .222              # The ends of the handles
DRUMS, BARREL = .0414, .0495   # Of the digits, and of the housing around them
WINDOW = (.0475, .0150)   # Half as wide and half as high as the opening in it


def ring_x(radius, x, count=30):
    return [(x, radius * math.sin(a), radius * math.cos(a)) for a in (math.tau * i / count for i in range(count))]


def ring_y(radius, y, count=96):
    return [(radius * math.cos(a), y, radius * math.sin(a)) for a in (math.tau * i / count for i in range(count))]


def straps(k, places):
    for x in places:
        k.wire(ring_x(RAIL + .0008, x), .0024, "brass", 6, True)
        k.screw(x, -.0005, -RAIL - .0020, .0045)


def foot():
    """Two straps around the rail, a saddle, and a hinge with a wing nut."""
    k = Shape()
    straps(k, (-.0300, .0300))
    k.box(-.0420, .0420, -.0200, .0200, RAIL + .0005, RAIL + .0055, "brass", .0014)
    for side in (-1, 1):
        k.slab(kit.soften([(side * .0130, RAIL + .004), (side * .0215, RAIL + .004), (side * .0205, HINGE + .010), (side * .0140, HINGE + .010)][::side], .003), .0125, -.0125, "enamelTeal", .0016)
    k.lathe([(-.0275, .0010), (-.0275, .0080), (-.0255, .0095), (-.0215, .0095), (-.0215, .0050), (.0215, .0050), (.0215, .0095), (.0255, .0095), (.0275, .0080), (.0275, .0010)], "brass", (0, 0, HINGE), "X", 22)
    for side in (-1, 1):  # The wing nut
        k.wire([(.0285, 0, HINGE), (.0310, side * .0110, HINGE + side * .0040), (.0325, side * .0200, HINGE + side * .0085)], .0034, "brass", 8)
        k.ball((.0325, side * .0205, HINGE + side * .0088), .0044, "brass", "X", 12, .7)
    return k.finish("Foot")


def stand():
    """A post behind the wheel, that ends in a barrel for the counter. A pointer hangs below that, in front of the dial."""
    k = Shape()
    k.lathe([(-.0115, .0010), (-.0115, .0120), (-.0100, .0135), (.0100, .0135), (.0115, .0120), (.0115, .0010)], "enamelTeal", (0, 0, 0), "X", 24)
    top = AXLE + COUNTER
    for side in (-1, 1):
        k.wire([(side * .0045, .004, .008), (side * .0100, .030, .040), (side * .0130, .046, .095), (side * .0130, .050, .170), (side * .0130, .050, AXLE + .06), (side * .0150, .050, top - .070), (side * .0230, .046, top - .040)], .0056, "brass", 10)
    for z in (.100, top - .085):  # Clamps that keep the two tubes together
        k.box(-.0220, .0220, .0415, .0585, z - .0060, z + .0060, "enamelTeal", .0016)
        k.screw(0, z, .0412, .0040)
    # The bearing of the axle
    k.lathe([(.022, .0010), (.022, .0250), (.0245, .0275), (.0580, .0275), (.0610, .0245), (.0620, .0120), (.0625, .0010)], "enamelTeal", (0, 0, AXLE), "Y", 32)
    for i in range(6):
        a = math.tau * i / 6 + .3
        k.ball((.0205 * math.cos(a), .0612, AXLE + .0205 * math.sin(a)), .0026, "brass", "Y", 10, .5)
    # The barrel: a thick shell that is open in front
    half = math.asin(WINDOW[1] / BARREL)
    outline = []
    for radius, way in ((BARREL, 1), (BARREL - .0034, -1)):
        turns = [half + (math.tau - 2 * half) * i / 40 for i in range(41)][::way]
        outline += [(-radius * math.cos(a), top + radius * math.sin(a)) for a in turns]
    for a, b in ((-.0590, -WINDOW[0]), (WINDOW[0], .0590)):  # Closed on both sides of the window
        k.lathe([(a, .0010), (a, BARREL), (b, BARREL), (b, .0010)], "enamelTeal", (0, 0, top), "X", 44)
    count = len(outline)
    verts = [[k.mesh.verts.new((x, y, z)) for y, z in outline] for x in (-WINDOW[0], WINDOW[0])]
    k.dress([k.mesh.faces.new((verts[0][i], verts[0][(i + 1) % count], verts[1][(i + 1) % count], verts[1][i])) for i in range(count)], "enamelTeal")
    # Brass on the ends, and around the window
    for side in (-1, 1):
        x = side * .0590
        rows = [(x, BARREL + .0022), (x + side * .0030, BARREL + .0026), (x + side * .0050, BARREL + .0010), (x + side * .0060, .034), (x + side * .0085, .030), (x + side * .0095, .012), (x + side * .0100, .0006)]
        k.lathe([(x - side * .004, .0010), (x - side * .004, BARREL + .0016), *rows], "brass", (0, 0, top), "X", 44)
        for i in range(5):
            a = math.tau * i / 5 + .5
            k.ball((x + side * .0052, .0405 * math.cos(a), top + .0405 * math.sin(a)), .0024, "iron", "X", 10, .5)
    front = -math.sqrt(BARREL ** 2 - WINDOW[1] ** 2)
    corner = [(-WINDOW[0], WINDOW[1]), (WINDOW[0], WINDOW[1]), (WINDOW[0], -WINDOW[1]), (-WINDOW[0], -WINDOW[1])]
    k.wire([(x, front - .0006, top + z) for x, z in kit.soften(corner, .004)], .0026, "brass", 8, True)
    # The pointer
    tip = AXLE + RIM[1] - .0075
    k.lathe([(-.0215, .0010), (-.0215, .0062), (-.0195, .0074), (-.0140, .0074), (-.0140, .0010)], "brass", (0, 0, top - BARREL - .0010), "Y", 18)
    k.slab(kit.soften([(-.0072, top - BARREL + .002), (.0, tip), (.0072, top - BARREL + .002)], .0016), -.0172, -.0206, "keyCoral", .0009)
    k.wire([(0, -.0180, top - BARREL), (0, -.004, top - BARREL + .004), (0, .012, top - BARREL + .010)], .0046, "brass", 10)
    return k.finish("Stand")


def wheel():
    """An old ship's wheel. The dial lies in front of its rim, and a brass hoop with a tooth for every year goes around that."""
    k = Shape()
    inner, outer = RIM
    # The rim, in eight pieces of wood so the grain goes round with it
    for i in range(8):
        rows = []
        for j in range(9):
            a = math.tau * (i + j / 8) / 8 + math.tau / 16
            c, s = math.cos(a), math.sin(a)
            rows.append([(r * c, y, r * s) for r, y in ((inner, -.0105), (inner + .0020, -.0125), (outer - .0012, -.0125), (outer - .0012, .0100), (outer - .0040, .0130), (inner + .0040, .0130), (inner, .0100))])
        k.rings(rows, "rim")
    k.wire(ring_y(inner + .0008, -.0132), .0018, "brass", 8, True)
    # The hoop: every year a tooth
    teeth = 84
    rows = []
    for y, deep in ((-.0118, .0010), (-.0142, .0016), (-.0142, .0040), (-.0110, .0044), (.0095, .0044), (.0110, .0030), (.0110, .0008)):
        ring = []
        for i in range(teeth):
            for part, high in ((0, 1), (.42, 1), (.50, 0), (.92, 0)):
                a = math.tau * (i + part) / teeth
                r = outer - .0012 + deep - (0 if high or deep < .0030 else .0021)
                ring.append((r * math.cos(a), y, r * math.sin(a)))
        rows.append(ring)
    k.rings(rows, "brass", False)
    # Turned spokes, that go on as handles
    spoke = [(.026, .0090), (.036, .0098), (.041, .0076), (.044, .0104), (.048, .0104), (.051, .0070), (.060, .0062), (.076, .0092), (.090, .0106), (.104, .0084), (.110, .0064), (.114, .0100), (.120, .0100), (.128, .0086)]
    grip = [(.1845, .0060), (.1870, .0090), (.1890, .0090), (.1905, .0062), (.1950, .0068), (.2040, .0098), (.2130, .0100), (.2190, .0076), (HANDS, .0034)]
    for i in range(8):
        a = math.tau * (i + .5) / 8
        turn = Matrix.Rotation(-a, 4, "Y")
        for rows, kind in ((spoke, "grip"), (grip, "grip")):
            before = set(k.mesh.verts)
            k.lathe([(rows[0][0], .0006), *rows, (rows[-1][0] + .0004, .0006)], kind, (0, 0, 0), "X", 16)
            for vert in set(k.mesh.verts) - before:
                vert.co = turn @ vert.co
    # The hub
    k.lathe([(-.0300, .0006), (-.0296, .0080), (-.0270, .0135), (-.0225, .0165), (-.0210, .0230), (-.0190, .0330), (-.0160, .0350), (-.0120, .0350), (-.0120, .0010)], "brass", (0, 0, 0), "Y", 40)
    k.lathe([(-.0130, .0010), (-.0130, .0385), (-.0110, .0400), (.0110, .0400), (.0130, .0385), (.0130, .0010)], "rim", (0, 0, 0), "Y", 40)
    k.lathe([(.0125, .0010), (.0125, .0300), (.0165, .0290), (.0185, .0130), (.0260, .0125), (.0260, .0010)], "brass", (0, 0, 0), "Y", 32)
    for i in range(8):
        a = math.tau * i / 8
        k.ball((.0285 * math.cos(a), -.0192, .0285 * math.sin(a)), .0026, "iron", "Y", 10, .5)
    return k.finish("Wheel")


def marker():
    """Today: a small bakelite arrow on the hoop. It points up here, from the axle."""
    k = Shape()
    r = RIM[1]
    k.slab(kit.soften([(-.0085, r + .0130), (0, r - .0060), (.0085, r + .0130)], .0018), -.0128, -.0178, "keyCoral", .0012)
    k.box(-.0062, .0062, -.0150, .0125, r + .0052, r + .0098, "brass", .0010)
    k.screw(0, r + .0080, -.0184, .0026)
    return k.finish("Marker")


def easel():
    """A board that leans back, with two clips for a sheet of paper."""
    k = Shape()
    straps(k, (-.0600, .0600))
    k.box(-.0740, .0740, -.0190, .0190, RAIL + .0005, RAIL + .0055, "brass", .0014)
    lean = math.radians(24)
    tilt = lambda x, y, z: (x, .004 + y * math.cos(lean) + z * math.sin(lean), RAIL + .030 - y * math.sin(lean) + z * math.cos(lean))
    for side in (-1, 1):
        k.wire([(side * .060, .000, RAIL + .004), (side * .060, .010, RAIL + .020), tilt(side * .060, .014, .030), tilt(side * .060, .014, .180)], .0050, "brass", 10)
    before = set(k.mesh.verts)
    k.box(-.1900, .1900, 0, .0130, 0, .2600, "rim", .0022)
    for x in (-.1300, .1300):  # Battens behind it
        k.box(x - .012, x + .012, .0125, .0205, .014, .246, "grip", .0016)
    k.box(-.1900, .1900, -.0150, .0005, -.0060, .0070, "grip", .0018)
    k.box(-.1880, .1880, -.0172, -.0140, -.0040, .0110, "brass", .0010)
    for x in (-.1150, .1150):  # Clips
        k.box(x - .0170, x + .0170, -.0046, .0190, .2540, .2650, "brass", .0014)
        k.slab(kit.soften([(x - .0190, .2380), (x + .0190, .2380), (x + .0140, .2600), (x - .0140, .2600)], .004), -.0022, -.0050, "brass", .0010)
        k.wire([(x - .0120, -.0046, .2600), (x - .0120, -.0140, .2780), (x + .0120, -.0140, .2780), (x + .0120, -.0046, .2600)], .0022, "iron", 8)
    for vert in set(k.mesh.verts) - before:
        vert.co = tilt(*vert.co)
    return k.finish("Easel")


def dish():
    """For what falls out of the sky: teal on the outside, felt on the inside."""
    k = Shape()
    straps(k, (-.0170, .0170))
    k.box(-.0260, .0260, -.0180, .0180, RAIL + .0005, RAIL + .0050, "brass", .0014)
    k.lathe([(RAIL + .0045, .0190), (RAIL + .0064, .0186), (.0370, .0140), (.0400, .0260), (.0440, .0520), (.0520, .0760), (.0600, .0860), (.0640, .0880), (.0650, .0866), (.0610, .0838), (.0560, .0790)], "enamelTeal", (0, 0, 0), "Z", 48)
    k.lathe([(.0555, .0800), (.0520, .0700), (.0485, .0500), (.0470, .0250), (.0468, .0006)], "felt", (0, 0, 0), "Z", 48)
    k.wire([(.0880 * math.cos(a), .0880 * math.sin(a), .0643) for a in (math.tau * i / 72 for i in range(72))], .0020, "brass", 8, True)
    return k.finish("Dish")


def pencil():
    """A thick one, as children get them at school. Its tip is the origin and points away from the player."""
    k = Shape()
    six = math.pi / 6
    def turned(profile, kind, sides=6):
        k.rings([[(radius * math.cos(six + math.tau * j / sides), along, radius * math.sin(six + math.tau * j / sides)) for j in range(sides)] for along, radius in profile], kind)
    k.lathe([(-.0068, .0014), (-.0030, .0008), (-.0004, .0003), (0, .00005)], "iron", (0, 0, 0), "Y", 12)
    k.lathe([(-.0250, .0050), (-.0230, .0046), (-.0066, .0014)], "card", (0, 0, 0), "Y", 24)
    turned([(-.1490, .0054), (-.0285, .0054), (-.0245, .0049)], "enamelTeal")
    turned([(-.0420, .0055), (-.0360, .0055)], "keyCream")
    k.lathe([(-.1600, .0046), (-.1598, .0053), (-.1580, .0051), (-.1564, .0054), (-.1548, .0051), (-.1532, .0054), (-.1500, .0053), (-.1480, .0052), (-.1478, .0040)], "brass", (0, 0, 0), "Y", 24)
    k.lathe([(-.1720, .0010), (-.1716, .0034), (-.1698, .0047), (-.1595, .0048)], "washer", (0, 0, 0), "Y", 24)
    return k.finish("Pencil")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(7)
baked = [foot(), stand(), wheel(), marker(), easel(), dish(), pencil()]
kit.unwrap(baked, [(baked[3:4], 1.4), (baked[4:6], .8), (baked[6:7], 1.7)])
kit.bake(baked, "UranusThings", OUT, SIZE, SAMPLES)
kit.one_material(baked, "UranusThings")
kit.export(baked, "UranusThings", OUT)
print("faces", [(made.name, len(made.data.polygons)) for made in baked])
if "look" in ARGS:  # A picture to check it
    where = {"Foot": (0, 0, 0), "Stand": (0, 0, HINGE), "Wheel": (0, 0, HINGE + AXLE), "Marker": (0, 0, HINGE + AXLE), "Easel": (.46, 0, 0), "Dish": (-.36, 0, 0), "Pencil": (.46, -.12, .10)}
    skin = bpy.data.materials["UranusThings"]
    skin.use_nodes = True
    tree = skin.node_tree
    shade = tree.nodes["Principled BSDF"]
    for name, socket in (("Color", "Base Color"), ("Surface", None), ("Normal", "Normal")):
        picture = tree.nodes.new("ShaderNodeTexImage")
        picture.image = bpy.data.images["UranusThings_" + name]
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
    eye.location = (.05, -1.40, .70)
    eye.rotation_euler = (Vector((.05, 0, .27)) - eye.location).to_track_quat("-Z", "Y").to_euler()
    eye.data.lens = 40
    bpy.context.scene.collection.objects.link(eye)
    scene = bpy.context.scene
    scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples = eye, 1600, 900, 32
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "JPEG"
    scene.render.filepath = os.path.join(OUT, "look.jpg")
    bpy.ops.render.render(write_still=True)
