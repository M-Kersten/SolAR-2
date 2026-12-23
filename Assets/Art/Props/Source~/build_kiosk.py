"""Builds the travel kiosk and the settings box, and bakes their materials into three pictures. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_kiosk.py -- [size] [samples] [web.glb]
It writes Models/*.fbx and Textures/Kiosk_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
Sizes are in metres, the front is -Y. The kiosk's origin is the front of the counter top, in the middle."""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import prop_kit as kit
from prop_kit import Shape, rounded, soften

OUT = os.path.join(HERE, "..", "Models")
TEXTURES = os.path.join(HERE, "..", "Textures")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 2048
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32


# --- Kiosk --------------------------------------------------------------------------------------------------------
def kiosk():
    k = Shape()
    k.box(-.53, .53, -.045, .165, -.028, 0, "woodX", .0065, 3)  # Counter top
    k.box(-.49, .49, -.014, .004, -.046, -.029, "paintSand", .003)
    planks = 9
    for i in range(planks):  # Front boards, each a little different in height
        x = -.485 + i * .97 / planks
        k.box(x + .0008, x + .97 / planks - .0008, random.uniform(0, .0012), .014, -.35, -.032, "paintTeal", .0024)
    k.box(-.48, .48, .013, .016, -.345, -.032, "hole", .0004, 1)
    k.box(-.497, .497, -.013, .003, -.352, -.306, "paintSand", .003)
    for s in (-1, 1):
        for i in range(3):  # Sides
            k.box(*sorted((s * .472, s * .487)), .016 + i * .122, .1365 + i * .122, -.35, -.029, "paintTeal", .0024)
        k.box(*sorted((s * .448, s * .482)), .004, .038, -.001, .590, "woodZ", .004, 3)  # Front posts, on the counter
        k.box(*sorted((s * .452, s * .486)), .350, .384, -.35, .792, "woodZ", .004)
        k.box(*sorted((s * .456, s * .478)), .036, .352, .596, .620, "woodX", .003)
        for z in (.012, .578):
            k.frame(rounded(.044, .016, .002, s * .465, z), rounded(.0345, .0165, .0005, s * .465, z), .010, .0005, "brass", .0008)
        for x, z in ((s * .484, -.329), (s * .30, -.329)):
            k.screw(x, z, -.013, .0045)
        k.wire([(s * .465, .012, .606), (s * .470, -.075, .630), (s * .475, -.158, .643)], .0045, "iron", 8)  # Arms of the awning
        k.wire([(s * .19, -.045, -.012), (s * .19, -.052, -.012), (s * .19, -.054, -.018), (s * .19, -.053, -.023)], .0016, "brass", 6)
    k.box(-.47, .47, .016, .372, -.352, -.340, "woodDark", .002, 1)
    for i in range(8):  # Back wall
        x = -.452 + i * .904 / 8
        k.box(x + .0008, x + .113 - .0008, .370, .384, -.35, .775, "paintDeep", .0022)
    k.box(-.484, .484, .002, .042, .590, .628, "woodX", .004, 3)  # Beam above the opening
    k.lathe([(-.440, .003), (-.4385, .0058), (.4385, .0058), (.440, .003)], "brass", (0, -.130, .560), sides=14)  # Rail: everything that comes down hangs here
    for x in (-.425, -.142, .142, .425):
        k.wire([(x, .006, .612), (x, -.090, .608), (x, -.124, .598), (x, -.130, .584), (x, -.130, .562)], .0034, "brass", 8)
        k.ball((x, -.130, .560), .0088, "brass", "X", 12)
    k.box(-.261, -.239, .040, .372, .632, .652, "woodDark", .002)  # The lamp hangs here
    # Shelf with luggage and rolled posters
    k.box(.02, .43, .235, .371, .226, .240, "woodX", .003)
    for x in (.06, .39):
        k.wire([(x, .366, .165), (x, .300, .180), (x, .250, .224)], .004, "iron", 8)
    suitcase(k, .045, .265, .255, .350, .240, .372, "leather")
    suitcase(k, .075, .235, .262, .345, .3725, .470, "leatherDark")
    for x, z in ((.312, .2625), (.358, .2625), (.335, .302)):
        k.lathe([(-.055, .0215), (-.0545, .0222), (.050, .0222), (.0505, .0215)], "roll", (x, .300, z), "Y", 18)
        k.lathe([(-.0560, .008), (-.0552, .0085)], "hole", (x, .300, z), "Y", 12)
    # Framed poster on the wall
    k.frame(rounded(.196, .212, .004, -.25, .500), rounded(.170, .186, .001, -.25, .500), .370, .356, "woodDark", .003)
    k.slab(rounded(.174, .190, .001, -.25, .500), .3695, .3670, "card", .0002, 1, False)
    # Name board on two iron legs
    for x in (-.19, .19):
        k.wire([(x, .020, .62), (x, .004, .70), (x, -.010, .76), (x, -.012, .84)], .0055, "iron", 8)
    k.slab(rounded(.56, .130, .020, 0, .812), -.017, -.0225, "enamelTeal", .0018, 2)
    k.frame(rounded(.56, .130, .020, 0, .812), rounded(.540, .110, .012, 0, .812), -.019, -.0245, "enamelSand", .0012)
    for x in (-.19, .19):
        for z in (.763, .861):
            k.screw(x, z, -.0225, .0042)
    return k.finish("KioskBody")


def suitcase(k, x0, x1, y0, y1, z0, z1, kind):
    k.box(x0, x1, y0, y1, z0, z1, kind, .008, 3)
    middle = (y0 + y1) / 2
    k.box(x0 - .0012, x1 + .0012, middle - .0022, middle + .0022, z0 + .001, z1 + .0012, "brass", .001, 1)
    for x in (x0 + .012, x1 - .012):
        for z in (z0 + .012, z1 - .012):
            k.box(x - .013, x + .013, y0 - .0014, y0 + .008, z - .013, z + .013, "brass", .0012, 1)
            k.screw(x, z, y0 - .0012, .0024, "brass", False)
    centre = (x0 + x1) / 2
    k.wire([(centre + .030 * math.cos(a), middle, z1 + .014 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))], .0042, "leatherDark", 8)


def awning():
    k = Shape()
    rings, back = [], .0022
    for i in range(67):
        x = -.55 + 1.1 * i / 66
        wave = math.cos(2 * math.pi * x / .1)
        line = []
        for j in range(8):
            t = j / 7
            line.append((.372 - .544 * t, .802 - .155 * t - .016 * math.sin(math.pi * t) + .0022 * wave * math.sin(math.pi * min(1, t * 1.2))))
        drop = .040 + .024 * abs(math.cos(math.pi * x / .1)) ** .7
        line += [(-.1755, .6445 - .002), (-.1765 + .001 * wave, .6445 - drop * .45), (-.1745 + .002 * wave, .6445 - drop)]
        under = [(y + (back if j >= 8 else 0), z - (back if j < 8 else 0)) for j, (y, z) in enumerate(line)]
        under[7] = (line[7][0] + back, line[7][1] - back)
        rings.append([(x, y, z) for y, z in line + under[::-1]])
    k.rings(rings, "awning")
    return k.finish("KioskAwning")


def legs():
    """The legs stretch until the counter has the right height. The feet do not. Origin of the legs: the top."""
    wood, feet = Shape(), Shape()
    for x in (-.463, .463):
        for y in (.033, .362):
            wood.box(x - .016, x + .016, y - .016, y + .016, -.6, 0, "woodZ", .003)
            feet.lathe([(0, .018), (.002, .0225), (.012, .0235), (.018, .0265), (.036, .0265), (.040, .0245)], "brass", (x, y, 0), "Z", 18)
    return [wood.finish("KioskLegs"), feet.finish("KioskFeet")]


def lamp():
    """Origin: the hook. The bulb is a part of its own, because it gives light."""
    shade, bulb = Shape(), Shape()
    shade.wire([(0, 0, 0), (0, 0, -.045)], .0020, "hole", 6)
    shade.lathe([(-.041, .006), (-.043, .012), (-.055, .0135), (-.058, .016), (-.074, .031), (-.092, .057), (-.095, .0605),
                 (-.0965, .0605), (-.0955, .058), (-.093, .0545), (-.076, .029), (-.066, .017)], "brass", (0, 0, 0), "Z", 28)
    bulb.ball((0, 0, -.083), .0155, "bulb", "Z", 16)
    return [shade.finish("KioskLamp"), bulb.finish("KioskBulb")]


def sign_lamps():
    """Two curved lamps over the name board. They light the front, so everything can be read in a dark room. Origin: the kiosk's."""
    lamps, bulbs = Shape(), Shape()
    tilt, tip = math.radians(20), (-.262, .902)
    for s in (-1, 1):
        def turned(shape, first):
            shape.mesh.verts.ensure_lookup_table()
            for v in shape.mesh.verts[first:]:
                x, y, z = v.co
                v.co = (x + s * .236, tip[0] + y * math.cos(tilt) - z * math.sin(tilt), tip[1] + y * math.sin(tilt) + z * math.cos(tilt))
        lamps.lathe([(.8755, .0125), (.8790, .0125), (.8815, .0085)], "brass", (s * .19, -.0165, 0), "Z", 16)
        lamps.wire([(s * .19, -.0165, .876), (s * .191, -.020, .915), (s * .196, -.042, .950), (s * .205, -.085, .972), (s * .215, -.140, .974),
                    (s * .226, -.200, .955), (s * .233, -.240, .928), (s * .236, -.262, .902)], .0046, "iron", 8)
        first = len(lamps.mesh.verts)
        lamps.lathe([(.004, .008), (.002, .0125), (-.012, .0135), (-.015, .016), (-.028, .029), (-.043, .049), (-.0455, .0515),
                     (-.0468, .0515), (-.0458, .049), (-.0435, .0465), (-.030, .027), (-.022, .016)], "enamelTeal", (0, 0, 0), "Z", 26)
        turned(lamps, first)
        first = len(bulbs.mesh.verts)
        bulbs.ball((0, 0, -.036), .0135, "bulb", "Z", 14)
        turned(bulbs, first)
    return [lamps.finish("KioskSignLamps"), bulbs.finish("KioskSignBulbs")]


def bell():
    base, button = Shape(), Shape()
    base.lathe([(0, .0500), (.0025, .0530), (.0095, .0530), (.0130, .0495), (.0135, .030)], "woodHandleZ", (0, 0, 0), "Z", 32)
    base.lathe([(.013, .012), (.019, .012), (.0195, .010)], "brass", (0, 0, 0), "Z", 14)
    base.lathe([(.0205, .0420), (.0195, .0450), (.0215, .0462), (.0240, .0450), (.0350, .0425), (.0460, .0350), (.0535, .0235), (.0570, .0110), (.0578, .004)],
               "brass", (0, 0, 0), "Z", 32)
    base.lathe([(.0570, .0085), (.0600, .0085), (.0610, .0070)], "brass", (0, 0, 0), "Z", 16)
    button.lathe([(-.006, .0042), (.0060, .0042), (.0066, .0088), (.0100, .0100), (.0125, .0085), (.0137, .004)], "brass", (0, 0, 0), "Z", 20)
    return [base.finish("Bell"), button.finish("BellButton")]


def card():
    """It hangs in front of the keys until the guide takes it away. Origin: the middle of the card."""
    k = Shape()
    k.slab(soften([(.262, -.066), (.262, .066), (-.262, .066), (-.262, -.066)], .005), .0011, -.0011, "card", .0005, 2)
    for x in (-.19, .19):
        ring = [[(x + math.cos(a) * r, .052 + math.sin(a) * r) for a in (2 * math.pi * i / 16 for i in range(16))] for r in (.0075, .0036)]
        k.frame(*ring, -.0008, -.0017, "washer", .0003)
        k.slab(ring[1], -.0008, -.0012, "hole", .0001, 1, False)
        k.wire([(x - .001, -.0022, .051), (x - .005, -.0010, .066), (x - .002, .008, .0815), (x + .003, .008, .0815), (x + .005, -.0010, .066), (x + .001, -.0022, .051)], .0012, "twine", 5)
    return k.finish("RingCard")


def passport():
    k = Shape()
    k.slab(rounded(.090, .126, .004), .0034, -.0034, "card", .0004, 1)
    for y in (.0034, -.0050):
        k.slab(rounded(.094, .130, .006), y + .0016, y, "leatherTeal", .0006, 2)
    k.box(-.0485, -.0450, -.0050, .0050, -.065, .065, "leatherTeal", .0012)
    return k.finish("Passport")


# --- Settings box -------------------------------------------------------------------------------------------------
TOP = -.066  # Upper edge of the enamel plate. The origin is the rail or rod that the box hangs on.


def settings_box():
    k = Shape()
    k.slab(rounded(.540, .448, .020, 0, -.276), .030, 0, "woodDark", .006, 4)
    k.slab(rounded(.506, .306, .012, 0, TOP - .153), .0006, -.0026, "enamelTeal", .0011, 2)
    for x in (-.241, .241):
        for z in (TOP - .012, TOP - .294):
            k.screw(x, z, -.0026, .0040)
    long, short = (.378, .0745), (.182, .0745)
    for x, z, (w, h) in ((.044, TOP - .100, long), (.142, TOP - .180, short), (.142, TOP - .260, short)):
        k.frame(rounded(w, h, .012, x, z), rounded(w - .0125, h - .0125, .0085, x, z), -.0015, -.0078, "brass", .0015)
        k.slab(rounded(w - .0125, h - .0125, .0085, x, z), -.0020, -.0032, "hole", .0001, 1, False)
    for x in (-.1195, .1195):
        z = TOP - .366
        k.frame(rounded(.231, .088, .018, x, z), rounded(.2175, .0745, .0135, x, z), .002, -.0055, "brass", .0016)
        k.slab(rounded(.2175, .0745, .0135, x, z), .001, -.0004, "hole", .0001, 1, False)
    for x in (-.258, .258):
        k.screw(x, -.488, 0, .0036)
    for x in (-.185, .185):  # Two leather straps around the rail
        path = [(-.0030, -.098), (-.0034, -.058), (-.0060, -.046), (-.0108, -.012)]
        path += [(-.0112 * math.cos(a), .0112 * math.sin(a)) for a in (math.pi * i / 8 for i in range(9))]
        path += [(.0108, -.012), (.0290, -.046), (.0320, -.054), (.0320, -.098)]
        rings = []
        for i, (y, z) in enumerate(path):
            before, after = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            size = math.hypot(after[0] - before[0], after[1] - before[1])
            ny, nz = -(after[1] - before[1]) / size * .0013, (after[0] - before[0]) / size * .0013
            rings.append([(x - .014, y + ny, z + nz), (x + .014, y + ny, z + nz), (x + .014, y - ny, z - nz), (x - .014, y - ny, z - nz)])
        k.rings(rings, "leather")
        k.frame(rounded(.040, .026, .005, x, -.074), rounded(.030, .016, .002, x, -.074), -.0032, -.0062, "brass", .0010)
        k.box(x - .0014, x + .0014, -.0072, -.0044, -.084, -.064, "brass", .0008, 1)
    return k.finish("SettingsBox")


def sound_key():
    k = Shape()
    k.slab(rounded(.0700, .0590, .0065), -.002, -.0190, "keyCream", .0048, 4, False)
    return k.finish("SoundKey")


def rocker():
    """A key with two halves. It turns around its middle, and one half always lies lower than the other."""
    k, rings = Shape(), []
    half, high = .0830, .0295
    spots = [-half, -half + .0012, -half + .0042, -half + .009, -.055, -.028, -.010, 0]
    for x in spots + [-v for v in spots[-2::-1]]:
        edge = max(0, 1 - (half - abs(x)) / .009)
        inside = .009 * (1 - math.sqrt(max(0, 1 - edge * edge)))
        front = -.0125 - .0085 * (abs(x) / half) ** 1.25 + inside * .9
        h = high - inside * .55
        corner = .0050
        ring = [(.011, -h), (front + corner, -h)]
        ring += [(front + corner * (1 - math.sin(a)), -h + corner * (1 - math.cos(a))) for a in (math.pi / 2 * i / 4 for i in range(1, 5))]
        ring += [(y, -z) for y, z in ring[::-1]]
        rings.append([(x, y, z) for y, z in ring])
    k.rings(rings, "keyCream")
    return k.finish("RockerKey")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(7)
kit.KINDS["woodHandleZ"] = lambda n: kit.wood(n, "X", "9c6232", "4e2b14", rough=(.24, .38))
parts = {"Kiosk": [kiosk(), awning(), *legs(), *lamp(), *sign_lamps()], "Bell": bell(), "RingCard": [card()], "Passport": [passport()],
         "SettingsBox": [settings_box(), sound_key(), rocker()]}
everything = [thing for things in parts.values() for thing in things]
near = parts["SettingsBox"] + parts["Bell"] + parts["RingCard"] + parts["Passport"]
kit.unwrap(everything, [(near, 1.7), (parts["Kiosk"][2:4], .7)])
kit.bake(everything, "Kiosk", TEXTURES, SIZE, SAMPLES)
kit.one_material(everything, "Kiosk")
for file, things in parts.items():
    kit.export(things, file, OUT)
if len(ARGS) > 2:
    kit.choose(everything)
    bpy.ops.export_scene.gltf(filepath=ARGS[2], export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True)
