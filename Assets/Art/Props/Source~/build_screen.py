"""Builds the screen that rolls out of the robot's backpack, like the roll-out solar panels of the ISS.
Run it from this folder, after build_props.py:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_screen.py -- [size] [samples]
Brass, enamel and all form tools come from build_props.py. It writes Textures/Screen_{Color,Surface,Normal}.png and
Models/Screen.fbx, with these parts. Everything that rolls out goes to +X, and the front is -Y:
   ScreenDrum   the tube that the sheet comes out of, its origin in the middle
   ScreenBar    the bar at the other end of the sheet, its origin in the middle
   ScreenBooms  two thin rods that push the sheet open, from 0 at the drum to WIDTH. Half open they are scaled along X
   ScreenSheet  the sheet between them. RobotScreen.shader draws the words on it
   ScreenArm    one half of the arm from the backpack, ARM long, from the joint at its origin along +X
   ScreenHooks  what the box with keys hangs on, its origin in the middle of that box
Turned upside down, the drum and the bar look the same: that is how the screen can also roll out to the other side."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--", *(ARGS or ["1024", "32"])]

# Everything of build_props.py up to where it makes its own props
tools = open(os.path.join(HERE, "build_props.py")).read().split("\nparts = {")[0].replace('"Props_"', '"Screen_"')
exec(compile(tools, "build_props.py", "exec"))
random.seed(5)

WIDTH, HEIGHT = .420, .194   # RobotScreenView and RobotScreen.shader know these too
BOW = .008                   # The middle comes this much towards the player
ARM = .072
STEPS = 28
HALF = HEIGHT / 2 + .010

KINDS["shell"] = lambda n: enamel(n, "f1e8d6", .20)
KINDS["coral"] = lambda n: enamel(n, "ef7340", .30)
KINDS["steel"] = lambda n: metal(n, "a9afba", "565b66", .28)


def bow(x):
    return -BOW * math.sin(math.pi * x / WIDTH)


def turned(shape, profile, kind, sides=28):
    """The same at the top and at the bottom."""
    shape.lathe(profile, kind, axis="Z", sides=sides)
    shape.lathe([(-z, r) for z, r in reversed(profile)], kind, axis="Z", sides=sides)


def drum():
    shape = Shape()
    shape.lathe([(-HALF, .0118), (-HALF + .001, .0124), (HALF - .001, .0124), (HALF, .0118)], "shell", axis="Z", sides=32)
    turned(shape, [(HALF - .012, .0128), (HALF - .0112, .0142), (HALF + .003, .0142), (HALF + .0052, .0128), (HALF + .0066, .0085), (HALF + .0070, .001)], "brass", 32)
    turned(shape, [(.0125, .0127), (.0128, .0132), (.0142, .0132), (.0145, .0127)], "brass", 32)
    shape.lathe([(-.0125, .0126), (-.0120, .0131), (.0120, .0131), (.0125, .0126)], "coral", axis="Z", sides=32)
    # The slit, with a rubber lip on both sides
    for y in (-.0042, .0042):
        shape.wire([(.0117, y, -HALF + .013), (.0117, y, HALF - .013)], .0012, "rubber", 8)
    shape.slab([(.0123, -HALF + .013), (.0123, HALF - .013), (.0100, HALF - .013), (.0100, -HALF + .013)], .0040, -.0040, "hole", .0004, 1)
    # Where the arm holds it
    shape.lathe([(.0120, .0075), (.0128, .0085), (.0165, .0085), (.0172, .0075)], "steel", axis="Y", sides=20)
    shape.ball((0, .0205, 0), .0068, "brass", "Y")
    return shape.finish("ScreenDrum")


def bar():
    shape = Shape()
    shape.lathe([(-HALF, .0050), (-HALF + .001, .0056), (HALF - .001, .0056), (HALF, .0050)], "shell", axis="Z", sides=20)
    turned(shape, [(HALF - .0130, .0058), (HALF - .0125, .0068), (HALF - .0065, .0068), (HALF - .0060, .0058)], "brass", 20)
    for side in (-1, 1):
        shape.ball((0, 0, side * (HALF + .0040)), .0082, "coral", "Z", 18)
    return shape.finish("ScreenBar")


def booms():
    shape = Shape()
    for side in (-1, 1):
        shape.wire([(WIDTH * i / STEPS, bow(WIDTH * i / STEPS), side * (HEIGHT / 2 + .0006)) for i in range(STEPS + 1)], .0021, "brass", 8)
    return shape.finish("ScreenBooms")


def arm():
    shape = Shape()
    shape.ball((0, 0, 0), .0068, "brass", "Z")
    shape.lathe([(.0040, .0036), (.0075, .0044), (.0090, .0044), (.0098, .0034), (ARM - .0098, .0034), (ARM - .0090, .0044), (ARM - .0075, .0044), (ARM - .0040, .0036)], "steel", axis="X", sides=16)
    return shape.finish("ScreenArm")


def hooks():
    """An S of brass wire: around the lower boom, and through the eye on top of the box."""
    shape = Shape()
    low, high = .062, .0745
    for x in (-.19, .19):
        points = [(x, .016 + .0042 * math.sin(a), low - .0008 - .0042 * math.cos(a)) for a in (math.radians(d) for d in range(-130, 91, 20))]
        points += [(x, .0205, low + .006), (x, .0195, high - .003)]
        points += [(x, .016 + .0040 * math.cos(a), high + .0040 * math.sin(a)) for a in (math.radians(d) for d in range(0, 211, 20))]
        shape.wire(points, .0011, "brass", 7)
    return shape.finish("ScreenHooks")


def sheet():
    """Its picture is upright: U from the drum to the bar, V from the lower to the upper boom."""
    mesh = bpy.data.meshes.new("ScreenSheet")
    points = [(WIDTH * i / STEPS, bow(WIDTH * i / STEPS), z) for i in range(STEPS + 1) for z in (-HEIGHT / 2, HEIGHT / 2)]
    mesh.from_pydata(points, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(STEPS)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        x, _, z = mesh.vertices[loop.vertex_index].co
        layer.data[loop.index].uv = (x / WIDTH, z / HEIGHT + .5)
    for face in mesh.polygons:
        face.use_smooth = True
    thing = bpy.data.objects.new("ScreenSheet", mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
made = [drum(), bar(), booms(), arm(), hooks()]
unwrap(made)
bake(made)
made.append(sheet())
one = bpy.data.materials.new("Screen")
for thing in made:
    thing.data.materials.clear()
    thing.data.materials.append(one)
    for face in thing.data.polygons:
        face.material_index = 0
export(made, "Screen")
