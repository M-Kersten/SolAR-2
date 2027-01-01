"""Builds what the player needs in the game "Can you hear me?": a ship's horn with three pipes that the wind of Neptune blows,
and the golden record that comes off the chest of Voyager 2. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_horn.py -- [size] [samples]
It writes ../models/Horn.fbx with its {Color,Surface,Normal}.png, and ../models/Record.fbx. The pictures of the record come from
paint_record.py. Surface: red = occlusion, green = roughness, blue = metal. Metres. The front is -Y here,
and -Z in Unity. Zero of the horn is the middle of the wooden rail that it is clamped on."""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape, rounded  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 1024
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
TAU = 2 * math.pi

# The pipes from low to high: where they stand, how thick they are, and where their bells start and how wide those get.
# HornView in Unity needs the same numbers
PIPES = ((-.118, .0245, .640, .083), (.000, .0215, .610, .068), (.106, .0190, .580, .055))
SLOT = (.190, .570)
CHEST = (.048, .150)
# In real life, 30 cm wide
RECORD, THICK = .150, .0050


kit.KINDS["pipe"] = lambda n: kit.metal(n, "c9983f", "4f4027", .26)
kit.KINDS["bell"] = lambda n: kit.metal(n, "d3a24a", "6a5128", .20)
kit.KINDS["plate"] = lambda n: kit.metal(n, "4a4640", "2a2622", .42)
kit.KINDS["woodChest"] = lambda n: kit.wood(n, "X", "a5672f", "4e2b14", rough=(.30, .48))


def tube(path, radii, sides):
    """The rings of a tube that bends in one plane only, from the front to the back, and gets wider and narrower."""
    rings = []
    for i, p in enumerate(path):
        before, after = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        along = kit.unit([b - a for a, b in zip(before, after)])
        up = kit.cross((1, 0, 0), along)
        turns = [TAU * j / sides for j in range(sides)]
        rings.append([tuple(p[a] + radii[i] * (math.cos(t) * (1, 0, 0)[a] + math.sin(t) * up[a]) for a in range(3)) for t in turns])
    return rings


def bell(name, radius, wide, long):
    """Bends from the pipe to the back, where Voyager is. Zero is the end of the pipe. It has an inside too."""
    k, bend, lean = Shape(), .045 + radius, math.radians(76)
    path = [(0, 0, 0), (0, 0, .012)]
    path += [(0, bend * (1 - math.cos(a)), .012 + bend * math.sin(a)) for a in (lean * i / 9 for i in range(1, 10))]
    way = (math.sin(lean), math.cos(lean))
    start, steps, bent = path[-1], 13, len(path)
    path += [(0, start[1] + way[0] * long * i / steps, start[2] + way[1] * long * i / steps) for i in range(1, steps + 1)]
    flare = [radius * 1.02] * bent + [radius * 1.02 + (wide - radius) * (i / steps) ** 3.1 for i in range(1, steps + 1)]
    outside = tube(path, flare, 30)
    end = path[-1]

    def around(along, wider):
        """A ring near the edge, with the same number of points as the others, so that they fit together."""
        middle = (0, end[1] + way[0] * along, end[2] + way[1] * along)
        up = kit.cross((1, 0, 0), (0, *way))
        return [tuple(middle[a] + (wide + wider) * (math.cos(t) * (1, 0, 0)[a] + math.sin(t) * up[a]) for a in range(3)) for t in (TAU * j / 30 for j in range(30))]

    # The painted edge, and back in along the inside. It is one skin, so every side of it looks the right way
    edge = [outside[-1]] + [around(*p) for p in ((-.0004, .0044), (.0030, .0042), (.0044, .0014), (.0030, -.0016), (.0004, -.0034))]
    inside = [edge[-1]] + tube(path[bent - 2:-1], [max(r - .0030, .004) for r in flare[bent - 2:-1]], 30)[::-1]
    k.rings(outside, "bell", False)
    k.rings(edge, "keyCoral", False)
    k.rings(inside, "bell", False)
    k.dress([k.mesh.faces.new([k.mesh.verts.new(p) for p in inside[-1]])], "hole")
    k.dress([k.mesh.faces.new([k.mesh.verts.new(p) for p in outside[0]])], "hole")
    # The nut that keeps it on the pipe
    k.lathe([(-.010, radius * 1.02), (-.0096, radius + .0052), (.0050, radius + .0052), (.0062, radius * 1.02)], "brass", (0, 0, 0), "Z", 8)
    k.lathe([(.0066, radius * 1.02), (.0070, radius + .0030), (.0100, radius + .0030), (.0106, radius * 1.02)], "brass", (0, 0, 0), "Z", 24)
    return k.finish(name)


def clamp(k, x):
    """Holds on to the wooden rail, which is 42 mm thick, with leather in between."""
    k.box(x - .024, x + .024, -.046, .046, .028, .046, "brass", .003)
    k.box(x - .019, x + .019, .029, .040, -.052, .034, "brass", .003)
    k.box(x - .019, x + .019, -.026, .040, -.062, -.049, "brass", .003)
    k.box(x - .022, x + .022, -.026, .0275, .0205, .0285, "leatherDark", .002)
    k.box(x - .017, x + .017, .0212, .0292, -.022, .022, "leatherDark", .002)
    k.lathe([(-.094, .0010), (-.0935, .0052), (-.026, .0052), (-.0255, .0110), (-.0215, .0110), (-.0210, .0090)], "iron", (x, .004, 0), "Z", 14)
    k.lathe([(-.096, .0060), (-.095, .0086), (-.080, .0086), (-.079, .0060)], "brass", (x, .004, 0), "Z", 16)
    for side in (-1, 1):  # The wings of the screw
        k.ball((x + side * .0145, .004, -.0905), .0088, "brass", "Y", 12, .42)


def body():
    k = Shape()
    low, high = CHEST
    for x in (-.120, .120):
        clamp(k, x)
    # The wind chest: planks with a lid, brass corners, and a leather strap that once held it on the backpack
    k.box(-.172, .172, -.058, .058, low, high - .010, "woodChest", .003)
    k.box(-.180, .180, -.066, .066, high - .012, high, "woodDark", .004)
    k.box(-.180, .180, -.064, .064, low - .002, low + .010, "woodDark", .004)
    for x in (-.172, .172):
        side = math.copysign(1, x)
        for z in (low + .012, high - .032):
            k.box(min(x - side * .026, x + side * .0014), max(x - side * .026, x + side * .0014), -.0596, .0596, z, z + .018, "brass", .0012)
            k.screw(x - side * .013, z + .009, -.0598, .0032)
    k.box(.052, .074, -.0618, .0618, low - .004, high + .0025, "leather", .0016)
    k.frame(rounded(.034, .030, .006, .063, .098), rounded(.022, .016, .003, .063, .098), -.0630, -.0668, "brass")
    k.box(.0615, .0645, -.0680, -.0630, .094, .112, "brass", .0008)
    # The pipes stand on the chest. The dark slot is where the handle goes up and down
    for x, radius, top, _ in PIPES:
        k.lathe([(high - .002, radius + .013), (high + .003, radius + .014), (high + .008, radius + .010), (high + .010, radius + .0045), (high + .024, radius + .0040),
                 (high + .026, radius)], "brass", (x, 0, 0), "Z", 26)
        k.lathe([(high, radius), (SLOT[0] - .012, radius), (SLOT[1] + .012, radius), (top + .004, radius)], "pipe", (x, 0, 0), "Z", 26)
        for z in (SLOT[0] - .012, SLOT[1] + .012):
            k.lathe([(z - .0042, radius), (z - .0038, radius + .0030), (z + .0038, radius + .0030), (z + .0042, radius)], "brass", (x, 0, 0), "Z", 26)
        middle, tall = (SLOT[0] + SLOT[1]) / 2, SLOT[1] - SLOT[0]
        k.slab(rounded(.0150, tall + .0110, .0074, x, middle), -radius + .0060, -radius - .0012, "brass", .0008, 2, False)
        k.slab(rounded(.0088, tall + .0050, .0043, x, middle), -radius + .0040, -radius - .0016, "hole", .0002, 1, False)
        for i in range(9):  # Marks beside the slot
            z = SLOT[0] + tall * i / 8
            wide = .0062 if i % 4 == 0 else .0040
            turn = .0120 / radius
            k.wire([(x + (radius + .0002) * math.sin(turn + wide / radius * t), -(radius + .0002) * math.cos(turn + wide / radius * t), z) for t in (0, .5, 1)], .00055, "hole", 5)
    # A brace, so that the long pipes don't shake
    brace = SLOT[1] + .030
    for x, radius, *_ in PIPES:
        k.lathe([(brace - .006, radius), (brace - .0055, radius + .0045), (brace + .0055, radius + .0045), (brace + .006, radius)], "iron", (x, 0, 0), "Z", 26)
    k.box(PIPES[0][0] + .024, PIPES[2][0] - .018, .008, .0125, brace - .0048, brace + .0048, "iron", .001)
    # Where the wind comes in: a scoop on the left end, with a pipe to the chest
    pipe = [(-.170, .010, .098), (-.196, .010, .098), (-.214, .010, .104), (-.222, .010, .120), (-.223, .010, .150), (-.223, .010, .176)]
    k.wire(pipe, .0170, "pipe", 18)
    k.lathe([(-.186, .0170), (-.1855, .0225), (-.1735, .0225), (-.173, .0170)], "brass", (0, .010, .098), "X", 20)
    k.lathe([(.170, .0168), (.172, .0205), (.182, .0205), (.186, .0190), (.196, .0230), (.206, .0320), (.214, .0430), (.219, .0520), (.2215, .0545), (.2235, .0538),
             (.2215, .0500), (.214, .0400), (.204, .0290), (.194, .0190)], "bell", (-.223, .010, 0), "Z", 30)
    k.lathe([(.1935, .0192), (.1945, .0192)], "hole", (-.223, .010, 0), "Z", 24)
    # The hinge of the lid on the scoop
    k.box(-.231, -.215, .062, .072, .212, .230, "brass", .0014)
    k.lathe([(-.236, .0032), (-.2356, .0044), (-.2104, .0044), (-.210, .0032)], "iron", (0, .0690, .2290), "X", 12)
    return k.finish("HornBody")


def flap():
    """The lid on the scoop. Zero is its hinge, and it lies down to the front."""
    k = Shape()
    k.lathe([(-.0036, .0560), (-.0026, .0580), (.0002, .0580), (.0020, .0560), (.0052, .0400), (.0078, .0210), (.0088, .0010)], "bell", (0, -.0590, .0010), "Z", 30)
    k.lathe([(-.0044, .0006), (-.0042, .0500), (-.0030, .0510)], "leatherDark", (0, -.0590, .0010), "Z", 30)
    k.box(-.0070, .0070, -.0320, .0040, .0010, .0074, "brass", .0012)
    k.lathe([(.0070, .0030), (.0090, .0040), (.0150, .0034), (.0170, .0060), (.0200, .0075), (.0240, .0060), (.0252, .0008)], "keyCoral", (0, -.0590, .0010), "Z", 18)
    return k.finish("HornFlap")


def knob():
    """The handle. Zero is the middle of the pipe behind it, for the thinnest pipe. It is polished by many hands."""
    k = Shape()
    k.lathe([(-.0200, .0030), (-.0300, .0036), (-.0345, .0036), (-.0355, .0088), (-.0385, .0098), (-.0405, .0088), (-.0415, .0066)], "brass", (0, 0, 0), "Y", 20)
    k.lathe([(-.0412, .0070), (-.0430, .0122), (-.0470, .0176), (-.0530, .0208), (-.0600, .0214), (-.0670, .0196), (-.0720, .0152), (-.0744, .0090), (-.0750, .0010)], "keyCoral", (0, 0, 0), "Y", 26)
    k.lathe([(-.0742, .0052), (-.0756, .0046), (-.0762, .0010)], "brass", (0, 0, 0), "Y", 16)
    # A plate that runs along the slot
    k.slab(rounded(.0170, .0300, .0060), -.0215, -.0245, "brass", .0010, 2)
    return k.finish("HornKnob")


def holder():
    """On the chest of Voyager, where the record hangs. Zero is the middle of the back of the record. The size is that of the
    record there, which is a bit smaller than in real life."""
    k, wide = Shape(), .1180
    k.lathe([(.0170, wide - .004), (.0165, wide + .0010), (.0010, wide + .0010), (.0004, wide - .0010), (.0004, .0010)], "plate", (0, 0, 0), "Y", 56)
    k.lathe([(.0004, .0240), (-.0002, .0236), (-.0002, .0010)], "leatherDark", (0, 0, 0), "Y", 28)
    for i in range(3):
        a = TAU * (i / 3 + .25)
        x, z = math.cos(a), math.sin(a)
        path = [((wide - .004) * x, .004, (wide - .004) * z), ((wide + .0040) * x, .001, (wide + .0040) * z), ((wide + .0048) * x, -.0035, (wide + .0048) * z), ((wide - .0010) * x, -.0066, (wide - .0010) * z)]
        k.wire(path, .0030, "brass", 8)
    return k.finish("RecordHolder")


def record():
    """The golden record in its cover. The pictures lie flat on it: the front on the left half, the back on the right half."""
    mesh, rings = bmesh.new(), []
    half, edge = THICK / 2, .0014
    profile = [(RECORD * .5, -half), (RECORD * .93, -half), (RECORD - edge, -half), (RECORD - edge * .3, -half + edge * .3), (RECORD, -half + edge), (RECORD, half - edge),
               (RECORD - edge * .3, half - edge * .3), (RECORD - edge, half), (RECORD * .93, half), (RECORD * .5, half)]
    count = 96
    for radius, y in profile:
        rings.append([mesh.verts.new((radius * math.cos(TAU * i / count), y, radius * math.sin(TAU * i / count))) for i in range(count)])
    front, back = mesh.verts.new((0, -half, 0)), mesh.verts.new((0, half, 0))
    faces = [mesh.faces.new((front, rings[0][i], rings[0][(i + 1) % count])) for i in range(count)]
    faces += [mesh.faces.new((a[i], b[i], b[(i + 1) % count], a[(i + 1) % count])) for a, b in zip(rings, rings[1:]) for i in range(count)]
    faces += [mesh.faces.new((back, rings[-1][(i + 1) % count], rings[-1][i])) for i in range(count)]
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces)
    layer = mesh.loops.layers.uv.new("UVMap")
    for face in mesh.faces:
        face.smooth = True
        on_front = face.calc_center_median().y < 0
        for loop in face.loops:
            x, _, z = loop.vert.co
            u, v = x / (RECORD * 2.04) + .5, z / (RECORD * 2.04) + .5
            loop[layer].uv = (u * .5, v) if on_front else ((1 - u) * .5 + .5, v)
    for e in mesh.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(50)
    data = bpy.data.meshes.new("Record")
    mesh.to_mesh(data)
    mesh.free()
    thing = bpy.data.objects.new("Record", data)
    bpy.context.scene.collection.objects.link(thing)
    data.materials.append(bpy.data.materials.new("Record"))
    print("PROP Record triangles", sum(len(p.vertices) - 2 for p in data.polygons))
    return thing


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(8)
horn = [body(), flap(), knob(), holder()] + [bell(f"HornBell{i + 1}", radius, wide, .150 - .016 * i) for i, (_, radius, _, wide) in enumerate(PIPES)]
if SIZE:
    kit.unwrap(horn, [(horn[2:3], 1.7), (horn[4:], .85), (horn[3:4], .8)])
    kit.bake(horn, "Horn", OUT, SIZE, SAMPLES)
kit.one_material(horn, "Horn")
plate = record()
# On its way to Unity every model turns its back to the player. These things have a front, so they turn first
for thing in horn + [plate]:
    thing.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
kit.export(horn, "Horn", OUT)
kit.export([plate], "Record", OUT)
