"""Builds the base camp: a mast with a big striped ball that you can find from far away, and the luggage at its foot.
Run it from this folder, after build_props.py:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_camp.py -- [size] [samples]
Wood, brass, enamel and all form tools come from build_props.py, so everything looks like one family. It writes
Models/Camp.fbx and Textures/Camp_{Color,Surface,Normal}.png. The origin is on the ground, at the foot of the mast.
The same picture has the brass rod that slides out of the stick of the robot's sign (Models/SignRod.fbx).
A ball and not a flag: it looks the same from every side, and the air on Mars is too thin to hold out a flag."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--", *(ARGS or ["2048", "32"])]

# Everything of build_props.py up to where it makes its own props
tools = open(os.path.join(HERE, "build_props.py")).read().split("\nparts = {")[0].replace('"Props_"', '"Camp_"')
exec(compile(tools, "build_props.py", "exec"))
random.seed(9)

MAST, BALL = 4.6, .46
ROD_SCALE = 12  # It is so small that it would get only a few pixels next to the mast
KINDS["mastZ"] = lambda n: wood(n, "Z", "c49a68", "7a5432", .45, (.68, .86))
KINDS["crateX"] = lambda n: wood(n, "X", "c49a68", "7a5432", .35, (.62, .82))
KINDS["enamelCoral"] = lambda n: enamel(n, "e9713f", .50)
KINDS["leather"] = lambda n: board(n, "7d4526", "3f2113")


def mast():
    shape = Shape()
    joints = (-.35, 1.25, 2.85, MAST)
    for low, high in zip(joints, joints[1:]):
        thick = [.050 - .016 * max(0, z) / MAST for z in (low, high)]
        shape.lathe([(low, thick[0] * .9), (low + .01, thick[0]), (high - .01, thick[1]), (high, thick[1] * .9)], "mastZ", axis="Z", sides=20)
    for z in joints[1:-1]:
        shape.lathe([(z - .09, .049), (z - .085, .054), (z + .085, .053), (z + .09, .048)], "brass", axis="Z", sides=24)
        for side in (1, -1):
            shape.ball((0, side * .053, z + .045), .008, "brass", "Y", 10, .6)
    # Three ropes keep it up
    for i in range(3):
        a = math.radians(30 + 120 * i)
        x, y = math.cos(a), math.sin(a)
        shape.wire([(x * r, y * r, z) for r, z in ((.05, 2.96), (.55, 1.86), (1.02, .88), (1.42, .05))], .007, "twine", 5)
        shape.lathe([(-.22, .006), (-.20, .017), (.10, .019), (.115, .013)], "woodHandle", (x * 1.42, y * 1.42, 0), "Z", 10)
    return shape.finish("CampMast")


def ball():
    """Eight stripes with a brass seam, like a buoy."""
    shape, centre, stripes, steps, thick = Shape(), MAST + BALL * .96, 8, 14, 7
    for stripe in range(stripes):
        rings = []
        for i in range(steps + 1):
            tilt = math.pi * (.035 + .93 * i / steps)
            turns = [2 * math.pi * (stripe + j / thick) / stripes for j in range(thick + 1)]
            rings.append([(BALL * math.sin(tilt) * math.cos(t), BALL * math.sin(tilt) * math.sin(t), centre - BALL * math.cos(tilt)) for t in turns])
        verts = [[shape.mesh.verts.new(p) for p in ring] for ring in rings]
        faces = [shape.mesh.faces.new((a[j], a[j + 1], b[j + 1], b[j])) for a, b in zip(verts, verts[1:]) for j in range(thick)]
        shape.dress(faces, "enamelCoral" if stripe % 2 else "enamelSand")
    shape.lathe([(centre - .022, BALL * .995), (centre - .018, BALL * 1.018), (centre + .018, BALL * 1.018), (centre + .022, BALL * .995)], "brass", axis="Z", sides=56)
    shape.lathe([(centre - BALL * 1.02, .06), (centre - BALL * .98, .09), (centre - BALL * .955, .075)], "brass", axis="Z")
    shape.lathe([(centre + BALL * .955, .075), (centre + BALL * .99, .07), (centre + BALL * 1.03, .03), (centre + BALL * 1.16, .018), (centre + BALL * 1.19, .006)], "brass", axis="Z")
    return shape.finish("CampBall")


def crate(name, wide, deep, high, planks):
    """A travel crate of planks with brass corners. The front is -Y."""
    shape, gap = Shape(), .006
    step = high / planks
    for side in (1, -1):
        for i in range(planks):
            z = step * (i + .5)
            shape.slab(rounded(wide, step - gap, .006, 0, z), side * deep / 2 + (.018 if side < 0 else 0), side * deep / 2 - (0 if side < 0 else .018), "crateX", .003, 2)
            x = side * (wide / 2 - .009)
            shape.rings([[(x + a * .009, b * (deep / 2 - .02), z + c * (step - gap) / 2) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for c in (-1, 1)], "crateX")
    for i in range(4):  # The lid
        y = deep * ((i + .5) / 4 - .5)
        shape.rings([[(a * (wide / 2 + .012), y + b * (deep / 8 - gap / 2), high + z) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for z in (0, .020)], "woodDark" if i == 1 else "crateX")
    for x in (1, -1):
        for y in (1, -1):
            for low in (0, high - .10):
                shape.lathe([(low - .002, .012), (low, .022), (low + .10, .022), (low + .102, .012)], "brass", (x * (wide / 2 - .006), y * (deep / 2 - .006), 0), "Z", 12)
    return shape.finish(name)


def suitcase():
    shape, wide, deep, high = Shape(), .62, .20, .42
    shape.slab(rounded(wide, high, .05, 0, high / 2), deep / 2, -deep / 2, "leather", .018, 4)
    for x in (.17, -.17):
        shape.slab(rounded(.045, high + .012, .010, x, high / 2), deep / 2 + .006, -deep / 2 - .006, "woodDark", .004, 2)
        shape.slab(rounded(.052, .040, .006, x, high * .72), -deep / 2, -deep / 2 - .013, "brass", .003, 2)
    shape.wire([(-.075, 0, high - .005), (-.068, 0, high + .032), (-.03, 0, high + .043), (.03, 0, high + .043), (.068, 0, high + .032), (.075, 0, high - .005)], .011, "leather", 8)
    return shape.finish("CampSuitcase")


def sign_rod():
    """Fits in the stick of robot_sign() in build_props.py, only the end sticks out. The origin is the grip."""
    shape, big = Shape(), ROD_SCALE
    shape.lathe([(z * big, r * big) for z, r in ((-.0565, .0040), (-.0555, .0056), (-.0495, .0060), (-.0485, .0044), (.112, .0044), (.113, .003))], "brass", (0, .0062 * big, 0), "Z", 16)
    return shape.finish("SignRod")


def put(thing, x, y, turn, z=0., lean=0.):
    thing.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X")
    return thing


from mathutils import Matrix

things = [mast(), ball(), put(crate("CampCrate", .86, .56, .54, 4), .62, -.12, 14), put(crate("CampCrateSmall", .56, .42, .36, 3), .55, -.10, -9, .562),
          put(suitcase(), .30, -.62, -24, .0, -9)]
rod = sign_rod()
choose(things)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
unwrap([*things, rod])
bake([*things, rod])
one = bpy.data.materials.new("Camp")
for thing in [*things, rod]:
    thing.data.materials.clear()
    thing.data.materials.append(one)
    for face in thing.data.polygons:
        face.material_index = 0
rod.data.transform(Matrix.Scale(1 / ROD_SCALE, 4))
export([rod], "SignRod")
choose(things)
bpy.ops.object.join()
bpy.context.view_layer.objects.active.name = bpy.context.view_layer.objects.active.data.name = "Camp"
export([bpy.context.view_layer.objects.active], "Camp")
