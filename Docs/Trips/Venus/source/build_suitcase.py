"""Builds the props of the trip to Venus: the suitcase on its stand, the six things in it, and the piece of lead that melts.
Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_suitcase.py -- [size] [samples] [web.glb]
It writes ../models/*.fbx and ../models/Suitcase_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
The front is -Y. The suitcase, the stand and the lead are in metres. What Venera 13 wears is in the units of its own model, and the
game shows that model 1.5 times as large. The materials and forms come from the travel kiosk."""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "UI", "kiosk"))
sys.dont_write_bytecode = True
import prop_kit as kit
from prop_kit import Shape, rgb, rounded

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 2048
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
TAU = 2 * math.pi


# --- Materials ----------------------------------------------------------------------------------------------------
def cloth(n, code, light, stain="4a3524", weave=1300.):
    """Canvas: a weave, sun-bleached clouds, bare edges and a few stains."""
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(7, 5), .3, .8), .45), rgb(code), rgb(light))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(16, 6), .56, .82), .42), colour, rgb(stain))
    colour = n.mix(n.math("MULTIPLY", n.edge(.006), .55), colour, rgb(light))
    colour = n.mix(n.step(n.open(.02), .2, .85), rgb("1b1510"), colour)
    threads = n.math("ADD", n.noise(1., 1, (weave, 90., 90.)), n.noise(1., 1, (90., weave, weave)))
    colour = n.mix(n.math("MULTIPLY", n.step(threads, .8, 1.2), .2), colour, rgb(stain))
    return colour, .92, 0., threads, .0006


def stripes(n, axis, width, share=.5):
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place)
    return n.step(n.math("PINGPONG", n.math("DIVIDE", split.outputs[axis], width), 1.), share - .03, share + .03)


def check(n):
    """The cotton of an old ice bag: teal and cream squares."""
    colour, rough, shine, height, depth = cloth(n, "ead3a2", "f7e8c8", "8d6b45")
    lines = n.math("ADD", stripes(n, "X", .034), stripes(n, "Y", .034))
    colour = n.mix(n.math("MULTIPLY", lines, .46), colour, rgb("17636a"))
    return colour, .78, shine, height, depth


def foil(n):
    """Thin gold foil: sharp creases in all directions."""
    creases = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(26, 3, twist=2.2), .5))
    small = n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(85, 3, twist=1.4), .5))
    height = n.math("ADD", n.math("MULTIPLY", creases, 2.4), small)
    colour = n.mix(n.step(creases, .0, .10), rgb("8a5516"), rgb("eeb53c"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(12, 4), .5, .8), .4), colour, rgb("f7d684"))
    return colour, n.number(n.noise(40, 4), .16, .34), 1., height, .010


def lead(n):
    """Soft and dull, with a rest of red paint: an old toy."""
    colour, rough, shine, height, depth = kit.metal(n, "9a9da4", "53565c", .44)
    paint = n.step(n.math("SUBTRACT", n.noise(130, 5), n.math("MULTIPLY", n.edge(.003), .3)), .50, .53)
    colour = n.mix(n.math("MULTIPLY", paint, .92), colour, rgb("a8321f"))
    return colour, n.number(paint, .46, .62), n.math("SUBTRACT", 1., paint), height, .0003


def lining(n):
    """Striped paper on the inside of the suitcase."""
    colour = n.mix(stripes(n, "X", .012), rgb("e6cd97"), rgb("d9b377"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(9, 6), .5, .82), .55), colour, rgb("8a5f38"))
    colour = n.mix(n.step(n.open(.05), .15, .95), rgb("4b2f1b"), colour)
    return colour, .9, 0., n.noise(300, 3), .0003


kit.KINDS.update({
    "steel": lambda n: kit.metal(n, "6d7980", "33302d", .36),
    "quilt": lambda n: cloth(n, "17656b", "5fa09a"),
    "tape": lambda n: cloth(n, "e8cf9c", "f6e6c4", "8d6b45"),
    "clothCoral": lambda n: cloth(n, "dd6440", "efa27c", "6b3a26"),
    "clothSand": lambda n: cloth(n, "ecd6a8", "f8ecd2", "94724c"),
    "check": check, "foil": foil, "lead": lead, "lining": lining,
    "bamboo": lambda n: kit.wood(n, "Z", "d8ad66", "94642c", rough=(.30, .46)),
    "woodY": lambda n: kit.wood(n, "Y", "9c6232", "4e2b14", rough=(.28, .42)),
    "webbing": lambda n: cloth(n, "7f4a2a", "b9895a", "2b1a10"),
})


# --- Forms --------------------------------------------------------------------------------------------------------
def band(k, profile, start, end, steps, kind, wave=None):
    """Sweeps a closed outline of (radius, height) around Z. The angles are in degrees from the front, towards the left of who wears it."""
    rings = []
    for i in range(steps + 1):
        a = math.radians(start + (end - start) * i / steps)
        line = [wave(a, j, r, z) if wave else (r, z) for j, (r, z) in enumerate(profile)]
        rings.append([(r * math.sin(a), -r * math.cos(a), z) for r, z in line])
    k.rings(rings, kind)


def moved(k, first, change):
    """Changes the place of everything that was added after vertex number `first`."""
    k.mesh.verts.ensure_lookup_table()
    for v in k.mesh.verts[first:]:
        v.co = change(*v.co)


def upright(x, y, z):
    """From something that faces the front to something that faces up."""
    return x, z, -y


# --- The suitcase ---------------------------------------------------------------------------------------------------
W, D, H, HL = .66, .42, .115, .062  # Width, depth, height of the lower half and of the lid


def shell_of_case(k, depth):
    """Half a suitcase that faces the front: the opening is at y = -depth, the outside at y = 0."""
    outer, inner = rounded(W, D, .030), rounded(W - .020, D - .020, .022)
    k.slab(outer, 0, -.012, "leather", .006, 3)
    k.frame(outer, inner, -.006, -depth, "leather", .003)
    k.slab(rounded(W - .021, D - .021, .021), -.012, -.0145, "lining", .0004, 1, False)
    k.frame(rounded(W - .0195, D - .0195, .0215), rounded(W - .0225, D - .0225, .020), -.0125, -depth + .012, "lining", .0004)
    k.frame(rounded(W + .003, D + .003, .0315), rounded(W - .012, D - .012, .024), -depth + .010, -depth - .0008, "brass", .001)  # The metal edge
    for sx in (-1, 1):
        for sz in (-1, 1):  # Corners of thick leather with nails
            x, z = sx * (W / 2 - .026), sz * (D / 2 - .026)
            k.slab(rounded(.060, .060, .026, x, z), .0022, -.004, "leatherDark", .002, 2)
            for a, b in ((-.018, .018), (.018, -.018)):
                k.ball((x + a * sx, .0024, z + b * sz), .0028, "brass", "Y", 10, .5)


def base():
    """Origin: the middle of the bottom."""
    k = Shape()
    shell_of_case(k, H)
    moved(k, 0, upright)
    top = H - .018
    for x in (-.107, .107):  # Compartments
        k.box(x - .003, x + .003, -.118, D / 2 - .012, .014, top - .010, "leatherTeal", .002, 1)
    k.box(-W / 2 + .011, W / 2 - .011, .028, .034, .014, top - .010, "leatherTeal", .002, 1)
    first = len(k.mesh.verts)  # The wooden strip with the key, turned to the player
    k.slab(rounded(W - .030, .086, .006), 0, -.012, "woodDark", .003, 3)
    k.frame(rounded(.176, .069, .008), rounded(.160, .053, .006), -.010, -.0165, "brass", .0016)
    k.slab(rounded(.164, .057, .006), -.0118, -.0126, "hole", .0002, 1, False)
    for x in (-.295, .295):
        k.screw(x, 0, -.012, .0055)
    lean = math.radians(-70)  # Almost flat and level with the edge, so the edge does not hide the key
    moved(k, first, lambda x, y, z: (x, y * math.cos(lean) - z * math.sin(lean) - .1655, y * math.sin(lean) + z * math.cos(lean) + .110))
    for x in (-.215, .215):  # Locks
        k.box(x - .022, x + .022, -D / 2 - .0055, -D / 2 + .002, .062, .104, "brass", .002, 2)
        k.box(x - .012, x + .012, -D / 2 - .0095, -D / 2 - .004, .074, .094, "brass", .002, 2)
        k.box(x - .030, x + .030, -D / 2 - .0030, -D / 2 + .002, .000, .110, "leatherDark", .0016, 1)  # Straps
    k.wire([(.070 * math.cos(a) * -1, -D / 2 - .010 - .030 * math.sin(a), .060) for a in (math.pi * i / 12 for i in range(13))], .0085, "leatherDark", 10)
    for x in (-.070, .070):
        k.box(x - .012, x + .012, -D / 2 - .010, -D / 2 + .001, .048, .072, "brass", .002, 1)
    for x in (-.2, .2):  # Hinges
        k.lathe([(-.026, .003), (-.0255, .0055), (.0255, .0055), (.026, .003)], "brass", (x, D / 2 + .002, H), sides=12)
    return k.finish("SuitcaseBase")


def lid():
    """Stands straight up, with the inside to the front. Origin: the hinge. It holds the dial and the card."""
    k = Shape()
    shell_of_case(k, HL)
    moved(k, 0, lambda x, y, z: (x, y + HL, z + D / 2))
    # The dial, sunk in the lining: a brass ring with a glassless face
    k.lathe([(HL - .014, .150), (.030, .150), (.024, .148), (.021, .143), (.020, .137), (.023, .131), (.030, .129), (HL - .014, .129)], "brass", (-.163, 0, D / 2), "Y", 56)
    k.lathe([(.046, .130), (.0372, .130), (.0370, .129)], "card", (-.163, 0, D / 2), "Y", 48)
    k.lathe([(.040, .0095), (.026, .0095), (.0235, .006)], "brass", (-.163, 0, D / 2), "Y", 18)
    for i in range(6):
        a = TAU * (i + .5) / 6
        k.screw(-.163 + .140 * math.cos(a), D / 2 + .140 * math.sin(a), .0205, .0032)
    # Two leather loops that hold the card
    for x in (.052, .278):
        k.box(x - .013, x + .013, .034, HL - .012, .022, .040, "leatherDark", .002, 1)
        k.screw(x, .031, .034, .0035, "brass", False)
    return k.finish("SuitcaseLid")


def card():
    """Origin: the middle. The words come from the game."""
    k = Shape()
    k.slab(rounded(.286, .330, .006), .0011, -.0011, "card", .0008, 2)
    return k.finish("TripCard")


def hand():
    """Points up at 0 minutes. Origin: the axis."""
    k = Shape()
    k.slab([(-.0035, -.034), (.0035, -.034), (.0050, .008), (.0018, .096), (0, .104), (-.0018, .096), (-.0050, .008)][::1], .0008, -.0012, "hole", .0005, 1)
    k.lathe([(.001, .011), (-.0015, .011), (-.0035, .008)], "brass", (0, 0, 0), "Y", 18)
    return k.finish("DialHand")


def label():
    """A small card in front of each thing. Origin: the middle."""
    k = Shape()
    k.slab(rounded(.186, .0285, .003), .0008, -.0008, "card", .0006, 2)
    return k.finish("ItemLabel")


def stand():
    """A folding luggage rack, 60 cm high. Origin: the top, in the middle."""
    k = Shape()
    for s in (-1, 1):
        k.lathe([(-.300, .008), (-.297, .0135), (.297, .0135), (.300, .008)], "woodDark", (0, s * .165, -.016), "X", 16)
        k.lathe([(-.262, .009), (-.260, .0105), (.260, .0105), (.262, .009)], "woodDark", (0, s * .176, -.470), "X", 14)
        for side in (-1, 1):
            x = side * (.255 + s * .013)
            first = len(k.mesh.verts)
            k.box(-.010, .010, -.015, .015, -.345, .345, "woodZ", .004, 2)
            lean = math.atan2(.355, .575) * s
            moved(k, first, lambda a, b, c, x=x, lean=lean: (a + x, b * math.cos(lean) + c * math.sin(lean), -b * math.sin(lean) + c * math.cos(lean) - .306))
            k.ball((x, s * .186, -.598), .0125, "brass", "X", 12)
    for side in (-1, 1):
        k.lathe([(-.026, .006), (-.024, .009), (.024, .009), (.026, .006)], "brass", (side * .255, 0, -.306), "X", 12)
    for x in (-.17, 0, .17):  # Webbing that carries the suitcase
        rings = []
        for i in range(13):
            y = -.178 + .356 * i / 12
            sag = -.0015 - .010 * (1 - (y / .178) ** 2)
            rings.append([(x - .024, y, sag), (x + .024, y, sag), (x + .024, y, sag - .0028), (x - .024, y, sag - .0028)])
        k.rings(rings, "webbing")
    return k.finish("SuitcaseStand")


# --- What goes on Venera 13. Its ball: middle at the origin, radius .255. The hat starts at z = .245 ----------------------------
def iron_shell(side):
    """Half of a thick shell that closes around the ball. The front stays open for the eye."""
    k, out, inn = Shape(), .312, .288
    low, high = math.radians(-34), math.radians(35)
    arc = [low + (high - low) * i / 12 for i in range(13)]
    profile = [(out * math.cos(t), out * math.sin(t)) for t in arc] + [(inn * math.cos(t), inn * math.sin(t)) for t in arc[::-1]]
    a, b = (37, 178.6) if side > 0 else (-37, -178.6)
    band(k, profile, a, b, 44, "steel")
    for t in (low, high, 0):  # Hoops on the outside
        r, z, h = (out + .004) * math.cos(t), (out + .004) * math.sin(t), .013 if t else .019
        hoop = [(r - .010, z - h), (r + .004, z - h), (r + .008, z - h + .004), (r + .008, z + h - .004), (r + .004, z + h), (r - .010, z + h)]
        band(k, hoop, a, b, 44, "steel")
        for i in range(12):
            q = math.radians(a + (b - a) * (i + .5) / 12)
            k.ball(((r + .008) * math.sin(q), -(r + .008) * math.cos(q), z), .0075, "steel", "Z", 10, .9)
    for end in (a, b - (3.2 if side > 0 else -3.2)):  # Edges, and at the front a brass clamp
        q0, q1 = end, end + (3.2 if side > 0 else -3.2)
        thick = [(r * 1.045, z) for r, z in profile[:13]] + [(r * .995, z) for r, z in profile[13:]]
        band(k, thick, q0, q1, 3, "steel")
    q = math.radians(a + (3 if side > 0 else -3))
    for z in (-.090, .100):
        r = math.sqrt(out ** 2 - z ** 2) + .012
        k.lathe([(-.022, .008), (-.020, .012), (.020, .012), (.022, .008)], "brass", (r * math.sin(q), -r * math.cos(q), z), "Z", 14)
    return k.finish("ShellLeft" if side > 0 else "ShellRight")


def blanket():
    """A quilted coat over the shell, open at the front, with a band of tape along its edge."""
    k, rows, columns = Shape(), 5, 11
    low, high, start, end = -.225, .205, 41, 319
    around = lambda z: .322 + .030 * max(0., (.02 - z) / .245) ** 1.4 - .055 * max(0., (z - .08) / .125) ** 2
    count = rows * 7
    heights = [low + (high - low) * j / count for j in range(count + 1)]
    profile = [(around(z), z) for z in heights] + [(around(z) - .012, z) for z in heights[::-1]]

    def puff(a, j, r, z):
        if j > count:
            return r, z
        row = abs(math.sin(math.pi * rows * j / count))
        across = (math.degrees(a) - start) / (end - start) * columns
        column = abs(math.sin(math.pi * across))
        return r + .026 * (row * column) ** .42 + .004 * math.sin(a * 5 + z * 20), z
    band(k, profile, start, end, columns * 9, "quilt", puff)
    for z, r in ((low, around(low)), (high, around(high))):
        band(k, [(r - .016, z - .008), (r + .008, z - .010), (r + .013, z), (r + .008, z + .010), (r - .016, z + .008)], start - .6, end + .6, 90, "tape")
    for edge in (start, end):
        q = math.radians(edge)
        line = [((around(z) + .002) * math.sin(q), -(around(z) + .002) * math.cos(q), z) for z in heights[::3] + [high]]
        k.wire(line, .0125, "tape", 10)
    q = math.radians(start)
    for z in (.070, -.075):  # Wooden toggles
        r = around(z) + .024
        k.lathe([(-.026, .004), (-.020, .0095), (.020, .0095), (.026, .004)], "woodDark", (r * math.sin(q), -r * math.cos(q), z), "Z", 12)
    return k.finish("Blanket")


def blanket_roll():
    """The same blanket, rolled up for the suitcase. In metres."""
    k = Shape()
    rings = []
    for i in range(61):
        x = -.086 + .172 * i / 60
        end = max(0., (abs(x) - .070) / .016)
        swell = .0052 * abs(math.sin(math.pi * (x + .086) / .172 * 5)) ** .45
        tight = .0050 * math.exp(-((abs(x) - .048) / .010) ** 2)
        ring = []
        for j in range(40):
            a = TAU * j / 40
            r = (.047 + swell * (.6 + .4 * abs(math.sin(a * 5))) - tight) * (1 - .30 * end ** 2.4)
            ring.append((x, r * math.cos(a) * 1.10, r * math.sin(a) * .94 + .046))
        rings.append(ring)
    k.rings(rings, "quilt")
    for s in (-1, 1):  # You see the layers at both ends
        spiral = [(s * .0835, .0042 * t * math.cos(t * 2.6) * 1.1, .0042 * t * math.sin(t * 2.6) * .94 + .046) for t in (i * .16 for i in range(52))]
        k.wire(spiral, .0030, "tape", 6)
        k.lathe([(-.0085, .0445), (-.0080, .0470), (.0080, .0470), (.0085, .0445)], "leatherDark", (s * .048, 0, .046), "X", 30)
        k.box(s * .048 - .010, s * .048 + .010, -.056, -.048, .036, .058, "brass", .0015, 1)
    k.wire([(-.048, 0, .092), (-.036, 0, .106), (0, 0, .110), (.036, 0, .106), (.048, 0, .092)], .0050, "leatherDark", 8)
    return k.finish("BlanketRoll")


def ice_bag():
    """A bag for a headache. Origin: the bottom, that lies on the hat."""
    k = Shape()
    profile = [(.012, .020), (.006, .060), (.000, .100), (.004, .132), (.022, .154), (.046, .160), (.070, .148), (.090, .118), (.104, .086), (.112, .070)]
    rings = []
    for z, r in profile:
        fold = max(0., (z - .030) / .08)
        rings.append([(r * math.cos(a) * (1 + .070 * fold * math.sin(a * 14)) + .004 * math.sin(a * 3 + z * 40), r * math.sin(a) * (1 + .070 * fold * math.sin(a * 14)), z + .004 * math.sin(a * 2 + 1))
                      for a in (TAU * j / 84 for j in range(84))])
    k.rings(rings, "check")
    k.lathe([(.100, .066), (.103, .072), (.118, .072), (.121, .068), (.121, .062), (.124, .066), (.143, .066), (.148, .062), (.149, .050), (.1495, .010)], "brass", (0, 0, 0), "Z", 40)
    for i in range(20):  # A milled edge
        a = TAU * i / 20
        k.box(.0655 * math.cos(a) - .0025, .0655 * math.cos(a) + .0025, .0655 * math.sin(a) - .0025, .0655 * math.sin(a) + .0025, .127, .141, "brass", .001, 1)
    return k.finish("IceBag")


def gold_hat():
    """Gold foil over the whole hat. Origin: the middle of the ball, so the hat starts at z = .245."""
    k = Shape()
    base_ = .245
    line = [(.452, .040), (.446, .072), (.400, .088), (.320, .100), (.250, .112), (.222, .140), (.214, .200), (.216, .260), (.212, .315), (.196, .352), (.150, .372), (.080, .380), (.006, .382)]
    rings = []
    for i, (r, z) in enumerate(line + [(r - .006, z - .006) for r, z in line[::-1]]):
        ring = []
        for j in range(110):
            a = TAU * j / 110
            rough = random.Random((j * 31 + min(i, 25 - i) * 977) % 5003).uniform(-1, 1)
            wave = .010 * math.sin(a * 9 + z * 30) + .007 * math.sin(a * 17 - z * 60) + .006 * rough
            edge = .030 * math.sin(a * 7) * max(0., 1 - i / 2) if i < 3 else (.030 * math.sin(a * 7) * max(0., 1 - (25 - i) / 2) if i > 22 else 0)
            share = min(1., r / .15)
            ring.append(((r + wave * share) * math.cos(a), (r + wave * share) * math.sin(a), base_ + z + edge * .5 + .5 * wave * share))
        rings.append(ring)
    k.rings(rings, "foil")
    return k.finish("GoldHat")


def gold_folded():
    """The foil, folded for the suitcase. In metres."""
    k = Shape()
    for level in range(4):
        rings, z0 = [], .004 + level * .0085
        for i in range(27):
            x = -.080 + .160 * i / 26
            ring = []
            for j in range(22):
                y = -.055 + .110 * j / 21
                r = random.Random(i * 77 + j * 13 + level * 991).uniform(-1, 1)
                ring.append((x + .002 * r, y + .002 * r + .003 * math.sin(level * 2 + x * 40), z0 + .0030 * math.sin(x * 90 + level) * math.cos(y * 70) + .0016 * r))
            under = [(x_, y_, z_ - .0050) for x_, y_, z_ in ring[::-1]]
            rings.append(ring + under)
        k.rings(rings, "foil")
    k.lathe([(-.056, .0008), (-.0555, .0016), (.0555, .0016), (.056, .0008)], "twine", (0, 0, .0365), "Y", 8)
    k.lathe([(-.081, .0008), (-.0805, .0016), (.0805, .0016), (.081, .0008)], "twine", (0, 0, .0380), "X", 8)
    return k.finish("GoldFolded")


def parasol():
    """Open. Origin: where the hand holds it. The top is 1.12 higher."""
    k, ribs, radius, top = Shape(), 8, .50, 1.12
    first = len(k.mesh.faces)
    rings, steps, around_ = [], 9, ribs * 8
    for under in (0, 1):
        for i in (range(steps + 1) if not under else range(steps, -1, -1)):
            t = max(.012, i / steps)
            ring = []
            for j in range(around_):
                a = TAU * j / around_
                between = abs(math.sin(a * ribs / 2))  # 0 at a rib, 1 in the middle of a panel
                r = radius * t * (1 - .060 * between * t)
                z = top - .235 * t ** 1.75 + .020 * between * t * t - under * .0035
                ring.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(ring)
    k.rings(rings, "clothSand", False)
    k.dress([], "clothCoral")
    coral = k.kinds.index("clothCoral")
    k.mesh.faces.ensure_lookup_table()
    for face in k.mesh.faces[first:]:
        c = face.calc_center_median()
        if int((math.atan2(c.y, c.x) + TAU) / TAU * ribs) % 2 == 0:
            face.material_index = coral
    for i in range(ribs):  # Ribs, and the arms that push them up
        a = TAU * i / ribs
        x, y = math.cos(a), math.sin(a)
        k.wire([(radius * t * x, radius * t * y, top - .235 * t ** 1.75 - .007) for t in (.03, .25, .5, .75, .99)], .0042, "iron", 6)
        k.wire([(.012 * x, .012 * y, top - .30), (radius * .52 * x, radius * .52 * y, top - .235 * .52 ** 1.75 - .010)], .0036, "iron", 6)
        k.ball((radius * 1.0 * x, radius * 1.0 * y, top - .240), .0085, "brass", "Z", 10)
    k.lathe([(-.115, .010), (-.112, .0135), (top - .02, .0125), (top + .01, .0125)], "bamboo", (0, 0, 0), "Z", 16)
    for z in (.10, .33, .56, .74):  # The knots of the bamboo
        k.lathe([(z - .008, .0128), (z, .0152), (z + .008, .0128)], "bamboo", (0, 0, 0), "Z", 16)
    k.lathe([(top - .325, .015), (top - .320, .020), (top - .290, .020), (top - .285, .015)], "brass", (0, 0, 0), "Z", 18)
    k.lathe([(top - .004, .022), (top + .006, .024), (top + .014, .016), (top + .050, .010), (top + .066, .003)], "brass", (0, 0, 0), "Z", 18)
    k.lathe([(-.135, .012), (-.130, .0165), (-.060, .0165), (-.052, .013)], "leatherDark", (0, 0, 0), "Z", 16)
    return k.finish("Parasol")


def parasol_closed():
    """Rolled up for the suitcase, along X. In metres."""
    k, rings = Shape(), []
    for i in range(31):
        t = i / 30
        r = .006 + .0185 * math.sin(math.pi * min(1, t * 1.18) ** .8 * .92) ** .8
        ring = []
        for j in range(48):
            a = TAU * j / 48
            f = 1 + .20 * math.sin(a * 8 + t * 5) * min(1, t * 3)
            ring.append((-.108 + .150 * t, r * f * math.cos(a), r * f * math.sin(a) + .026))
        rings.append(ring)
    first = len(k.mesh.faces)
    k.rings(rings, "clothSand")
    k.dress([], "clothCoral")
    coral = k.kinds.index("clothCoral")
    k.mesh.faces.ensure_lookup_table()
    for face in k.mesh.faces[first:]:
        c = face.calc_center_median()
        if int(((math.atan2(c.z - .026, c.y) + TAU) / TAU * 8 + (c.x + .108) * 5)) % 2 == 0:
            face.material_index = coral
    k.lathe([(-.128, .001), (-.124, .0034), (-.106, .0060), (-.103, .0052)], "brass", (0, 0, .026), "X", 14)
    k.lathe([(.036, .0052), (.108, .0052)], "bamboo", (0, 0, .026), "X", 12)
    k.lathe([(-.006, .0275), (-.005, .0285), (.003, .0285), (.004, .0275)], "leatherDark", (-.010, 0, .026), "X", 24)
    k.wire([(.100, 0, .026), (.114, 0, .026), (.124, .006, .026), (.128, .018, .026), (.122, .029, .026), (.110, .032, .026)], .0062, "woodDark", 10)
    return k.finish("ParasolClosed")


def fan():
    """Blows to the front. Origin: the axis, in the middle of the cage. The neck clamps on the edge of the ball."""
    k = Shape()
    R = .135
    for r, y in ((R, 0), (R, .036), (R * .80, -.022), (R * .55, -.032), (R * .30, -.036), (R * .62, .050)):
        k.loop((0, y, 0), r, r, .0034 if r < R else .0052, "brass")
    for i in range(18):
        a = TAU * i / 18
        x, z = math.cos(a), math.sin(a)
        k.wire([(R * t * x, y, R * t * z) for t, y in ((.12, -.037), (.55, -.032), (.86, -.018), (1, 0), (1, .036), (.62, .050), (.30, .052))], .0020, "brass", 5)
    k.lathe([(-.043, .008), (-.040, .018), (-.034, .020)], "enamelTeal", (0, 0, 0), "Y", 24)
    k.lathe([(.040, .030), (.044, .040), (.090, .044), (.112, .036), (.122, .018), (.124, .004)], "enamelTeal", (0, 0, 0), "Y", 28)
    k.lathe([(.058, .0415), (.060, .0455), (.066, .0455), (.068, .0425)], "brass", (0, 0, 0), "Y", 28)
    neck = [(0, .080, -.040), (0, .084, -.085), (0, .070, -.130), (0, .035, -.165), (0, -.015, -.185), (0, -.070, -.190)]
    k.wire(neck, .0100, "iron", 10)
    for i in range(1, 5):
        k.ball(neck[i], .0125, "brass", "Z", 10)
    k.box(-.024, .024, -.118, -.070, -.212, -.168, "iron", .005, 2)
    k.lathe([(-.250, .012), (-.247, .016), (-.238, .016), (-.234, .007), (-.205, .007)], "brass", (0, -.094, 0), "Z", 14)
    return k.finish("Fan")


def fan_blades():
    """Four blades around Y. Origin: the axis."""
    k = Shape()
    for b in range(4):
        rings = []
        for i in range(9):
            t = i / 8
            r, wide, pitch = .018 + .098 * t, .016 + .044 * math.sin(math.pi * min(1, t * .80 + .12)), math.radians(48 - 22 * t)
            mid = TAU * b / 4 + .30 * t
            ring = []
            for j in range(10):
                a = TAU * j / 10
                u, v = wide * math.cos(a), .0016 * math.sin(a)
                across, deep = u * math.cos(pitch) - v * math.sin(pitch), u * math.sin(pitch) + v * math.cos(pitch)
                ring.append((r * math.cos(mid) - across * math.sin(mid), deep * .55 + .006, r * math.sin(mid) + across * math.cos(mid)))
            rings.append(ring)
        k.rings(rings, "brass")
    k.lathe([(-.018, .006), (-.014, .018), (.024, .020), (.030, .014)], "brass", (0, 0, 0), "Y", 20)
    return k.finish("FanBlades")


# --- The piece of lead ----------------------------------------------------------------------------------------------
def spoon():
    """An iron ladle. Origin: the grip. The bowl is at the front, and its floor is the place of the rocket: (0, -.190, -.014)."""
    k = Shape()
    k.lathe([(-.0215, .004), (-.0205, .018), (-.0150, .036), (-.0040, .047), (.0050, .050), (.0056, .0475), (-.0030, .0440), (-.0125, .034), (-.0170, .017), (-.0175, .003)], "iron", (0, -.190, 0), "Z", 36)
    k.wire([(0, -.143, .003), (0, -.120, .007), (0, -.080, .004), (0, -.050, 0)], .0050, "iron", 8)
    k.lathe([(-.054, .0070), (-.052, .0095), (-.040, .0100), (-.036, .0085), (-.010, .0105), (.030, .0115), (.052, .0095), (.058, .0040)], "woodY", (0, 0, 0), "Y", 18)
    k.lathe([(-.056, .0082), (-.0555, .0104), (-.046, .0104), (-.0455, .0090)], "brass", (0, 0, 0), "Y", 18)
    return k.finish("LeadSpoon")


def rocket():
    """A toy of lead. Shape key Melt: a flat pool in the bowl. Origin: under its fins."""
    k, HIGH = Shape(), .074
    line = [(.004, .0085), (.006, .0120), (.010, .0125), (.014, .0110), (.022, .0135), (.032, .0145), (.042, .0135), (.043, .0143), (.045, .0143), (.046, .0132), (.054, .0105), (.062, .0066), (.068, .0032), (HIGH, .0008)]
    k.lathe(line, "lead", (0, 0, 0), "Z", 28)
    for i in range(3):
        a = TAU * i / 3 + math.pi / 6
        first = len(k.mesh.verts)
        k.slab(kit.soften([(.010, .034), (.010, .012), (.0225, 0), (.0245, .004), (.0225, .018)][::-1], .0025, 2), .0016, -.0016, "lead", .0008, 2)
        moved(k, first, lambda x, y, z, a=a: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z))
    k.loop((0, -.0133, .037), .0042, .0042, .0012, "lead")
    thing = k.finish("LeadRocket")
    thing.shape_key_add(name="Basis")
    melt = thing.shape_key_add(name="Melt")
    for v, new in zip(thing.data.vertices, melt.data):
        x, y, z = v.co
        r, t = math.hypot(x, y), min(1., max(0., v.co.z / HIGH))
        away = .0335 * (1 - t) ** .62 * (.86 + .14 * min(1., r / .012))
        a = math.atan2(y, x)
        away *= 1 + .05 * math.sin(a * 3 + 1)
        new.co = (away * math.cos(a), away * math.sin(a), .0028 + .0034 * math.cos(min(1., away / .035) * math.pi / 2) - .0024 * (away / .0335) ** 4)
    return thing


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(13)
parts = {
    "Suitcase": [base(), lid(), stand(), card(), hand(), label()],
    "PackedThings": [blanket_roll(), gold_folded(), parasol_closed()],
    "WornThings": [iron_shell(1), iron_shell(-1), blanket(), ice_bag(), gold_hat(), parasol(), fan(), fan_blades()],
    "Lead": [spoon(), rocket()],
}
everything = [thing for things in parts.values() for thing in things]
kit.unwrap(everything, [(parts["Suitcase"][:2] + parts["PackedThings"], 1.5), (parts["Suitcase"][3:], .9), (parts["Lead"], 2.2), (parts["WornThings"], .62)])
kit.bake(everything, "Suitcase", OUT, SIZE, SAMPLES)
kit.one_material(everything, "Suitcase")
for file, things in parts.items():
    kit.export(things, file, OUT)
if len(ARGS) > 2:
    kit.choose(everything)
    bpy.ops.export_scene.gltf(filepath=ARGS[2], export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True, export_morph=True)
