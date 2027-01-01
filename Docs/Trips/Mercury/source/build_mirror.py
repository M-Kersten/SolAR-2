"""Builds what the player and Mariner 10 use in the game "Light in the dark": the travel mirror of the robot, and the photos with
their pegs. Run it from this folder, after the photos of build_dark.py:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_mirror.py -- [size] [samples]
It writes ../models/Mirror.fbx with Mirror_{Color,Surface,Normal}.png, for everything but the glass and the photos.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The front is -Y, and the mirror stands upright in the hand."""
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
from prop_kit import Shape  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 1024
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
TAU = 2 * math.pi

kit.KINDS["woodGrip"] = lambda n: kit.wood(n, "Z", "9c6232", "4e2b14", rough=(.24, .38))
kit.KINDS["silver"] = lambda n: kit.metal(n, "c9c6bd", "6f6a60", .22)

# The mirror swings in a fork. This is how high that is above the middle of the grip
PIVOT = .1255
FORK = .0715

# A photo with its white edge, and how far it bends towards the player at its sides
PHOTO_WIDE, PHOTO_HIGH, PHOTO_BEND = .300, .226, .013
PHOTOS = ("Flake", "Rock", "Ice")


def circle(radius, count, y=0., z=0.):
    return [(radius * math.sin(i / count * TAU), y, z + radius * math.cos(i / count * TAU)) for i in range(count)]


def grip():
    k = Shape()
    k.lathe([(-.066, .0040), (-.064, .0088), (-.058, .0108), (-.046, .0112), (-.030, .0096), (-.010, .0104), (.012, .0116), (.028, .0106), (.037, .0088), (.040, .0080)], "woodGrip", (0, 0, 0), "Z", 22)
    k.lathe([(-.0480, .0106), (-.0476, .0121), (-.0424, .0121), (-.0420, .0106)], "keyCoral", (0, 0, 0), "Z", 22)
    k.lathe([(-.0720, .0030), (-.0712, .0070), (-.0680, .0100), (-.0620, .0108), (-.0600, .0100)], "brass", (0, 0, 0), "Z", 22)
    k.lathe([(.0350, .0092), (.0356, .0108), (.0400, .0108), (.0412, .0088), (.0440, .0078), (.0500, .0088), (.0530, .0070), (.0560, .0050), (.0565, .0010)], "brass", (0, 0, 0), "Z", 22)
    bend = [(FORK * math.cos(a), 0, PIVOT + FORK * math.sin(a)) for a in (math.radians(180 + 180 * i / 30) for i in range(31))]
    k.wire(bend, .0033, "brass", 8)
    for side in (-1, 1):  # What the mirror hangs on, with a knob to turn it
        k.lathe([(-.0060, .0028), (-.0058, .0052), (.0010, .0052), (.0014, .0040), (.0030, .0040), (.0034, .0066), (.0085, .0070), (.0098, .0058), (.0100, .0010)][::side],
                "brass", (side * FORK, 0, PIVOT), "X", 14) if side == 1 else k.lathe(
            [(-.0100, .0010), (-.0098, .0058), (-.0085, .0070), (-.0034, .0066), (-.0030, .0040), (-.0014, .0040), (-.0010, .0052), (.0058, .0052), (.0060, .0028)],
            "brass", (side * FORK, 0, PIVOT), "X", 14)
    k.loop((0, 0, -.0775), .0052, .0062, .0013, "brass")  # A strap, so nobody drops it into a crater
    strap = [(.0022 * math.sin(i / 26 * TAU * 2), .016 * math.sin(i / 26 * TAU), -.1085 + .0265 * math.cos(i / 26 * TAU)) for i in range(26)]
    k.wire(strap, .0021, "leather", 6, True)
    return k.finish("MirrorGrip")


def disc():
    """Its origin is where it hangs. The player mostly sees its back, because the light goes away from them."""
    k = Shape()
    k.lathe([(-.0045, .0020), (-.0045, .0588), (.0010, .0600), (.0060, .0585), (.0092, .0520), (.0112, .0400), (.0120, .0220), (.0122, .0010)], "enamelTeal", (0, 0, 0), "Y", 56)
    k.wire(circle(.0610, 56, .0002), .0046, "brass", 8, True)
    k.wire(circle(.0500, 56, .0098), .0011, "brass", 5, True)
    for i in range(16):  # The Sun, in brass
        turn, far = i / 16 * TAU, .0440 if i % 2 == 0 else .0325
        wide = .0050 if i % 2 == 0 else .0036
        line = [(-wide, .0190), (wide, .0190), (0, far)]
        rings = []
        for lift, inside in ((-.0010, 0), (.0008, 0), (.0021, .0011)):
            ring = []
            for x, z in kit.shrink(line, inside):
                r = math.hypot(x, z)
                y = .0122 - .0012 * (r / .040) ** 3 + lift  # On the round back
                ring.append((x * math.cos(turn) + z * math.sin(turn), y, -x * math.sin(turn) + z * math.cos(turn)))
            rings.append(ring)
        k.rings(rings, "brass")
    k.lathe([(.0110, .0168), (.0150, .0160), (.0172, .0125), (.0184, .0070), (.0188, .0010)], "brass", (0, 0, 0), "Y", 28)
    return k.finish("MirrorDisc")


def glass():
    """Its own shader shows what a mirror would really show there."""
    shape = bmesh.new()
    middle = shape.verts.new((0, -.0052, 0))
    edge = [shape.verts.new(p) for p in circle(.0578, 48, -.0047)]
    for i in range(48):
        shape.faces.new((middle, edge[i], edge[(i + 1) % 48]))
    return save(shape, "MirrorGlass", True)


def save(shape, name, smooth, uv=None):
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces) if uv is None else None
    data = bpy.data.meshes.new(name)
    shape.to_mesh(data)
    shape.free()
    for face in data.polygons:
        face.use_smooth = smooth
    layer = data.uv_layers.new(name="UVMap")
    if uv:
        for face in data.polygons:
            for corner in face.loop_indices:
                layer.data[corner].uv = uv(data.vertices[data.loops[corner].vertex_index].co, face.index)
    data.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    made = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(made)
    if name == "MirrorGlass" and data.polygons[0].normal.y > 0:
        data.flip_normals()
    return made


def photo(index):
    """Hangs from the middle of its upper edge. The back shows the white edge of the picture."""
    shape, columns, rows = bmesh.new(), 10, 3
    sides = []
    for back in (0, 1):
        grid = [[shape.verts.new((((i / columns) - .5) * PHOTO_WIDE, .0006 * back - PHOTO_BEND * ((i / columns) * 2 - 1) ** 2 - .006 * (j / rows) ** 2, .008 - j / rows * PHOTO_HIGH))
                 for i in range(columns + 1)] for j in range(rows + 1)]
        sides.append(grid)
        for j in range(rows):
            for i in range(columns):
                corners = (grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1])
                shape.faces.new(corners if back == 0 else corners[::-1])
    half = columns * rows
    shape.faces.ensure_lookup_table()

    def uv(place, face):
        x, z = place.x / PHOTO_WIDE + .5, (place.z - .008) / PHOTO_HIGH + 1
        return ((index + .003 + x * .994) / len(PHOTOS), z) if face < half else ((index + .02) / len(PHOTOS), .5 + .1 * z)
    return save(shape, "Photo" + PHOTOS[index], True, uv)


def peg():
    """A wooden clothes peg. Its origin is the cord."""
    k = Shape()
    for side in (-1, 1):
        y0, y1 = (-.0075, -.0012) if side == -1 else (.0012, .0075)
        k.box(-.0062, .0062, y0, y1, -.0300, .0440, "woodZ", .0014)
    k.wire([(.0075 * math.cos(a) * 1.05, .0092 * math.sin(a), .0085 + .0012 * i) for i, a in enumerate(TAU * j / 12 for j in range(37)) if i < 24], .0010, "iron", 5)
    return k.finish("Peg")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(10)
baked = [grip(), disc(), peg()]
others = [glass()] + [photo(i) for i in range(len(PHOTOS))]
kit.unwrap(baked, [(baked[:2], 1.5)])
kit.bake(baked, "Mirror", OUT, SIZE, SAMPLES)
kit.one_material(baked, "Mirror")
kit.export(baked + others, "Mirror", OUT)
