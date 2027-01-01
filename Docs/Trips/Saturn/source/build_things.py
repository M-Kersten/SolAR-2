"""Builds the things that the player and the robot use at the moons of Saturn: a bowl of snowballs, a tin of black dust with a stand, and two wings. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- OUT [size] [samples] [look]
It writes OUT/SaturnThings.fbx with SaturnThings_{Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres. The rail goes along X and its middle is the origin of Bowl and Stand. The player
stands at -Y, and outside the deck is +Y. Tin stands on its origin, Snowball has it in the middle. Wing is the right one, and its hinge is the origin:
it goes to +X, its front edge is at -Y, and what the wind lifts is above. Unity bends it, so it has a row of points every few centimetres."""
import math
import os
import random
import sys

import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, SIZE, SAMPLES = ARGS[0], int(ARGS[1]) if len(ARGS) > 1 else 1024, int(ARGS[2]) if len(ARGS) > 2 else 32
RAIL = .0245          # The wooden rail, with room for paint
BALL = .034           # A snowball
BOWL = .040           # The inside of the bottom of the bowl, above the middle of the rail
TIN, HIGH = .0290, .086   # Half as wide as the tin, and how high it is without its lid
SPAN, CHORD = .400, .235  # Of one wing


def snow(n):
    """Pressed by a hand: soft hollows, and grains that didn't melt."""
    colour = n.mix(n.step(n.noise(34, 5), .32, .70), kit.rgb("d9e4ee"), kit.rgb("fbfcfd"))
    height = n.math("ADD", n.math("MULTIPLY", n.noise(70, 5, rough=.6), 1.), n.math("MULTIPLY", n.noise(420, 3), .35))
    return colour, n.number(n.noise(50, 3), .72, .94), 0., height, .0022


def cloth(n):
    """Old sailcloth, cream, with a darker rim where hands held it."""
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place)
    colour = n.mix(n.step(n.noise(9, 5), .3, .75), kit.rgb("ecd9b0"), kit.rgb("d8bd8a"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(26, 6), .56, .8), .32), colour, kit.rgb("9a7448"))
    weave = n.math("ADD", n.noise(1., 1, (900., 60., 60.)), n.noise(1., 1, (60., 900., 60.)))
    colour = n.mix(n.math("MULTIPLY", n.step(weave, .8, 1.2), .18), colour, kit.rgb("7c5a34"))
    return colour, .92, 0., weave, .0004


def soot(n):
    """What the tin is full of: it sticks to its holes."""
    return n.mix(n.noise(300, 4), kit.rgb("18100b"), kit.rgb("3a2a1e")), .97, 0., n.noise(400, 4), .0006


kit.KINDS.update(snow=snow, cloth=cloth, soot=soot, rib=lambda n: kit.wood(n, "X", "b98648", "6b4120", rough=(.36, .52)), inside=lambda n: kit.enamel(n, "f2e6c8", .84), brush=lambda n: kit.enamel(n, "e0663a", .70))


def straps(k, places):
    for x in places:
        k.wire([(x, (RAIL + .0008) * math.sin(a), (RAIL + .0008) * math.cos(a)) for a in (math.tau * i / 30 for i in range(30))], .0024, "brass", 6, True)
        k.screw(x, -.0005, -RAIL - .0020, .0045)


def bowl():
    """An enamel bowl on a foot, as from an old kitchen. Teal outside and cream inside, with a brass rim."""
    k = Shape()
    straps(k, (-.0170, .0170))
    k.box(-.0260, .0260, -.0180, .0180, RAIL + .0005, RAIL + .0050, "brass", .0014)
    k.lathe([(RAIL + .0045, .0200), (RAIL + .0062, .0206), (RAIL + .0072, .0150), (BOWL - .0052, .0140), (BOWL - .0040, .0250), (BOWL - .0024, .0420), (BOWL + .0040, .0600), (BOWL + .0150, .0745), (BOWL + .0280, .0822), (BOWL + .0385, .0850)], "enamelTeal", (0, 0, 0), "Z", 48)
    k.lathe([(BOWL + .0385, .0832), (BOWL + .0280, .0802), (BOWL + .0155, .0722), (BOWL + .0060, .0580), (BOWL + .0010, .0400), (BOWL, .0010)], "inside", (0, 0, 0), "Z", 48)
    k.wire([(.0843 * math.cos(a), .0843 * math.sin(a), BOWL + .0388) for a in (math.tau * i / 60 for i in range(60))], .0021, "brass", 6, True)
    return k.finish("Bowl")


def snowball():
    """Not quite round. The same one lies in the bowl a few times, always turned differently."""
    k, rows = Shape(), []
    around, up = 26, 15
    for j in range(up + 1):
        a = math.pi * (j + .02) / (up + .04)
        row = []
        for i in range(around):
            t = math.tau * i / around
            way = Vector((math.sin(a) * math.cos(t), math.sin(a) * math.sin(t), -math.cos(a)))
            bump = .070 * noise.noise(way * 1.7 + Vector((3, 1, 7))) + .050 * noise.noise(way * 4.2) + .020 * noise.noise(way * 11)
            row.append(tuple(way * BALL * (1 + bump)))
        rows.append(row)
    k.rings(rows, "snow")
    return k.finish("Snowball")


def tin():
    """For cocoa on a cake, once. Now there is black dust in it. It stands on its origin, and its holes are on top."""
    k = Shape()
    k.lathe([(.0000, .0010), (.0000, TIN - .0020), (.0016, TIN), (.0030, TIN + .0010), (.0044, TIN), (.0120, TIN - .0006), (HIGH - .0100, TIN - .0006), (HIGH - .0060, TIN), (HIGH - .0046, TIN + .0010), (HIGH - .0030, TIN), (HIGH, TIN - .0004)], "brush", (0, 0, 0), "Z", 44)
    # A band of cream around it, and a round label with a moon that is half black
    k.lathe([(.0170, TIN - .0004), (.0172, TIN + .0004), (.0208, TIN + .0004), (.0210, TIN - .0004)], "inside", (0, 0, 0), "Z", 44)
    k.lathe([(HIGH - .0230, TIN - .0004), (HIGH - .0228, TIN + .0004), (HIGH - .0192, TIN + .0004), (HIGH - .0190, TIN - .0004)], "inside", (0, 0, 0), "Z", 44)
    middle = (.0210 + HIGH - .0230) / 2
    for kind, lift, radius, half in (("inside", .0007, .0142, 0), ("soot", .0011, .0118, 0), ("inside", .0015, .0118, 1)):
        rows = []
        for step in range(7):
            r = radius * (1 - step / 6.02)
            row = []
            for i in range(28):
                a = math.tau * i / 28
                x, z = r * math.cos(a), r * math.sin(a)
                if half:  # The white half has a crooked edge
                    x = max(x, .0012 * math.sin(z * 900) + .0010 * math.sin(z * 2100 + 1))
                turn = x / TIN
                row.append(((TIN + lift) * math.sin(turn), -(TIN + lift) * math.cos(turn), middle + z))
            rows.append(row)
        k.rings(rows, kind, False)
    # Somebody who sprinkles sees its bottom, so the moon is there too
    for kind, lift, radius, half in (("inside", .0005, .0236, 0), ("soot", .0009, .0204, 0), ("inside", .0013, .0204, 1)):
        rows = []
        for step in range(5):
            r = radius * (1 - step / 4.02)
            row = []
            for i in range(36):
                a = math.tau * i / 36
                x, y = r * math.cos(a), r * math.sin(a)
                if half:
                    x = max(x, .0018 * math.sin(y * 560) + .0014 * math.sin(y * 1300 + 1))
                row.append((x, y, .0010 - lift))
            rows.append(row)
        k.rings(rows, kind, False)
    # The lid is a dome of brass with holes
    k.lathe([(HIGH - .0040, TIN + .0002), (HIGH - .0040, TIN + .0022), (HIGH + .0060, TIN + .0022), (HIGH + .0078, TIN + .0012), (HIGH + .0112, TIN - .0040), (HIGH + .0140, TIN - .0110), (HIGH + .0156, TIN - .0200), (HIGH + .0160, .0010)], "brass", (0, 0, 0), "Z", 44)

    def dome(r):
        rows = ((0, .0160), (.0090, .0156), (.0180, .0140), (.0250, .0112), (.0302, .0078))
        for (r0, h0), (r1, h1) in zip(rows, rows[1:]):
            if r <= r1:
                return HIGH + h0 + (h1 - h0) * (r - r0) / (r1 - r0)
        return HIGH
    for count, r in ((1, 0), (6, .0072), (12, .0144), (18, .0212)):
        for i in range(count):
            a = math.tau * (i + .5 * (count == 12)) / count
            slope = (dome(r + .001) - dome(max(0, r - .001))) / .002 if r else 0
            out = Vector((-slope * math.cos(a), -slope * math.sin(a), 1)).normalized()
            side = Vector((-math.sin(a), math.cos(a), 0))
            fore = side.cross(out)
            at = Vector((r * math.cos(a), r * math.sin(a), dome(r))) + out * .0003
            k.rings([[tuple(at + (side * math.cos(t) + fore * math.sin(t)) * size + out * lift) for t in (math.tau * j / 10 for j in range(10))] for size, lift in ((.0017, 0), (.0013, .0002), (.0001, .0001))], "soot", False)
    return k.finish("Tin")


def stand():
    """A ring on the rail that the tin stands in."""
    k = Shape()
    straps(k, (-.0170, .0170))
    k.box(-.0260, .0260, -.0180, .0180, RAIL + .0005, RAIL + .0050, "brass", .0014)
    k.lathe([(RAIL + .0045, .0190), (RAIL + .0064, .0186), (RAIL + .0070, .0330), (RAIL + .0080, .0372), (RAIL + .0140, .0376), (RAIL + .0148, .0366), (RAIL + .0140, .0344), (RAIL + .0096, .0336), (RAIL + .0092, .0010)], "enamelTeal", (0, 0, 0), "Z", 44)
    k.wire([(.0372 * math.cos(a), .0372 * math.sin(a), RAIL + .0146) for a in (math.tau * i / 48 for i in range(48))], .0014, "brass", 6, True)
    return k.finish("Stand")


def rim(t):
    """The shape of the wing: how far its front edge and its back edge are, for a place from the hinge (0) to the tip (1)."""
    front = -.030 - .046 * math.sin(math.pi * min(1, t * 1.02) ** .8) + .078 * max(0, t - .55) ** 1.6 / .45 ** 1.6
    ribs = (0, .30, .56, .80, 1)
    back = .082 + (CHORD - .150) * math.sin(math.pi * min(1, .16 + t * .80)) - .095 * max(0, t - .62) ** 1.3
    # Between the ribs the cloth is cut in a bow, as in the wing of a bat
    for a, b in zip(ribs, ribs[1:]):
        if a <= t <= b:
            back -= .026 * math.sin(math.pi * (t - a) / (b - a))
    return front, max(back, front + .012)


def hollow(t, across):
    """How far the cloth stands up between the ribs."""
    ribs = (0, .30, .56, .80, 1)
    for a, b in zip(ribs, ribs[1:]):
        if a <= t <= b:
            return .016 * math.sin(math.pi * (t - a) / (b - a)) * math.sin(math.pi * min(1, across * .9 + .06)) * (b - a) / .30 + .012 * math.sin(math.pi * across) * (1 - t * .6)
    return 0


def wing():
    """As Leonardo da Vinci drew them: a bent wooden arm at the front, thin ribs, and cloth in between."""
    k = Shape()
    columns, rows = 33, 11
    sheets = []
    for side in (1, -1):  # Both sides of the cloth, a hair apart
        grid = []
        for i in range(columns):
            t = i / (columns - 1)
            front, back = rim(t)
            line = []
            for j in range(rows):
                s = j / (rows - 1)
                line.append((SPAN * t, front + (back - front) * s, hollow(t, s) + side * .0006))
            grid.append(line)
        faces = []
        points = [[k.mesh.verts.new(p) for p in line] for line in grid]
        for i in range(columns - 1):
            for j in range(rows - 1):
                corners = (points[i][j], points[i + 1][j], points[i + 1][j + 1], points[i][j + 1])
                faces.append(k.mesh.faces.new(corners if side > 0 else corners[::-1]))
        k.dress(faces, "cloth")
        sheets.append([points[i][0] for i in range(columns)] + [points[-1][j] for j in range(1, rows)]
                      + [points[i][-1] for i in range(columns - 2, -1, -1)] + [points[0][j] for j in range(rows - 2, 0, -1)])
    # The hem closes it, or the kit does not know which side is the outside
    upper, lower = sheets
    k.dress([k.mesh.faces.new((upper[i], lower[i], lower[(i + 1) % len(upper)], upper[(i + 1) % len(upper)])) for i in range(len(upper))], "cloth")
    # The arm along the front edge
    steps = 26
    for a in range(steps):
        t0, t1 = a / steps, (a + 1) / steps
        k.wire([(SPAN * t0, rim(t0)[0], hollow(t0, 0) + .001), (SPAN * t1, rim(t1)[0], hollow(t1, 0) + .001)], .0056 - .0030 * t0, "rib", 8)
    # Ribs from the arm to the points of the back edge
    for t, start in ((.02, .02), (.30, .16), (.56, .34), (.80, .56)):
        points = []
        for i in range(8):
            s = i / 7
            u = start + (t - start) * s
            front, back = rim(u)
            y = front + (rim(t)[1] - .002 - front) * s
            f, b = rim(u)
            points.append((SPAN * u, y, hollow(u, min(1, max(0, (y - f) / (b - f)))) + .0030))
        k.wire(points, .0027, "rib", 7)
        k.ball(points[-1], .0036, "brass", "Z", 10)
        k.ball(points[0], .0066 - .003 * start, "brass", "Z", 12)
    # The hinge
    k.lathe([(-.020, .0010), (-.020, .0066), (-.017, .0080), (.017, .0080), (.020, .0066), (.020, .0010)], "brass", (0, rim(0)[0] + .022, .001), "Y", 18)
    k.ball((SPAN, rim(1)[0], hollow(1, 0) + .001), .0046, "brass", "Z", 12)
    return k.finish("Wing")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(12)
baked = [bowl(), snowball(), tin(), stand(), wing()]
kit.unwrap(baked, [(baked[1:2], 1.35), (baked[2:3], 1.5), (baked[4:5], .62)])
kit.bake(baked, "SaturnThings", OUT, SIZE, SAMPLES)
kit.one_material(baked, "SaturnThings")
kit.export(baked, "SaturnThings", OUT)
print("faces", [(made.name, len(made.data.polygons)) for made in baked])
if "look" in ARGS:  # A picture to check it
    import bmesh
    import mathutils
    where = {"Bowl": (-.20, 0, 0), "Snowball": (-.20, -.030, BOWL + .034), "Tin": (.05, 0, RAIL + .0092), "Stand": (.05, 0, 0), "Wing": (-.12, .26, .16)}
    for made in baked:
        made.location = where[made.name]
    for i, (x, y, z) in enumerate(((-.034, .022, .034), (.036, .020, .034), (.002, .002, .086))):
        more = bpy.data.objects.new(f"More{i}", baked[1].data)
        more.location, more.rotation_euler = (-.20 + x, y, BOWL + z), (i * 1.3 + 1, i * 2.1, i)
        bpy.context.scene.collection.objects.link(more)
    lying = bpy.data.objects.new("Lying", baked[2].data)
    lying.location, lying.rotation_euler = (.24, -.02, .10), (2.2, .2, .3)
    bpy.context.scene.collection.objects.link(lying)
    rail = bpy.data.meshes.new("Rail")
    shape = bmesh.new()
    bmesh.ops.create_cone(shape, segments=24, radius1=.022, radius2=.022, depth=.8)
    shape.to_mesh(rail)
    bar = bpy.data.objects.new("Rail", rail)
    bar.rotation_euler = (0, math.pi / 2, 0)
    bpy.context.scene.collection.objects.link(bar)
    for energy, way in ((3.2, (-.5, -.7, 1)), (.9, (.9, .3, .3))):
        light = bpy.data.lights.new("Sun", "SUN")
        light.energy = energy
        made = bpy.data.objects.new("Sun", light)
        made.rotation_euler = mathutils.Vector(way).to_track_quat("Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)
    bpy.context.scene.world.use_nodes = True
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.32, .30, .28, 1)
    eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    eye.location = (.20, -.62, .52)
    eye.rotation_euler = (Vector((0, .06, .08)) - eye.location).to_track_quat("-Z", "Y").to_euler()
    eye.data.lens = 36
    bpy.context.scene.collection.objects.link(eye)
    scene = bpy.context.scene
    scene.camera, scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples = eye, 1200, 900, 48
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(OUT, "look.png")
    bpy.ops.render.render(write_still=True)
