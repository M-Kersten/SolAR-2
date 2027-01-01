"""Builds what the player needs for the launch of Sputnik: the launch box on the deck, and the end of the rocket up in space, with the nose
that comes off. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_launch_props.py -- box|stage [size] [samples]
It writes ../models/LaunchBox.fbx or ../models/Stage.fbx, each with its {Color,Surface,Normal}.png. Surface: red = occlusion, green =
roughness, blue = metal. Metres. The front is -Y here, and -Z in Unity.
The panel of the box is built upright, because its key, lamps, flap and button stay upright until Unity tilts them all: PANEL has to be the
same there. Zero of the box is the floor of the deck under it, and zero of the rocket is the middle of the ring where its nose was."""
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
from prop_kit import Shape, rounded, rgb  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
WHAT = ARGS[0]
SIZE = int(ARGS[1]) if len(ARGS) > 1 else 1024
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 32
TAU = 2 * math.pi

PANEL = (.660, 60.)  # How high its middle is, and how far it leans back
KEY, BUTTON, LAMPS, LAMP_ROW = (-.128, -.018), (.062, -.028), (-.163, -.127, -.091, -.055, -.019), .092  # On the panel: x and z


def frost(n):
    """Ice on a tank that is colder than anything you ever touched. Here and there a flake fell off."""
    clouds = n.noise(2.2, 7, rough=.62)
    colour = n.mix(n.step(clouds, .3, .7), rgb("c9dbe4"), rgb("f7fbfc"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(34, 5), .45, .75), .35), colour, rgb("aebfca"))
    bare = n.step(n.noise(5.5, 7, (.5, 1, 1), rough=.62), .64, .68)
    colour = n.mix(bare, colour, rgb("8d998c"))
    return colour, n.number(bare, .92, .55), 0., n.math("SUBTRACT", n.noise(26, 6), bare), .006


def skin(n, code, light):
    """The paint of the rocket: sheets with rows of rivets are shapes, and this is the weather on them."""
    clouds = n.noise(3.1, 6, rough=.6)
    colour = n.mix(n.step(clouds, .3, .7), rgb(code), rgb(light))
    streaks = n.step(n.noise(9., 5, (.12, 1, 1)), .52, .74)
    colour = n.mix(n.math("MULTIPLY", streaks, .4), colour, rgb("5c665c"))
    colour = n.mix(n.math("MULTIPLY", n.edge(.02), .5), colour, rgb("d6dccf"))
    return colour, n.number(n.noise(12, 4), .38, .60), 0., n.noise(40, 4), .0006


kit.KINDS.update({
    "field": lambda n: kit.enamel(n, "5f6c4e", .52), "fieldDark": lambda n: kit.enamel(n, "39432f", .58), "red": lambda n: kit.enamel(n, "c2492c", .55),
    "button": lambda n: kit.bakelite(n, "d8431f", "f28a5c"), "glass": lambda n: kit.plain(n, "e8c07a", .16), "black": lambda n: kit.plain(n, "1b1c1c", .55),
    "steel": lambda n: kit.metal(n, "9a9c98", "5c5e5c", .30), "ice": frost, "skin": lambda n: skin(n, "97a598", "b9c4b6"), "skinDark": lambda n: skin(n, "6f7c70", "8a978a"),
    "foil": lambda n: kit.metal(n, "c9a45a", "7d6236", .34), "engine": lambda n: kit.metal(n, "8a6248", "4a3428", .42), "plank": lambda n: kit.wood(n, "Z", "b98450", "6d4524", rough=(.44, .66)),
    "plankX": lambda n: kit.wood(n, "X", "b98450", "6d4524", rough=(.44, .66))})


def word(text, x, z, high, y, kind="black"):
    """Letters that lie on the panel."""
    curve = bpy.data.curves.new(text, "FONT")
    curve.body, curve.size, curve.align_x, curve.align_y, curve.extrude = text, high, "CENTER", "CENTER", .0003
    curve.resolution_u = 3
    made = bpy.data.objects.new(text, curve)
    bpy.context.scene.collection.objects.link(made)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(made.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(made)
    mesh.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    mesh.materials.clear()
    mesh.materials.append(kit.material(kind))
    thing = bpy.data.objects.new(text, mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


def join(things, name):
    kit.choose(things)
    bpy.ops.object.join()
    things[0].name = things[0].data.name = name
    return things[0]


# --- The box ------------------------------------------------------------------------------------------------------------
def panel():
    k = Shape()
    k.slab(rounded(.400, .262, .014), .010, 0, "field", .0025)
    k.frame(rounded(.420, .282, .020), rounded(.392, .254, .012), .012, -.0050, "fieldDark", .0016)
    for x in (-.190, 0, .190):
        for z in (-.121, .121):
            if x or z > 0:
                k.screw(x, z, -.0052, .0042, "steel")
    # The lock: a brass plate with a slot, and marks where the key goes
    x, z = KEY
    k.lathe([(.002, .0405), (-.0022, .0405), (-.0034, .0390), (-.0036, .0300), (-.0050, .0290), (-.0052, .0140), (-.0030, .0132), (-.0030, .0010)], "brass", (x, 0, z), "Y", 40)
    for a in (90, 0):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.wire([(x + r * c, -.0040, z + r * s) for r in (.0315, .0375)], .0012, "red" if a == 0 else "black", 6)
    # The ring around the button, that the flap closes on
    x, z = BUTTON
    k.slab(rounded(.112, .112, .010, x, z), .002, -.0030, "fieldDark", .001, 2)
    k.lathe([(-.0028, .0440), (-.0080, .0440), (-.0092, .0425), (-.0092, .0395), (-.0060, .0385), (-.0010, .0385)], "steel", (x, 0, z), "Y", 40)
    for side in (-1, 1):  # Its hinge
        k.lathe([(side * .034 - .008, .0001), (side * .034 - .008, .0052), (side * .034 + .008, .0052), (side * .034 + .008, .0001)], "steel", (x, -.0062, z + .0605), "X", 14)
    # Where the lamps sit: beside the flap, or it hides them when it is open
    k.slab(rounded(.184, .036, .012, LAMPS[2], LAMP_ROW), .002, -.0024, "fieldDark", .001, 2)
    for x in LAMPS:
        k.lathe([(-.0020, .0142), (-.0062, .0142), (-.0072, .0130), (-.0070, .0112), (-.0040, .0106)], "steel", (x, 0, LAMP_ROW), "Y", 24)
        k.lathe([(-.0044, .0108), (-.0045, .0002)], "black", (x, 0, LAMP_ROW), "Y", 20)
    # A meter, for how much is in the tanks. What lies in a ring has to be in front of the end of that ring, because that is closed
    x, z = .152, .006
    k.lathe([(.002, .0310), (-.0070, .0310), (-.0088, .0296), (-.0088, .0268), (-.0050, .0262)], "steel", (x, 0, z), "Y", 32)
    k.lathe([(-.0054, .0264), (-.0055, .0002)], "enamelSand", (x, 0, z), "Y", 32)
    for i in range(9):
        a = math.radians(210 - 30 * i)
        k.wire([(x + r * math.cos(a), -.0057, z + r * math.sin(a)) for r in (.0185 if i % 4 else .0160, .0225)], .0007, "black" if i < 7 else "red", 5)
    a = math.radians(12)
    k.wire([(x - .006 * math.cos(a), -.0066, z - .006 * math.sin(a)), (x + .0205 * math.cos(a), -.0066, z + .0205 * math.sin(a))], .0009, "red", 5)
    k.lathe([(-.0050, .0034), (-.0076, .0034), (-.0080, .0004)], "black", (x, 0, z), "Y", 12)
    # Small enamel plates, with what it says in the language of the people who built it
    for x, z, w in ((KEY[0], -.082, .082), (BUTTON[0], -.106, .082)):
        k.slab(rounded(w, .024, .004, x, z), .001, -.0018, "enamelSand", .0006, 2)
        for side in (-1, 1):
            k.screw(x + side * (w / 2 - .0065), z, -.0019, .0020, "brass")
    made = k.finish("Panel")
    return join([made, word("КЛЮЧ", KEY[0], -.082, .0155, -.0019), word("ПУСК", BUTTON[0], -.106, .0155, -.0019)], "Panel")


def box():
    high, lean = PANEL
    tilt = Matrix.Translation((0, 0, high)) @ Matrix.Rotation(math.radians(-lean), 4, "X")
    top = panel()
    top.data.transform(tilt)
    k = Shape()
    at = lambda z, y=0.: tilt @ Vector((0, y, z))  # On the panel: up along it, and into the box
    front, back = at(-.131), at(.131)
    # The case, with sides that follow the panel
    low = high - .150
    for x in (-.203, .203):
        side = [(front.y + .001, low), (back.y + .010, low), (back.y + .010, back.z - .012), (front.y + .001, front.z - .012)]
        rings = [[(x + dx, y, z) for y, z in side] for dx in (-.004, .004)]
        k.rings(rings, "field")
    k.box(-.203, .203, back.y + .004, back.y + .012, low, back.z - .010, "field", .002)
    k.box(-.203, .203, front.y - .003, front.y + .005, low, front.z - .010, "field", .002)
    k.box(-.207, .207, front.y - .007, back.y + .014, low - .012, low + .006, "fieldDark", .003)
    for x in (-.207, .207):  # Corners of steel
        for y in (front.y - .001, back.y + .008):
            k.box(x - .010, x + .010, y - .010, y + .010, low - .014, low + .030, "steel", .002)
    for x in (-.120, .120):  # Clasps, for the lid that lies next to the pad now
        k.box(x - .013, x + .013, front.y - .010, front.y - .002, front.z - .062, front.z - .026, "steel", .002)
        k.wire([(x - .009, front.y - .0115, front.z - .060), (x - .009, front.y - .0135, front.z - .078), (x + .009, front.y - .0135, front.z - .078), (x + .009, front.y - .0115, front.z - .060)], .0016, "steel", 6)
    # A strap over its left side, to carry it
    strap = [(-.209, front.y + .055, high - .070), (-.226, front.y + .070, high - .064), (-.232, front.y + .125, high - .058), (-.226, front.y + .180, high - .064), (-.209, front.y + .195, high - .070)]
    k.wire(strap, .0068, "leather", 10)
    for y in (front.y + .055, front.y + .195):
        k.box(-.213, -.203, y - .012, y + .012, high - .082, high - .058, "steel", .002)
    # Four wooden legs with a crossbar
    for sx in (-1, 1):
        for y, lean_y in ((front.y + .020, -.055), (back.y - .012, .055)):
            a, b = Vector((sx * .180, y, low - .008)), Vector((sx * .222, y + lean_y, .004))
            rings = [[tuple(a.lerp(b, t) + Vector((dx, dy, 0))) for dx, dy in ((-.014, -.011), (.014, -.011), (.014, .011), (-.014, .011))] for t in (0, .5, 1)]
            k.rings(rings, "plank")
            k.lathe([(-.002, .017), (.022, .0185), (.024, .016)], "rubber", (b.x, b.y, 0), "Z", 14)
    middle = (low - .008) * .46
    k.box(-.212, .212, front.y - .012, front.y + .006, middle - .014, middle + .014, "plankX", .003)
    k.box(-.212, .212, back.y + .010, back.y + .028, middle - .014, middle + .014, "plankX", .003)
    # The plug of the cable at the back
    k.lathe([(back.y + .010, .024), (back.y + .030, .024), (back.y + .032, .020), (back.y + .056, .019), (back.y + .060, .014), (back.y + .074, .0125)], "steel", (.110, 0, low + .055), "Y", 24)
    return join([k.finish("LaunchBody"), top], "LaunchBody")


def key():
    """Zero is on the panel, in the middle of the lock. The bow stands up until the player turns it."""
    k = Shape()
    k.lathe([(-.0030, .0040), (-.0340, .0040), (-.0350, .0052), (-.0385, .0052), (-.0395, .0036)], "brass", (0, 0, 0), "Y", 18)
    # A wide bow, so that a glove can turn it
    ring = [(.0225 * math.cos(TAU * i / 26), -.0395 - .0002, .0255 + .0215 * math.sin(TAU * i / 26)) for i in range(26)]
    k.wire(ring, .0040, "brass", 10, True)
    k.wire([(0, -.0392, -.006), (0, -.0392, .005)], .0046, "brass", 10)
    # A label of leather hangs on it
    k.wire([(.010, -.0397, .0440), (.016, -.0415, .0490), (.023, -.0420, .0440), (.022, -.0410, .0300)], .0011, "twine", 5)
    k.slab(rounded(.0190, .0330, .0050, .0225, .0135), -.0405, -.0430, "leather", .0008, 2)
    return k.finish("LaunchKey")


def lens():
    k = Shape()
    k.lathe([(-.0030, .0108), (-.0065, .0106), (-.0100, .0088), (-.0125, .0055), (-.0134, .0004)], "glass", (0, 0, 0), "Y", 22)
    return k.finish("LaunchLamp")


def flap():
    """Over the button. Zero is its hinge, and it hangs down from that."""
    k, wide = Shape(), .104
    layers = [(rounded(wide, .104, .012, 0, -.0540), 0, .0010), (rounded(wide, .104, .012, 0, -.0540), 0, -.0330), (rounded(wide, .104, .012, 0, -.0540), .0030, -.0368), (rounded(wide, .104, .012, 0, -.0540), .0090, -.0384)]
    k.rings([[(x, y, z) for x, z in kit.shrink(line, inside)] for line, inside, y in layers] + [[(x, -.0350, z) for x, z in kit.shrink(rounded(wide, .104, .012, 0, -.0540), .010)], [(x, .0010, z) for x, z in kit.shrink(rounded(wide, .104, .012, 0, -.0540), .0026)]], "red", False)
    top = [(x, -.0384, z) for x, z in kit.shrink(rounded(wide, .104, .012, 0, -.0540), .0090)]
    under = [(x, -.0350, z) for x, z in kit.shrink(rounded(wide, .104, .012, 0, -.0540), .010)]
    k.dress([k.mesh.faces.new([k.mesh.verts.new(p) for p in top]), k.mesh.faces.new([k.mesh.verts.new(p) for p in under[::-1]])], "red")
    for i in range(3):  # Ribs, for a finger
        k.box(-.020, .020, -.0420, -.0380, -.092 + .0095 * i, -.0875 + .0095 * i, "steel", .001)
    k.lathe([(-.024, .0001), (-.024, .0046), (.024, .0046), (.024, .0001)], "steel", (0, -.0002, 0), "X", 14)
    return k.finish("LaunchFlap")


def button():
    k = Shape()
    k.lathe([(-.0010, .0370), (-.0140, .0370), (-.0150, .0350), (-.0150, .0300)], "black", (0, 0, 0), "Y", 40)
    k.lathe([(-.0140, .0300), (-.0180, .0345), (-.0225, .0355), (-.0270, .0335), (-.0305, .0270), (-.0322, .0170), (-.0326, .0008)], "button", (0, 0, 0), "Y", 40)
    return k.finish("LaunchButton")


def cable():
    """From the box over the floor to the edge of the deck, between two posts. The box stands .97 m in front of the player, a bit to the right."""
    high, lean = PANEL
    x, y, z = .110, .131 * math.sin(math.radians(lean)) + .074, high - .150 + .055
    points = [(x, y, z), (x + .001, y + .050, z - .012), (x - .004, y + .085, z - .110), (x - .012, y + .075, z - .300), (x - .040, y + .080, .040), (x - .090, y + .110, .014), (-.120, y + .165, .012), (-.240, y + .235, .012),
              (-.302, y + .350, .012), (-.318, y + .440, .006), (-.322, y + .490, -.060), (-.324, y + .505, -.200), (-.325, y + .500, -.330)]
    path = []
    for i in range(len(points) - 1):  # A smooth line through the points
        a, b, c, d = (Vector(points[max(0, min(len(points) - 1, i + j))]) for j in (-1, 0, 1, 2))
        for step in range(6):
            t = step / 6
            path.append(tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    k = Shape()
    k.wire(path + [points[-1]], .0115, "black", 10)
    return k.finish("LaunchCable")


# --- The end of the rocket, in space --------------------------------------------------------------------------------------
def rivet(k, x, r, a, size=.011):
    """A small one, because there are hundreds of them."""
    c, s = math.cos(a), math.sin(a)
    rings = [[(x + w * math.cos(TAU * j / 6), (r + h) * c - w * math.sin(TAU * j / 6) * s, (r + h) * s + w * math.sin(TAU * j / 6) * c) for j in range(6)] for w, h in ((size, -.002), (size * .8, size * .55), (size * .3, size * .75))]
    k.rings(rings, "steel")


def hull(rows, name, skins, ribs=(), sides=56, rivets=28):
    """Turned around X, with the nose at the right. skins = (from x, kind), from the front to the back."""
    k = Shape()
    for (start, kind), (end, _) in zip(skins, skins[1:] + [(rows[-1][0], None)]):
        part = [r for r in rows if end - 1e-6 <= r[0] <= start + 1e-6]
        steps = []
        for a, b in zip(part, part[1:]):
            count = max(1, round((a[0] - b[0]) / (.35 if sides > 40 else 2.)))
            steps += [(a[0] + (b[0] - a[0]) * i / count, a[1] + (b[1] - a[1]) * i / count) for i in range(count)]
        k.rings([[(x, r * math.cos(TAU * j / sides), r * math.sin(TAU * j / sides)) for j in range(sides)] for x, r in steps + [part[-1]]], kind, False)
    for x, r, wide, kind in ribs:
        k.lathe([(x - wide / 2, r), (x - wide / 2, r + .010), (x - wide / 2 + .006, r + .015), (x + wide / 2 - .006, r + .015), (x + wide / 2, r + .010), (x + wide / 2, r)], kind, (0, 0, 0), "X", sides)
        for j in range(rivets):
            rivet(k, x, r + .015, TAU * j / rivets)
    return k


def cone_radius(x):
    """How wide the rocket is, x metres behind its nose ring (so x is below zero)."""
    rows = [(0, .560), (-1.0, .775), (-3.0, 1.075), (-5.2, 1.335), (-7.38, 1.455)]
    for (a, r), (b, s) in zip(rows, rows[1:]):
        if x >= b:
            return r + (s - r) * (a - x) / (a - b)
    return 1.475


def stage_front():
    far = -2.4
    rows = [(0, .545), (-.012, .560), (-.90, cone_radius(-.90)), (-1.0, cone_radius(-1.0)), (far, cone_radius(far))]
    k = hull(rows, "StageFront", [(0, "skin"), (-.90, "ice")], [(-.075, cone_radius(-.075), .070, "skinDark"), (-.90, cone_radius(-.90), .060, "skinDark")])
    # Ribs in the wall behind the ring
    for j in range(28):
        a = TAU * (j + .5) / 28
        k.wire([(x, (cone_radius(x) + .001) * math.cos(a), (cone_radius(x) + .001) * math.sin(a)) for x in (-.14, -.84)], .009, "skinDark", 5)
    # Inside: where the ball lay, on a ring of leather, with the spring that pushed it off
    k.lathe([(0, .545), (-.004, .520), (-.030, .505), (-.120, .470), (-.300, .400), (-.330, .300), (-.335, .001)][::-1], "foil", (0, 0, 0), "X", 56)
    # The ball lay in a cup on a pole, with its antennas folded back around that. A spring pushed it off
    k.lathe([(-.335, .085), (-.310, .085), (-.300, .040), (.380, .036), (.385, .058), (.400, .060), (.405, .036), (.440, .034), (.445, .001)], "steel", (0, 0, 0), "X", 24)
    k.wire([(.405 + .105 * t / 72, .056 * math.cos(TAU * t / 14.4), .056 * math.sin(TAU * t / 14.4)) for t in range(73)], .0055, "steel", 6)
    k.lathe([(.505, .030), (.503, .062), (.520, .088), (.545, .104), (.551, .100), (.534, .080), (.522, .050), (.520, .001)], "leatherDark", (0, 0, 0), "X", 32)
    for j in range(4):
        a = TAU * (j + .5) / 4
        c, s = math.cos(a), math.sin(a)
        k.wire([(-.330, .30 * c, .30 * s), (-.100, .120 * c, .120 * s), (.060, .036 * c, .036 * s)], .012, "steel", 8)
        k.wire([(-.050, .400 * c, .400 * s), (.020, .420 * c, .420 * s), (.034, .390 * c, .390 * s)], .012, "brass", 8)  # The clamps, open
        k.box(-.075, -.030, .44 * c - .03, .44 * c + .03, .44 * s - .03, .44 * s + .03, "steel", .004)
    # The cables along the outside
    raceway(k, -.16, far)
    return k.finish("StageFront")


def raceway(k, start, end):
    for turn in (-2.0, .75):
        c, s = math.cos(turn), math.sin(turn)
        rings = []
        for i in range(9):
            x = start + (end - start) * i / 8
            r = cone_radius(x)
            across = lambda w, h: (x, (r + h) * c - w * s, (r + h) * s + w * c)
            rings.append([across(-.075, -.01), across(-.060, .050), across(.060, .050), across(.075, -.01)])
        k.rings(rings, "skinDark")


def stage_body():
    rows = [(x, cone_radius(x)) for x in (-2.4, -3.0, -5.2, -6.9, -7.36)] + [(-7.38, 1.475), (-8.28, 1.475), (-8.30, 1.455), (-9.2, 1.406)]
    k = hull(rows, "StageBody", [(-2.4, "ice"), (-6.9, "skin")], [(-6.95, cone_radius(-6.95), .08, "skinDark"), (-7.42, 1.475, .06, "skinDark"), (-8.25, 1.475, .06, "skinDark")])
    for j in range(44):
        a = TAU * j / 44
        k.wire([(x, 1.476 * math.cos(a), 1.476 * math.sin(a)) for x in (-7.46, -8.21)], .012, "skinDark", 5)
    raceway(k, -2.4, -7.35)
    return k.finish("StageBody")


def stage_tail():
    rows = [(-9.2, 1.406), (-16.2, 1.03), (-26.0, 1.03), (-26.65, 1.03)]
    k = hull(rows, "StageTail", [(-9.2, "skin"), (-26.0, "engine")], [(x, r, .08, "skinDark") for x, r in ((-12.0, 1.255), (-16.2, 1.03), (-19.0, 1.03), (-22.0, 1.03), (-24.9, 1.03))], 32, 0)
    k.lathe([(-26.64, .001), (-26.65, 1.03)], "engine", (0, 0, 0), "X", 32)
    for y, z, r, long in [(sy * .46, sz * .46, .36, 1.05) for sy in (-1, 1) for sz in (-1, 1)] + [(.93 * math.cos(a), .93 * math.sin(a), .13, .7) for a in (.785, 2.356, 3.927, 5.498)]:
        k.lathe([(-26.6, r * .36), (-26.6 - long * .14, r * .40), (-26.6 - long * .38, r * .66), (-26.6 - long * .7, r * .90), (-26.6 - long, r), (-26.6 - long * .99, r * .94), (-26.6 - long * .4, r * .60), (-26.6 - long * .2, r * .1)], "engine", (0, y, z), "X", 18)
    return k.finish("StageTail")


def stage_nose():
    """Zero is the middle of the ring. Unity turns it around its own middle."""
    k = Shape()
    rows = [(.004, .560), (.10, .553), (.40, .492), (.78, .390), (1.12, .268), (1.37, .148), (1.50, .058), (1.545, .002)]
    k.rings([[(x, r * math.cos(TAU * j / 56), r * math.sin(TAU * j / 56)) for j in range(56)] for x, r in rows], "skin", False)
    k.rings([[(x, max(r - .012, .001) * math.cos(TAU * j / 56), max(r - .012, .001) * math.sin(TAU * j / 56)) for j in range(56)][::-1] for x, r in rows], "foil", False)
    k.lathe([(.004, .548), (.000, .560), (.012, .574), (.060, .574), (.066, .560)], "skinDark", (0, 0, 0), "X", 56)
    for j in range(20):
        a = TAU * j / 20
        rivet(k, .036, .574, a, .010)
        if j % 5 == 0:  # The springs that pushed it off
            k.wire([(-.050 + .06 * t / 24, .505 * math.cos(a) + .022 * math.cos(TAU * t / 8), .505 * math.sin(a) + .022 * math.sin(TAU * t / 8)) for t in range(25)], .0045, "steel", 6)
    for x, r in ((.42, .489), (.80, .385), (1.14, .262)):
        k.lathe([(x - .010, r), (x - .009, r + .0035), (x + .009, r + .0035), (x + .010, r - .004)], "skinDark", (0, 0, 0), "X", 56)
    return k.finish("StageNose")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(8)
if WHAT == "box":
    things, name = [box(), key(), lens(), flap(), button(), cable()], "LaunchBox"
    larger = [(things[1:5], 1.35), (things[5:], .7)]
else:
    things, name = [stage_front(), stage_nose(), stage_body(), stage_tail()], "Stage"
    larger = [(things[2:3], .55), (things[3:], .22)]
if SIZE:
    kit.unwrap(things, larger)
    kit.bake(things, name, OUT, SIZE, SAMPLES)
kit.one_material(things, name)
if "save" in ARGS:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + ".blend"))
# On its way to Unity every model turns its back to the player. These things have a front, so they turn first
for thing in things:
    thing.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
kit.export(things, name, OUT)
