"""Builds the things at the places in the distance on Venus: a snowman of metal, toy balloons with a bottle of air,
the balloon of the travel agency, and the balloon that flew here in 1985.
Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- [size] [samples] [folder for .glb]
It writes ../models/Sights.fbx with Sights_{Color,Surface,Normal}.png, and ../models/Balloon.fbx with Balloon_{Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The front is -Y. The .glb files are for build_places.py, that paints
them in the distance."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape, rgb, rounded  # noqa: E402

OUT = os.environ.get("SOLAR_OUT", os.path.join(HERE, "..", "models"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 2048
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
GLB = ARGS[2] if len(ARGS) > 2 else None
TAU = 2 * math.pi


# --- Materials ---------------------------------------------------------------------------------------------------------
def cloth(n, code, light, stain="4a3524", weave=1300., size=1.):
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(7 / size, 5), .3, .8), .45), rgb(code), rgb(light))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(16 / size, 6), .56, .82), .42), colour, rgb(stain))
    colour = n.mix(n.math("MULTIPLY", n.edge(.006 * size), .55), colour, rgb(light))
    colour = n.mix(n.step(n.open(.02 * size), .2, .85), rgb("1b1510"), colour)
    threads = n.math("ADD", n.noise(1., 1, (weave, 90., 90.)), n.noise(1., 1, (90., weave, weave)))
    colour = n.mix(n.math("MULTIPLY", n.step(threads, .8, 1.2), .2), colour, rgb(stain))
    return colour, .92, 0., threads, .0006


def frost(n):
    """Metal that came down from the air like frost: small sharp crystals, bright on top of the lumps."""
    lumps, crystals, fine = n.noise(9, 6, rough=.62), n.noise(70, 5, rough=.72), n.noise(260, 3)
    colour = n.mix(n.step(lumps, .32, .68), rgb("8f8a85"), rgb("d9d3ca"))
    colour = n.mix(n.math("MULTIPLY", n.step(crystals, .52, .70), .75), colour, rgb("fbf7ef"))
    colour = n.mix(n.step(n.open(.05), .2, .9), rgb("4d4742"), colour)
    height = n.math("ADD", n.math("MULTIPLY", crystals, 1.2), n.math("MULTIPLY", fine, .5))
    return colour, n.number(crystals, .30, .62), n.math("SUBTRACT", .72, n.math("MULTIPLY", crystals, .35)), height, .010


def rubber(n):
    """White, because the game gives every toy balloon its own colour."""
    return n.mix(n.math("MULTIPLY", n.noise(5, 3), .10), rgb("ffffff"), rgb("e9e4dc")), .24, 0., n.noise(8, 2), .0002


def crust(n):
    """Cold lava around a crack in the ground."""
    grit, wide = n.noise(60, 8, rough=.7), n.noise(7, 6, rough=.62)
    colour = n.mix(n.step(wide, .35, .7), rgb("2a211c"), rgb("5f4f43"))
    colour = n.mix(n.math("MULTIPLY", n.step(grit, .55, .72), .5), colour, rgb("14100d"))
    return colour, n.number(grit, .75, .95), 0., n.math("ADD", grit, wide), .018


kit.KINDS.update({
    "frost": frost, "rubber": rubber, "crust": crust,
    "tin": lambda n: kit.metal(n, "9aa3a6", "4b4a48", .30),
    "steel": lambda n: kit.metal(n, "6d7980", "33302d", .36),
    "gasCoral": lambda n: cloth(n, "d9603c", "ee9b76", "7a3a26", 240., 9.),
    "gasSand": lambda n: cloth(n, "ecd3a0", "f9ecd0", "a07c50", 240., 9.),
    "gasTeal": lambda n: cloth(n, "17636a", "5c9f9a", "0e3a3f", 240., 9.),
    "silk": lambda n: cloth(n, "e9e2d2", "fbf8f0", "a99878", 300., 4.),
    "sack": lambda n: cloth(n, "a98556", "cfae7c", "5f4526", 500.),
    "netting": lambda n: kit.twine(n),
})


# --- Small things ------------------------------------------------------------------------------------------------------
def lump_size(p, radius, seed):
    """How far the surface of a ball of frost is from its middle, in the direction p."""
    return radius * (1 + .055 * noise.fractal(p * 1.7 + Vector((seed, 0, 0)), .9, 2.1, 4) + .020 * noise.fractal(p * 6 + Vector((0, seed, 0)), .7, 2.1, 3))


def front_of(centre, radius, flat, seed):
    """For everything that is stuck on a ball: where its front is at a certain x and z."""
    def front(x, z):
        inside, outside = 0., 1.3 * radius
        for _ in range(24):
            middle = (inside + outside) / 2
            p = Vector((x - centre[0], -middle, (z - centre[2]) / flat))
            inside, outside = (middle, outside) if p.length < lump_size(p.normalized(), radius, seed) else (inside, middle)
        return centre[1] - inside
    return front


def lump(k, centre, radius, flat, seed, sides=40, rows=24):
    """A ball of frost, rolled by hand."""
    rings = []
    for i in range(rows + 1):
        b = math.pi * (i + .02) / (rows + .04)
        ring = []
        for j in range(sides):
            a = TAU * j / sides
            p = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), -math.cos(b)))
            size = lump_size(p, radius, seed)
            ring.append((centre[0] + p.x * size, centre[1] + p.y * size, centre[2] + p.z * size * flat))
        rings.append(ring)
    k.rings(rings, "frost")


def snow_base():
    k = Shape()
    lump(k, (0, 0, .285), .36, .86, 3, 60, 36)
    return k.finish("SnowBase")


def snow_belly():
    """Origin: its underside, a little sunk in the ball below it. With two old antennas for arms."""
    k = Shape()
    lump(k, (0, 0, .205), .262, .90, 8, 52, 30)
    front = front_of((0, 0, .205), .262, .90, 8)
    for i, z in enumerate((.115, .205, .295)):  # Buttons: washers
        y = min(front(x, z + up) for x, up in ((0, 0), (-.026, 0), (.026, 0), (0, .026), (0, -.026))) + .002
        k.lathe([(y + .028, .030), (y - .006, .030), (y - .008, .027), (y - .008, .012), (y - .002, .011)], "brass" if i == 1 else "steel", (0, 0, z), "Y", 6 if i == 1 else 22)
    for side in (-1, 1):
        start, elbow, end = Vector((side * .21, -.02, .27)), Vector((side * .42, -.05, .36)), Vector((side * .60, -.10, .52 if side > 0 else .30))
        k.wire([tuple(start), tuple(start.lerp(elbow, .5)), tuple(elbow), tuple(elbow.lerp(end, .5)), tuple(end)], .0095, "steel", 8)
        k.ball(tuple(elbow), .017, "brass", "X", 12)
        along = (end - elbow).normalized()
        for spread in (-.55, 0, .55):  # Fingers
            tip = end + (along * math.cos(spread) + Vector((0, 0, 1)).cross(along).cross(along).normalized() * math.sin(spread)) * .105
            k.wire([tuple(end), tuple(end.lerp(tip, .5)), tuple(tip)], .0050, "steel", 6)
            k.ball(tuple(tip), .010, "brass", "X", 10)
    return k.finish("SnowBelly")


def snow_head():
    """Origin: its underside. The face is made of what falls off a spacecraft, and the hat is a bucket."""
    k = Shape()
    lump(k, (0, 0, .150), .182, .95, 14, 44, 26)
    face = front_of((0, 0, .150), .182, .95, 14)
    for x in (-.066, .066):  # Two nuts to see with
        y = face(x, .185) + .006
        k.lathe([(y + .030, .033), (y - .014, .033), (y - .018, .029), (y - .018, .017), (y - .004, .016)], "brass", (x, 0, .185), "Y", 6)
        k.lathe([(y - .003, .0165), (y - .0045, .001)], "hole", (x, 0, .185), "Y", 18)
    y = face(0, .135)  # A long bolt for a nose
    k.lathe([(y + .03, .016), (y - .006, .016), (y - .010, .020), (y - .012, .016), (y - .10, .0125), (y - .126, .0095), (y - .130, .003)], "keyCoral", (0, 0, .135), "Y", 16)
    for i in range(7):  # A smile of rivets
        x = -.075 + .15 * i / 6
        z = .070 + .030 * (abs(i - 3) / 3) ** 1.8
        k.ball((x, face(x, z) - .001, z), .0095, "steel", "Y", 10, .7)
    lean = math.radians(-9)
    place = lambda r, z, a: (r * math.cos(a) * math.cos(lean) + z * math.sin(lean) + .012, r * math.sin(a), -r * math.cos(a) * math.sin(lean) + z * math.cos(lean) + .272)
    outline = [(.148, .000), (.153, .004), (.153, .012), (.143, .016), (.128, .120), (.112, .232), (.115, .236), (.112, .241), (.004, .238)]
    rings = [[place(r * (1 + .012 * math.sin(3 * TAU * j / 44 + z * 20)), z, TAU * j / 44) for j in range(44)] for r, z in outline]
    k.rings(rings, "enamelTeal")
    for z, r in ((.060, .139), (.180, .1215)):
        k.wire([place(r + .002, z, TAU * j / 40) for j in range(40)], .0042, "tin", 6, True)
    k.wire([place(.150 * math.cos(b), .020 - .095 * math.sin(b) * .9, 0)[:1] + (-.172 * math.sin(b) - .02, place(.150 * math.cos(b), .020, 0)[2] + .030 * math.sin(b)) for b in (math.pi * i / 16 for i in range(17))], .0045, "tin", 6)
    for a in (0, math.pi):
        k.ball(place(.150, .020, a), .012, "tin", "X", 10)
    return k.finish("SnowHead")


def smooth(points, steps):
    """A round line through all the points."""
    out = []
    for i in range(len(points) - 1):
        near = [points[min(max(j, 0), len(points) - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for t in (s / steps for s in range(steps)):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*near)))
    return out + [points[-1]]


def toy_balloon():
    """Origin: the ring of the neck. Shape keys: Limp, before there is air in it, and Small, after the first breath. Straight from limp to
    full it would look like a cup."""
    k = Shape()
    neck = [(.000, .0125), (.003, .0150), (.007, .0125), (.012, .0085)]
    k.lathe(neck + smooth([(.026, .0080), (.040, .0125), (.062, .034), (.095, .072), (.140, .106), (.190, .128), (.240, .134), (.285, .122), (.322, .090), (.342, .050), (.350, .006)], 3), "rubber", (0, 0, 0), "Z", 36)
    thing = k.finish("ToyBalloon")
    thing.shape_key_add(name="Basis")
    limp, small = thing.shape_key_add(name="Limp"), thing.shape_key_add(name="Small")
    for v, hanging, first in zip(thing.data.vertices, limp.data, small.data):
        x, y, z = v.co
        r, a, t = math.hypot(x, y), math.atan2(y, x), max(0., (z - .026) / .324)
        if z > .027:
            wide = (.008 + max(0., r - .008) * .36) / max(r, 1e-6) if r > .008 else 1.
            first.co = (x * wide, y * wide, .026 + (z - .026) * .40)
        thin = r if z < .027 else .008 + .011 * math.sin(math.pi * min(1, t * .92 + .04)) ** .7 * min(1., r / .05)
        flat = 1 - .55 * min(1, t * 3)
        bend = 1.9 * t  # It hangs over the edge
        down = Vector((thin * math.cos(a), thin * math.sin(a) * flat, 0))
        length = .115 * t
        hanging.co = (down.x, down.y * math.cos(bend) - .060 * (1 - math.cos(bend)) * 1.0 - length * .10, min(z, .026) + .060 * math.sin(min(bend, 1.57)) - max(0., bend - 1.57) * .10 + down.y * math.sin(bend) * .8)
    return thing


def air_bottle():
    """A bottle with ordinary air from Earth, in a wooden foot. Origin: the floor. The balloons go on the tap at the top, at z = .905."""
    k = Shape()
    k.lathe([(.000, .150), (.004, .158), (.034, .158), (.040, .150), (.040, .110), (.060, .104), (.064, .098), (.060, .094), (.040, .092)], "woodDark", (0, 0, 0), "Z", 40)
    k.lathe([(.030, .020), (.032, .070), (.046, .088), (.070, .092), (.600, .092), (.650, .084), (.690, .062), (.712, .038), (.730, .030), (.742, .030), (.746, .022)], "enamelTeal", (0, 0, 0), "Z", 40)
    for z in (.150, .520):
        k.lathe([(z - .012, .0915), (z - .010, .0955), (z + .010, .0955), (z + .012, .0915)], "brass", (0, 0, 0), "Z", 40)
    k.lathe([(.738, .020), (.742, .027), (.760, .027), (.766, .020), (.800, .017), (.804, .022), (.812, .022), (.816, .013), (.880, .0105), (.888, .0140), (.896, .0140), (.905, .0100)], "brass", (0, 0, 0), "Z", 22)
    k.lathe([(-.055, .006), (-.053, .0085), (.030, .0085)], "brass", (0, 0, .784), "X", 12)
    first = len(k.mesh.verts)
    k.lathe([(-.0075, .014), (-.0060, .034), (.0060, .034), (.0075, .014)], "keyCoral", (0, 0, 0), "X", 6)
    k.mesh.verts.ensure_lookup_table()
    for v in k.mesh.verts[first:]:
        v.co = (v.co.x - .060, v.co.y, v.co.z + .784)
    k.lathe([(-.044, .029), (-.042, .033), (-.020, .033), (-.018, .029)], "brass", (.030, 0, .784), "Y", 24)  # A dial
    k.lathe([(-.0425, .0285), (-.0435, .001)], "card", (.030, 0, .784), "Y", 24)
    k.slab([(-.0016, -.004), (.0016, -.004), (.0007, .022), (-.0007, .022)], -.0440, -.0452, "hole", .0002, 1)
    return k.finish("AirBottle")


def air_label():
    """Hangs on the bottle. The words come from the game: 'Air from home'. Origin: its middle."""
    k = Shape()
    k.slab(rounded(.196, .046, .005), .0010, -.0010, "card", .0007, 2)
    for x in (-.086, .086):
        k.screw(x, 0, -.0010, .0042, "brass", False)
    return k.finish("AirLabel")


def vent():
    """A crack in the ground where thick lava comes up. Origin: the ground in the middle."""
    k = Shape()
    rings = []
    for r, z in ((.86, -.05), (.74, .015), (.58, .060), (.42, .105), (.30, .120), (.235, .095), (.20, .030), (.18, -.06)):
        ring = []
        for j in range(56):
            a = TAU * j / 56
            p = Vector((math.cos(a) * r * 3, math.sin(a) * r * 3, 2.))
            wild = noise.fractal(p, .9, 2.1, 4)
            ring.append((r * (1 + .10 * wild) * math.cos(a), r * (1 + .10 * wild) * math.sin(a) * .92, z * (1 + .45 * wild)))
        rings.append(ring)
    k.rings(rings, "crust")
    return k.finish("Vent")


def vega():
    """The balloon that flew here in 1985, with its small basket of instruments. The line was 13 metres, here it is 5. Origin: the middle of the ball."""
    k = Shape()
    R = 1.7
    sides, rows = 40, 22
    rings = []
    for i in range(rows + 1):
        b = math.pi * (i + .02) / (rows + .04)
        rings.append([(R * math.sin(b) * math.cos(TAU * j / sides) * (1 - .012 * abs(math.sin(TAU * j / sides * 8))), R * math.sin(b) * math.sin(TAU * j / sides) * (1 - .012 * abs(math.sin(TAU * j / sides * 8))), -R * math.cos(b)) for j in range(sides)])
    k.rings(rings, "silk")
    k.lathe([(-R - .14, .03), (-R - .12, .10), (-R + .02, .14), (-R + .06, .10)], "tin", (0, 0, 0), "Z", 20)
    k.wire([(0, 0, -R - .12), (0, 0, -R - 2.5), (0, 0, -R - 5)], .012, "twine", 6)
    z = -R - 5
    k.lathe([(z - .36, .02), (z - .34, .07), (z - .02, .07), (z, .02)], "silk", (0, 0, 0), "Z", 16)
    k.box(-.075, .075, -.075, .075, z - .80, z - .42, "tin", .01, 2)
    k.box(-.070, .070, -.070, .070, z - 1.22, z - .86, "silk", .01, 2)
    k.wire([(0, 0, z - .36), (0, 0, z - .42)], .010, "twine", 6)
    k.wire([(0, 0, z - .80), (0, 0, z - .86)], .010, "twine", 6)
    k.wire([(.075, 0, z - .60), (.32, 0, z - .58), (.40, 0, z - .50)], .008, "tin", 6)
    k.ball((.40, 0, z - .50), .028, "tin", "Z", 12)
    return k.finish("VegaBalloon")


# --- The balloon of the travel agency -------------------------------------------------------------------------------------
RING, HANG = 3.35, 1.05  # Height of the wooden ring above the floor of the deck, and how wide it is
GORES = 16


def gas_bag():
    """Origin: the middle of the floor of the deck that hangs under it."""
    k = Shape()
    low, high, R = RING + .75, RING + 11.2, 4.75
    rows, sides = 40, GORES * 4
    rings = []
    for i in range(rows + 1):
        t = (i + .01) / (rows + .02)
        # Round at the top, and it narrows to a neck
        r = R * (math.sin(math.pi * t ** .80) ** .62 * (1 - .10 * (1 - t)) + .085 * (1 - t) ** 5)
        z = low + (high - low) * (t ** 1.08)
        ring = []
        for j in range(sides):
            a = TAU * j / sides
            puff = 1 + .022 * abs(math.sin(a * GORES / 2)) * math.sin(math.pi * t)
            ring.append((r * puff * math.cos(a), r * puff * math.sin(a), z))
        rings.append(ring)
    first = len(k.mesh.faces)
    k.rings(rings, "gasSand")
    for kind in ("gasCoral", "gasTeal"):
        k.dress([], kind)
    k.mesh.faces.ensure_lookup_table()
    for face in k.mesh.faces[first:]:
        c = face.calc_center_median()
        gore = int((math.atan2(c.y, c.x) + TAU) % TAU / TAU * GORES) % GORES
        band = (c.z - low) / (high - low)
        face.material_index = k.kinds.index("gasTeal" if .455 < band < .555 else "gasCoral" if gore % 2 == 0 else "gasSand")
    k.lathe([(high - .05, .10), (high, .30), (high + .06, .30), (high + .14, .12), (high + .30, .05), (high + .36, .005)], "brass", (0, 0, 0), "Z", 20)
    net = []
    for i in range(GORES):  # Ropes over the balloon, that come together at the ring
        a = TAU * (i + .5) / GORES
        line = []
        for ring in rings[::4][::-1] + [rings[0]]:
            r = math.hypot(ring[2][0], ring[2][1])
            line.append((r * 1.012 * math.cos(a), r * 1.012 * math.sin(a), ring[0][2]))
        b = TAU * (i // 2 * 2 + 1) / GORES
        k.wire(line + [(HANG * math.cos(b), HANG * math.sin(b), RING + .05)], .016, "netting", 5)
        net.append(line)
    for level in (3, 5, 7):  # And around it
        k.wire([(math.hypot(*rings[level * 4][0][:2]) * 1.026 * math.cos(TAU * j / 48), math.hypot(*rings[level * 4][0][:2]) * 1.026 * math.sin(TAU * j / 48), rings[level * 4][0][2]) for j in range(48)], .014, "netting", 5, True)
    return k.finish("GasBag")


def ropes(corners):
    """The ring, and six ropes to the railing of the deck."""
    k = Shape()
    k.wire([(HANG * math.cos(TAU * j / 40), HANG * math.sin(TAU * j / 40), RING) for j in range(40)], .045, "woodDark", 12, True)
    for i, (x, y, z) in enumerate(corners):
        a = math.atan2(y, x)
        top = (HANG * math.cos(a), HANG * math.sin(a), RING - .03)
        k.wire([(x, y, z), tuple(p + (q - p) * .5 for p, q in zip((x, y, z), top)), top], .017, "netting", 8)
        for turn in range(4):  # The knots
            k.loop((x, y, z + .02 + .032 * turn), .032, .032, .013, "netting", "XY")
        k.loop((top[0], top[1], RING), .062, .062, .014, "netting", "XZ")
    return k.finish("BalloonRopes")


def sandbag():
    """Origin: the loop that it hangs from."""
    k = Shape()
    rings = []
    for z, r in ((-.52, .02), (-.515, .085), (-.49, .128), (-.42, .150), (-.33, .146), (-.24, .122), (-.17, .070), (-.145, .040), (-.125, .052), (-.095, .075), (-.09, .066)):
        ring = []
        for j in range(26):
            a = TAU * j / 26
            fold = 1 + (.05 if z < -.17 else .16) * math.sin(a * 6 + z * 9)
            ring.append((r * fold * math.cos(a), r * fold * math.sin(a), z + .008 * math.sin(a * 2)))
        rings.append(ring)
    k.rings(rings, "sack")
    k.loop((0, 0, -.146), .050, .046, .011, "netting", "XY")
    k.wire([(0, 0, -.12), (.006, 0, -.05), (0, 0, 0)], .011, "netting", 6)
    k.loop((0, 0, .018), .024, .026, .009, "netting", "XZ")
    return k.finish("Sandbag")


def fix_loops(shape):
    """`loop` of the kit knows two planes: XZ, and any other name lies in YZ. A flat one is made here."""
    old = shape.loop

    def loop(self, centre, wide, high, radius, kind, plane="XZ"):
        if plane != "XY":
            return old(self, centre, wide, high, radius, kind, plane)
        self.wire([(centre[0] + wide * math.cos(TAU * i / 18), centre[1] + high * math.sin(TAU * i / 18), centre[2]) for i in range(18)], radius, kind, 6, True)
    shape.loop = loop


def lay_out_gores(bag, share):
    """Every strip of cloth gets its own straight strip of the picture, so the edges between two colours are sharp. The strips take
    the left part of the picture, and `rest` remembers which faces they are."""
    mesh, uv = bag.data, bag.data.uv_layers.active.data
    strips = {i for i, m in enumerate(mesh.materials) if m.name.startswith("gas")}
    low, high = RING + .75, RING + 11.2
    rest = []
    for face in mesh.polygons:
        heights = [mesh.vertices[i].co.z for i in face.vertices]
        if face.material_index not in strips or max(heights) - min(heights) < .001:  # Also the round lid of the neck
            rest.extend(face.loop_indices)
            continue
        middle = (math.atan2(face.center.y, face.center.x) + TAU) % TAU / TAU * GORES
        gore = int(middle)
        for i in face.loop_indices:
            co = mesh.vertices[mesh.loops[i].vertex_index].co
            along = (math.atan2(co.y, co.x) + TAU) % TAU / TAU * GORES if math.hypot(co.x, co.y) > .02 else middle
            along += GORES * round((middle - along) / GORES)
            across = min(1., max(0., along - gore))
            uv[i].uv = ((gore + .03 + .94 * across) / GORES * share, .004 + .992 * (co.z - low) / (high - low))
    bag["rest"] = rest


def squeeze(things, start, end):
    """Everything that is not a strip of the balloon goes in the right part of the picture."""
    loops = [(thing, list(thing["rest"]) if "rest" in thing else range(len(thing.data.loops))) for thing in things]
    kept = {}
    for thing, some in loops:
        for i in some:
            kept[thing.name, i] = tuple(thing.data.uv_layers.active.data[i].uv)
    # They lie in the same square, but the strips took most of it. Packed again they fit in a tall narrow one
    for thing, some in loops:
        for i in some:
            u, v = kept[thing.name, i]
            thing.data.uv_layers.active.data[i].uv = (start + .002 + u * (end - start - .004), v)
        if "rest" in thing:
            del thing["rest"]


def fill_gaps(name):
    """Gives the empty places between the pieces the colour of the nearest piece. From further away the headset looks at smaller
    copies of a picture, and those would mix in the black: then a thin rope gets a black line."""
    used = None
    for kind in ("Color", "Surface", "Normal"):  # The colour comes first, because only there black means empty
        picture = bpy.data.images.load(os.path.join(OUT, f"{name}_{kind}.png"), check_existing=False)
        wide, high = picture.size
        data = np.empty(wide * high * 4, np.float32)
        picture.pixels.foreach_get(data)
        data = data.reshape(high, wide, 4)
        if used is None:
            used = data[..., :3].max(-1) > .012
            for _ in range(4):  # The edge of a piece is already a bit darker. Around it the bake left 8 pixels
                used = np.logical_and.reduce([used, *(np.roll(used, step, side) for step in (-1, 1) for side in (0, 1))])
            used = used.astype(np.float32)
        sizes = [(data[..., :3] * used[..., None], used)]
        half = lambda a: a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]
        while sizes[-1][1].shape[0] > 1:
            sizes.append(tuple(half(a) for a in sizes[-1]))
        filled = None
        for colour, share in reversed(sizes):
            here = colour / np.maximum(share, 1e-6)[..., None]
            filled = here if filled is None else np.where(share[..., None] > 0, here, filled.repeat(2, 0).repeat(2, 1))
        data[..., :3] = filled
        picture.pixels.foreach_set(data.ravel())
        picture.save()
        bpy.data.images.remove(picture)
    print("PROP", name, f"{1 - used.mean():.0%} was empty")


def with_skin(things, name, folder):
    """A material with the baked pictures, for the .glb files."""
    made = bpy.data.materials.new(name + "Far")
    made.use_nodes = True
    tree, skin = made.node_tree, made.node_tree.nodes["Principled BSDF"]
    colour = tree.nodes.new("ShaderNodeTexImage")
    colour.image = bpy.data.images.load(os.path.join(folder, name), check_existing=True)
    tree.links.new(colour.outputs[0], skin.inputs["Base Color"])
    skin.inputs["Roughness"].default_value = .7
    for thing in things:
        thing.data.materials.clear()
        thing.data.materials.append(made)
        for face in thing.data.polygons:
            face.material_index = 0


def bring(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return [thing for thing in bpy.data.objects if thing not in before]


def light(thing, share, name):
    """The same thing with fewer corners, for when it is far away."""
    copy = thing.copy()
    copy.data = thing.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    kit.choose([copy])
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    less = copy.modifiers.new("Less", "DECIMATE")
    less.ratio, less.use_collapse_triangulate = share, True
    bpy.ops.object.modifier_apply(modifier=less.name)
    copy.name = copy.data.name = name
    print("PROP", name, "triangles", sum(len(p.vertices) - 2 for p in copy.data.polygons))
    return copy


def far_balloon(large):
    """The balloon as it waits at the landing place, 40 metres away. The deck keeps its own skin."""
    planets = os.path.join(os.environ.get("SOLAR_PROJECT", os.path.join(HERE, "..", "..", "..", "..")), "Docs", "Planets", "models")
    deck = {thing.name.split(".")[0]: thing for thing in bring(os.path.join(planets, "Deck.fbx")) if thing.type == "MESH"}
    far = [light(large[0], .30, "GasBagFar"), light(large[1], .16, "RopesFar"), light(large[2], .22, "SandbagFar"),
           light(deck["DeckFloor"], .05, "DeckFloorFar"), light(deck["DeckBody"], .16, "DeckBodyFar"), light(deck["DeckRail"], .10, "DeckRailFar")]
    kit.export(far, "BalloonFar", OUT)
    for thing in [*deck.values(), *far]:
        bpy.data.objects.remove(thing)


def for_the_painter(large):
    """The balloon with its deck, the suitcase and Venera, as the player sees them from far away."""
    project = os.environ.get("SOLAR_PROJECT", os.path.join(HERE, "..", "..", "..", ".."))
    os.makedirs(GLB, exist_ok=True)
    with_skin(large, "Balloon_Color.png", OUT)
    large[2].hide_set(True)
    planets = os.path.join(project, "Docs", "Planets", "models")
    deck = [thing for thing in bring(os.path.join(planets, "Deck.fbx")) if thing.type == "MESH"]
    with_skin(deck, "Deck_Color.png", planets)
    for thing in deck:
        thing.location.z += .40  # It stands on its foot
    for thing in large[:2]:
        thing.location.z += .40
    kit.choose([*deck, *large[:2]])
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, "balloon.glb"), export_format="GLB", export_yup=True, use_selection=True)
    trip = os.path.join(project, "Docs", "Trips", "Venus", "models")
    case = {thing.name.split(".")[0]: thing for thing in bring(os.path.join(trip, "Suitcase.fbx"))}
    with_skin(list(case.values()), "Suitcase_Color.png", trip)
    lid = case["SuitcaseLid"]  # Closed: it turns around its hinge
    lid.rotation_euler.x += math.radians(90)
    for thing in case.values():
        thing.location.z += .605
    lid.location = (0, .212, .605 + .115)
    kit.choose([case["SuitcaseBase"], case["SuitcaseStand"], lid])
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, "suitcase.glb"), export_format="GLB", export_yup=True, use_selection=True)
    venera = os.path.join(project, "Assets", "Art", "Planets", "Venera13")
    parts = bring(os.path.join(venera, "Models", "Venera13.fbx"))
    with_skin([thing for thing in parts if thing.type == "MESH"], "Venera13_BaseColor.png", os.path.join(venera, "Textures"))
    kit.choose(parts)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB, "venera.glb"), export_format="GLB", export_yup=True, use_selection=True, export_animations=False)


fix_loops(Shape)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(14)

# Where the ropes go: to every second post of the railing of the deck (see build_craft.py of the planets). None is straight ahead
CORNERS = [(1.49 * math.sin(math.radians(a)), 1.49 * math.cos(math.radians(a)), .80) for a in (45, 105, 165, -165, -105, -45)]
base, belly, head, toy, bottle, paper, crack, white = sights = [snow_base(), snow_belly(), snow_head(), toy_balloon(), air_bottle(), air_label(), vent(), vega()]
kit.unwrap(sights, [([toy], 1.1), ([paper], 1.6), ([crack], .8), ([white], .26)])
kit.bake(sights, "Sights", OUT, SIZE, SAMPLES)
fill_gaps("Sights")
kit.one_material(sights, "Sights")
kit.export(sights, "Sights", OUT)
kit.OUTPUTS.clear()
for kind in list(bpy.data.materials):
    if kind.name != "Sights":
        bpy.data.materials.remove(kind)
large = [gas_bag(), ropes(CORNERS), sandbag()]
kit.unwrap(large, [([large[1]], 3.), ([large[2]], 4.)])
lay_out_gores(large[0], .84)
squeeze(large, .85, 1.)
kit.bake(large, "Balloon", OUT, SIZE, SAMPLES)
fill_gaps("Balloon")
kit.one_material(large, "Balloon")
kit.export(large, "Balloon", OUT)
far_balloon(large)
if GLB:
    for_the_painter(large)
