"""Builds what Juno needs for the game "Hold still!": the travel suit that the player wears in her photos, and the card with
the twelve strips of a photo. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_photo.py -- [size] [samples]
It writes ../models/Photo.fbx with Suit_{Color,Surface,Normal}.png. The picture on the card comes from paint_card.py.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The front is -Y, so the right hand of the player is at -X."""
import math
import os
import random
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape, rgb  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 1024
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
TAU = 2 * math.pi


# --- Materials ------------------------------------------------------------------------------------------------------
def cloth(n, code, shade, weave=700., folds=.007, rough=(.80, .95)):
    """Thick cloth: threads, soft folds, and grey where it touches something."""
    threads = n.math("ADD", n.noise(1., 1, (weave, weave * .1, weave * .1)), n.noise(1., 1, (weave * .1, weave * .1, weave)))
    soft = n.noise(1., 3, (13, 13, 30), twist=.6)
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(10, 5), .35, .8), .30), rgb(code), rgb(shade))
    colour = n.mix(n.math("MULTIPLY", n.step(soft, .52, .30), .22), colour, rgb(shade))
    colour = n.mix(n.math("MULTIPLY", n.step(threads, .85, 1.25), .10), colour, rgb(shade))
    colour = n.mix(n.step(n.open(.05), .15, .9), rgb(shade), colour)
    height = n.math("ADD", n.math("MULTIPLY", soft, 1.), n.math("MULTIPLY", threads, .035))
    return colour, n.number(threads, *rough), 0., height, folds


def shell(n):
    """The white helmet, with the stripe of the robot over it."""
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place)
    side = n.math("ABSOLUTE", split.outputs["X"])
    white = n.mix(n.math("MULTIPLY", n.noise(7, 4), .22), rgb("f7f4ec"), rgb("cfcabf"))
    colour = n.mix(n.step(side, .0235, .0245), rgb("ef6f3f"), white)
    line = n.math("MULTIPLY", n.step(side, .0238, .0246), n.step(side, .0268, .0260))
    colour = n.mix(n.math("MULTIPLY", line, .8), colour, rgb("4a5064"))
    chips = n.step(n.math("ADD", n.math("MULTIPLY", n.edge(.004), .3), n.noise(38, 7, rough=.62)), .83, .85)
    colour = n.mix(n.math("MULTIPLY", chips, .6), colour, rgb("7d7a76"))
    colour = n.mix(n.step(n.open(.02), .2, .9), rgb("5b5a5c"), colour)
    return colour, n.number(n.noise(24, 4), .16, .30), 0., n.math("SUBTRACT", n.math("MULTIPLY", n.noise(40, 2), .1), line), .0006


def enamel(n, code, shade, rough=(.18, .32)):
    colour = n.mix(n.math("MULTIPLY", n.noise(16, 4), .3), rgb(code), rgb(shade))
    colour = n.mix(n.step(n.open(.012), .2, .9), rgb("4b3a36"), colour)
    return colour, n.number(n.noise(24, 4), *rough), 0., n.noise(40, 2), .0002


kit.KINDS.update({
    "shell": shell,
    "suit": lambda n: cloth(n, "f1ede3", "a7a49d"),
    "suitGrey": lambda n: cloth(n, "6d7487", "3f4454", 900.),
    "band": lambda n: cloth(n, "ec6a3c", "a8401f", 900., .003),
    "scarf": lambda n: cloth(n, "f06a38", "a63c1c", 420., .006),
    "blanket": lambda n: cloth(n, "48566e", "2a3344", 380., .006),
    "glove": lambda n: cloth(n, "d9d6cd", "8b8982", 900., .003),
    "coral": lambda n: enamel(n, "ee6d3f", "b9482a"),
    "white": lambda n: enamel(n, "f2eee4", "bdb8ad"),
    "teal": lambda n: enamel(n, "1c6a70", "0f4247"),
    "glass": lambda n: (rgb("05070d"), .05, 0., n.noise(3, 1), .00001),
    "seal": lambda n: kit.plain(n, "2c3140", .55),
    "steel": lambda n: kit.metal(n, "c6ccd8", "7b8292", .24),
})


# --- Forms ----------------------------------------------------------------------------------------------------------
def power(value, n):
    return math.copysign(abs(value) ** (2 / n), value)


def oval(a, b, z, y=0., n=2.4, count=36):
    """Around the body at one height: a = half of its width, b = half of its depth."""
    return [(a * power(math.cos(t), n), y + b * power(math.sin(t), n), z) for t in (TAU * i / count for i in range(count))]


def sleeve(k, sizes, kind, count=24):
    """Along the arm. A size is (how far, radius)."""
    k.rings([[(r * math.cos(t), -y, r * math.sin(t)) for t in (TAU * i / count for i in range(count))] for y, r in sizes], kind)


def smooth(path, steps=4):
    """A flowing line through points."""
    line = [path[0]] + list(path) + [path[-1]]
    result = []
    for i in range(len(path) - 1):
        a, b, c, d = line[i:i + 4]
        for j in range(steps):
            f = j / steps
            result.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * f + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * f ** 2 + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * f ** 3)
                                for k in range(3)))
    return result + [path[-1]]


def ribbon(k, path, wide, thick, kind):
    """A flat strip of cloth: its flat side looks to the front."""
    path = smooth(path)
    rings = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        along = kit.unit([b[j] - a[j] for j in range(3)])
        out = (0, -1, 0) if abs(along[1]) < .8 else (0, 0, 1)
        side = kit.unit(kit.cross(along, out))
        flat = kit.cross(side, along)
        w = wide * (1 + .12 * i / len(path))
        rings.append([tuple(p[j] + side[j] * x * w / 2 + flat[j] * z * thick / 2 for j in range(3))
                      for x, z in ((-1, -.5), (-.9, -1), (0, -1.1), (.9, -1), (1, -.5), (1, .5), (.9, 1), (0, 1.1), (-.9, 1), (-1, .5))])
    k.rings(rings, kind)


# --- The helmet: its origin is between the eyes of the player -------------------------------------------------------
BACK, LOW = .076, -.006
WIDE, DEEP, HIGH, ROUND = .163, .180, .170, 2.25
GLASS_WIDE, GLASS_HIGH, GLASS_LOW, GLASS_ROUND = .126, .094, .000, 2.8


def front(x, z):
    left = max(0., 1 - abs(x / WIDE) ** ROUND - abs((z - LOW) / HIGH) ** ROUND)
    return BACK - DEEP * left ** (1 / ROUND)


def on_glass(r, turn, lift):
    x = GLASS_WIDE * r * power(math.cos(turn), GLASS_ROUND)
    z = GLASS_LOW + GLASS_HIGH * r * power(math.sin(turn), GLASS_ROUND)
    return x, front(x, z) - lift, z


def helmet():
    k = Shape()
    rings = []
    for i in range(33):
        t = -math.pi / 2 + math.pi * (i + .15) / 32.3
        x, size = WIDE * power(math.sin(t), ROUND), abs(math.cos(t)) ** (2 / ROUND)
        rings.append([(x, BACK + DEEP * size * power(math.cos(a), ROUND), LOW + HIGH * size * power(math.sin(a), ROUND)) for a in (TAU * j / 48 for j in range(48))])
    k.rings(rings, "shell")
    turns = [TAU * i / 56 for i in range(56)]
    k.rings([[on_glass(r, a, .0035 + .0065 * (1 - r * r)) for a in turns] for r in (.03, .2, .4, .58, .74, .87, .95, 1.)], "glass")
    k.wire([on_glass(1.015, a, .003) for a in turns], .0062, "seal", 10, True)
    k.wire([on_glass(1.10, a, .000) for a in turns], .0036, "steel", 8, True)
    for side in (-1, 1):  # Where the sound comes out, like on the robot
        for profile, kind in (([(.150, .050), (.166, .049), (.172, .044), (.1725, .034)], "coral"), ([(.166, .032), (.176, .031), (.179, .026), (.1795, .002)], "white"), ([(.176, .013), (.1822, .012), (.1828, .001)], "steel")):
            line = [(side * along, radius) for along, radius in profile]
            k.lathe(line if side == 1 else line[::-1], kind, (0, BACK, LOW), "X", 32)
    k.wire([(.150, BACK + .012, .070), (.158, BACK + .016, .105), (.165, BACK + .022, .150), (.170, BACK + .030, .205)], .0032, "steel", 8)
    k.lathe([(.060, .012), (.072, .011), (.080, .007)], "seal", (.151, BACK + .012, 0), "Z", 16)
    k.ball((.1705, BACK + .031, .212), .0125, "coral", "Z", 16)
    k.lathe([(-.196, .104), (-.192, .112), (-.176, .114), (-.170, .112), (-.150, .118)], "steel", (0, BACK - .006, 0), "Z", 40)
    return k.finish("SuitHelmet")


# --- The body: its origin is on the floor ---------------------------------------------------------------------------
NECK = 1.17


def body():
    k = Shape()
    k.rings([oval(a, b, z, y) for z, a, b, y in (
        (.585, .070, .060, .000), (.600, .128, .088, .000), (.640, .150, .104, .002), (.690, .158, .112, .004), (.735, .152, .108, .004),
        (.775, .149, .106, .002), (.815, .158, .113, .000), (.850, .153, .110, .000), (.890, .164, .118, .000), (.930, .160, .115, .000),
        (.975, .172, .121, .000), (1.015, .170, .116, .002), (1.055, .164, .107, .004), (1.090, .146, .096, .006), (1.120, .118, .088, .008), (1.145, .098, .084, .010))], "suit")
    k.rings([oval(a, b, z, .004, 2.4, 40) for z, a, b in ((.724, .154, .110), (.727, .159, .115), (.768, .157, .114), (.771, .152, .109))], "leatherDark")
    k.box(-.030, .030, -.119, -.108, .728, .767, "brass", .003)
    k.box(-.019, .019, -.122, -.117, .737, .758, "leatherDark", .001)
    k.lathe([(1.128, .100), (1.136, .110), (1.158, .112), (1.166, .106), (1.170, .096)], "steel", (0, .010, 0), "Z", 40)
    for side in (-1, 1):
        k.rings([[(side * (.080 + .010 * (.62 - z)) + r * math.cos(t), y + r * 1.04 * math.sin(t), z) for t in (TAU * i / 28 for i in range(28))]
                 for z, r, y in ((.130, .060, .012), (.150, .068, .012), (.190, .074, .010), (.230, .071, .008), (.270, .079, .006), (.320, .077, .004), (.350, .083, .000),
                                 (.385, .078, -.004), (.420, .086, -.004), (.470, .083, -.002), (.520, .090, .000), (.570, .088, .002), (.620, .086, .002), (.640, .070, .002))], "suit")
        k.lathe([(.118, .062), (.122, .071), (.158, .073), (.162, .066)], "suitGrey", (side * .085, .012, 0), "Z", 28)
        boot(k, side * .086)
        k.ball((side * .165, .004, 1.050), .063, "suit", "X", 24)
    chest(k)
    pack(k)
    scarf(k)
    return k.finish("SuitBody")


def boot(k, x):
    rings = []
    for y, wide, low, high in ((.092, .024, .026, .060), (.086, .040, .020, .088), (.060, .050, .018, .122), (.020, .054, .018, .130), (-.020, .054, .018, .118),
                               (-.060, .056, .018, .092), (-.105, .057, .018, .076), (-.140, .050, .019, .064), (-.162, .036, .022, .052), (-.170, .018, .028, .042)):
        middle, half = (low + high) / 2, (high - low) / 2
        rings.append([(x + wide * power(math.cos(t), 2.8), y, middle + half * power(math.sin(t), 2.8)) for t in (TAU * i / 24 for i in range(24))])
    k.rings(rings, "leather")
    k.rings([[(x + (.060 if y > 0 else .062) * grow * power(math.cos(t), 2.6), -.039 + .139 * grow * math.sin(t), z) for t, y in ((TAU * i / 32, math.sin(TAU * i / 32)) for i in range(32))]
             for z, grow in ((.000, .96), (.004, 1.), (.020, 1.), (.024, .97))], "seal")


def chest(k):
    """The box with which the suit is turned on."""
    k.box(-.080, .080, -.176, -.104, .896, .988, "white", .008, 3)
    k.box(-.066, .010, -.1785, -.174, .934, .974, "seal", .002)
    for i, kind in enumerate(("coral", "teal", "brass")):
        k.lathe([(-.186, .001), (-.1855, .0085), (-.182, .0098), (-.170, .0100)], kind, (-.052 + .0255 * i, 0, .913), "Y", 18)
    k.lathe([(-.1815, .001), (-.1812, .018), (-.1835, .0195), (-.1830, .0225), (-.170, .0230)], "brass", (.044, 0, .943), "Y", 28)
    k.box(.0432, .0448, -.1835, -.1805, .943, .957, "coral", .0004, 1)
    for side in (-1, 1):
        k.wire([(side * .058, -.150, .985), (side * .066, -.152, 1.020), (side * .072, -.140, 1.062), (side * .070, -.112, 1.108), (side * .062, -.085, 1.138)], .0105, "seal", 10)
        k.lathe([(.982, .0150), (.996, .0150), (.999, .0120)], "steel", (side * .058, -.150, 0), "Z", 16)


def pack(k):
    """A travel bag, because this is a holiday."""
    k.box(-.142, .142, .112, .250, .760, 1.080, "leather", .022, 4)
    k.box(-.148, .148, .108, .262, .985, 1.092, "leather", .016, 3)
    k.box(-.090, .090, .246, .282, .790, .920, "leather", .012, 3)
    for side in (-1, 1):
        k.box(side * .078 - .010, side * .078 + .010, .256, .270, .900, 1.070, "leatherDark", .002)
        k.box(side * .078 - .014, side * .078 + .014, .266, .274, .955, .980, "brass", .002)
        k.box(min(side * .140, side * .168), max(side * .140, side * .168), .130, .225, .790, .930, "leather", .010, 3)
        ribbon(k, [(side * .092, .118, 1.085), (side * .098, .060, 1.122), (side * .102, .000, 1.118), (side * .106, -.062, 1.085), (side * .110, -.108, 1.020),
                   (side * .116, -.119, .950), (side * .128, -.108, .880), (side * .148, -.070, .825), (side * .160, .000, .800), (side * .150, .080, .800), (side * .130, .120, .800)], .030, .009, "leatherDark")
        k.lathe([(-.012, .0560), (-.011, .0585), (.011, .0585), (.012, .0560)], "leatherDark", (side * .078, .186, 1.140), "X", 24)
    k.lathe([(-.178, .012), (-.180, .030), (-.174, .046), (-.160, .054), (0., .056), (.160, .054), (.174, .046), (.180, .030), (.178, .012)], "blanket", (0, .186, 1.140), "X", 28)


def scarf(k):
    ring = []
    for i in range(48):
        a = TAU * i / 48
        far = .098 + .005 * math.sin(3 * a + .6)
        ring.append((far * 1.08 * math.cos(a), .008 + far * math.sin(a), 1.146 + .007 * math.sin(2 * a + 1.1)))
    k.wire(ring, .0290, "scarf", 14, True)
    k.wire([(p[0] * 1.03, .008 + (p[1] - .008) * 1.03, p[2] - .030 + .004 * math.sin(i * .9)) for i, p in enumerate(ring)], .0210, "scarf", 12, True)
    k.ball((.050, -.108, 1.122), .033, "scarf", "X", 18, 1.1)
    ribbon(k, [(.052, -.126, 1.120), (.060, -.146, 1.075), (.070, -.158, 1.020), (.080, -.170, .960), (.084, -.186, .900), (.080, -.186, .840), (.086, -.172, .800)], .066, .014, "scarf")
    ribbon(k, [(.070, .010, 1.150), (.120, .070, 1.172), (.180, .108, 1.166), (.240, .124, 1.188), (.300, .140, 1.180), (.356, .150, 1.206), (.404, .160, 1.200)], .060, .013, "scarf")


# --- The arms, with their length to the front. Their origin is the joint that they turn around ----------------------
def upper_arm():
    k = Shape()
    sleeve(k, [(-.050, .024), (-.040, .046), (-.015, .060), (.030, .063), (.065, .057), (.090, .062), (.150, .056), (.178, .060), (.215, .054), (.250, .046), (.262, .026)], "suit")
    sleeve(k, [(.108, .058), (.110, .0635), (.138, .0615), (.140, .055)], "band")
    return k.finish("SuitUpperArm")


def forearm():
    k = Shape()
    sleeve(k, [(-.044, .022), (-.036, .042), (-.012, .053), (.030, .056), (.060, .051), (.085, .056), (.130, .050), (.155, .053), (.190, .046), (.200, .040)], "suit")
    sleeve(k, [(.190, .0440), (.192, .0490), (.212, .0490), (.214, .0440)], "steel")
    sleeve(k, [(.210, .0425), (.213, .0455), (.226, .0440), (.228, .0380)], "seal")
    return k.finish("SuitForearm")


def glove():
    """For a hand that holds a controller. The right one: the palm is down, and the thumb is on the left."""
    k = Shape()
    k.rings([[(w * power(math.cos(t), 2.6), -y, h * power(math.sin(t), 2.6) + z) for t in (TAU * i / 24 for i in range(24))]
             for y, w, h, z in ((-.012, .028, .024, 0), (.000, .036, .030, 0), (.030, .042, .028, .001), (.065, .046, .024, .001), (.088, .045, .020, 0), (.096, .036, .013, 0))], "glove")
    for i in range(4):
        x = -.0330 + .0220 * i
        far = (.026, .032, .034, .028)[i]
        k.wire([(x, -.080, .002), (x * 1.04, -.080 - far, .000), (x * 1.04, -.090 - far * 1.5, -.014), (x * 1.02, -.088 - far * 1.5, -.034)], .0118, "glove", 12)
        k.ball((x * 1.02, -.088 - far * 1.5, -.035), .0117, "glove", "Z", 12)
    k.wire([(.030, -.018, -.004), (.052, -.040, -.010), (.060, -.066, -.018), (.054, -.088, -.026)], .0130, "glove", 12)
    k.ball((.0535, -.089, -.0265), .0129, "glove", "Y", 12)
    sleeve(k, [(-.014, .034), (-.012, .0400), (.006, .0395), (.008, .034)], "suitGrey")
    return k.finish("SuitGlove")


# --- The photo: it hangs from the middle of its upper edge, and the picture is on the front --------------------------
CARD_WIDE, CARD_HIGH, ABOVE_CORD, BEND = .400, .345, .008, .012
PICTURE_WIDE, PICTURE_HIGH, MARGIN, STRIPS = .360, .270, .020, 12
STRIP = PICTURE_WIDE / STRIPS
MIDDLE = ABOVE_CORD - MARGIN - PICTURE_HIGH / 2


def bend(x, z):
    """Paper is never flat: its sides come to the front."""
    return -BEND * (x / CARD_WIDE * 2) ** 2 - .005 * ((ABOVE_CORD - z) / CARD_HIGH) ** 2


def save(shape, name, uv):
    data = bpy.data.meshes.new(name)
    shape.to_mesh(data)
    shape.free()
    layer = data.uv_layers.new(name="UVMap")
    for face in data.polygons:
        face.use_smooth = True
        for corner in face.loop_indices:
            layer.data[corner].uv = uv(data.loops[corner].vertex_index, face.index)
    data.materials.append(bpy.data.materials.get("Card") or bpy.data.materials.new("Card"))
    made = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(made)
    print("PROP", name, "triangles", sum(len(p.vertices) - 2 for p in data.polygons), flush=True)
    return made


def card():
    """The back shows bare paper."""
    shape, columns, rows, places = bmesh.new(), 12, 6, []
    for back in (0, 1):
        grid = []
        for j in range(rows + 1):
            line = []
            for i in range(columns + 1):
                x, z = (i / columns - .5) * CARD_WIDE, ABOVE_CORD - j / rows * CARD_HIGH
                line.append(shape.verts.new((x, bend(x, z) + .0009 * back, z)))
                places.append((i / columns, 1 - j / rows, back))
            grid.append(line)
        for j in range(rows):
            for i in range(columns):
                corners = (grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1])
                shape.faces.new(corners if back == 0 else corners[::-1])
    return save(shape, "PhotoCard", lambda v, f: (places[v][0], places[v][1]) if not places[v][2] else (.004 + places[v][0] * .02, .3 + places[v][1] * .3))


def strips():
    """Stuck on by hand, so never quite straight. Each of them apart, around its own middle, and all of them together."""
    made, joined, all_places = [], bmesh.new(), []
    for number in range(STRIPS):
        turn, aside, up, off = math.radians(random.uniform(-.45, .45)), random.uniform(-.0005, .0005), random.uniform(-.0016, .0016), .0007 + .0005 * (number % 2)
        middle = -PICTURE_WIDE / 2 + (number + .5) * STRIP
        shape, places = bmesh.new(), []
        for target, home in ((shape, False), (joined, True)):
            keep = places if not home else all_places
            grid = []
            for j in range(7):
                line = []
                for i in range(3):
                    x, z = (i / 2 - .5) * (STRIP - .0007), (.5 - j / 6) * PICTURE_HIGH
                    a, b = x * math.cos(turn) - z * math.sin(turn) + aside, x * math.sin(turn) + z * math.cos(turn) + up
                    y = bend(middle + a, MIDDLE + b) - off
                    line.append(target.verts.new((middle + a, y, MIDDLE + b) if home else (a, y, b)))
                    keep.append(((number + .012 + i / 2 * .976) / STRIPS, 1 - j / 6))
                grid.append(line)
            for j in range(6):
                for i in range(2):
                    target.faces.new((grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]))
        made.append(save(shape, f"PhotoStrip{number + 1:02}", lambda v, f, p=places: p[v]))
    made.append(save(joined, "PhotoStrips", lambda v, f: all_places[v]))
    return made


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world = bpy.data.worlds.new("World")
    os.makedirs(OUT, exist_ok=True)
    random.seed(12)
    baked = [helmet(), body(), upper_arm(), forearm(), glove()]
    paper = [card()] + strips()
    if os.environ.get("SOLAR_LOOK"):
        import look_photo
        look_photo.show(baked)
    else:
        kit.unwrap(baked, [(baked[:1], 1.35)])
        kit.bake(baked, "Suit", OUT, SIZE, SAMPLES)
        kit.one_material(baked, "Suit")
        kit.export(baked + paper, "Photo", OUT)
