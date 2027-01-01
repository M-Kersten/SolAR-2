"""What the astronauts of Apollo 15 left behind on the Moon, as detailed as the player can see it from the deck. stop_moon.py uses this.
Everything is only as fine as one pixel of the painting: about 1 cm at 15 metres, and 2 mm at 3 metres.
Metres. x = right, y = ahead, z = up. Every thing is made around its own middle and then put in its place with a frame."""
import math

import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import at, land, lathe, level, meadow, paint, put, rgb, ring, rounded, skin, tube

block = meadow.block
SKINS = {}


# --- Paint ---------------------------------------------------------------------------------------------------------------
def foil(one, two, size=5., rough=.33, depth=.045, metal=.88):
    """Thin plastic with a layer of metal, wrinkled by hand: every flat bit between the wrinkles shines in its own direction."""
    def make(n):
        p, twist = n.local(), n.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
        n.put(twist.inputs[0], n.add("ShaderNodeTexNoise").outputs["Color"])
        twist.inputs[1].default_value = (.10,) * 3
        n.put(twist.inputs[2], p)
        cells = [n.add("ShaderNodeTexVoronoi") for _ in range(2)]
        for cell, scale in zip(cells, (size, size * 2.7)):
            n.put(cell.inputs["Vector"], twist.outputs[0])
            cell.inputs["Scale"].default_value = scale
        wrinkles = n.math("ADD", cells[0].outputs["Distance"], n.math("MULTIPLY", cells[1].outputs["Distance"], .42))
        shiny = n.add("ShaderNodeBsdfPrincipled")
        n.put(shiny.inputs["Base Color"], n.mix(n.step(n.noise(p, size * .8, 4, .6), .35, .65), rgb(one), rgb(two)))
        n.put(shiny.inputs["Roughness"], rough)
        shiny.inputs["Metallic"].default_value = metal
        n.put(shiny.inputs["Normal"], n.bump(wrinkles, depth))
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shiny.outputs[0])
    return make


def dusty(code, other, scale=9., rough=.8, metal=0., dust=.55, up=.01):
    """Paint or cloth with grey dust on top of it, because dust from the Moon sticks to everything."""
    def make(n):
        p = n.local()
        dirt = n.noise(p, scale, 6, .65)
        c = n.mix(n.step(dirt, .35, .7), rgb(code), rgb(other))
        lies = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .8)), .95, 1.45)
        c = n.mix(n.math("MULTIPLY", lies, dust), c, rgb("6f6c69"))
        shape = n.add("ShaderNodeBsdfPrincipled")
        n.put(shape.inputs["Base Color"], c)
        n.put(shape.inputs["Roughness"], n.math("ADD", rough, n.math("MULTIPLY", lies, .9 - rough)))
        shape.inputs["Metallic"].default_value = metal
        n.put(shape.inputs["Normal"], n.bump(n.noise(p, scale * 4, 5, .6), up))
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shape.outputs[0])
    return make


def woven(code, dark, wide, axes=(0, 1)):
    """Straps, or the woven wire of a wheel: dark squares between light lines."""
    def make(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        lines = [n.step(n.math("SINE", n.math("MULTIPLY", split.outputs[k], 2 * math.pi / wide)), -.35, .15) for k in axes]
        c = n.mix(n.math("MAXIMUM", *lines), rgb(dark), rgb(code))
        land.finish(n, c, .7, n.bump(n.math("MAXIMUM", *lines), .008))
    return make


def white_rock(n):
    """Anorthosite: the first crust of the Moon. Large pale crystals, with grey dust in the hollows."""
    p = n.local()
    cell = n.add("ShaderNodeTexVoronoi")
    n.put(cell.inputs["Vector"], p)
    cell.inputs["Scale"].default_value = 34
    tone = n.add("ShaderNodeSeparateColor")
    n.put(tone.inputs[0], cell.outputs["Color"])
    grit, wide = n.noise(p, 60, 7, .7), n.noise(p, 7, 5, .6)
    c = n.mix(n.step(tone.outputs[0], .1, .9), rgb("cfcac0"), rgb("fbf8f1"))
    c = n.mix(n.math("MULTIPLY", n.step(wide, .52, .66), .6), c, rgb("8d8983"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .62, .72), .5), c, rgb("6b6762"))
    shape = n.add("ShaderNodeBsdfPrincipled")
    n.put(shape.inputs["Base Color"], c)
    n.put(shape.inputs["Roughness"], n.math("ADD", .28, n.math("MULTIPLY", tone.outputs[1], .5)))
    n.put(shape.inputs["Normal"], n.bump(n.math("ADD", cell.outputs["Distance"], n.math("MULTIPLY", grit, .3)), .018))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shape.outputs[0])


def skins():
    SKINS.clear()
    for name, make in {
            "gold": foil("c98f35", "e3b257"), "amber": foil("a8601f", "c98234", 6.), "black": foil("1d1c1c", "34302c", 5., .42, .04, .55), "silver": foil("b9b9b8", "e2e1dd", 7., .26, .035),
            "mylar": foil("c9c9c9", "f2f1ee", 9., .20, .030, .95), "strut": dusty("a9a69e", "c4c0b6", 5., .45, .55, .35), "metal": dusty("8d8b86", "b5b2ab", 8., .4, .7, .5),
            "dark": dusty("24231f", "3a3833", 7., .6, .2, .4), "white": dusty("d9d5cb", "eeebe3", 9., .75), "cloth": dusty("bdb6a7", "d8d2c5", 14., .95, 0, .6, .02), "burnt": dusty("2a241f", "5d5043", 6., .9, 0, .2),
            "orange": dusty("b5642a", "cf8240", 8., .6), "straps": woven("c9c2b2", "55504a", .055), "wire": woven("a19e97", "35332f", .030), "tread": dusty("8f8c85", "aaa69d", 9., .5, .5, .5),
            "dish": foil("b98a3e", "dcb56a", 14., .42, .008), "lens": skin("0c0d10", "1b1d24", .12, 6., 0, 0, .7), "ribbon": dusty("c06a2e", "d98a47", 6., .7, 0, .35), "red": skin("a8322a"), "blue": skin("2f5597"),
            "green": skin("3d7d45"), "yellow": skin("d9b233"), "ink": skin("191919"), "glass": skin("16222b", "3f5c70", .10, 50., .3, 0, .9)}.items():
        SKINS[name] = paint("Moon_" + name, make)
    SKINS["anorthosite"] = paint("Moon_anorthosite", white_rock)


# --- Shapes ----------------------------------------------------------------------------------------------------------------
class Thing:
    """Parts in different paint that belong together. In the game they are one shape."""
    def __init__(self, name, frame):
        self.name, self.frame, self.parts = name, frame, {}

    def add(self, paint_, *parts, frame=None, soft=False):
        self.parts.setdefault((paint_, soft), []).extend(([frame @ Vector(p) for p in points], faces) if frame else (points, faces) for points, faces in parts)
        return self

    def put(self, faces=None, near=True, alone=None):
        """faces = {paint: how many triangles it gets in the game}. alone = the name of a shape of its own, for something that moves or glows."""
        for (key, soft), parts in self.parts.items():
            mesh = meadow.shapes(self.name + key, parts, SKINS[key])
            made = put(self.name + key, rounded(mesh) if soft else mesh, near=near)
            made.matrix_world = self.frame
            made["faces"] = (faces or {}).get(key, 1000000)
            if alone:
                made["alone"] = alone


def standing(yaw, away, turn=0., up=0., tip=(0., 0.)):
    """turn = in degrees, like a yaw: 0 looks ahead, 90 to the right."""
    return Matrix.Translation(at(yaw, away, up)) @ Matrix.Rotation(math.radians(-turn), 4, "Z") @ Matrix.Rotation(math.radians(tip[0]), 4, "X") @ Matrix.Rotation(math.radians(tip[1]), 4, "Y")


def towards(where, direction):
    """A frame at that place with its z in that direction."""
    return Matrix.Translation(where) @ Vector(direction).to_track_quat("Z", "Y").to_matrix().to_4x4()


def moved(part, x=0., y=0., z=0., turn=0., axis="Z", size=1.):
    frame = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, axis) @ Matrix.Scale(size, 4)
    return [frame @ Vector(p) for p in part[0]], part[1]


def wheel_round(rows, n, middle):
    """The same as lathe, but lying down along x."""
    points, quads = lathe(rows, n)
    return [(z + middle[0], x + middle[1], y + middle[2]) for x, y, z in points], quads


def crumpled(name, seed, size):
    """A bag, or something else soft."""
    mesh = far.boulder(name, seed, size, 5, rough=1.6, slices=9)
    points = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", points)
    faces = [tuple(p.vertices) for p in mesh.polygons]
    b.bpy.data.meshes.remove(mesh)
    return points.reshape(-1, 3).tolist(), faces


def sheet_of(rows, columns, make):
    points = [make(i / columns, j / rows) for j in range(rows + 1) for i in range(columns + 1)]
    w = columns + 1
    return points, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(rows) for i in range(columns)]


def cable(path, wide=.035, name="Cable", key="ribbon"):
    """A flat cable that lies on the dust."""
    spots = [p for p, _ in far.along([(*p, 0) for p in path], .06)]
    points = []
    for k, p in enumerate(spots):
        a, c = spots[max(0, k - 1)], spots[min(len(spots) - 1, k + 1)]
        side = Vector((c.y - a.y, a.x - c.x, 0)).normalized() * wide / 2
        wave = Vector((side.y, -side.x, 0)).normalized() * 0 + side.normalized() * .025 * math.sin(k * .31) * math.sin(k * .043 + 1)
        for s in (-1, 1):
            q = p + side * s + wave
            points.append((q.x, q.y, .012 + .006 * math.sin(k * .5 + s)))
    flat = np.array(points)
    flat[:, 2] += level(flat[:, 0], flat[:, 1])  # All at once: every question about the ground goes along all craters
    points = flat.tolist()
    faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(spots) - 1)]
    put(name, meadow.shapes(name, [(points, faces)], SKINS[key]))


# --- The lander ---------------------------------------------------------------------------------------------------------------
def lander(yaw, away):
    """The lower half of Falcon. The upper half took the two astronauts home, and its fire tore and burnt the foil on top."""
    r = b.random.Random(15)
    frame = Matrix.Translation(at(yaw, away)) @ Matrix.Rotation(math.radians(-yaw - 90 - 30), 4, "Z") @ Matrix.Rotation(math.radians(5), 4, "Y")
    t = Thing("Lander", frame)
    w, cut, low, top = 2.12, 1.02, 1.48, 3.16
    ring8 = [Vector(p) for p in ((w, -cut, 0), (w, cut, 0), (cut, w, 0), (-cut, w, 0), (-w, cut, 0), (-w, -cut, 0), (-cut, -w, 0), (cut, -w, 0))]
    solid = lambda s, z0, z1: ([p * s + Vector((0, 0, z)) for z in (z0, z1) for p in ring8], [(k, (k + 1) % 8, (k + 1) % 8 + 8, k + 8) for k in range(8)] + [tuple(range(8))[::-1], tuple(range(8, 16))])
    t.add("black", solid(.985, low, top))
    # Every side is covered with panels of foil in other colours
    for side in range(8):
        p, q = ring8[side], ring8[(side + 1) % 8]
        out = Vector(((p + q).x, (p + q).y, 0)).normalized()
        columns = 3 if side % 2 == 0 else 2
        for row, (z0, z1) in enumerate(((low + .02, 2.02), (2.04, 2.66), (2.68, top - .03))):
            edges = [0, *sorted(r.uniform(.2, .8) for _ in range(columns - 1)), 1]
            for u0, u1 in zip(edges, edges[1:]):
                if u1 - u0 < .08:
                    continue
                if side == 7 and row < 2 and u0 < .5:  # The open bay, where the rover hung
                    continue
                key = r.choices(("gold", "amber", "black", "silver"), ((5, 3, 2, .4), (4, 3, 4, .5), (2, 2, 6, 1))[row])[0]
                lift, puff = r.uniform(.012, .035), r.uniform(.01, .045)
                a, c = p.lerp(q, u0 + .006), p.lerp(q, u1 - .006)
                t.add(key, sheet_of(8, 10, lambda u, v, a=a, c=c, z0=z0, z1=z1, lift=lift, puff=puff: a.lerp(c, u) + out * (lift + puff * math.sin(math.pi * u) * math.sin(math.pi * v)) + Vector((0, 0, z0 + (z1 - z0) * v))), soft=True)
    # On top: a burnt deck, with what is left of the bolts and the pipes
    t.add("burnt", solid(.94, top, top + .05))
    t.add("dark", block(-.95, .95, -.8, .8, top + .05, top + .16), lathe([(.01, top + .22), (.42, top + .20), (.55, top + .1)], 24))
    for x, y in ((1.25, 1.05), (1.25, -1.05), (-1.25, 1.05), (-1.25, -1.05)):
        t.add("strut", tube([(x, y, top), (x, y, top + .24)], .06, 10, True), tube([(x - .2, y, top + .02), (x, y, top + .2)], .02, 6))
    for _ in range(16):  # Torn foil that stands up along the edge
        side, u = r.randrange(8), r.uniform(.05, .8)
        p, q = ring8[side], ring8[(side + 1) % 8]
        out = Vector(((p + q).x, (p + q).y, 0)).normalized()
        a, c, high, bend = p.lerp(q, u), p.lerp(q, u + r.uniform(.05, .16)), r.uniform(.10, .34), r.uniform(-.25, .3)
        t.add(r.choice(("gold", "amber", "silver")), sheet_of(4, 3, lambda u, v, a=a, c=c, high=high, bend=bend: a.lerp(c, u * (1 - .4 * v) + .2 * v) + out * bend * v * v + Vector((0, 0, top - .02 + high * v * (1 - .3 * math.sin(u * 5))))), soft=True)
    # The motor
    t.add("dark", lathe([(.75, low + .02), (.42, 1.30), (.46, 1.14), (.60, .88), (.74, .62), (.72, .62), (.57, .9)], 36), soft=True)
    # Four legs
    for k in range(4):
        a = math.radians(90 * k)
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        foot, hip = u * 4.55 + Vector((0, 0, .17)), u * 2.32 + Vector((0, 0, 3.02))
        knee = hip.lerp(foot, .52)
        t.add("strut", tube([hip, hip.lerp(foot, .6)], .095, 12), tube([hip.lerp(foot, .58), foot], .07, 12))
        t.add("gold", tube([hip.lerp(foot, .60), hip.lerp(foot, .72), hip.lerp(foot, .84), hip.lerp(foot, .93)], [.09, .098, .088, .094], 12), soft=True)
        for s in (-1, 1):
            t.add("strut", tube([u * 2.12 + v * .98 * s + Vector((0, 0, 1.60)), knee], .052, 8), tube([u * 2.12 + v * .98 * s + Vector((0, 0, 3.02)), hip.lerp(foot, .30)], .040, 8), tube([u * 2.12 + v * .98 * s + Vector((0, 0, 1.60)), hip.lerp(foot, .30)], .030, 6))
            t.add("black", tube([(u * 2.12 + v * .98 * s + Vector((0, 0, 1.60))).lerp(knee, .3), (u * 2.12 + v * .98 * s + Vector((0, 0, 1.60))).lerp(knee, .8)], .062, 8))
        t.add("amber", moved(lathe([(.06, .23), (.30, .18), (.47, .07), (.45, .0), (.01, -.02)], 28), *foot.xy), soft=True)
        if k:  # A thin wire hung under three of the feet, to feel the ground first. They bent under it
            t.add("strut", tube([foot + u * .3, foot + u * .8 + v * .2 + Vector((0, 0, -.09)), foot + u * 1.5 + v * .55 + Vector((0, 0, -.10))], .014, 6))
    # The ladder, the platform and the plate with their names
    a, c = Vector((2.50, 0, 3.05)), Vector((4.12, 0, .92))
    for s in (-.21, .21):
        t.add("strut", tube([a + Vector((.13, s, 0)), c + Vector((.13, s, 0))], .022, 8))
    t.add("strut", *[tube([a.lerp(c, k / 9) + Vector((.13, -.21, 0)), a.lerp(c, k / 9) + Vector((.13, .21, 0))], .018, 8) for k in range(10)])
    t.add("silver", ([a.lerp(c, .43) + Vector((.165, s, z)) for s, z in ((-.13, -.1), (.13, -.1), (.13, .1), (-.13, .1))], [(0, 1, 2, 3)]))
    t.add("strut", block(1.95, 2.72, -.42, .42, 3.16, 3.20), *[tube([(1.95, s, 3.2), (1.95, s, 3.62), (2.55, s, 3.62), (2.72, s, 3.2)], .018, 6) for s in (-.42, .42)])
    # The folding table with the tools, and the empty bay of the rover with its loose cords
    p, q = ring8[1], ring8[2]
    out, along = Vector((1, 1, 0)).normalized(), (q - p).normalized()
    mid = (p + q) / 2
    table = Matrix((((along.x, out.x, 0, mid.x + out.x * .06), (along.y, out.y, 0, mid.y + out.y * .06), (0, 0, 1, 1.72), (0, 0, 0, 1)))) @ Matrix.Rotation(math.radians(-14), 4, "X")
    t.add("white", block(-.52, .52, .02, .78, -.05, .0), frame=table)
    t.add("gold", sheet_of(8, 10, lambda u, v: Vector((-.56 + 1.12 * u, .80 + .03 * math.sin(u * 14), -.62 * v + .02 * math.sin(u * 9 + v * 5)))), frame=table, soft=True)
    t.add("metal", block(-.4, -.1, .1, .5, 0, .22), block(.05, .42, .2, .6, 0, .16), frame=table)
    t.add("cloth", moved(crumpled("Pack", 61, (.4, .3, .26)), .1, .25, .15), frame=table, soft=True)
    p, q = ring8[7], ring8[0]
    out = Vector((1, -1, 0)).normalized()
    for k in range(5):
        root = p.lerp(q, .08 + k * .10) + out * .05
        t.add("cloth", tube([root + Vector((0, 0, 2.6)), root + out * (.10 + .05 * k) + Vector((0, 0, 2.0 - .1 * k)), root + out * .16 + Vector((0, 0, 1.45 - .16 * (k % 3)))], .011, 5))
    t.put({"dark": 1500, "cloth": 500, "gold": 5000, "amber": 3500, "black": 2600, "silver": 1600, "strut": 5200})
    # What they threw out to have less weight on the way home: two backpacks, a bag, a camera
    spot = frame @ Vector((4.4, -1.7, 0))
    x, y = spot.x, spot.y
    pack = Thing("Backpacks", Matrix.Identity(4))
    for dx, dy, turn, tip in ((0, 0, 20, 80), (.95, -.65, 75, 8)):
        z = float(level(x + dx, y + dy)[0])
        where = Matrix.Translation((x + dx, y + dy, z + .17)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "X")
        pack.add("white", block(-.25, .25, -.14, .14, -.33, .33), block(-.22, .22, -.12, .12, .33, .47), frame=where)
        pack.add("metal", tube([(-.12, -.15, -.2), (-.12, -.2, .1), (.1, -.2, .2)], .018, 6), tube([(.14, -.15, -.2), (.16, -.22, 0), (.0, -.17, .25)], .018, 6), frame=where)
    for i, (dx, dy, size) in enumerate(((-.9, .7, (.62, .5, .40)), (1.7, .5, (.5, .42, .3)))):
        pack.add("cloth", moved(crumpled(f"Bag{i}", 70 + i, size), x + dx, y + dy, float(level(x + dx, y + dy)[0]) - .03), soft=True)
    pack.put({"cloth": 900})


def rover(yaw, away, turn, earth):
    """The first car on another world. It drove 28 kilometres here. earth = where its antenna looks."""
    t = Thing("Rover", standing(yaw, away, turn))
    for x in (-.92, .92):
        for y in (-1.15, 1.15):
            c = (x, y, .41)
            t.add("wire", wheel_round([(.30, -.115), (.385, -.095), (.405, -.04), (.405, .04), (.385, .095), (.30, .115)], 40, c), soft=True)
            t.add("metal", wheel_round([(.02, -.09), (.13, -.09), (.29, -.05), (.30, 0), (.29, .05), (.13, .09), (.02, .09)], 28, c), wheel_round([(.02, -.13), (.085, -.12), (.10, -.08)], 16, c), wheel_round([(.10, .08), (.085, .12), (.02, .13)], 16, c))
            for k in range(20):  # Strips of titanium in the shape of a V keep it from sinking into the dust
                g = k / 20 * 6.2832
                for s in (-1, 1):
                    pts = [(x + s * u, y + .412 * math.cos(g + d), .41 + .412 * math.sin(g + d)) for u, d in ((.005, 0), (.09, .11), (.09, .17), (.005, .06))]
                    t.add("tread", (pts, [(0, 1, 2, 3)]))
            arc = np.linspace(.42, 2.72, 13)
            t.add("orange", ([(x + s, y + rad * math.cos(g), .41 + rad * math.sin(g)) for g in arc for s, rad in ((-.16, .47), (-.15, .50), (.15, .50), (.16, .47))], [(4 * k + i, 4 * k + i + 1, 4 * k + i + 5, 4 * k + i + 4) for k in range(12) for i in range(3)]))
            inner = .60 if x > 0 else -.60
            t.add("metal", tube([(inner, y - .16, .50), (x * .86, y, .41)], .022, 7), tube([(inner, y + .16, .50), (x * .86, y, .41)], .022, 7), tube([(inner, y, .66), (x * .86, y, .47)], .030, 8))
    rail = lambda x: tube([(x, -1.5, .52), (x, 1.52, .52)], .032, 8, True)
    t.add("metal", rail(-.60), rail(.60), *[tube([(-.60, y, .52), (.60, y, .52)], .028, 8) for y in (-1.5, -.78, .10, .82, 1.52)])
    t.add("dark", block(-.57, .57, -.78, .82, .47, .50))
    t.add("metal", block(-.56, .56, -.75, .80, .50, .515))
    # In front: the batteries under white covers, the radio, the camera and the antenna
    t.add("white", block(-.54, .54, .90, 1.50, .54, .74), block(-.52, -.04, .93, 1.47, .74, .80), block(.04, .52, .93, 1.47, .74, .80))
    t.add("gold", block(-.20, .24, 1.52, 1.76, .50, .80))
    t.add("silver", block(-.18, .22, 1.53, 1.75, .80, .815))
    t.add("strut", tube([(.42, 1.60, .5), (.42, 1.60, 1.40)], .022, 8), tube([(-.46, 1.55, .5), (-.46, 1.55, 1.98)], .022, 8), tube([(.10, 1.64, .80), (.10, 1.64, 1.32)], .010, 6), tube([(-.46, 1.55, 1.2), (-.36, 1.30, .74)], .010, 6))
    t.add("silver", block(.32, .52, 1.46, 1.78, 1.40, 1.56))
    t.add("gold", block(.335, .505, 1.47, 1.74, 1.56, 1.575), block(.36, .48, 1.50, 1.66, 1.32, 1.40))
    t.add("lens", moved(wheel_round([(.01, .0), (.055, .0), (.055, .12), (.045, .12), (.045, .02)], 18, (0, 0, 0)), .42, 1.78, 1.48, 90, "Z"))
    t.add("white", tube([(.10, 1.64, 1.32), (.10, 1.64, 1.50)], .028, 10, True))
    # Between the seats: the console with the handle that steers, brakes and gives gas
    t.add("metal", tube([(0, .46, .52), (0, .52, 1.0)], .035, 8), block(-.05, .05, -.28, .30, .74, .80), tube([(0, .02, .8), (0, .02, .93)], .014, 6), tube([(-.05, .02, .93), (.05, .02, .93)], .018, 8, True))
    t.add("dark", block(-.20, .20, .44, .62, .96, 1.24))
    dials = [((x, .435, z), key) for x, z, key in ((-.12, 1.17, "white"), (.02, 1.17, "white"), (.13, 1.17, "yellow"), (-.12, 1.05, "red"), (-.04, 1.04, "white"), (.05, 1.04, "white"), (.13, 1.04, "green"))]
    for (x, y, z), key in dials:
        t.add(key, block(x - .03, x + .03, y - .004, y, z - .022, z + .022))
    # Two folding chairs of pipes and straps
    for x in (-.33, .33):
        seat = [(x + sx * .24, y, .84) for sx, y in ((-1, -.52), (-1, .02), (1, .02), (1, -.52))]
        back = [(x + sx * .24, y, z) for sx, y, z in ((-1, -.52, .84), (-1, -.64, 1.42), (1, -.64, 1.42), (1, -.52, .84))]
        t.add("strut", tube([*seat, seat[0]], .016, 7), tube(back, .016, 7), *[tube([(x + s * .24, -.05, .84), (x + s * .24, .0, .52)], .013, 6) for s in (-1, 1)], *[tube([(x + s * .24, -.50, .84), (x + s * .24, -.55, .52)], .013, 6) for s in (-1, 1)], tube([(x + (.30 if x > 0 else -.30), -.40, 1.05), (x + (.30 if x > 0 else -.30), -.08, 1.05), (x + (.30 if x > 0 else -.30), -.08, .84)], .014, 6))
        t.add("straps", block(x - .225, x + .225, -.50, .0, .838, .848), ([(x - .225, -.53, .87), (x + .225, -.53, .87), (x + .225, -.635, 1.40), (x - .225, -.635, 1.40)], [(0, 1, 2, 3)]))
        t.add("white", block(x - .2, x + .2, -.76, -.62, .90, 1.34))
        t.add("metal", ([(x - .2, .55, .53), (x + .2, .55, .53), (x + .2, .72, .70), (x - .2, .72, .70)], [(0, 1, 2, 3)]))
    # Behind: the rack with tools and bags full of stones
    t.add("strut", tube([(-.52, -1.42, .52), (-.52, -1.42, 1.34), (.52, -1.42, 1.34), (.52, -1.42, .52)], .018, 7), tube([(-.52, -1.42, .95), (.52, -1.42, .95)], .014, 6), tube([(-.52, -1.0, .54), (-.52, -1.42, 1.0)], .014, 6), tube([(.52, -1.0, .54), (.52, -1.42, 1.0)], .014, 6))
    t.add("white", block(-.50, -.06, -1.34, -.98, .53, .86), block(.02, .30, -1.34, -1.0, .53, .80), block(-.46, -.2, -1.52, -1.44, .78, 1.12), block(.14, .40, -1.53, -1.44, .72, 1.08))
    t.add("cloth", moved(crumpled("Bag9", 81, (.34, .3, .28)), .40, -1.16, .54), soft=True)
    t.add("strut", tube([(-.40, -1.47, .56), (-.38, -1.50, 1.62)], .012, 6), tube([(-.02, -1.48, .56), (.03, -1.50, 1.70)], .012, 6), tube([(.46, -1.48, .56), (.44, -1.52, 1.58)], .012, 6))
    t.add("metal", block(-.13, .19, -1.53, -1.47, 1.68, 1.71), *[tube([(x, -1.50, 1.69), (x, -1.60, 1.60)], .005, 4) for x in np.linspace(-.12, .18, 9)], moved(lathe([(.01, 0), (.05, .02), (.06, .12), (.055, .12), (.045, .03)], 12), -.38, -1.50, 1.60), block(.38, .50, -1.55, -1.49, 1.55, 1.66))
    t.put({"wire": 2600, "metal": 7000, "tread": 700, "cloth": 400})
    # The antenna unfolds like an umbrella, and has to look at the Earth
    hub = t.frame @ Vector((-.46, 1.55, 1.98))
    d = Thing("RoverDish", towards(hub, earth))
    d.add("dish", lathe([(.03, .0), (.16, .018), (.30, .062), (.42, .122), (.49, .168)], 36), soft=True)
    d.add("strut", ring(.49, .008, .168, 36, 5), *[tube([(q * math.cos(g), q * math.sin(g), z - .006) for q, z in ((.03, 0), (.16, .018), (.30, .062), (.42, .122), (.49, .168))], .005, 4) for g in np.arange(0, 6.28, 6.2832 / 12)], tube([(0, 0, -.08), (0, 0, .30)], .014, 8, True), tube([(0, 0, -.08), (0, 0, -.02)], .05, 10, True))
    d.put()


def flag(yaw, away):
    """More than fifty years of sunlight without any air took nearly all of its colour. A rod along the top holds it up, for there is no wind."""
    def cloth(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        stripe = n.step(n.math("SINE", n.math("MULTIPLY", split.outputs[2], 2 * math.pi / .137)), -.2, .2)
        c = n.mix(stripe, rgb("e2dcd1"), rgb("c9a49a"))
        corner = n.math("MULTIPLY", n.step(split.outputs[0], .50, .48), n.step(split.outputs[2], 1.74, 1.76))
        stars = n.math("MULTIPLY", n.step(n.math("SINE", n.math("MULTIPLY", split.outputs[0], 75.)), .5, .8), n.step(n.math("SINE", n.math("MULTIPLY", split.outputs[2], 80.)), .5, .8))
        c = n.mix(corner, c, n.mix(stars, rgb("8b93a8"), rgb("dcdcdc")))
        land.finish(n, c, .9, n.bump(n.noise(n.local(), 5, 4, .6), .05))
    SKINS["flag"] = paint("Moon_flag", cloth)
    t = Thing("Flag", standing(yaw, away, 56, 0, (0, 2.5)))  # The side that the player sees is the one in the sun
    t.add("flag", sheet_of(24, 40, lambda u, v: Vector((u * 1.25, (.055 * math.sin(u * 13 + .6 * math.sin(v * 5)) + .035 * math.sin(u * 5 + v * 4)) * (1.25 - .7 * v), 1.35 + v * .82 - .03 * (1 - v) * math.sin(u * 9)))), soft=True)
    t.add("strut", tube([(-.02, 0, -.3), (-.02, 0, 2.22)], .015, 8), tube([(-.02, 0, 2.19), (1.27, 0, 2.19)], .010, 8), moved(lathe([(.001, .05), (.022, .03), (.022, 0), (.001, 0)], 12), -.02, 0, 2.2))
    t.put({"flag": 900})


# --- The instruments ------------------------------------------------------------------------------------------------------------
def ear(yaw, away):
    """The instrument that felt the ground shake, under a round silver blanket that keeps it at the same temperature day and night."""
    x, y = at(yaw, away).xy
    t = Thing("Ear", Matrix.Translation(at(yaw, away)))
    zero = float(level(x, y)[0])
    rows, columns = 16, 132
    turn, out = np.meshgrid(np.arange(columns + 1) / columns * 2 * math.pi, .125 + .66 * np.arange(rows + 1) / rows)
    under = level(x + (out * np.cos(turn)).ravel(), y + (out * np.sin(turn)).ravel()).reshape(out.shape) - zero

    def blanket(u, v):
        g, q = u * 2 * math.pi, .125 + .66 * v
        folds = math.sin(g * 11 + 2 * math.sin(g * 3)) * .030 * v + math.sin(g * 23 + v * 6) * .012 * v
        px, py = q * math.cos(g), q * math.sin(g)
        ground = float(under[round(v * rows), round(u * columns)])
        return Vector((px, py, max(ground + .012, ground * v + .30 * (1 - v) ** 1.9 + .022 + folds)))
    t.add("mylar", sheet_of(rows, columns, blanket), soft=True)
    t.add("silver", lathe([(.125, .30), (.15, .36), (.15, .47), (.13, .50), (.01, .505)], 36), soft=True)
    t.add("white", lathe([(.052, .505), (.052, .528), (.01, .53)], 20))
    t.add("strut", tube([(.09, .02, .50), (.09, .02, .60)], .005, 6, True), tube([(-.15, 0, .42), (-.19, 0, .46), (-.19, 0, .52)], .008, 6))
    t.add("orange", block(-.03, .03, -.158, -.148, .39, .44))
    t.put({"mylar": 2600}, alone="Ear")


def mirrors(yaw, away, look):
    """300 prisms of glass in a tray, that send light back to exactly where it came from. look = (yaw, height) of what the tray faces.
    Gives back the corners of the glass."""
    frame = towards(at(yaw, away, .36), land.direction(*look)) @ Matrix.Rotation(math.radians(90), 4, "Z")
    t = Thing("Mirrors", frame)
    t.add("metal", block(-.53, .53, -.335, .335, -.06, .0))
    t.add("silver", block(-.56, -.52, -.36, .36, -.06, .035), block(.52, .56, -.36, .36, -.06, .035), block(-.56, .56, -.36, -.325, -.06, .035), block(-.56, .56, .325, .36, -.06, .035))
    t.add("glass", *[moved(lathe([(.001, .008), (.0165, .008), (.019, .016), (.0225, .016), (.0225, .0)], 10), -.475 + i * .05, -.285 + j * .0407) for i in range(20) for j in range(15)])
    foot = frame.inverted()
    legs = []
    for sx in (-.42, .42):
        for sy in (-.26, .26):
            top = frame @ Vector((sx, sy, -.05))
            down = Vector((top.x + (.03 if sy > 0 else -.03), top.y, float(level(top.x, top.y)[0]) - .02))
            if top.z - down.z > .06:
                legs.append(tube([foot @ top, foot @ down], .014, 7))
    t.add("strut", *legs, tube([(.56, .1, .0), (.66, .1, .10)], .010, 6))
    t.add("orange", block(.36, .50, -.34, -.327, .036, .05))
    t.put({"glass": 1500, "metal": 200})
    return [frame @ Vector((sx * .50, sy * .305, .017)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def station(where, source, magnet, earth):
    """The station that sent the news of all the instruments to the Earth, the box that gave it power, and the instrument that felt magnetism."""
    s = Thing("Station", standing(*where, where[0] + 200))
    s.add("dark", block(-.30, .30, -.30, .30, .02, .22))
    s.add("white", block(-.36, .36, -.36, .36, .66, .70))
    for k in range(4):  # A roof on springs keeps the sun off, with curtains of foil
        g = Matrix.Rotation(math.radians(90 * k), 4, "Z")
        if k != 0:
            s.add("gold" if k % 2 else "silver", sheet_of(8, 14, lambda u, v: Vector((-.32 + .64 * u, -.32 + .02 * math.sin(u * 16 + v * 3), .20 + .46 * v))), frame=g, soft=True)
        s.add("strut", tube([(-.30, -.30, 0), (-.30, -.30, .67)], .010, 6), frame=g)
    s.add("metal", block(-.2, .2, -.33, -.30, .06, .18), block(-.26, -.06, -.31, -.08, .22, .40), block(.02, .24, -.31, -.12, .22, .34))
    s.add("orange", block(-.10, .10, -.345, -.33, .10, .14))
    s.put({"gold": 500, "silver": 400})
    a = Thing("StationAntenna", towards(s.frame @ Vector((.12, .1, .86)), earth))
    a.add("white", tube([(0, 0, 0), (0, 0, .58)], .045, 14, True))
    a.add("ribbon", tube([(.047 * math.cos(k * .7), .047 * math.sin(k * .7), .02 + k * .0088) for k in range(62)], .005, 4))
    a.add("strut", tube([(0, 0, -.16), (0, 0, 0)], .02, 8), lathe([(.01, 0), (.09, 0), (.09, .02), (.01, .02)], 16))
    a.put({"ribbon": 500})
    p = Thing("Power", standing(*source, 40))
    p.add("silver", block(-.36, .36, -.36, .36, .02, .05))
    p.add("dark", tube([(0, 0, .05), (0, 0, .52)], .10, 16, True), *[moved(block(.09, .24, -.006, .006, .07, .50), turn=45 * k) for k in range(8)])
    p.put()
    m = Thing("Magnetometer", standing(*magnet, 15))
    m.add("gold", block(-.12, .12, -.12, .12, .50, .74), soft=False)
    m.add("strut", *[tube([(.10 * math.cos(g), .10 * math.sin(g), .52), (.46 * math.cos(g), .46 * math.sin(g), 0)], .012, 6) for g in (.4, 2.5, 4.6)], *[tube([(0, 0, .72), (.78 * math.cos(g), .78 * math.sin(g), 1.12)], .012, 7) for g in (.0, 2.1, 4.2)])
    m.add("gold", *[tube([(.74 * math.cos(g), .74 * math.sin(g), 1.10), (.92 * math.cos(g), .92 * math.sin(g), 1.19)], .045, 12, True) for g in (.0, 2.1, 4.2)])
    m.put()
    flat = lambda spot: tuple(at(*spot).xy)
    cable([flat(where), Vector(flat(where)).lerp(Vector(flat(source)), .4) + Vector((-.5, .5)), flat(source)], .05, "PowerCable")
    cable([flat(where), Vector(flat(where)).lerp(Vector(flat(magnet)), .5) + Vector((.5, .3)), flat(magnet)], .04, "MagnetCable")


def drill(yaw, away):
    """With this drill they made holes of three metres deep, to feel how warm the Moon is inside. It got stuck, and that cost them a lot of time."""
    x, y = at(yaw, away).xy
    t = Thing("Drill", standing(yaw, away, yaw + 160))
    t.add("strut", *[tube([(.30 * math.cos(g), .30 * math.sin(g), 0), (.09 * math.cos(g), .09 * math.sin(g), .95)], .013, 7) for g in (.5, 2.6, 4.7)], ring(.13, .010, .80, 24, 5), ring(.21, .010, .40, 28, 5))
    t.add("metal", *[tube([(.08 * math.cos(g), .08 * math.sin(g), .1), (.10 * math.cos(g), .10 * math.sin(g), 1.12 + .03 * k)], .012, 8, True) for k, g in enumerate((0, 1.0, 2.1, 3.3, 4.4, 5.4))])
    t.add("orange", *[tube([(.10 * math.cos(g), .10 * math.sin(g), 1.05 + .03 * k), (.1005 * math.cos(g), .1005 * math.sin(g), 1.13 + .03 * k)], .0135, 8, True) for k, g in enumerate((0, 1.0, 2.1, 3.3, 4.4, 5.4))])
    t.put()
    # The drill itself lies next to it
    d = Thing("DrillHead", standing(yaw + 13, away - .55, yaw + 60, .10, (90, 0)))
    d.add("white", tube([(0, 0, -.16), (0, 0, .13)], .085, 18, True))
    d.add("dark", tube([(0, 0, .13), (0, 0, .24)], .06, 14, True), tube([(-.26, 0, -.05), (-.09, 0, -.05)], .016, 8, True), tube([(.09, 0, -.05), (.26, 0, -.05)], .016, 8, True))
    d.add("metal", tube([(0, 0, .24), (0, 0, .95)], .013, 8, True))
    d.put()
    h = Thing("DrillHole", standing(yaw - 14, away + 1.1, 0))
    h.add("metal", tube([(0, 0, -.1), (0, 0, .62)], .014, 10, True))
    h.add("white", tube([(0, 0, .5), (0, 0, .60)], .019, 10, True))
    h.put()
    return tuple(at(yaw - 14, away + 1.1).xy)


# --- Next to the deck -----------------------------------------------------------------------------------------------------------
def white_stone(yaw, away):
    """A piece of the first crust of the Moon, like the one that they found here on top of a grey stone and took home. Next to it stand the
    tools that they used for every stone: a scoop, tongs, bags, and a small tripod that shows in a photo how large and what colour things are."""
    x, y = at(yaw, away).xy
    below = far.boulder("Pedestal", 33, (.62, .5, .34), 6)
    below.materials.append(b.bpy.data.materials["Breccia"])
    far.stand("Pedestal", below, x, y, .4, .06, 1100)
    white = far.boulder("White", 35, (.27, .22, .19), 6, rough=.8, slices=17)
    white.materials.append(SKINS["anorthosite"])
    top = max(((below.vertices[i].co.z, below.vertices[i].co) for i in range(len(below.vertices)) if below.vertices[i].co.xy.length < .10), key=lambda v: v[0])[0]
    made = put("White", white, (x, y, float(level(x, y)[0]) - .06 + top - .018), 1.1, near=True)
    made["faces"] = 1300
    side = lambda right, back: (x + right * math.cos(math.radians(yaw)) + back * math.sin(math.radians(yaw)), y - right * math.sin(math.radians(yaw)) + back * math.cos(math.radians(yaw)))

    def ground(right, back, turn=0., up=0., tip=(0., 0.)):
        px, py = side(right, back)
        return Matrix.Translation((px, py, float(level(px, py)[0]) + up)) @ Matrix.Rotation(math.radians(-yaw - turn), 4, "Z") @ Matrix.Rotation(math.radians(tip[0]), 4, "X") @ Matrix.Rotation(math.radians(tip[1]), 4, "Y")
    g = Thing("Tripod", ground(.72, .15, 10))
    g.add("strut", *[tube([(.20 * math.cos(a), .20 * math.sin(a), 0), (0, 0, .36)], .007, 7) for a in (.6, 2.7, 4.8)], tube([(0, 0, .13), (0, 0, .62)], .007, 8, True))
    g.add("white", *[tube([(0, 0, z), (0, 0, z + .035)], .0085, 8) for z in (.40, .47, .54)])
    card = Matrix.Translation((.10, -.12, .16)) @ Matrix.Rotation(math.radians(24), 4, "X")
    g.add("white", block(-.085, .085, .0, .006, -.10, .10), frame=card)
    for k, key in enumerate(("red", "blue", "green", "yellow")):  # The colours look towards the deck
        g.add(key, block(-.075, -.005, -.004, .0, .055 - k * .043, .092 - k * .043), frame=card)
    for k, key in enumerate(("ink", "dark", "metal", "cloth")):
        g.add(key, block(.005, .075, -.004, .0, .055 - k * .043, .092 - k * .043), frame=card)
    g.put()
    s = Thing("Scoop", ground(-.62, .28, 25, 0, (-9, 7)))  # It stands upright in the dust
    s.add("strut", tube([(0, 0, -.05), (0, 0, .92)], .010, 8, True), tube([(-.055, 0, .92), (.055, 0, .92)], .013, 8, True))
    s.add("metal", block(-.055, .055, -.012, .012, -.14, .13), block(-.055, -.048, -.05, .012, -.14, .13), block(.048, .055, -.05, .012, -.14, .13))
    s.put()
    a = Thing("Tongs", ground(-.30, -.36, 78, .022, (90, 0)))
    a.add("strut", tube([(0, 0, -.40), (0, 0, .30)], .009, 8, True), tube([(-.05, 0, -.40), (.05, 0, -.40)], .011, 8, True))
    a.add("metal", *[tube([(0, 0, .30), (s * .045, .0, .34), (s * .05, .0, .42), (s * .012, 0, .47)], .005, 6) for s in (-1, -.35, .35, 1)])
    a.put()
    bags = Thing("Bags", ground(.34, -.34, 15))
    for i, (dx, dy) in enumerate(((0, 0), (.16, .07), (.05, .17))):
        bags.add("silver" if i else "cloth", moved(crumpled(f"SampleBag{i}", 90 + i, (.13, .10, .085)), dx, dy, -.005, 40 * i), soft=True)
    bags.put({"silver": 500, "cloth": 300})
