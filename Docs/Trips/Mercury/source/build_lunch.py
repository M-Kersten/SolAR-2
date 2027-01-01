"""Builds the loose things in the places in the distance on Mercury: the lunch box of the robot with an apple, and what lies at the pale slab: pieces of
black rock to draw with, and a cloth. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_lunch.py -- OUT [size] [samples] [look]
It writes OUT/Lunch.fbx with Lunch_{Color,Surface,Normal}.png, and OUT/Apple.fbx with Apple_{Color,Surface,Normal}.png and the same for an apple
without water, AppleDried. The first shape key of the apple is the wrinkled one.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The front is -Y. "look" makes a picture to check it."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import noise as rough, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape, rgb  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 1024, int(ARGS[2]) if len(ARGS) > 2 else 32

# The lunch box: from the middle to its sides
WIDE, DEEP, HIGH = .112, .074, .066
LID = .021
CORNER = .026
APPLE = .0355


# --- What they are made of -------------------------------------------------------------------------------------------------
def cotton(n):
    """An old tea towel: cream, with thin coral lines that cross each other."""
    def line(axis, width, share):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.place)
        return n.step(n.math("PINGPONG", n.math("DIVIDE", split.outputs[axis], width), 1.), share, share + .06)
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(9, 5), .3, .8), .5), rgb("e9d8b4"), rgb("f7ecd3"))
    lines = n.math("MAXIMUM", line("X", .021, .80), line("Y", .021, .80))
    colour = n.mix(n.math("MULTIPLY", lines, .72), colour, rgb("cf5a38"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(26, 6), .56, .80), .30), colour, rgb("9a7b55"))
    colour = n.mix(n.step(n.open(.012), .2, .9), rgb("6a4c33"), colour)
    threads = n.math("ADD", n.noise(1., 1, (1500, 120., 120.)), n.noise(1., 1, (120., 1500, 1500)))
    colour = n.mix(n.math("MULTIPLY", n.step(threads, .8, 1.2), .16), colour, rgb("7f6545"))
    return colour, .93, 0., threads, .0005


def smudged(n):
    """The same towel, after somebody wiped black stone with it."""
    colour, dull, shine, height, depth = cotton(n)
    black = n.step(n.math("ADD", n.noise(17, 6, rough=.62), n.math("MULTIPLY", n.noise(60, 4), .25)), .62, .84)
    return n.mix(n.math("MULTIPLY", black, .74), colour, rgb("2b2a2b")), dull, shine, height, depth


def graphite(n):
    """Black, in thin layers, and shiny where a layer came off: like the lead of a pencil."""
    layers = n.noise(1., 5, (26., 26., 210.), .6)
    crumbs = n.noise(170, 5, rough=.66)
    colour = n.mix(n.step(layers, .36, .64), rgb("1b1b1d"), rgb("3a3a3e"))
    colour = n.mix(n.math("MULTIPLY", n.step(crumbs, .60, .76), .4), colour, rgb("56565b"))
    colour = n.mix(n.math("MULTIPLY", n.edge(.0022), .55), colour, rgb("77777d"))
    dust = n.math("MULTIPLY", n.step(n.noise(34, 5), .58, .80), .35)
    colour = n.mix(dust, colour, rgb("6d645b"))
    height = n.math("ADD", n.math("MULTIPLY", layers, .8), n.math("MULTIPLY", crumbs, .35))
    return colour, n.math("ADD", n.number(layers, .30, .56), n.math("MULTIPLY", dust, .8)), n.math("MULTIPLY", n.math("SUBTRACT", 1., dust), .45), height, .0011


def tin(n):
    """Aluminium that went along on many trips: dull, with fine scratches in all directions."""
    colour, dull, shine, height, depth = kit.metal(n, "b9b7b0", "6b675f", .34)
    long_ = n.step(n.noise(1., 2, (14., 520., 640.), twist=1.1), .66, .74)
    short = n.step(n.noise(1., 2, (610., 90., 560.), twist=1.6), .69, .76)
    scratches = n.math("MAXIMUM", long_, n.math("MULTIPLY", short, .7))
    clouds = n.step(n.noise(16, 6, rough=.62), .38, .74)
    colour = n.mix(n.math("MULTIPLY", clouds, .38), colour, rgb("8a877f"))
    colour = n.mix(n.math("MULTIPLY", scratches, .16), colour, rgb("d8d6cf"))
    return colour, n.math("ADD", n.math("MULTIPLY", clouds, .12), n.math("ADD", dull, .04)), shine, n.math("SUBTRACT", height, n.math("MULTIPLY", scratches, .25)), .0002


kit.KINDS.update({"cotton": cotton, "smudged": smudged, "graphite": graphite, "tin": tin, "lidPaint": lambda n: kit.enamel(n, "1f6469", .66)})


# --- Forms --------------------------------------------------------------------------------------------------------------
def flat_ring(inside, z, steps=7):
    """The outline of the box, lying down, counter-clockwise."""
    round_ = min(max(.004, CORNER - inside), (DEEP - inside) * .98)  # Or the outline would cross itself in the middle
    return [(x, y, z) for x, y in kit.rounded((WIDE - inside) * 2, (DEEP - inside) * 2, round_, 0, 0, steps)]


def dent(thing, spots):
    """Knocks: x, y and z of the middle, how wide, and how deep it goes towards the middle of the box."""
    for corner in thing.data.vertices:
        for x, y, z, wide, deep in spots:
            far = (corner.co - Vector((x, y, z))).length / wide
            if far < 1:
                way = Vector((-corner.co.x, -corner.co.y, 0 if abs(z) < .06 else -math.copysign(.05, z)))
                corner.co += way.normalized() * deep * (1 - far * far) ** 2


def body():
    k = Shape()
    wall = .0011
    outside = [(.010, 0), (.0035, .0010), (0, .0055), (0, .020), (-.0006, .040), (0, HIGH - .0045), (-.0022, HIGH - .0035), (-.0026, HIGH - .0012), (-.0010, HIGH), (wall, HIGH - .0012)]
    inner = [(wall, .030), (wall + .0010, .0070), (.0050, .0024), (.014, .0016)]
    k.rings([flat_ring(inside, z) for inside, z in outside + inner], "tin")
    # A hinge at the back: two short tubes on the box, with one of the lid between them
    for x0, x1 in ((-.036, -.013), (.013, .036)):
        k.lathe([(x0, .0006), (x0, .0036), (x1, .0036), (x1, .0006)], "tin", (0, DEEP + .0046, HIGH - .0008), "X", 14)
        k.box(x0, x1, DEEP + .0002, DEEP + .0046, HIGH - .0130, HIGH - .0016, "tin", .0006)
    k.lathe([(-.0385, .0004), (-.0383, .0023), (-.0366, .0028), (.0366, .0028), (.0383, .0023), (.0385, .0004)], "brass", (0, DEEP + .0046, HIGH - .0008), "X", 12)
    # In front, where the clasp hooks on
    k.box(-.0130, .0130, -DEEP - .0036, -DEEP - .0002, HIGH - .0260, HIGH - .0190, "brass", .0008)
    for x in (-.0090, .0090):
        k.screw(x, HIGH - .0225, -DEEP - .0036, .0017)
    # Handles of wire on both sides
    for side in (-1, 1):
        x = side * (WIDE + .0024)
        k.wire([(x, y, z) for y, z in kit.soften([(-.026, .046), (-.022, .022), (.022, .022), (.026, .046)], .008, 4)], .0018, "brass", 6)
        for y in (-.026, .026):
            k.box(min(x - side * .0030, x + side * .0014), max(x - side * .0030, x + side * .0014), y - .0055, y + .0055, .0425, .0500, "brass", .0006)
    made = k.finish("LunchBox")
    dent(made, ((-WIDE, -.03, .030, .034, .0040), (.05, -DEEP, .022, .030, .0032), (WIDE, .04, .044, .022, .0026)))
    return made


def towel():
    """Lies in the box around the apple, and hangs over the edge a bit. In a bed of folds, so the apple lies still."""
    k = Shape()
    rings = []
    count = 64
    for inside, z, wave in ((.0005, .0050, 0.), (.0022, .034, .10), (.0030, .0480, .4), (.0065, .0535, 1.), (.0145, .0500, 1.), (.0260, .0350, .9), (.0400, .0200, .6), (.0540, .0130, .35), (.0660, .0112, .1)):
        ring = []
        outline = kit.rounded((WIDE - inside) * 2, (DEEP - min(inside, .062)) * 2, max(.004, CORNER - inside * .4), 0, 0, 15)
        for i in range(count):
            x, y = outline[i % len(outline)]
            a = math.atan2(y, x)
            fold = math.sin(a * 9 + 1.3 * math.sin(a * 3 + 1)) + .6 * math.sin(a * 17 + 2)
            ring.append((x * (1 - .045 * wave * fold), y * (1 - .06 * wave * fold), z + .0052 * wave * fold))
        rings.append(ring)
    k.rings(rings, "cotton")
    return k.finish("LunchTowel")


def lid():
    """Its origin is the hinge, so it opens by turning."""
    k = Shape()
    x_, y_, z_ = 0, -(DEEP + .0046), .0008
    top = LID
    outer = [(-.0008, -.0026), (-.0024, -.0020), (-.0026, 0), (-.0020, .0030), (-.0014, top - .0075), (0, top - .0030), (.0030, top - .0006), (.0070, top), (.0130, top), (.0160, top + .0012), (.0200, top + .0014),
             (.0225, top + .0008), (.0600, top + .0016), (.0739, top + .0018)]
    k.rings([[(x + x_, y + y_, z + z_) for x, y, z in flat_ring(inside, z)] for inside, z in outer], "lidPaint", False)
    under = [(-.0008, -.0026), (.0006, -.0010), (.0010, top - .0070), (.0060, top - .0024), (.0400, top - .0008), (.0739, top - .0004)]
    k.rings([[(x + x_, y + y_, z + z_) for x, y, z in flat_ring(inside, z)][::-1] for inside, z in under], "tin", False)
    # The Sun, pressed into the lid
    for i in range(12):
        a = math.tau * i / 12
        far = .034 if i % 2 == 0 else .026
        k.wire([(x_ + r * math.cos(a), y_ + r * math.sin(a), z_ + top + .0018) for r in (.0170, .0200, far)], .0011, "lidPaint", 6)
    k.lathe([(top + .0004, .0005), (top + .0016, .0135), (top + .0030, .0128), (top + .0040, .0090), (top + .0044, .0004)][0:], "lidPaint", (x_, y_, z_), "Z", 28)
    k.lathe([(-.0122, .0006), (-.0122, .0036), (.0122, .0036), (.0122, .0006)], "tin", (0, 0, 0), "X", 14)
    k.box(-.0122, .0122, -.0048, -.0008, -.0010, .0090, "tin", .0006)
    # The clasp: a bent strip of brass, with a coral bead to lift it
    front = y_ - DEEP
    k.box(-.0070, .0070, front - .0034, front - .0014, -.0230, .0100, "brass", .0007)
    k.lathe([(-.0105, .0008), (-.0102, .0026), (-.0060, .0034), (.0060, .0034), (.0102, .0026), (.0105, .0008)], "keyCoral", (0, front - .0052, -.0235), "X", 14)
    for z in (.0010, .0070):
        k.screw(0, z + .0008, front - .0034, .0014)
    made = k.finish("LunchLid")
    for corner in made.data.vertices:  # Somebody sat on it
        if corner.co.z > .015:
            far = math.hypot(corner.co.x + .055, corner.co.y + .045) / .05
            corner.co.z -= .0040 * max(0, 1 - far * far) ** 2
    return made


def dried_place(p):
    """Where the skin of an apple goes when the water is gone: it is too large now, so it folds, from the top to the bottom and across."""
    way = p.normalized()
    around = math.atan2(p.y, p.x)
    high = p.z / APPLE
    q = Vector((way.x * 2.1, way.y * 2.1, way.z * .85))
    ridge = 0.
    size, part = 1., 1.
    for i in range(4):
        ridge += part * (1 - 2.4 * abs(rough.noise(q * size * 1.55 + Vector((i * 7.1, 3.3, 1.7)))))
        size, part = size * 1.9, part * .58
    long_ = math.sin(around * 13 + 3.2 * rough.noise(q * 1.1) + 1.6 * high) * (1 - high * high * .6)
    fold = .60 * ridge + .42 * long_
    sag = .055 * rough.noise(way * 1.5 + Vector((5, 1, 9)))
    return p * (1 + .082 * (fold - .80) + sag - .01)


def apple():
    """Its origin is its middle. An apple is widest above its middle, and it has five bumps at the bottom."""
    k = Shape()
    rows, sides = 64, 96
    rings = []
    for i in range(rows + 1):
        t = math.pi * (i + .02) / (rows + .04)
        flat, deep = math.sin(t), -math.cos(t)
        ring = []
        for j in range(sides):
            a = math.tau * j / sides
            wide = APPLE * (1.02 * flat ** .92) * (1 + .055 * deep) * (1 + .012 * math.sin(a * 5 + .6) * (1 - deep) * .5 + .010 * math.sin(a * 2 + 1.1))
            high = APPLE * .97 * deep * (1 + .02 * math.sin(a + 2))
            high -= APPLE * .36 * math.exp(-(wide / (APPLE * .30)) ** 2) * (1 if deep > 0 else -.62)
            if deep < 0:
                high += APPLE * .045 * math.cos(a * 5 + .6) * math.exp(-((wide / APPLE - .34) / .16) ** 2)
            ring.append((wide * math.cos(a), wide * math.sin(a), high))
        rings.append(ring)
    k.rings(rings, "apple")
    made = k.finish("Apple")
    made.shape_key_add(name="Fresh", from_mix=False)
    dry = made.shape_key_add(name="Dried", from_mix=False)
    for i, corner in enumerate(made.data.vertices):
        dry.data[i].co = dried_place(corner.co)
    return made


def stalk():
    """The stalk and one leaf. A part of the apple that hardly changes."""
    k = Shape()
    top = APPLE * .97 - APPLE * .34
    way = [(0, 0, top - .002), (.0006, .0002, top + .006), (.0020, .0006, top + .013), (.0046, .0012, top + .0205)]
    k.wire(way, .00115, "stalk", 8)
    k.lathe([(-.0010, .0004), (-.0008, .0019), (.0004, .0021), (.0010, .0012), (.0012, .0003)], "stalk", (.0047, .0012, top + .0212), "Z", 10)
    leaf = k.mesh
    rows = []
    for i in range(9):
        t = i / 8
        wide = .0072 * math.sin(math.pi * t ** .8) * (1 - .25 * t) + .0002
        x, z = .0030 + .027 * t, top + .0150 + .0085 * math.sin(t * 2.1)
        rows.append([(x, -.0012 + side * wide - .0030 * t, z + abs(side) * wide * .42 - .0012 * t) for side in (-1, -.5, 0, .5, 1)])
    for lift in (.00025, -.00025):
        grid = [[leaf.verts.new((x, y, z + lift)) for x, y, z in row] for row in rows]
        faces = [leaf.faces.new((a[i], a[i + 1], b[i + 1], b[i]) if lift < 0 else (a[i], b[i], b[i + 1], a[i + 1])) for a, b in zip(grid, grid[1:]) for i in range(4)]
        k.dress(faces, "leaf")
    return k.finish("AppleStalk")


def skin_of_apple(n, dried):
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place)
    high = n.math("DIVIDE", split.outputs["Z"], APPLE)
    streaks = n.noise(1., 5, (190., 190., 13.), .62)
    clouds = n.noise(38, 5)
    blush = n.step(n.math("ADD", n.math("ADD", n.math("MULTIPLY", clouds, .8), n.math("MULTIPLY", streaks, .55)), n.math("MULTIPLY", split.outputs["X"], 9.)), .34, .86)
    colour = n.mix(blush, rgb("d9b545"), rgb("a81e1a"))
    colour = n.mix(n.math("MULTIPLY", n.step(streaks, .55, .72), .45), colour, rgb("7d1216"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(420, 2), .69, .73), .75), colour, rgb("ecd9a0"))  # Pale dots
    hollow = n.math("MULTIPLY", n.step(high, .30, .56), n.step(n.math("ADD", n.math("MULTIPLY", split.outputs["X"], split.outputs["X"]), n.math("MULTIPLY", split.outputs["Y"], split.outputs["Y"])), .00016, .00003))
    colour = n.mix(n.math("MULTIPLY", hollow, .85), colour, rgb("8f8a35"))
    if not dried:
        return colour, n.number(n.noise(60, 4), .20, .32), 0., n.math("MULTIPLY", n.noise(160, 3), .4), .00012
    # The folds are dark, and their tops are worn and light
    fine = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(1., 5, (210., 210., 70.), .60, .5), .5))
    crease = n.step(fine, .0, .075)
    colour = n.mix(.42, colour, rgb("64281a"))
    colour = n.mix(n.number(crease, .50, 1.), rgb("3a140d"), colour)
    colour = n.mix(n.step(n.open(.008), .30, .92), rgb("240c08"), colour)
    colour = n.mix(n.math("MULTIPLY", n.step(clouds, .55, .78), .35), colour, rgb("7a5a2c"))
    return colour, n.number(crease, .72, .50), 0., n.math("MULTIPLY", fine, 5.), .0008


kit.KINDS["apple"] = lambda n: skin_of_apple(n, False)
kit.KINDS["appleDried"] = lambda n: skin_of_apple(n, True)
kit.KINDS["stalk"] = lambda n: kit.wood(n, "Z", "7a5a34", "3a2614", rough=(.6, .8))
kit.KINDS["leaf"] = lambda n: (n.mix(n.noise(120, 4), rgb("4f7a2e"), rgb("7d9a3f")), .55, 0., n.noise(260, 3), .0004)


def stone(name, seed, wide, deep, high):
    """A piece of graphite: flat sides that broke off, in layers."""
    chance = random.Random(seed)
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=5, radius=1)
    sides = []
    for axis, half in enumerate((wide / 2, deep / 2, high / 2)):
        for sign in (-1, 1):
            way = Vector([sign if axis == k else 0 for k in range(3)]) + Vector([chance.gauss(0, .20) for _ in range(3)])
            sides.append((way.normalized(), half * chance.uniform(.84, 1.06)))
    for _ in range(9):
        way = Vector([chance.gauss(0, 1) for _ in range(3)]).normalized()
        sides.append((way, Vector((way.x * wide / 2, way.y * deep / 2, way.z * high / 2)).length * chance.uniform(.84, 1.08)))
    for corner in shape.verts:
        way = corner.co.normalized()
        away = sum(max(way.dot(side) / reach, 1e-4) ** 34 for side, reach in sides) ** (-1 / 34)
        p = way * away
        steps = p.z / (high * .13) + 1.1 * rough.noise(p * 26 + Vector((seed, 0, 0)))  # Layers that stick out one after the other
        part = steps - math.floor(steps)
        corner.co = p * (1 + .040 * (part ** 6 - .5) + .030 * rough.noise(p * 60 + Vector((0, seed, 0))))
    bmesh.ops.triangulate(shape, faces=shape.faces)
    data = bpy.data.meshes.new(name)
    shape.to_mesh(data)
    shape.free()
    for face in data.polygons:
        face.use_smooth = True
    data.materials.append(kit.material("graphite"))
    made = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(made)
    cut = made.modifiers.new("Less", "DECIMATE")
    cut.ratio = min(1, 1500 / len(data.polygons))
    kit.choose([made])
    bpy.ops.object.modifier_apply(modifier="Less")
    made.data.update()
    return made


def pen():
    """The piece that writes. Its tip is its origin and points to +Y, away from the hand."""
    made = stone("BlackStone", 5, .034, .078, .028)
    for corner in made.data.vertices:
        t = max(0., min(1., (corner.co.y + .004) / .040))  # It gets thinner towards its tip
        corner.co.x *= 1 - .80 * t ** 1.5
        corner.co.z *= 1 - .80 * t ** 1.5
    far = max(corner.co.y for corner in made.data.vertices)
    tips = [corner.co for corner in made.data.vertices if corner.co.y > far - .0015]
    tip = sum(tips, Vector()) / len(tips)
    for corner in made.data.vertices:
        corner.co -= Vector((tip.x, far, tip.z))
    return made


def heap():
    """Three pieces that stay where they are. The origin is the ground in the middle."""
    parts = [(("HeapA", 11, .070, .052, .040), (-.030, .012, .019), (.1, -.06, .5)), (("HeapB", 12, .056, .044, .034), (.036, .024, .016), (-.08, .05, -.4)), (("HeapC", 13, .044, .034, .026), (.004, -.036, .0125), (.05, .1, 1.3))]
    made = []
    for spec, place, turn in parts:
        one = stone(*spec)
        one.location, one.rotation_euler = place, turn
        made.append(one)
    kit.choose(made)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.join()
    whole = bpy.context.view_layer.objects.active
    whole.name = whole.data.name = "BlackHeap"
    return whole


def cloth():
    """A towel, folded twice. Its origin is the middle of its underside, and that is what wipes: it looks to -Z."""
    k = Shape()
    layers = 4
    thick = .0052
    for i in range(layers):
        rings = []
        turn = .012 * math.sin(i * 2.3 + 1)
        for inside, z in ((.0030, 0), (.0004, .0010), (0, .0026), (.0004, .0042), (.0030, thick)):
            ring = []
            for x, y in kit.rounded((.078 - inside) * 2, (.056 - inside) * 2, .009, 0, 0, 12):
                far = math.hypot(x / .078, y / .056)
                bend = .0030 * rough.noise(Vector((x * 22, y * 22, i * .35))) + .0016 * rough.noise(Vector((x * 60, y * 60, i * 1.7)))
                droop = -.0022 * max(0, far - .75) * i
                px, py = x * math.cos(turn) - y * math.sin(turn) + .0024 * math.sin(i * 1.9), x * math.sin(turn) + y * math.cos(turn) + .0016 * math.cos(i * 2.7)
                ring.append((px, py, z + i * thick * .94 + max(0, bend) * (1 if i else 0) + droop))
            rings.append(ring)
        # The upper and lower side need points in the middle too, or they can't be uneven
        for part in (.72, .42, .14):
            rings.append([(x * part, y * part, z + .0028 * rough.noise(Vector((x * part * 26, y * part * 26, i * .35 + 4)))) for x, y, z in rings[4]])
        k.rings(rings, "smudged")
    return k.finish("WipeCloth")


# --- Make them all ---------------------------------------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(21)
box, cover, bed, pencil, rest, wipe = body(), lid(), towel(), pen(), heap(), cloth()
things = [box, cover, bed, pencil, rest, wipe]
kit.unwrap(things, [([pencil], 1.5), ([wipe], .8), ([bed], .8)])
if "shapes" not in ARGS:
    kit.bake(things, "Lunch", OUT, SIZE, SAMPLES)
kit.one_material(things, "Lunch")

fruit, stem = apple(), stalk()
kit.unwrap([fruit, stem], [([stem], 1.5)])
if "shapes" not in ARGS:
    half = SIZE // 2
    kit.bake([fruit, stem], "Apple", OUT, half, SAMPLES)
    fruit.active_shape_key_index = 1
    fruit.data.shape_keys.key_blocks["Dried"].value = 1
    fresh = fruit.data.materials[0]
    fruit.data.materials[0] = kit.material("appleDried")
    for kind in ("apple",):  # Or the fresh one would be baked again
        kit.OUTPUTS.pop(kind, None)
    bpy.context.view_layer.update()
    kit.bake([fruit, stem], "AppleDried", OUT, half, SAMPLES)
    fruit.data.shape_keys.key_blocks["Dried"].value = 0
kit.one_material([fruit, stem], "Apple")
kit.export(things, "Lunch", OUT)
kit.export([fruit, stem], "Apple", OUT)

if "look" in ARGS:
    scene = bpy.context.scene

    def dress(some, name):
        made = bpy.data.materials.new("Look" + name)
        made.use_nodes = True
        tree = made.node_tree
        skin = tree.nodes["Principled BSDF"]
        for part, colour in (("Color", True), ("Surface", False), ("Normal", False)):
            node = tree.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(os.path.join(OUT, f"{name}_{part}.png"))
            if not colour:
                node.image.colorspace_settings.name = "Non-Color"
            if part == "Color":
                tree.links.new(node.outputs[0], skin.inputs["Base Color"])
            elif part == "Surface":
                split = tree.nodes.new("ShaderNodeSeparateColor")
                tree.links.new(node.outputs[0], split.inputs[0])
                tree.links.new(split.outputs[1], skin.inputs["Roughness"])
                tree.links.new(split.outputs[2], skin.inputs["Metallic"])
            else:
                bump = tree.nodes.new("ShaderNodeNormalMap")
                tree.links.new(node.outputs[0], bump.inputs["Color"])
                tree.links.new(bump.outputs[0], skin.inputs["Normal"])
        for one in some:
            one.data.materials.clear()
            one.data.materials.append(made)
    dress(things, "Lunch")
    dress([fruit, stem], "Apple")
    old = fruit.copy()
    old.data = fruit.data.copy()
    scene.collection.objects.link(old)
    old.data.shape_keys.key_blocks["Dried"].value = 1
    dress([old], "AppleDried")
    old_stem = stem.copy()
    scene.collection.objects.link(old_stem)
    cover.location = (0, DEEP + .0046, HIGH - .0008)
    cover.rotation_euler = (-math.radians(112), 0, 0)
    fruit.location = stem.location = (-.030, 0, .046)
    old.location = old_stem.location = (.02, -.17, APPLE * .85)
    old.scale = old_stem.scale = (.8,) * 3
    pencil.location, rest.location, wipe.location = (.17, -.10, .016), (.24, .0, 0), (.42, -.02, 0)
    bpy.ops.mesh.primitive_plane_add(size=3)
    floor = bpy.data.materials.new("Floor")
    floor.use_nodes = True
    floor.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.13, .12, .11, 1)
    bpy.context.object.data.materials.append(floor)
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 4, .03
    sun.rotation_euler = (math.radians(55), 0, math.radians(-50))
    scene.collection.objects.link(sun)
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.25, .24, .23, 1)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.device, scene.cycles.samples = "GPU", 48
    scene.render.resolution_x, scene.render.resolution_y = 1100, 700
    for name, place, target, lens in (("a", (.02, -.62, .42), (.04, -.01, .04), 52), ("b", (.30, -.52, .30), (.27, -.03, .01), 50)):
        cam.location = place
        cam.rotation_euler = (Vector(target) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        scene.render.filepath = os.path.join(OUT, f"look_{name}.png")
        bpy.ops.render.render(write_still=True)
print("READY")
