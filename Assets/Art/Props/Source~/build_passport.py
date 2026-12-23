"""Builds the passport case and the guide's stamp, and bakes their materials into three pictures. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_passport.py -- [size] [samples] [web.glb]
It writes Models/*.fbx and Textures/Passport_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
Sizes are in metres, the front is -Y. The origin of both halves is the middle of the hinge, and the case lies open."""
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

WIDE, HIGH, DEEP = .138, .186, .013  # One half. The rims touch at y = 0 when the case is closed.
FLOOR = .0095
KEYS = (.0450, .0090, -.0270, -.0630)


def shell(k, side):
    """A hard tray, covered with leather that is sewn on. `side` is 1 for the right half and -1 for the left."""
    x = side * WIDE / 2
    k.slab(rounded(WIDE, HIGH, .011, x, 0), DEEP, FLOOR, "leatherTeal", .0016, 3)  # Rounding of both sides together must stay below the thickness
    k.frame(rounded(WIDE, HIGH, .011, x, 0), rounded(WIDE - .014, HIGH - .014, .0055, x, 0), FLOOR + .0012, .0002, "leatherTeal", .0016)
    k.slab(rounded(WIDE - .0142, HIGH - .0142, .0055, x, 0), FLOOR + .0004, FLOOR - .0004, "lining", .0002, 1, False)
    # Thread along the rim and along the outside
    for y, inside in ((-.0001, .0035), (DEEP + .0001, .0065)):
        line = rounded(WIDE - inside * 2, HIGH - inside * 2, .0075, x, 0, 4)
        length = [math.dist(a, line[(i + 1) % len(line)]) for i, a in enumerate(line)]
        steps = round(sum(length) / .0056)
        for s in range(steps):
            points = []
            for part in (.14, .86):
                along, i = (s + part) / steps * sum(length), 0
                while along > length[i]:
                    along -= length[i]
                    i += 1
                a, b = line[i], line[(i + 1) % len(line)]
                points.append((a[0] + (b[0] - a[0]) * along / length[i], y, a[1] + (b[1] - a[1]) * along / length[i]))
            k.wire(points, .00042, "thread", 4)
    # Brass on the two outer corners
    for up in (1, -1):
        cx, cz, r = side * (WIDE - .011), up * (HIGH / 2 - .011), .0117
        arc = [(cx + side * r * math.cos(a), cz + up * r * math.sin(a)) for a in (math.pi / 2 * i / 6 for i in range(7))]
        outline = [(cx + side * r, cz - up * .010)] + arc + [(cx - side * .010, cz + up * r)]
        if side * up < 0:
            outline.reverse()
        k.slab(outline, DEEP + .0007, -.0006, "brass", .0009, 2)
        for y in (-.0006, DEEP + .0007):
            k.ball((cx - side * .0002, y, cz - up * .0002), .0016, "brass", "Y", 10, .5)


def right_half():
    k = Shape()
    shell(k, 1)
    x = WIDE / 2
    k.slab(rounded(WIDE - .0150, HIGH - .0150, .005, x, 0), FLOOR, .0074, "woodDark", .0010, 2, False)
    # Enamel plate that says where you are
    k.slab(rounded(.1140, .0200, .004, x, .0757), .0076, .0056, "enamelTeal", .0008, 2)
    k.frame(rounded(.1180, .0230, .005, x, .0757), rounded(.1125, .0185, .0032, x, .0757), .0076, .0048, "brass", .0006)
    for z in KEYS:
        k.frame(rounded(.1212, .0344, .0065, x, z), rounded(.1162, .0312, .0052, x, z), .0076, .0040, "brass", .0009)
        k.slab(rounded(.1164, .0314, .0052, x, z), .0076, .0070, "hole", .0001, 1, False)
    # Hinge
    for i in range(7):
        z = (i - 3) * .0245
        k.lathe([(-.0116, .0018), (-.0112, .0027), (.0112, .0027), (.0116, .0018)], "brass", (0, .0001, z), "Z", 12)
    # Lug of the lock
    k.box(WIDE - .0016, WIDE + .0032, .0010, .0075, -.0110, .0110, "brass", .0010)
    k.wire([(WIDE + .0014, .0012, -.0055), (WIDE + .0014, -.0035, -.0055), (WIDE + .0014, -.0050, -.0035), (WIDE + .0014, -.0050, .0035),
            (WIDE + .0014, -.0035, .0055), (WIDE + .0014, .0012, .0055)], .0011, "brass", 7)
    return k.finish("PassportCase")


def left_half():
    k = Shape()
    shell(k, -1)
    k.box(-WIDE - .0032, -WIDE + .0016, .0010, .0100, -.0110, .0110, "brass", .0010)
    k.ball((-WIDE - .0032, .0058, 0), .0036, "brass", "X", 14, .6)
    # The pad of paper, and the two rings that it turns on
    x = -WIDE / 2
    for i in range(4):
        shift = random.uniform(-.0005, .0005)
        k.slab(rounded(.1180, .1560, .0022, x + shift, -.0040 + shift), .0092 - i * .0010, .0083 - i * .0010, "paper", .00018, 1)
    for side in (-1, 1):
        ring = [(x + side * .034, .0058 + .0068 * math.sin(a), .0738 + .0072 * math.cos(a)) for a in (2 * math.pi * i / 20 for i in range(20))]
        k.wire(ring, .0011, "brass", 7, True)
        k.box(x + side * .034 - .0065, x + side * .034 + .0065, .0060, .0092, .0755, .0838, "brass", .0008)
    return k.finish("PassportCover")


def key(name, kind):
    k = Shape()
    k.slab(rounded(.1140, .0292, .0048), .0072, -.0024, kind, .0032, 4, False)
    return k.finish(name)


def blank():
    """Closes the second hole while there is no choice to make there."""
    k = Shape()
    k.slab(rounded(.1158, .0308, .0050), .0076, .0046, "brass", .0008, 2)
    for i in (-1, 1):
        k.screw(i * .0500, 0, .0046, .0024)
    return k.finish("PassportBlank")


def stamp():
    """The guide holds it by the handle. Origin: the middle of the rubber."""
    k = Shape()
    k.lathe([(0, .0278), (-.0004, .0284), (-.0040, .0284)], "rubber", (0, 0, 0), "Y", 32)
    k.lathe([(-.0040, .0290), (-.0052, .0304), (-.0120, .0304), (-.0142, .0288), (-.0150, .0180), (-.0185, .0100), (-.0290, .0078), (-.0400, .0088),
             (-.0470, .0135), (-.0550, .0160), (-.0640, .0140), (-.0690, .0080), (-.0702, .0020)], "woodHandle", (0, 0, 0), "Y", 32)
    k.lathe([(-.0158, .0182), (-.0170, .0186), (-.0182, .0150)], "brass", (0, 0, 0), "Y", 28)
    return k.finish("WorldStamp")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(11)
kit.KINDS["lining"] = lambda n: kit.board(n, "b8543a", "7a2f1f")
kit.KINDS["paper"] = lambda n: kit.board(n, "ecd8ac", "b08a55")
kit.KINDS["thread"] = lambda n: kit.plain(n, "e9d3a0", .85)
kit.KINDS["leatherTeal"] = lambda n: kit.leather(n, "0f474c", "4f8f8b")
parts = {"PassportCase": [right_half(), left_half(), key("PassportKeyMain", "keyCoral"), key("PassportKey", "keyCream"), blank()], "WorldStamp": [stamp()]}
everything = [thing for things in parts.values() for thing in things]
kit.unwrap(everything, [(parts["PassportCase"][2:4], 1.25), (parts["WorldStamp"], .8)])
kit.bake(everything, "Passport", TEXTURES, SIZE, SAMPLES)
kit.one_material(everything, "Passport")
for file, things in parts.items():
    kit.export(things, file, OUT)
if len(ARGS) > 2:
    kit.choose(everything)
    bpy.ops.export_scene.gltf(filepath=ARGS[2], export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True)
