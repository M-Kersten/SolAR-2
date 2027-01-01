"""Builds the diving lamp of the sea floor, with the holder in which it stands on the rail of the deck. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_sea_lamp.py -- OUT [size] [samples]
It writes OUT/SeaLamp.fbx with SeaLamp_{Color,Surface,Normal}.png, for everything but the glass.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The lamp shines to +Y. Its origin is the middle of the handle, where the
hand has it. The origin of the holder is the middle of the rail, which goes along X."""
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

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 1024, int(ARGS[2]) if len(ARGS) > 2 else 32

kit.KINDS["grip"] = lambda n: kit.wood(n, "Y", "9c6232", "4e2b14", rough=(.24, .38))
DROP = -.0735       # The middle of the body, below the handle
WIDE = .0335        # The body
RAIL = .0245        # The wooden rail, with room for paint
STAND = RAIL + .0095 + WIDE  # The middle of the body above the middle of the rail


def ring_x(radius, start, end, x, middle, count=28):
    """A part of a circle around X."""
    return [(x, middle[0] + radius * math.sin(a), middle[1] + radius * math.cos(a)) for a in (math.radians(start + (end - start) * i / count) for i in range(count + 1))]


def lamp():
    k, c = Shape(), (0, 0, DROP)
    # A teal pot between two brass ends, as wide as a fist. In front the bell with the glass
    k.lathe([(-.066, WIDE - .002), (-.064, WIDE), (.030, WIDE), (.032, WIDE - .002)], "enamelTeal", c, "Y", 40)
    k.lathe([(-.0890, .0010), (-.0888, .0100), (-.0860, .0185), (-.0790, .0270), (-.0700, .0330), (-.0660, .0362), (-.0615, .0362), (-.0605, .0336)], "brass", c, "Y", 40)
    k.lathe([(.0270, .0336), (.0280, .0362), (.0330, .0366), (.0370, .0380), (.0560, .0470), (.0600, .0505), (.0660, .0520), (.0720, .0520), (.0742, .0505), (.0742, .0455), (.0700, .0440),
             (.0640, .0425), (.0480, .0290), (.0420, .0120), (.0410, .0010)], "brass", c, "Y", 48)
    for i in range(6):  # Nuts that press the glass against its rubber
        a = math.radians(30 + 60 * i)
        k.lathe([(.0720, .0010), (.0721, .0046), (.0770, .0046), (.0790, .0030), (.0794, .0008)], "brass", (.0480 * math.cos(a), 0, DROP + .0480 * math.sin(a)), "Y", 6)
    k.wire([(.0445 * math.cos(a), .0726, DROP + .0445 * math.sin(a)) for a in (math.tau * i / 40 for i in range(40))], .0021, "rubber", 6, True)
    # Bars in front of the glass, so that it never knocks against a rock
    for turn in (0, 90):
        bar = []
        for i in range(15):
            a = math.radians(-90 + 180 * i / 14)
            u, out = .0490 * math.sin(a), .0730 + .0150 * math.cos(a) ** .7
            bar.append((u, out, DROP) if turn == 0 else (0, out, DROP + u))
        k.wire(bar, .0021, "brass", 6)
    k.wire([((WIDE + .0014) * math.cos(a), -.0180, DROP + (WIDE + .0014) * math.sin(a)) for a in (math.tau * i / 40 for i in range(40))], .0024, "brass", 6, True)
    # The handle: two posts, and a round piece of wood between them
    for y in (-.050, .040):
        k.lathe([(DROP + WIDE - .004, .0085), (DROP + WIDE + .003, .0080), (DROP + WIDE + .006, .0052), (-.012, .0046), (-.0095, .0068)], "brass", (0, y, 0), "Z", 16)
        k.ball((0, y, 0), .0118, "brass", "Y", 18, .92)
    k.lathe([(-.042, .0072), (-.040, .0094), (-.030, .0108), (-.014, .0104), (-.004, .0112), (.010, .0104), (.022, .0110), (.030, .0094), (.032, .0072)], "grip", (0, 0, 0), "Y", 20)
    # A coral switch where the thumb is
    k.lathe([(DROP + WIDE - .002, .0062), (DROP + WIDE + .0035, .0062), (DROP + WIDE + .0050, .0050), (DROP + WIDE + .0055, .0006)], "keyCoral", (0, .0130, 0), "Z", 16)
    return k.finish("Lamp")


def holder():
    k = Shape()
    # Two straps around the rail, and a brass bed that follows the body of the lamp
    for x in (-.0125, .0125):
        k.wire(ring_x(RAIL + .0008, 0, 360, x, (0, 0), 30)[:-1], .0024, "brass", 6, True)
        k.screw(x, -.0005, -RAIL - .0020, .0045)
    k.box(-.0185, .0185, -.0520, .0420, RAIL + .0005, RAIL + .0060, "brass", .0016)
    for y in (-.0430, .0160):
        cup = [((WIDE + .0034) * math.sin(a), y, STAND - (WIDE + .0034) * math.cos(a)) for a in (math.radians(-78 + 156 * i / 22) for i in range(23))]
        k.wire(cup, .0036, "brass", 8)
        for end in (cup[0], cup[-1]):
            k.ball(end, .0056, "brass", "X", 12)
    return k.finish("Holder")


def glass():
    """Lies in the bell. It has a material of its own, because it lights up."""
    shape = bmesh.new()
    rows, count = [], 32
    for step, (radius, out) in enumerate(((.0436, .0705), (.0330, .0742), (.0180, .0765))):
        rows.append([shape.verts.new((radius * math.cos(math.tau * i / count), out, DROP + radius * math.sin(math.tau * i / count))) for i in range(count)])
    middle = shape.verts.new((0, .0772, DROP))
    for a, b in zip(rows, rows[1:]):
        for i in range(count):
            shape.faces.new((a[i], a[(i + 1) % count], b[(i + 1) % count], b[i]))
    for i in range(count):
        shape.faces.new((rows[-1][i], rows[-1][(i + 1) % count], middle))
    bmesh.ops.recalc_face_normals(shape, faces=shape.faces)
    data = bpy.data.meshes.new("LampGlass")
    shape.to_mesh(data)
    shape.free()
    if data.polygons[0].normal.y < 0:
        data.flip_normals()
    for face in data.polygons:
        face.use_smooth = True
    layer = data.uv_layers.new(name="UVMap")
    for loop in data.loops:
        place = data.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = (place.x / .09 + .5, (place.z - DROP) / .09 + .5)
    data.materials.append(bpy.data.materials.new("LampGlass"))
    made = bpy.data.objects.new("LampGlass", data)
    bpy.context.scene.collection.objects.link(made)
    return made


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(12)
baked = [lamp(), holder()]
others = [glass()]
kit.unwrap(baked, [(baked[:1], 1.4)])
kit.bake(baked, "SeaLamp", OUT, SIZE, SAMPLES)
kit.one_material(baked, "SeaLamp")
kit.export(baked + others, "SeaLamp", OUT)
if "look" in ARGS:  # A picture to check it
    bpy.ops.object.select_all(action="DESELECT")
