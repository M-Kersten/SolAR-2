"""Builds what stands around the travel kiosk and hangs in it: the screen with posters, the map of the trip, the bookcase with
souvenirs, a small planetarium that turns, plants, and what hangs or lies on the kiosk itself. Run it in this folder, after
build_kiosk_prints.py:

/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_kiosk_things.py -- [size of the textures] [samples]

It writes Models/KioskThings.fbx and Textures/KioskThings_{Color,Surface,Normal}.png. Sizes are in metres, the front is -Y.
Furniture has its origin on the floor. What belongs to the kiosk has the origin of the kiosk: the front of the counter top, in the
middle. What hangs has it at the hook. Everything with "Prints" or "Poster" in its name gets the sheet of build_kiosk_prints.py."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import prop_kit as kit  # noqa: E402
from kiosk_sheet import PLACES, SIZE as SHEET  # noqa: E402
from prop_kit import Shape, rounded, unit, cross  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE, SAMPLES = int(ARGS[0]) if ARGS else 2048, int(ARGS[1]) if len(ARGS) > 1 else 32
MODELS, TEXTURES = os.path.join(HERE, "..", "Models"), os.path.join(HERE, "..", "Textures")


# --- New materials --------------------------------------------------------------------------------------------------
def leaf_skin(n, code, light):
    spots = n.noise(34, 4)
    colour = n.mix(n.step(spots, .35, .75), kit.rgb(code), kit.rgb(light))
    return n.mix(n.math("MULTIPLY", n.step(n.noise(9, 3), .55, .8), .3), colour, kit.rgb("a9a24a")), .55, 0., n.noise(160, 3), .0004


def globe(n, dark, light, bands=False):
    """A painted ball, with land or with stripes."""
    pattern = n.noise(1., 3, (6., 6., 150.), twist=.4) if bands else n.noise(46, 5)
    colour = n.mix(n.step(pattern, .44, .56), kit.rgb(dark), kit.rgb(light))
    return n.mix(n.math("MULTIPLY", n.edge(.002), .4), colour, kit.rgb("f3dfb4")), .38, 0., pattern, .0003


def stone(n):
    colour = n.mix(n.step(n.noise(60, 6), .3, .7), kit.rgb("4c4a48"), kit.rgb("98938a"))
    return n.mix(n.math("MULTIPLY", n.step(n.noise(260, 3), .6, .7), .5), colour, kit.rgb("2a2928")), .95, 0., n.noise(70, 6), .004


GLOBES = {"Sun": ("f0a02c", "ffd873", False), "Mercury": ("77604b", "b89a78", False), "Venus": ("d49a45", "f3dc9c", True), "Earth": ("1d6f96", "6fae6c", False),
          "Mars": ("9c3a1c", "dd7644", False), "Jupiter": ("a9552f", "f0d3a0", True), "Saturn": ("c08a40", "f0d696", True),
          "Uranus": ("6fb9bb", "b5e0d8", True), "Neptune": ("1f5aa0", "4f93cc", True)}
for name_, (dark_, light_, bands_) in GLOBES.items():
    kit.KINDS["ball" + name_] = lambda n, d=dark_, l=light_, b=bands_: globe(n, d, l, b)
kit.KINDS.update({
    "leaf": lambda n: leaf_skin(n, "2c6b3c", "5c9a4c"), "leafDark": lambda n: leaf_skin(n, "1d5136", "3a7a48"), "leafPale": lambda n: leaf_skin(n, "5d8f58", "9cbc78"),
    "stem": lambda n: kit.plain(n, "5b6b35", .7), "cactus": lambda n: leaf_skin(n, "3d7a52", "6fa568"), "flower": lambda n: kit.plain(n, "f07a52", .6),
    "soil": lambda n: kit.plain(n, "3a2619", .97), "clay": lambda n: kit.enamel(n, "c8663c", .9), "potCream": lambda n: kit.enamel(n, "ecd8ac", .85),
    "potTeal": lambda n: kit.enamel(n, "1f6a70", .85), "stone": stone, "carton": lambda n: kit.board(n, "b98a55", "7a5330"), "pages": lambda n: kit.board(n, "ead9b4", "b8925e"),
    "coverRed": lambda n: kit.leather(n, "8d2f1a", "c8643c"), "coverBlue": lambda n: kit.leather(n, "1f4270", "4f7fae"), "coverGreen": lambda n: kit.leather(n, "1f5f52", "5a9a86"),
    "coverSand": lambda n: kit.leather(n, "b88a45", "e6c684"), "tinCoral": lambda n: kit.enamel(n, "e2683c", .8), "tinCream": lambda n: kit.enamel(n, "f1e2be", .85),
})


# --- Tools ----------------------------------------------------------------------------------------------------------
class Placed:
    """Everything that is added to a shape inside `with Placed(...)` is turned and moved together."""

    def __init__(self, shape, at=(0, 0, 0), turn=0., lean=0., roll=0., size=1.):
        self.shape = shape
        self.matrix = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X") \
            @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Scale(size, 4)

    def __enter__(self):
        self.before = len(self.shape.mesh.verts)
        return self.shape

    def __exit__(self, *_):
        self.shape.mesh.verts.ensure_lookup_table()
        for vert in self.shape.mesh.verts[self.before:]:
            vert.co = self.matrix @ vert.co


class Leaves(Shape):
    """Thin leaves with two sides. They have no inside, so nothing may turn their faces around."""

    def blade(self, points, kind, thick=.0005):
        """An outline in space, as a fan from its first point."""
        a, b, c = (Vector(points[i]) for i in (0, 1, -1))
        up = (b - a).cross(c - a).normalized() * thick / 2
        for side in (1, -1):
            verts = [self.mesh.verts.new(Vector(p) + up * side) for p in points][::side]
            self.dress([self.mesh.faces.new((verts[0], verts[i], verts[i + 1])) for i in range(1, len(verts) - 1)], kind)

    def leaf(self, start, along, across, long, wide, kind, fold=.18):
        """A pointed leaf, a little folded along its middle."""
        s, a, c = Vector(start), Vector(along).normalized(), Vector(across).normalized()
        down = a.cross(c).normalized() * wide * fold
        middle, tip = s + a * long * .42, s + a * long
        self.blade([s, middle + c * wide / 2 - down, tip, middle - c * wide / 2 - down], kind)

    def stalk(self, points, radius, kind="stem"):
        """With three sides."""
        self.wire(points, radius, kind, 3)

    def finish(self, name):
        data = bpy.data.meshes.new(name)
        self.mesh.to_mesh(data)
        self.mesh.free()
        for kind in self.kinds:
            data.materials.append(kit.material(kind))
        thing = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(thing)
        print("PROP", name, "triangles", sum(len(p.vertices) - 2 for p in data.polygons))
        return thing


class Prints:
    """Paper with a piece of the sheet on it."""

    def __init__(self):
        self.verts, self.faces, self.uvs = [], [], []

    def lay(self, name, matrix, wide, high, columns=1, rows=1, bend=None):
        """`matrix` puts the middle in its place. The paper lies in XZ and faces -Y. `bend` gives how far a point comes forward, for
        places from -1 to 1."""
        x, y, w, h = PLACES[name]
        first = len(self.verts)
        for row in range(rows + 1):
            for column in range(columns + 1):
                a, b = column / columns, row / rows
                forward = bend(a * 2 - 1, b * 2 - 1) if bend else 0
                self.verts.append(matrix @ Vector(((a - .5) * wide, -forward, (b - .5) * high)))
                self.uvs.append(((x + 1 + a * (w - 2)) / SHEET, 1 - (y + h - 1 - b * (h - 2)) / SHEET))
        for row in range(rows):
            for column in range(columns):
                i = first + row * (columns + 1) + column
                self.faces.append((i, i + 1, i + columns + 2, i + columns + 1))

    def blank(self, corners):
        """The empty back of the paper: a clean place on the sheet."""
        first = len(self.verts)
        self.verts += [Vector(c) for c in corners]
        self.uvs += [(2000 / SHEET, 1 - 500 / SHEET)] * len(corners)
        self.faces.append(tuple(range(first, first + len(corners))))

    def finish(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts, [], self.faces)
        layer = data.uv_layers.new(name="UVMap")
        for face in data.polygons:
            face.use_smooth = True
            for corner in face.loop_indices:
                layer.data[corner].uv = self.uvs[data.loops[corner].vertex_index]
        data.materials.append(bpy.data.materials.get("KioskPrints") or bpy.data.materials.new("KioskPrints"))
        thing = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(thing)
        print("PRINT", name, "triangles", sum(len(p.vertices) - 2 for p in data.polygons))
        return thing


def at(x=0, y=0, z=0, turn=0., lean=0., roll=0.):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(lean), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y")


def pin(k, x, y, z, radius=.0045, kind="brass"):
    k.lathe([(-radius * .9, radius * .35), (-radius * .7, radius * .85), (0, radius)], kind, (x, y, z), "Y", 8)


def pot(k, x, y, z, radius, high, kind):
    """A pot with a rim, and soil in it."""
    rim = high * .16
    k.lathe([(0, radius * .70), (high * .02, radius * .74), (high - rim, radius * .93), (high - rim + .0015, radius * 1.02), (high - .002, radius * 1.04),
             (high, radius * 1.01), (high, radius * .92), (high * .86, radius * .88)], kind, (x, y, z), "Z", 20)
    k.lathe([(high * .84, radius * .5), (high * .87, radius * .89), (high * .90, radius * .3)], "soil", (x, y, z), "Z", 12)


# --- The screen with posters --------------------------------------------------------------------------------------
WIDE, FOLD = .470, 12
POSTER, ROWS = (.360, .480), (1.268, .756)
HUNG = (("venus", "uranus"), ("jupiter", "mercury"), ("saturn", "neptune"))


def folds():
    """Where every panel of the screen begins and how it is turned, from left to right."""
    x, y = -1.5 * WIDE * math.cos(math.radians(FOLD)), .045
    for i in range(3):
        turn = -FOLD if i % 2 == 0 else FOLD
        yield i, x, y, turn
        x, y = x + WIDE * math.cos(math.radians(turn)), y + WIDE * math.sin(math.radians(turn))


def screen():
    k = Shape()
    for i, x, y, turn in folds():
        with Placed(k, (x, y, 0), turn):
            for a in (.0, WIDE - .034):
                k.box(a + .001, a + .033, -.015, .013, 0, 1.535, "woodZ", .003, 1)
            for low, high in ((.075, .120), (.462, .500), (1.518, 1.535)):
                k.box(.034, WIDE - .034, -.011, .009, low, high, "woodX", .002, 1)
            top = [(.001, 1.535)] + [(WIDE / 2 - math.cos(a) * (WIDE / 2 - .001), 1.548 + .045 * math.sin(a)) for a in (math.pi * j / 14 for j in range(15))] + [(WIDE - .001, 1.535)]
            k.slab(top[::-1], .013, -.015, "woodX", .003, 1)
            for j in range(4):  # Planks with a groove between them
                a, b = .034 + (WIDE - .068) * j / 4, .034 + (WIDE - .068) * (j + 1) / 4
                k.box(a + .0008, b - .0008, -.003, .006, .118, .464, "paintTeal", .0016, 1)
            k.box(.034, WIDE - .034, -.002, .006, .498, 1.520, "paintDeep", .001, 1)
            k.box(.034, WIDE - .034, .0045, .0055, .118, .464, "hole", .0002, 1)
            for row in ROWS:
                for side in (-1, 1):
                    pin(k, WIDE / 2 + side * (POSTER[0] / 2 - .014), -.0075, row + POSTER[1] / 2 - .013)
        if i < 2:  # Brass hinges where two panels meet
            end = Matrix.Rotation(math.radians(turn), 4, "Z") @ Vector((WIDE, -.016, 0))
            for z in (.30, .80, 1.36):
                k.lathe([(-.026, .003), (-.025, .0048), (.025, .0048), (.026, .003)], "brass", (x + end.x, y + end.y, z), "Z", 10)
    return k.finish("PosterScreen")


def hung(names):
    """Posters are never quite flat: the corners at the bottom come loose."""
    p = Prints()
    for i, x, y, turn in folds():
        for row, name in zip(ROWS, HUNG[i]):
            if name not in names and not (name == "uranus" and "uranus-photo" in names):
                continue
            loose = random.Random(name)
            left, right, belly = loose.uniform(.004, .013), loose.uniform(.004, .013), loose.uniform(.001, .003)

            def bend(a, b, left=left, right=right, belly=belly):
                low = max(0, -b) ** 2
                return .0012 + belly * (1 - b * b) + low * (left * max(0, -a) ** 2 + right * max(0, a) ** 2)
            tilt = loose.uniform(-.7, .7)
            print_ = "uranus-photo" if "uranus-photo" in names else name
            p.lay(print_, at(x, y, 0, turn) @ at(WIDE / 2, -.0032, row, roll=tilt), *POSTER, 4, 5, bend)
    return p


# --- The map on its stand, as at school ---------------------------------------------------------------------------------
MAP = (.80, .5286)
HOOK = 1.665  # Above the floor


def map_stand():
    k = Shape()
    k.lathe([(.03, .011), (.034, .0135), (1.70, .0135), (1.708, .010), (1.712, .017), (1.732, .017), (1.742, .008)], "poleZ", (0, .02, 0), "Z", 12)
    for a in (90, 210, 330):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.wire([(c * .02, .02 + s * .02, .30), (c * .10, .02 + s * .10, .16), (c * .25, .02 + s * .25, .012)], .0105, "woodHandle", 8)
        k.lathe([(0, .013), (.012, .015), (.016, .010)], "rubber", (c * .25, .02 + s * .25, 0), "Z", 8)
    k.lathe([(.275, .020), (.28, .022), (.325, .022), (.33, .020)], "brass", (0, .02, 0), "Z", 12)
    k.wire([(0, .012, 1.69), (0, -.012, 1.695), (0, -.020, 1.682), (0, -.017, 1.668)], .0035, "iron", 6)
    return k.finish("MapStand")


def map_rods():
    """The two rods and the cord. The origin is the hook."""
    k = Shape()
    top = -.115
    for z, r in ((top, .0125), (top - MAP[1] + .004, .0125)):
        k.lathe([(-.435, .006), (-.432, .013), (-.424, .016), (-.416, .013), (-.410, r), (.410, r), (.416, .013), (.424, .016), (.432, .013), (.435, .006)], "woodDark", (0, 0, z), "X", 10)
    k.wire([(-.30, 0, top + .012), (0, 0, .004), (.30, 0, top + .012)], .0022, "twine", 5)
    for x in (-.30, .30):
        k.loop((x, 0, top), .0045, .0155, .0022, "twine", "YZ")
    return k.finish("MapRods")


def map_paper():
    p = Prints()
    middle = -.115 - MAP[1] / 2

    def bend(a, b):  # It has been rolled up for years
        return .0125 + .006 * math.sin(a * 2.4 + .6) * (1 - b * b) + .004 * (1 - b * b)
    p.lay("map", at(0, 0, middle), *MAP, 10, 4, bend)
    z0, z1, x = middle - MAP[1] / 2, middle + MAP[1] / 2, MAP[0] / 2
    for a, b in ((-x, 0), (0, x)):
        p.blank([(b, -.008, z0), (a, -.008, z0), (a, -.008, z1), (b, -.008, z1)])
    return p.finish("MapPrints")


# --- The bookcase -----------------------------------------------------------------------------------------------------
CASE, DEEP = .66, .25
BOARDS = (.070, .360, .640, .910, 1.160)  # Their tops
COVERS = ("leather", "coverSand", "coverGreen", "coverRed", "leather", "coverSand", "coverBlue", "leatherDark", "leatherTeal")


def books():
    """Place, width, height and lean of every book on the top shelf."""
    x = -CASE / 2 + .028
    for i in range(9):
        high = (.176, .188, .182, .196, .190, .200, .180, .170, .186)[i]
        wide = high * 56 / 340
        lean = 9. if i == 8 else 0.
        x += .022 if i == 8 else 0
        yield i, x + wide / 2, wide, high, lean
        x += wide + .0012


def book(k, i, wide, high, deep=.145):
    """It stands on its lower edge with its back to the player."""
    k.box(-wide / 2, wide / 2, 0, .006, 0, high, COVERS[i], .0022, 1)
    for side in (-1, 1):
        k.box(side * wide / 2 - .0013, side * wide / 2 + .0013, .004, deep, 0, high, COVERS[i], .0008, 1)
    k.box(-wide / 2 + .001, wide / 2 - .001, .005, deep - .004, .003, high - .004, "pages", .0008, 1)


def bookcase():
    k = Shape()
    half = CASE / 2
    for side in (-1, 1):
        k.box(side * half - .011, side * half + .011, 0, DEEP, 0, 1.140, "woodZ", .003, 1)
        k.box(side * half - .014, side * half + .014, -.003, .030, 0, .050, "brass", .002, 1)
    for i, top in enumerate(BOARDS):
        out = .018 if i == 4 else 0
        k.box(-half + .010 - out * 1.8, half - .010 + out * 1.8, .004 - out, DEEP + (.004 if i == 4 else -.004), top - .020, top, "woodX", .003, 1)
    for j in range(5):
        a, b = -half + .008 + (CASE - .016) * j / 5, -half + .008 + (CASE - .016) * (j + 1) / 5
        k.box(a + .0008, b - .0008, DEEP - .010, DEEP - .001, .050, 1.142, "paintTeal", .0016, 1)
    k.box(-half + .009, half - .009, DEEP - .0025, DEEP - .0005, .050, 1.142, "hole", .0004, 1)
    # Books, read so often that they are worn
    shelf = BOARDS[3]
    for i, x, wide, high, lean in books():
        with Placed(k, (x, .030 + .004 * math.sin(i * 2.3), shelf), 0, 0, -lean):
            book(k, i, wide, high)
    with Placed(k, (.105, .070, shelf + .002), 0, -14):  # The guide to Mars, with its cover to the player
        k.box(-.0665, .0665, 0, .013, 0, .176, "coverRed", .002, 1)
        k.box(-.064, .066, .002, .011, .003, .173, "pages", .001, 1)
    k.wire([(.060, .058, shelf + .004), (.060, .052, shelf + .016), (.060, .064, shelf + .003), (.060, .15, shelf + .003), (.075, .118, shelf + .10)], .0020, "brass", 5)
    k.wire([(.150, .058, shelf + .004), (.150, .052, shelf + .016), (.150, .064, shelf + .003), (.150, .15, shelf + .003), (.135, .118, shelf + .10)], .0020, "brass", 5)
    planet_on_stand(k, .247, .10, shelf, .044, "ballMars")
    # Magazines, with their covers to the player
    shelf = BOARDS[2]
    k.box(-half + .012, half - .012, .024, .034, shelf, shelf + .014, "woodX", .002, 1)
    k.box(-half + .012, half - .012, .034, .110, shelf, shelf + .0095, "woodX", .001, 1)
    for i, x in enumerate((-.198, 0, .198)):
        with Placed(k, (x, .040, shelf + .010), (1.5, -1, .8)[i], -13):
            for j in range(3):
                k.box(-.0790 + .002 * j, .0790 + .0015 * j, .0045 * j, .0045 * j + .0036, 0, .209 - .002 * j, "pages", .0006, 1)
    # Souvenirs
    shelf = BOARDS[1]
    mug(k, -.253, .085, shelf, "tinCream", 28)
    mug(k, -.142, .105, shelf, "potTeal", 20)
    tin_rocket(k, -.022, .105, shelf)
    k.box(.055, .185, .050, .150, shelf, shelf + .030, "woodDark", .004)
    rock(k, .120, .100, shelf + .030, .046)
    planet_on_stand(k, .254, .100, shelf, .034, "ballSaturn", True)
    # A box full of them
    shelf = BOARDS[0]
    k.box(-.285, .005, .035, .215, shelf, shelf + .190, "carton", .003, 1)
    for x0, x1 in ((-.285, -.142), (-.138, .005)):  # The flaps stand open
        with Placed(k, ((x0 + x1) / 2, .035, shelf + .190), 0, 38):
            k.box((x0 - x1) / 2, (x1 - x0) / 2, -.002, .001, -.001, .055, "carton", .0008, 1)
    z = shelf
    for i, (kind, wide, high, turn) in enumerate((("coverBlue", .200, .034, 3), ("leather", .188, .040, -5), ("coverSand", .176, .026, 7), ("coverGreen", .160, .030, -3))):
        with Placed(k, (.172, .125, z), turn):  # A pile of old ones, lying down
            k.box(-wide / 2, wide / 2, -.072, .072, 0, .0026, kind, .0010, 1)
            k.box(-wide / 2, wide / 2, -.072, .072, high - .0026, high, kind, .0010, 1)
            k.box(-wide / 2 + .004, wide / 2 - .001, -.068, .068, .002, high - .002, "pages", .001, 1)
            k.box(-wide / 2 - .001, -wide / 2 + .002, -.072, .072, 0, high, kind, .0010, 1)
        z += high
    pot(k, -.238, .115, BOARDS[4], .054, .088, "potCream")
    return k.finish("Bookcase")


def planet_on_stand(k, x, y, z, radius, kind, ring=False):
    k.lathe([(0, radius * .72), (.004, radius * .76), (.012, radius * .66), (.016, radius * .22), (radius * .55, radius * .10)], "woodDark", (x, y, z), "Z", 14)
    middle = z + .010 + radius * 1.55
    points = [(x + math.cos(a) * radius * 1.13, y, middle + math.sin(a) * radius * 1.13) for a in (math.radians(-100 + 185 * i / 12) for i in range(13))]
    k.wire(points, .0022, "brass", 5)
    with Placed(k, (x, y, middle), 0, 0, 23):
        k.lathe([(-radius * math.cos(a), max(.0004, radius * math.sin(a))) for a in (math.pi * i / 12 for i in range(13))], kind, (0, 0, 0), "Z", 20)
        if ring:
            k.lathe([(-.0008, radius * 1.28), (-.0008, radius * 1.85), (.0008, radius * 1.85), (.0008, radius * 1.28), (-.0008, radius * 1.28)], "ballSaturn", (0, 0, 0), "Z", 26)


def mug(k, x, y, z, kind, turn):
    r, high = .038, .092
    k.lathe([(0, r * .9), (.003, r * .97), (high - .003, r), (high, r * .97), (high - .002, r * .91), (.010, r * .88), (.006, r * .3)], kind, (x, y, z), "Z", 22)
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    points = [(x + (r - .002 + .027 * math.sin(a)) * c, y + (r - .002 + .027 * math.sin(a)) * s, z + high / 2 - math.cos(a) * .028) for a in (math.pi * i / 9 for i in range(10))]
    k.wire(points, .0046, kind, 7)


def tin_rocket(k, x, y, z):
    """A toy of tin. The real ones look different."""
    k.lathe([(.030, .013), (.034, .020), (.060, .026), (.095, .027), (.125, .023)], "tinCream", (x, y, z), "Z", 18)
    k.lathe([(.125, .0232), (.150, .0165), (.172, .0070), (.180, .0012)], "tinCoral", (x, y, z), "Z", 18)
    k.lathe([(.180, .0014), (.200, .0009)], "brass", (x, y, z), "Z", 6)
    k.lathe([(.022, .010), (.030, .0125), (.031, .008)], "iron", (x, y, z), "Z", 12)
    for a in (20, 140, 260):
        with Placed(k, (x, y, z), a):
            k.rings([[(px, side * .0014, pz) for px, pz in ((.021, .034), (.042, .004), (.052, .000), (.050, .020), (.026, .078))] for side in (-1, 1)], "tinCoral")
    k.lathe([(-.0290, .0010), (-.0288, .0075), (-.0262, .0088), (-.020, .0088)], "brass", (x, y, z + .100), "Y", 14)
    k.lathe([(-.0296, .0008), (-.0292, .0060), (-.026, .0062)], "enamelTeal", (x, y, z + .100), "Y", 12)


def rock(k, x, y, z, radius):
    dice = random.Random(12)
    shifts = [(Vector((dice.gauss(0, 1), dice.gauss(0, 1), dice.gauss(0, 1))).normalized(), dice.uniform(-.16, .20)) for _ in range(16)]

    def push(d):
        return 1 + sum(size * max(0, d.dot(v)) ** 6 for v, size in shifts)
    rings = []
    for i in range(1, 9):
        a = math.pi * i / 9
        ring = []
        for j in range(14):
            b = 2 * math.pi * j / 14
            d = Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), -math.cos(a)))
            p = d * radius * push(d)
            ring.append((x + p.x * 1.15, y + p.y * .9, z + max(0, radius * .70 + p.z * .80)))
        rings.append(ring)
    k.rings(rings, "stone")


def case_prints():
    p = Prints()
    shelf = BOARDS[3]
    for i, x, wide, high, lean in books():
        p.lay(f"spine-{i}", at(x, .030 + .004 * math.sin(i * 2.3) - .0004, shelf, roll=-lean) @ at(0, 0, high / 2), wide - .003, high - .003)
    p.lay("guide-cover", at(.105, .070, shelf + .002, 0, -14) @ at(0, -.0005, .088), .131, .174)
    shelf = BOARDS[2]
    for i, (x, name) in enumerate(zip((-.198, 0, .198), ("magazine-venus", "magazine-solar", "magazine-wubbo"))):
        p.lay(name, at(x, .040, shelf + .010, (1.5, -1, .8)[i], -13) @ at(0, -.0006, .1045), .158, .209, 2, 3, lambda a, b: .002 * max(0, b) ** 2 * max(0, a) ** 2)
    shelf = BOARDS[1]
    for x, y, name in ((-.253, .085, "mug-saturn"), (-.142, .105, "mug-guide")):
        curved(p, name, x, y, shelf + .046, .0386, .070, .0576)
    p.lay("moon-rock", at(.120, .0492, shelf + .0155), .070, .0257)
    p.lay("box", at(-.140, .0342, BOARDS[0] + .092), .215, .0657)
    return p.finish("BookcasePrints")


def curved(p, name, x, y, z, radius, wide, high):
    """Around a mug."""
    for i in range(6):
        px, py, w, h = PLACES[name]
        first = len(p.verts)
        for a in (i / 6, (i + 1) / 6):
            t = (a - .5) * wide / radius
            for b in (0, 1):
                p.verts.append(Vector((x + math.sin(t) * radius, y - math.cos(t) * radius, z + (b - .5) * high)))
                p.uvs.append(((px + 1 + a * (w - 2)) / SHEET, 1 - (py + h - 1 - b * (h - 2)) / SHEET))
        p.faces.append((first, first + 2, first + 3, first + 1))


def ivy():
    """It hangs down from the pot on the bookcase."""
    k, dice = Leaves(), random.Random(5)
    x, y, z = -.238, .115, BOARDS[4] + .080
    for way, down in ((-104, .15), (-122, .30), (-84, .09), (-165, .58), (-152, .36), (-178, .44), (-60, .05), (60, .05), (130, .06)):
        c, s = math.cos(math.radians(way)), math.sin(math.radians(way))
        edge = min(.17 / max(.01, abs(s)), .125 / max(.01, abs(c))) if way < -30 else .07  # Until it is over the edge of the wood
        points = [Vector((x + c * r, y + s * r, z + h)) for r, h in ((0, 0), (.035, .035), (edge * .75, .030), (edge, -.02))]
        steps = max(1, round(down / .05))
        for i in range(1, steps + 1):
            points.append(points[3] + Vector((dice.uniform(-.009, .009) + c * .004 * i, s * .002 * i, -down * i / steps)))
        k.stalk(points, .0016)
        for a, b in zip(points, points[1:]):
            for part in (.25, .75):
                spot = a.lerp(b, part)
                out = Vector((c, s, 0)) if way < -30 else Vector((c, s, .6))
                side = Vector((-s, c, 0)) * (1 if part < .5 else -1)
                size = dice.uniform(.026, .038)
                along = side * .8 + out * .55 + Vector((0, 0, -.65))
                k.leaf(spot, along, along.cross(out), size, size * .82, dice.choice(("leaf", "leaf", "leafDark", "leafPale")))
    return k.finish("Ivy")


# --- The small planetarium. It stands on the bookcase, and every planet has its own arm ------------------------------------
ORBITS = {"Mercury": (.036, .0052), "Venus": (.050, .0072), "Earth": (.066, .0076), "Mars": (.082, .0060), "Jupiter": (.105, .0145), "Saturn": (.131, .0118), "Uranus": (.153, .0090), "Neptune": (.171, .0088)}


def planetarium():
    k = Shape()
    k.lathe([(0, .058), (.004, .061), (.012, .061), (.018, .050), (.022, .022)], "woodDark", (0, 0, 0), "Z", 26)
    k.lathe([(.020, .021), (.024, .023), (.028, .012), (.036, .0072), (.128, .0060), (.129, .0035), (.140, .0032)], "brass", (0, 0, 0), "Z", 14)
    k.lathe([(.156 - .022 * math.cos(a), max(.0004, .022 * math.sin(a))) for a in (math.pi * i / 12 for i in range(13))], "ballSun", (0, 0, 0), "Z", 22)
    things = [k.finish("Planetarium")]
    for i, (name, (far, radius)) in enumerate(ORBITS.items()):
        k = Shape()
        low = .112 - i * .0100
        k.lathe([(low - .0036, .0088), (low - .003, .0098), (low + .003, .0098), (low + .0036, .0088)], "brass", (0, 0, 0), "Z", 12)
        k.wire([(.008, 0, low), (far - .010, 0, low), (far - .002, 0, low + .004), (far, 0, low + .012), (far, 0, .156 - radius * .9)], .0015, "brass", 5)
        with Placed(k, (far, 0, .156), 0, 0, 20):
            k.lathe([(-radius * math.cos(a), max(.0002, radius * math.sin(a))) for a in (math.pi * j / 8 for j in range(9))], "ball" + name, (0, 0, 0), "Z", 14)
            if name == "Saturn":
                k.lathe([(-.0004, radius * 1.3), (-.0004, radius * 1.95), (.0004, radius * 1.95), (.0004, radius * 1.3), (-.0004, radius * 1.3)], "ballSaturn", (0, 0, 0), "Z", 18)
        things.append(k.finish("Arm" + name))
    return things


# --- Plants -------------------------------------------------------------------------------------------------------------
def fern_stool():
    k = Shape()
    k.lathe([(.395, .125), (.398, .130), (.414, .130), (.418, .125)], "woodDark", (0, 0, 0), "Z", 24)
    for a in (45, 165, 285):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.wire([(c * .085, s * .085, .400), (c * .125, s * .125, .004)], .0115, "woodHandle", 8)
        k.wire([(c * .105, s * .105, .20), (math.cos(math.radians(a + 120)) * .105, math.sin(math.radians(a + 120)) * .105, .20)], .0065, "woodHandle", 6)
    pot(k, 0, 0, .418, .098, .165, "tinCoral")
    return k.finish("FernStool")


def fern():
    """The origin is where the leaves come out of the soil, so the plant can move a little around it."""
    k, dice = Leaves(), random.Random(9)
    count = 19
    for i in range(count):
        way = 2 * math.pi * (i * .381966 % 1) + dice.uniform(-.1, .1)
        up = 1 - i / count  # The youngest stand up, the oldest hang down
        if math.sin(way) < -.72 and up < .5:  # The name on the pot stays free
            continue
        long = .22 + .13 * math.sin(math.pi * (.25 + .7 * (1 - up)))
        out = Vector((math.cos(way), math.sin(way), 0))
        points = []
        for j in range(8):
            t = j / 7
            rise = long * ((.55 + .75 * up) * t - (.62 + .30 * (1 - up)) * t * t * 1.05)
            points.append(out * (.010 + long * t * (.98 - .45 * up)) + Vector((0, 0, rise)))
        k.stalk(points, .0017)
        kind = dice.choice(("leaf", "leaf", "leafDark", "leafPale" if up > .6 else "leaf"))
        pairs = 11
        for j in range(1, pairs + 1):
            t = j / pairs * 7
            a = min(6, int(t))
            spot, along = points[a].lerp(points[a + 1], t - a), (points[a + 1] - points[a]).normalized()
            size = .082 * math.sin(math.pi * (.16 + .80 * j / pairs)) ** .9
            side = along.cross(Vector((0, 0, 1))).normalized()
            for s in (1, -1):
                to = side * s + along * .42 - Vector((0, 0, .16))
                k.leaf(spot, to, along * s, size, size * .30, kind, .1)
        k.leaf(points[-1], points[-1] - points[-2], side, .030, .012, kind)
    return k.finish("FernLeaves")


# --- On the kiosk itself ----------------------------------------------------------------------------------------------------
def on_kiosk():
    k = Shape()
    # Holders on the front, on both sides of the keys
    for x, wide in ((-.374, .172), (.374, .200)):
        k.box(x - wide / 2, x + wide / 2, -.036, -.029, -.300, -.215, "woodX", .003)
        k.box(x - wide / 2, x + wide / 2, -.031, .001, -.306, -.297, "woodX", .002, 1)
        for side in (-1, 1):
            k.box(x + side * (wide / 2 - .004) - .004, x + side * (wide / 2 - .004) + .004, -.031, .001, -.300, -.215, "woodZ", .002, 1)
            pin(k, x + side * (wide / 2 - .014), -.0375, -.2575, .0040)
    with Placed(k, (-.374, -.024, -.296), 0, -5):
        for j in range(3):
            k.box(-.077 + .002 * j, .077, .0040 * j, .0040 * j + .0032, 0, .205 - .003 * j, "pages", .0006, 1)
    for x, high in ((.331, .155), (.417, .150)):
        with Placed(k, (x, -.024, -.296), 0, -5):
            for j in range(4):
                k.box(-.0395 + .0012 * j, .0395 + .0008 * j, .0036 * j, .0036 * j + .0028, 0, high + .0025 * (j % 2), "pages", .0006, 1)
    for x, z in ((-.073, .5475), (-.081, .4330)):  # Pins of the postcards
        pin(k, x, .3685, z, .0040, "tinCoral")
    # The string of the price tag, from the handle of the small suitcase over its edge
    k.wire([(.174, .3035, .482), (.186, .285, .4722), (.190, .2600, .4720), (.190, .2575, .4690)], .0010, "twine", 5)
    # A cactus. It needs almost no water, and nobody has to stay at home for it
    x, y = -.432, .112
    pot(k, x, y, 0, .030, .044, "clay")
    ribs, rings = 11, []
    for i in range(9):
        a = math.pi * (.13 + .83 * i / 8)
        rings.append([(x + math.cos(2 * math.pi * j / (ribs * 2)) * .0270 * math.sin(a) * (1 if j % 2 else .82), y + math.sin(2 * math.pi * j / (ribs * 2)) * .0270 * math.sin(a) * (1 if j % 2 else .82),
                       .068 - .036 * math.cos(a)) for j in range(ribs * 2)])
    k.rings(rings, "cactus")
    for j in range(6):
        a = 2 * math.pi * j / 6
        k.wire([(x + .006, y - .004, .101), (x + .006 + math.cos(a) * .007, y - .004 + math.sin(a) * .007, .108), (x + .006 + math.cos(a) * .011, y - .004 + math.sin(a) * .011, .109)], .0028, "flower", 5)
    k.lathe([(0, .003), (.007, .0036), (.009, .001)], "ballSun", (x + .006, y - .004, .101), "Z", 8)
    return k.finish("KioskExtras")


def kiosk_prints():
    p = Prints()
    p.lay("magazine-solar", at(-.374, -.024, -.296, 0, -5) @ at(0, -.0006, .1025), .154, .2035)
    for x, high in ((.331, .155), (.417, .150)):
        p.lay("leaflet", at(x, -.024, -.296, 0, -5) @ at(0, -.0006, high / 2), .079, high)
    p.lay("card-saturn", at(-.073, .3692, .5050, roll=-4), .128, .0911, 2, 2, lambda a, b: .0008 + .005 * max(0, -b) ** 2)
    p.lay("card-moon", at(-.081, .3692, .3905, roll=5), .128, .0911, 2, 2, lambda a, b: .0008 + .006 * max(0, -b) ** 2 * max(0, a))
    return p.finish("KioskPrints")


def price_tag():
    """It hangs from the handle of the suitcase. The origin is the handle."""
    k = Shape()
    k.wire([(0, 0, 0), (.0035, -.004, -.010), (.0010, -.005, -.0205)], .0009, "twine", 5)
    k.wire([(0, 0, 0), (-.0035, -.004, -.010), (-.0010, -.005, -.0205)], .0009, "twine", 5)
    k.slab(rounded(.054, .081, .004, 0, -.0555, 3), -.0036, -.0050, "pages", .0004, 1)
    p = Prints()
    p.lay("price", at(0, -.0055, -.0555), .052, .078)
    return k.finish("PriceTag"), p.finish("PriceTagPrints")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
random.seed(3)
furniture = [screen(), bookcase()]
stands = [map_stand(), fern_stool(), on_kiosk()]
small = [map_rods(), *planetarium()]
tag, tag_print = price_tag()
leaves = [ivy(), fern()]
things = furniture + stands + small + [tag] + leaves
fern_label = Prints()
fern_label.lay("plant", at(0, -.1005, .490), .062, .0292, 2, 1, lambda a, b: -.0045 * a * a)
prints = [hung({"venus", "jupiter", "mercury", "saturn", "neptune"}).finish("PosterPrints"), hung({"uranus"}).finish("PosterUranus"), hung({"uranus-photo"}).finish("PosterUranusPhoto"),
          map_paper(), case_prints(), kiosk_prints(), tag_print, fern_label.finish("FernPrints")]
kit.unwrap(things, [(furniture[:1], .62), (furniture[1:], .92), (small + [tag], 1.7), (leaves, .85)])
for kind in ("leaf", "leafDark", "leafPale", "stem"):
    # Light shines through a leaf, so it never gets as dark as a corner of wood. Without this, half of them bake black
    n, ends, *_ = kit.OUTPUTS[kind]
    shade = ends["Surface"].inputs["Color"].links[0].from_node.inputs[0]
    open_part = shade.links[0].from_socket
    n.put(shade, n.number(open_part, .62, 1.))
if SIZE:
    kit.bake(things, "KioskThings", TEXTURES, SIZE, SAMPLES)
kit.one_material(things, "KioskThings")
kit.export(things + prints, "KioskThings", MODELS)
print("TOTAL", sum(len(p.vertices) - 2 for t in things + prints for p in t.data.polygons), "triangles")
