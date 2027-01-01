"""Builds the passport case and the guide's stamp, and bakes their materials into three pictures. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_passport.py -- [size] [samples] [web.glb]
The paper side of the open passport is two halves wide (journal): Inner is next to the keys, Outer folds over it. Their origins are the lines
that they turn around. PassportCover is the same with one half: the passports on the counter, and the one of the guide.
It writes Models/*.fbx and Textures/Passport_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
Sizes are in metres, the front is -Y. The origin of both halves is the middle of the hinge, and the case lies open."""
import math
import os
import random
import sys

import bmesh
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
# The plate and the keys on the right half, with 4.9 mm between everything
PLATE, KEYS = .0706, (.0405, .0052, -.0301, -.0654)


def shell(k, side, WIDE=WIDE):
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
    k.slab(rounded(.1060, .0174, .0036, x, PLATE), .0076, .0056, "enamelTeal", .0008, 2)
    k.frame(rounded(.1100, .0200, .0046, x, PLATE), rounded(.1048, .0160, .0030, x, PLATE), .0076, .0048, "brass", .0006)
    for z in KEYS:
        k.frame(rounded(.1100, .0304, .0060, x, z), rounded(.1052, .0274, .0048, x, z), .0076, .0040, "brass", .0009)
        k.slab(rounded(.1054, .0276, .0048, x, z), .0076, .0070, "hole", .0001, 1, False)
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
    x = -WIDE / 2
    for i in range(4):
        shift = random.uniform(-.0005, .0005)
        k.slab(rounded(.1180, .1560, .0022, x + shift, -.0040 + shift), .0092 - i * .0010, .0083 - i * .0010, "paper", .00018, 1)
    rings(k, x)
    return k.finish("PassportCover")


def rings(k, x):
    """The pages turn on these."""
    for side in (-1, 1):
        ring = [(x + side * .034, .0056 + .0060 * math.sin(a), .0738 + .0072 * math.cos(a)) for a in (2 * math.pi * i / 20 for i in range(20))]
        k.wire(ring, .0011, "brass", 7, True)
        k.box(x + side * .034 - .0065, x + side * .034 + .0065, .0060, .0092, .0755, .0838, "brass", .0008)


def journal():
    """The side with the paper. It is two halves wide, and folds in the middle like the board of a board game. It is made as one tray and
    then cut, so both halves are open where they meet and the paper runs on."""
    k = Shape()
    shell(k, -1, WIDE * 2)
    for i in range(4):
        shift = random.uniform(-.0004, .0004)
        k.slab(rounded(WIDE * 2 - .0180, .1580, .0022, -WIDE + shift, -.0040 + shift), .0092 - i * .0010, .0083 - i * .0010, "paper", .00018, 1)
    halves = [half_of(k, name, side) for name, side in (("PassportInner", 1), ("PassportOuter", -1))]
    k.mesh.free()
    for (half, side) in zip(halves, (1, -1)):
        rings(half, -WIDE + side * WIDE / 2)
        # In both rims a hinge
        for up in (1, -1):
            z, x = up * (HIGH / 2 - .0040), -WIDE + side * .0058
            half.box(x - .0044, x + .0044, -.0009, .0010, z - .0026, z + .0026, "brass", .0006)
            half.screw(x + side * .0008, z, -.0009, .0011)
            if side > 0:
                half.lathe([(-.0030, .0009), (-.0026, .0016), (.0026, .0016), (.0030, .0009)], "brass", (-WIDE, -.0006, z), "Z", 12)
    inner, outer = halves
    # Closed, this is the front. Brass on its loose corners, and the button of the lock
    for up in (1, -1):
        x, z = -WIDE + .0012, up * (HIGH / 2 - .0012)
        corner = [(x, z), (x + .0170, z), (x, z - up * .0170)]
        inner.slab(soften(corner if up > 0 else corner[::-1], .0030), DEEP + .0007, DEEP - .0002, "brass", .0004, 2)
        inner.ball((x + .0050, DEEP + .0007, z - up * .0050), .0016, "brass", "Y", 10, .5)
    inner.slab(rounded(.0110, .0240, .0030, -WIDE + .0068, 0), DEEP + .0008, DEEP - .0002, "brass", .0004, 2)
    inner.ball((-WIDE + .0068, DEEP + .0012, 0), .0036, "brass", "Y", 14, .6)
    outer.mesh.verts.ensure_lookup_table()
    for vert in outer.mesh.verts:
        vert.co.x += WIDE
    return inner.finish("PassportInner"), outer.finish("PassportOuter")


def half_of(whole, name, side):
    """What is at the right (1) or at the left (-1) of the fold, closed where it was cut."""
    k = Shape()
    k.mesh, k.kinds = whole.mesh.copy(), whole.kinds[:]
    everything = k.mesh.verts[:] + k.mesh.edges[:] + k.mesh.faces[:]
    cut = bmesh.ops.bisect_plane(k.mesh, geom=everything, dist=1e-7, plane_co=(-WIDE + side * .00015, 0, 0), plane_no=(1, 0, 0),
                                 clear_inner=side > 0, clear_outer=side < 0)["geom_cut"]
    bmesh.ops.holes_fill(k.mesh, edges=[part for part in cut if isinstance(part, bmesh.types.BMEdge)], sides=0)
    return k


def sign():
    """The photo in the passport hangs on a clip, and below it is a board with an arrow point: that is something to press."""
    k = Shape()
    w, h, point = .0820, .0226, .0110
    k.slab(soften([(-w / 2, -h / 2), (w / 2 - point, -h / 2), (w / 2, 0), (w / 2 - point, h / 2), (-w / 2, h / 2)], .0018), .0032, 0, "paintTeal", .0009, 3)
    k.screw(-w / 2 + .0052, 0, 0, .0016)
    return k.finish("PassportSign")


def clip():
    k = Shape()
    path = [(-.0042, -.010), (-.0042, .006), (-.0030, .0088), (0, .0100), (.0030, .0088), (.0042, .006), (.0042, -.0090), (.0033, -.0112),
            (.0014, -.0122), (-.0006, -.0112), (-.0014, -.0090), (-.0014, .0030), (0, .0046), (.0014, .0030), (.0014, -.0050)]
    k.wire([(x * .82, 0, z * .82) for x, z in soften(path, .0012)][4:-4], .00065, "brass", 6)
    return k.finish("PassportClip")


def flag():
    """A strip of paper on a photo that nobody has looked at yet."""
    k = Shape()
    w, h = .0340, .0118
    k.slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 - .0030, 0), (w / 2, h / 2), (-w / 2, h / 2)], .0005, 0, "flag", .00015, 1)
    return k.finish("PassportFlag")


def key(name, kind):
    k = Shape()
    k.slab(rounded(.1030, .0254, .0044), .0072, -.0024, kind, .0030, 4, False)
    return k.finish(name)


def blank():
    """Closes the second hole while there is no choice to make there."""
    k = Shape()
    k.slab(rounded(.1048, .0270, .0046), .0076, .0046, "brass", .0008, 2)
    for i in (-1, 1):
        k.screw(i * .0450, 0, .0046, .0022)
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
kit.KINDS["flag"] = lambda n: kit.board(n, "f08a5d", "c4603a")
kit.KINDS["leatherTeal"] = lambda n: kit.leather(n, "0f474c", "4f8f8b")
keys = [key("PassportKeyMain", "keyCoral"), key("PassportKey", "keyCream")]
parts = {"PassportCase": [right_half(), left_half(), *journal(), *keys, blank(), sign(), clip(), flag()], "WorldStamp": [stamp()]}
everything = [thing for things in parts.values() for thing in things]
# On the counter and in the hands of the guide it is small or far away
small = [thing for thing in parts["PassportCase"] if thing.name == "PassportCover"]
kit.unwrap(everything, [(keys, 1.25), (small, .6), (parts["WorldStamp"], .8)])
kit.bake(everything, "Passport", TEXTURES, SIZE, SAMPLES)
kit.one_material(everything, "Passport")
for file, things in parts.items():
    kit.export(things, file, OUT)
if len(ARGS) > 2:
    kit.choose(everything)
    bpy.ops.export_scene.gltf(filepath=ARGS[2], export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True)
