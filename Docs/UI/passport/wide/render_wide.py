"""Renders the parts of the wide passport for the preview: straight from the front, every part on nothing. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_wide.py -- [pixels per mm] [samples] [names of parts]
It uses the shapes and materials of ../build_passport.py, and the lesson screen of the game. No model for the game comes out of it yet: that is the next step,
after the design is approved. Sizes are in metres, the front is -Y."""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SCALE = float(ARGS[0]) if ARGS else 5
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 48

ONLY = ARGS[2:]


def shapes_of(path):
    """Everything in a build script up to the part that builds and bakes."""
    script = open(path).read().split("\nbpy.ops.wm.read_factory_settings")[0]
    names = {"__name__": "shapes", "__file__": path}
    exec(compile(script, path, "exec"), names)
    return names


case = shapes_of(os.path.join(HERE, "..", "build_passport.py"))
lesson = shapes_of(os.path.join(HERE, "..", "..", "..", "..", "Assets", "Art", "Props", "Source~", "build_lesson.py"))
kit, Shape, rounded = case["kit"], case["Shape"], case["rounded"]
HALF, HIGH, DEEP = case["WIDE"], case["HIGH"], case["DEEP"]
WIDE = HALF * 2  # The journey gets two halves

kit.KINDS["lining"] = lambda n: kit.board(n, "b8543a", "7a2f1f")
kit.KINDS["paper"] = lambda n: kit.board(n, "ecd8ac", "b08a55")
kit.KINDS["thread"] = lambda n: kit.plain(n, "e9d3a0", .85)
kit.KINDS["leatherTeal"] = lambda n: kit.leather(n, "0f474c", "4f8f8b")


def journal(with_paper=True):
    """The side with the paper. It is twice as wide, and folds in the middle like the board of a board game."""
    k = Shape()
    case["WIDE"] = WIDE
    case["shell"](k, -1)
    case["WIDE"] = HALF
    k.box(-WIDE - .0032, -WIDE + .0016, .0010, .0100, -.0110, .0110, "brass", .0010)
    k.ball((-WIDE - .0032, .0058, 0), .0036, "brass", "X", 14, .6)
    # The fold: a gap in both rims, and a hinge in each
    for up in (1, -1):
        z = up * (HIGH / 2 - .0040)
        k.box(-HALF - .0005, -HALF + .0005, -.0004, .0030, z - .0042, z + .0042, "hole", .0001, 1)
        for side in (-1, 1):
            k.box(-HALF + side * .0058 - .0044, -HALF + side * .0058 + .0044, -.0009, .0010, z - .0026, z + .0026, "brass", .0006)
            k.screw(-HALF + side * .0066, z, -.0009, .0011)
        k.lathe([(-.0030, .0009), (-.0026, .0016), (.0026, .0016), (.0030, .0009)], "brass", (-HALF, -.0006, z), "Z", 12)
    if with_paper:
        x = -WIDE / 2
        for i in range(4):
            shift = random.uniform(-.0005, .0005)
            k.slab(rounded(WIDE - .0200, .1560, .0022, x + shift, -.0040 + shift), .0092 - i * .0010, .0083 - i * .0010, "paper", .00018, 1)
    return k.finish("Journal")


def rings():
    """On their own, because they lie over the paper."""
    k = Shape()
    for x in (-HALF * 1.5, -HALF * .5):
        for side in (-1, 1):
            ring = [(x + side * .034, .0058 + .0068 * math.sin(a), .0738 + .0072 * math.cos(a)) for a in (2 * math.pi * i / 20 for i in range(20))]
            k.wire(ring, .0011, "brass", 7, True)
            k.box(x + side * .034 - .0065, x + side * .034 + .0065, .0060, .0092, .0755, .0838, "brass", .0008)
    return k.finish("Rings")


# The right half with room between the keys: 4.9 mm everywhere, also above the plate and below the last key
PLATE, SPOTS = .0706, (.0405, .0052, -.0301, -.0654)


def keys_side():
    """As right_half in build_passport.py, with a smaller plate and smaller frames."""
    k = Shape()
    case["shell"](k, 1)
    x = HALF / 2
    k.slab(rounded(HALF - .0150, HIGH - .0150, .005, x, 0), case["FLOOR"], .0074, "woodDark", .0010, 2, False)
    k.slab(rounded(.1060, .0174, .0036, x, PLATE), .0076, .0056, "enamelTeal", .0008, 2)
    k.frame(rounded(.1100, .0200, .0046, x, PLATE), rounded(.1048, .0160, .0030, x, PLATE), .0076, .0048, "brass", .0006)
    for z in SPOTS:
        k.frame(rounded(.1100, .0304, .0060, x, z), rounded(.1052, .0274, .0048, x, z), .0076, .0040, "brass", .0009)
        k.slab(rounded(.1054, .0276, .0048, x, z), .0076, .0070, "hole", .0001, 1, False)
    for i in range(7):
        k.lathe([(-.0116, .0018), (-.0112, .0027), (.0112, .0027), (.0116, .0018)], "brass", (0, .0001, (i - 3) * .0245), "Z", 12)
    k.box(HALF - .0016, HALF + .0032, .0010, .0075, -.0110, .0110, "brass", .0010)
    k.wire([(HALF + .0014, y, z) for y, z in ((.0012, -.0055), (-.0035, -.0055), (-.0050, -.0035), (-.0050, .0035), (-.0035, .0055), (.0012, .0055))],
           .0011, "brass", 7)
    return k.finish("KeysSide")


def small_key(kind):
    k = Shape()
    k.slab(rounded(.1030, .0254, .0044), .0072, -.0024, kind, .0030, 4, False)
    return k.finish("SmallKey")


def clip():
    """Holds the photo on the page."""
    k = Shape()
    path = [(-.0042, -.010), (-.0042, .006), (-.0030, .0088), (0, .0100), (.0030, .0088), (.0042, .006), (.0042, -.0090), (.0033, -.0112),
            (.0014, -.0122), (-.0006, -.0112), (-.0014, -.0090), (-.0014, .0030), (0, .0046), (.0014, .0030), (.0014, -.0050)]
    fine = kit.soften(path, .0012)
    k.wire([(x, 0, z) for x, z in fine][4:-4], .00075, "brass", 8)
    return k.finish("Clip")


def label():
    """A small board with an arrow point: something you can press."""
    k = Shape()
    w, h = .0620, .0170
    k.slab(kit.soften([(-w / 2, -h / 2), (w / 2 - .0085, -h / 2), (w / 2, 0), (w / 2 - .0085, h / 2), (-w / 2, h / 2)], .0016), .0030, 0, "paintTeal", .0009, 3)
    k.screw(-w / 2 + .0045, 0, 0, .0015)
    return k.finish("Label")


def lesson_key(kind):
    k = Shape()
    k.slab(rounded(.2130, .0700, .0120), .010, -.012, kind, .0060, 4, False)
    return k.finish("LessonKey")


def light(name, place, size, power, colour):
    lamp = bpy.data.lights.new(name, "AREA")
    lamp.size, lamp.energy, lamp.color = size, power, colour
    thing = bpy.data.objects.new(name, lamp)
    thing.location = place
    thing.rotation_euler = (-thing.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)


def use_skins():
    """The materials are made to be baked. Here they are lit directly."""
    for n, ends, end, _ in kit.OUTPUTS.values():
        skin, pack = ends["Normal"], ends["Surface"].inputs["Color"].links[0].from_node
        n.put(skin.inputs["Base Color"], ends["Color"].inputs["Color"].links[0].from_socket)
        for socket, name in ((1, "Roughness"), (2, "Metallic")):
            source = pack.inputs[socket]
            n.put(skin.inputs[name], source.links[0].from_socket if source.links else source.default_value)
        n.put(end.inputs["Surface"], skin.outputs[0])


def render(thing, name, x, wide, high, scale=SCALE):
    """`x` is the middle of the picture; sizes in millimetres."""
    if ONLY and name not in ONLY:
        return
    for other in bpy.context.scene.objects:
        if other.type == "MESH":
            other.hide_render = other != thing
    scene = bpy.context.scene
    camera = scene.camera
    camera.location = (x / 1000, -1, 0)
    camera.data.ortho_scale = max(wide, high) / 1000
    scene.render.resolution_x, scene.render.resolution_y = round(wide * scale), round(high * scale)
    scene.render.filepath = os.path.join(HERE, "images", name + ".png")
    bpy.ops.render.render(write_still=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("World")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.62, .60, .58, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = .75
random.seed(11)
keys = case["right_half"]()
parts = [(keys, "case-keys", 69, 150, 196), (journal(), "case-journal", -138, 288, 196), (rings(), "rings", -138, 288, 196),
         (case["key"]("Main", "keyCoral"), "key-main", 0, 118, 34), (case["key"]("Key", "keyCream"), "key", 0, 118, 34),
         (keys_side(), "case-keys-small", 69, 150, 196), (small_key("keyCoral"), "key-small-main", 0, 107, 30), (small_key("keyCream"), "key-small", 0, 107, 30),
         (clip(), "clip", 0, 14, 28), (label(), "label", 0, 66, 21),
         (case["left_half"](), "case-now", -69, 150, 196),
         (lesson["rod"](), "lesson-rod", 0, 1160, 50, 1.4), (lesson["roll"](), "lesson-roll", 0, 1020, 56, 1.4),
         (lesson["bar"](), "lesson-bar", 0, 1040, 90, 1.4), (lesson["rail"](), "lesson-rail", 0, 750, 150, 1.4),
         (lesson_key("keyCream"), "lesson-key", 0, 217, 74, 2), (lesson_key("keyCoral"), "lesson-key-main", 0, 217, 74, 2)]
camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
camera.data.type = "ORTHO"
camera.rotation_euler = (math.pi / 2, 0, 0)
scene.collection.objects.link(camera)
scene.camera = camera
light("Key", (-.5, -.9, .9), .5, 13, (1, .93, .82))
light("Fill", (.8, -1, .1), .8, 4, (.8, .9, 1))
use_skins()
scene.render.engine = "CYCLES"
found = bpy.context.preferences.addons["cycles"].preferences
found.compute_device_type = "METAL"
found.get_devices()
for device in found.devices:
    device.use = device.type == "METAL"
scene.cycles.device = "GPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
for part in parts:
    render(*part)
