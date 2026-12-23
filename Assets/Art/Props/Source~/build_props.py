"""Builds the worn, real-looking props of the Mars trip and bakes their materials into three pictures.
Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_props.py -- [size] [samples] [web.glb]
It writes Models/*.fbx and Textures/Props_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness,
blue = metal. Sizes are in metres. The front of a prop is -Y here. Every prop has its origin where it is held, hung or nailed."""
import math
import os
import random
import sys
import time

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Models")
TEXTURES = os.path.join(HERE, "..", "Textures")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 2048
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 48
random.seed(4)


def rgb(code):
    """A colour like f08a5d as the linear numbers that Blender calculates with."""
    values = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values] + [1]


# --- Materials ----------------------------------------------------------------------------------------------------
class Nodes:
    """Short names for the shader nodes that the materials are made of."""

    def __init__(self, material):
        material.use_nodes = True
        self.tree = material.node_tree
        self.tree.nodes.clear()
        self.place = self.add("ShaderNodeTexCoord").outputs["Object"]

    def add(self, kind, **settings):
        node = self.tree.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        return node

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def math(self, how, a, b=0., clamp=False):
        node = self.add("ShaderNodeMath", operation=how, use_clamp=clamp)
        self.put(node.inputs[0], a)
        self.put(node.inputs[1], b)
        return node.outputs[0]

    def noise(self, scale, detail=4, stretch=(1, 1, 1), rough=.55, twist=0.):
        spread = self.add("ShaderNodeVectorMath", operation="MULTIPLY")
        self.put(spread.inputs[0], self.place)
        spread.inputs[1].default_value = stretch
        node = self.add("ShaderNodeTexNoise")
        self.put(node.inputs["Vector"], spread.outputs[0])
        for key, value in (("Scale", scale), ("Detail", detail), ("Roughness", rough), ("Distortion", twist)):
            node.inputs[key].default_value = value
        return node.outputs["Fac"]

    def step(self, value, low, high):
        node = self.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(node.inputs["Value"], value)
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
        return node.outputs["Result"]

    def mix(self, amount, a, b):
        node = self.add("ShaderNodeMix", data_type="RGBA")
        self.put(node.inputs[0], amount)
        self.put(node.inputs[6], a)
        self.put(node.inputs[7], b)
        return node.outputs[2]

    def number(self, amount, a, b):
        return self.math("ADD", self.math("MULTIPLY", amount, b - a), a)

    def edge(self, radius):
        """1 on the edges of the form, where hands and wind wear it down."""
        soft = self.add("ShaderNodeBevel", samples=8)
        soft.inputs["Radius"].default_value = radius
        dot = self.add("ShaderNodeVectorMath", operation="DOT_PRODUCT")
        self.put(dot.inputs[0], soft.outputs[0])
        self.put(dot.inputs[1], self.add("ShaderNodeNewGeometry").outputs["Normal"])
        return self.step(self.math("SUBTRACT", 1., dot.outputs["Value"]), .01, .16)

    def open(self, distance):
        """1 where the form is open, 0 in corners, where dirt stays."""
        node = self.add("ShaderNodeAmbientOcclusion", samples=16, only_local=True)
        node.inputs["Distance"].default_value = distance
        return node.outputs["AO"]


def grain(n, axis):
    """Wood: rings and fibres that run along the plank."""
    along = [18., 18., 18.]
    along["XYZ".index(axis)] = .9
    fine = [420., 420., 420.]
    fine["XYZ".index(axis)] = 9.
    rings = n.noise(2.2, 3, along, twist=1.6)
    waves = n.math("PINGPONG", n.math("MULTIPLY", rings, 9.), .5)
    fibres = n.noise(1., 3, fine)
    return n.math("ADD", n.math("MULTIPLY", waves, 1.3), n.math("MULTIPLY", n.math("SUBTRACT", fibres, .5), .9)), fibres


def wood(n, axis, light, dark, grey=0., rough=(.42, .62), sand=False):
    lines, fibres = grain(n, axis)
    colour = n.mix(n.step(lines, .05, .85), rgb(light), rgb(dark))
    colour = n.mix(n.math("MULTIPLY", n.noise(14, 3), .35), colour, rgb(dark))
    worn = n.math("MULTIPLY", n.edge(.004), n.step(n.noise(60, 4), .35, .6))
    colour = n.mix(n.math("MULTIPLY", worn, .75), colour, rgb("ecd2a2"))
    if grey:
        colour = n.mix(n.math("MULTIPLY", n.step(n.noise(9, 5), .3, .75), grey), colour, rgb("9b8a76"))
    cracks = n.step(n.noise(1., 2, [150. if a != axis else 2.2 for a in "XYZ"]), .30, .36)
    colour = n.mix(n.math("SUBTRACT", 1., cracks), colour, rgb("4a3018"))
    dirt = n.step(n.open(.02), .25, .95)
    colour = n.mix(dirt, rgb("3b2818"), colour)
    roughness = n.number(n.noise(30, 3), *rough)
    if sand:  # The foot of the pole is dusty
        low = n.add("ShaderNodeSeparateXYZ")
        n.put(low.inputs[0], n.place)
        dust = n.step(n.math("ADD", low.outputs["Z"], n.math("MULTIPLY", n.noise(25, 4), .28)), -.72, -1.08)
        colour = n.mix(n.math("MULTIPLY", dust, .8), colour, rgb("9a5637"))
    height = n.math("ADD", n.math("MULTIPLY", fibres, .35), n.math("MULTIPLY", cracks, .9))
    return colour, roughness, 0., height, .0011


def paint(n, axis, code, under="c79a63", chip=.5):
    """Old house paint on wood: brush strokes, faded patches, and chips on the edges that show the wood."""
    strokes = n.noise(1., 3, [6. if a == axis else 260. for a in "XYZ"])
    tone = n.mix(n.math("MULTIPLY", n.step(n.noise(11, 5), .3, .8), .3), rgb(code), rgb("f3cfa0"))
    tone = n.mix(n.math("MULTIPLY", n.step(n.noise(26, 5), .5, .8), .35), tone, rgb("7a3b24"))
    tone = n.mix(n.math("MULTIPLY", strokes, .16), tone, rgb("fff0d6"))
    scars = n.math("ADD", n.math("MULTIPLY", n.edge(.006), .22), n.noise(42, 8, rough=.68))
    off = n.step(scars, 1.14 - chip * .62, 1.17 - chip * .62)
    lines, fibres = grain(n, axis)
    bare = n.mix(n.step(lines, .05, .85), rgb(under), rgb("80562f"))
    colour = n.mix(off, tone, bare)
    colour = n.mix(n.step(n.open(.015), .25, .9), rgb("3a2418"), colour)
    roughness = n.math("ADD", n.math("MULTIPLY", off, .25), n.number(strokes, .40, .56))
    height = n.math("SUBTRACT", n.math("ADD", n.math("MULTIPLY", strokes, .18), n.math("MULTIPLY", fibres, .12)), off)
    return colour, roughness, 0., height, .0007


def metal(n, code, dull, rough):
    spots = n.step(n.noise(55, 6, rough=.65), .42, .72)
    corner = n.math("SUBTRACT", 1., n.step(n.open(.006), .3, .9))
    old = n.math("MAXIMUM", n.math("MULTIPLY", spots, .55), corner)
    colour = n.mix(old, rgb(code), rgb(dull))
    colour = n.mix(n.math("MULTIPLY", n.edge(.0015), .5), colour, rgb("f4dc9c"))
    scratches = n.noise(1., 2, (900., 60., 40.))
    roughness = n.math("ADD", n.math("MULTIPLY", old, .3), n.number(scratches, rough, rough + .16))
    return colour, roughness, n.math("SUBTRACT", 1., n.math("MULTIPLY", old, .45)), n.math("MULTIPLY", scratches, .3), .0002


def enamel(n, code, chip=.45):
    """Glass on iron, like old station signs. It breaks at the edge, and then it rusts."""
    hits = n.math("ADD", n.math("MULTIPLY", n.edge(.007), .30), n.noise(34, 7, rough=.62))
    rim = 1.16 - chip * .62
    rust = n.step(hits, rim - .05, rim)
    bare = n.step(hits, rim, rim + .012)
    tone = n.mix(n.math("MULTIPLY", n.noise(7, 4), .3), rgb(code), rgb("6f5f45"))
    colour = n.mix(n.math("MULTIPLY", rust, .75), tone, rgb("8a4a22"))
    colour = n.mix(bare, colour, n.mix(n.noise(160, 3), rgb("2b1c16"), rgb("6d3a1e")))
    roughness = n.math("ADD", n.math("MULTIPLY", rust, .5), n.number(n.noise(22, 4), .16, .30))
    ripple = n.math("MULTIPLY", n.noise(45, 2), .12)
    return colour, roughness, 0., n.math("SUBTRACT", ripple, bare), .0008


def bakelite(n, code, light):
    """A thick old button: cast colour with clouds in it, polished by fingers, dirty around the edge."""
    clouds = n.noise(20, 5, twist=1.4)
    colour = n.mix(n.math("MULTIPLY", clouds, .45), rgb(code), rgb(light))
    colour = n.mix(n.math("MULTIPLY", n.edge(.004), .45), colour, rgb(light))
    specks = n.step(n.noise(260, 3), .70, .76)
    colour = n.mix(n.math("MULTIPLY", specks, .45), colour, rgb("5a3322"))
    low = n.add("ShaderNodeSeparateXYZ")
    n.put(low.inputs[0], n.place)
    grime = n.math("MULTIPLY", n.step(low.outputs["Y"], -.012, .001), n.step(n.noise(50, 4), .2, .6))
    colour = n.mix(n.math("MULTIPLY", grime, .7), colour, rgb("3b2216"))
    scratches = n.step(n.noise(1., 3, (50., 700., 700.)), .60, .72)
    roughness = n.math("ADD", n.math("MULTIPLY", scratches, .14), n.number(n.noise(16, 4), .22, .40))
    return colour, roughness, 0., n.math("MULTIPLY", scratches, -.15), .0002


def board(n, code, stain):
    """Thick card, soft and stained at the edges."""
    fibres = n.noise(420, 3, (1, 1, .5))
    spots = n.step(n.noise(24, 5), .45, .8)
    colour = n.mix(n.math("MULTIPLY", fibres, .22), rgb(code), rgb("fff4d8"))
    colour = n.mix(n.math("MULTIPLY", spots, .4), colour, rgb(stain))
    worn = n.math("MULTIPLY", n.edge(.004), n.step(n.noise(70, 4), .3, .6))
    colour = n.mix(n.math("MULTIPLY", worn, .65), colour, rgb(stain))
    return colour, n.number(fibres, .82, .96), 0., fibres, .00035


def twine(n):
    turns = n.noise(1., 2, (500., 500., 160.))
    return n.mix(turns, rgb("7d5f3a"), rgb("e6cf9f")), .95, 0., turns, .0004


def plain(n, code, rough):
    return n.mix(n.math("MULTIPLY", n.noise(60, 4), .5), rgb(code), rgb("000000")), rough, 0., n.noise(120, 3), .0003


def dust(n):
    colour = n.mix(n.step(n.noise(28, 6), .3, .7), rgb("7d422b"), rgb("b06a44"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(300, 3), .6, .7), .5), colour, rgb("5a2c1c"))
    return colour, .97, 0., n.noise(220, 5), .003


KINDS = {
    "woodX": lambda n: wood(n, "X", "d9a866", "8a5729"),
    "woodZ": lambda n: wood(n, "Z", "d9a866", "8a5729"),
    "woodDark": lambda n: wood(n, "X", "9c6232", "4e2b14", rough=(.26, .42)),
    "woodHandle": lambda n: wood(n, "Y", "9c6232", "4e2b14", rough=(.24, .38)),
    "poleZ": lambda n: wood(n, "Z", "c49a68", "7a5432", .45, (.68, .86), True),
    "paintCoral": lambda n: paint(n, "X", "ee7f50", chip=.89),
    "paintSand": lambda n: paint(n, "X", "ecd2a2", chip=.80),
    "brass": lambda n: metal(n, "c9983f", "5e4a26", .24),
    "iron": lambda n: metal(n, "6b5d52", "6d3a1e", .5),
    "enamelTeal": lambda n: enamel(n, "1a5a60", .62),
    "enamelSand": lambda n: enamel(n, "efd9ab", .80),
    "keyCoral": lambda n: bakelite(n, "e9713f", "f8a67c"),
    "keyCream": lambda n: bakelite(n, "e6cb95", "fbeccb"),
    "card": lambda n: board(n, "e3c48c", "a87a45"),
    "roll": lambda n: board(n, "dcc292", "a87a45"),
    "washer": lambda n: board(n, "c94f2c", "7a2c18"),
    "twine": twine,
    "rubber": lambda n: plain(n, "7c2418", .8),
    "hole": lambda n: plain(n, "1a120d", .9),
    "dust": dust,
}
OUTPUTS = {}


def material(kind):
    found = bpy.data.materials.get(kind)
    if found:
        return found
    made = bpy.data.materials.new(kind)
    n = Nodes(made)
    colour, rough, shine, height, depth = KINDS[kind](n)
    ends = {name: n.add("ShaderNodeEmission") for name in ("Color", "Surface")}
    n.put(ends["Color"].inputs["Color"], colour)
    pack = n.add("ShaderNodeCombineColor")
    for socket, value in zip(pack.inputs, (n.open(.03), rough, shine)):
        n.put(socket, value)
    n.put(ends["Surface"].inputs["Color"], pack.outputs[0])
    skin, bump = n.add("ShaderNodeBsdfPrincipled"), n.add("ShaderNodeBump")
    bump.inputs["Distance"].default_value = depth
    n.put(bump.inputs["Height"], height)
    n.put(skin.inputs["Normal"], bump.outputs[0])
    ends["Normal"] = skin
    OUTPUTS[kind] = (n, ends, n.add("ShaderNodeOutputMaterial"), n.add("ShaderNodeTexImage"))
    return made


# --- Forms --------------------------------------------------------------------------------------------------------
def rounded(width, height, radius, x=0., z=0., steps=5):
    points = []
    for cx, cz, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(steps + 1):
            a = math.radians(start + 90 * i / steps)
            points.append((x + cx * (width / 2 - radius) + radius * math.cos(a),
                           z + cz * (height / 2 - radius) + radius * math.sin(a)))
    return points


def soften(corners, radius, steps=3):
    """Rounds the corners of an outline, because nothing real has a perfectly sharp corner."""
    points = []
    for i, corner in enumerate(corners):
        ends = []
        for other in (corners[i - 1], corners[(i + 1) % len(corners)]):
            away = [other[k] - corner[k] for k in (0, 1)]
            size = math.hypot(*away)
            ends.append([corner[k] + away[k] / size * min(radius, size / 2.1) for k in (0, 1)])
        for j in range(steps + 1):
            t = j / steps
            points.append(tuple((1 - t) ** 2 * ends[0][k] + 2 * t * (1 - t) * corner[k] + t * t * ends[1][k] for k in (0, 1)))
    return points


def shrink(points, distance):
    """Moves an outline (counter-clockwise) inwards."""
    result = []
    for i, p in enumerate(points):
        normals = []
        for a, b in ((points[i - 1], p), (p, points[(i + 1) % len(points)])):
            size = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
            normals.append((-(b[1] - a[1]) / size, (b[0] - a[0]) / size))
        (ax, az), (bx, bz) = normals
        scale = distance / max(.35, 1 + ax * bx + az * bz)
        result.append((p[0] + (ax + bx) * scale, p[1] + (az + bz) * scale))
    return result


class Shape:
    def __init__(self):
        self.mesh = bmesh.new()
        self.kinds = []

    def dress(self, faces, kind):
        if kind not in self.kinds:
            self.kinds.append(kind)
        for face in faces:
            face.material_index = self.kinds.index(kind)
            face.smooth = True

    def rings(self, rings, kind, close=True):
        verts = [[self.mesh.verts.new(p) for p in ring] for ring in rings]
        count = len(verts[0])
        faces = [self.mesh.faces.new((a[i], a[(i + 1) % count], b[(i + 1) % count], b[i]))
                 for a, b in zip(verts, verts[1:]) for i in range(count)]
        if close:
            faces += [self.mesh.faces.new(verts[0][::-1]), self.mesh.faces.new(verts[-1])]
        self.dress(faces, kind)

    def slab(self, outline, back, front, kind, soft=.002, steps=3, both=True):
        """A board in the XZ plane that faces -Y, with rounded edges."""
        turns = [(soft * (1 - math.cos(math.pi / 2 * i / steps)), soft * (1 - math.sin(math.pi / 2 * i / steps))) for i in range(steps + 1)]
        layers = [(back - deep, inside) for inside, deep in reversed(turns)] if both else [(back, 0)]
        layers += [(front + deep, inside) for inside, deep in turns]
        self.rings([[(x, y, z) for x, z in shrink(outline, inside)] for y, inside in layers], kind)

    def frame(self, outer, inner, back, front, kind, soft=.001):
        layers = [(outer, 0, back), (outer, 0, front + soft), (outer, soft, front), (inner, -soft, front), (inner, 0, front + soft), (inner, 0, back)]
        self.rings([[(x, y, z) for x, z in shrink(line, inside)] for line, inside, y in layers], kind, False)

    def lathe(self, profile, kind, centre=(0, 0, 0), axis="X", sides=24):
        """A turned form. The profile is a list of (place along the axis, radius)."""
        def point(along, radius, t):
            a, b = radius * math.cos(t), radius * math.sin(t)
            p = {"X": (along, a, b), "Y": (a, along, b), "Z": (a, b, along)}[axis]
            return tuple(p[k] + centre[k] for k in range(3))
        self.rings([[point(along, radius, 2 * math.pi * j / sides) for j in range(sides)] for along, radius in profile], kind)

    def ball(self, centre, radius, kind, axis="X", sides=20, flat=1.):
        steps = 9
        self.lathe([(-radius * flat * math.cos(a), radius * math.sin(a)) for a in (math.pi * (i + .06) / (steps + .12) for i in range(steps + 1))],
                   kind, centre, axis, sides)

    def wire(self, points, radius, kind, sides=6, closed=False):
        rings = []
        for i, p in enumerate(points):
            before = points[i - 1] if closed or i else p
            after = points[(i + 1) % len(points)] if closed or i < len(points) - 1 else p
            along = unit([b - a for a, b in zip(before, after)])
            side = unit(cross(along, (0, 0, 1) if abs(along[2]) < .9 else (0, 1, 0)))
            up = cross(side, along)
            rings.append([tuple(p[k] + radius * (math.cos(t) * side[k] + math.sin(t) * up[k]) for k in range(3))
                          for t in (2 * math.pi * j / sides for j in range(sides))])
        self.rings(rings + rings[:1] if closed else rings, kind, not closed)

    def loop(self, centre, wide, high, radius, kind, plane="XZ"):
        points = []
        for i in range(18):
            a = 2 * math.pi * i / 18
            u, v = wide * math.cos(a), high * math.sin(a)
            points.append((centre[0] + (u if plane == "XZ" else 0), centre[1] + (0 if plane == "XZ" else u), centre[2] + v))
        self.wire(points, radius, kind, 6, True)

    def screw(self, x, z, y, radius, kind="brass", slot=True):
        self.ball((x, y, z), radius, kind, "Y", 14, .45)
        if slot:
            turn = random.uniform(-1, 1)
            c, s, l, w = math.cos(turn), math.sin(turn), radius * .85, radius * .13
            line = [(x + a * c - b * s, z + a * s + b * c) for a, b in ((l, -w), (l, w), (-l, w), (-l, -w))]
            self.slab(line, y - radius * .2, y - radius * .47, "hole", radius * .02, 1, False)

    def finish(self, name):
        bmesh.ops.remove_doubles(self.mesh, verts=self.mesh.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(self.mesh, faces=self.mesh.faces)
        bmesh.ops.triangulate(self.mesh, faces=[f for f in self.mesh.faces if len(f.verts) > 4])
        for edge in self.mesh.edges:
            edge.smooth = edge.calc_face_angle(0) < math.radians(38)
        data = bpy.data.meshes.new(name)
        self.mesh.to_mesh(data)
        self.mesh.free()
        for kind in self.kinds:
            data.materials.append(material(kind))
        thing = bpy.data.objects.new(name, data)
        bpy.context.scene.collection.objects.link(thing)
        print("PROP", name, "triangles", sum(len(p.vertices) - 2 for p in data.polygons), "size", [round(v, 3) for v in thing.dimensions])
        return thing


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def unit(a):
    size = math.sqrt(sum(v * v for v in a)) or 1
    return [v / size for v in a]


# --- Props --------------------------------------------------------------------------------------------------------
def poster():
    rod = Shape()
    rod.lathe([(-.259, .0082), (-.15, .0088), (0, .0085), (.15, .0089), (.259, .0082)], "woodX")
    for s in (-1, 1):
        cap = [(-.0105, .0088), (-.0095, .0108), (-.004, .0108), (-.002, .0098), (.002, .0098), (.004, .0108), (.0085, .0108), (.0095, .009)]
        rod.lathe([(a * s, r) for a, r in cap][::s], "brass", (s * .2635, 0, 0))
        rod.ball((s * .289, 0, 0), .0185, "paintCoral")
    roll = Shape()
    roll.lathe([(-.241, .016), (-.2405, .0215), (0, .0225), (.2405, .0215), (.241, .016)], "roll", sides=28)
    bar = Shape()
    bar.slab(rounded(.504, .024, .006), .006, -.008, "woodX", .0035)
    for x in (-.225, -.08, .08, .225):
        bar.screw(x, 0, -.008, .0036)
    for x in (-.19, .19):
        bar.loop((x, 0, -.0165), .0055, .0055, .0014, "brass")
        bar.loop((x, 0, -.0275), .0052, .0085, .0012, "brass", "YZ")
    return [rod.finish("PosterRod"), roll.finish("PosterRoll"), bar.finish("PosterBar")]


def keys():
    rail = Shape()
    rail.slab(rounded(.492, .114, .010), .036, 0, "woodDark", .0055, 4)
    for x in (-.1195, .1195):
        rail.frame(rounded(.231, .088, .018, x), rounded(.2175, .0745, .0135, x), .002, -.0055, "brass", .0016)
        rail.slab(rounded(.2175, .0745, .0135, x), .001, -.0004, "hole", .0001, 1, False)
    for x in (-.234, .234):
        for z in (-.0495, .0495):
            rail.screw(x, z, 0, .0042)
    for x in (-.19, .19):
        rail.loop((x, .016, .062), .0055, .0055, .0014, "brass")
    rail.slab(rounded(.112, .010, .003, 0, -.058), .030, .006, "brass", .0015)
    made = [rail.finish("KeyRail")]
    for name, kind in (("KeyLand", "keyCoral"), ("KeyBack", "keyCream")):
        key = Shape()
        key.slab(rounded(.213, .070, .012), .002, -.021, kind, .0062, 5, False)
        made.append(key.finish(name))
    return made


def stamp():
    """Origin: the rubber, which touches the paper. The handle comes towards the player."""
    shape = Shape()
    shape.lathe([(0, .0225), (-.004, .0235), (-.0042, .021)], "rubber", axis="Y", sides=28)
    shape.lathe([(-.004, .0245), (-.005, .0262), (-.015, .0262), (-.0185, .024), (-.0195, .012)], "woodHandle", axis="Y", sides=28)
    shape.lathe([(-.019, .0105), (-.020, .0118), (-.0265, .0118), (-.0275, .0098)], "brass", axis="Y")
    shape.lathe([(-.027, .0085), (-.036, .0078), (-.047, .0115), (-.060, .0162), (-.071, .0172), (-.080, .0142), (-.0855, .0075), (-.0865, .001)],
                "woodHandle", axis="Y", sides=28)
    return shape.finish("Stamp")


def clip():
    shape = Shape()
    shape.slab(rounded(.036, .015, .002, 0, -.004), -.0022, -.0040, "brass", .0006, 2)
    shape.slab(rounded(.036, .015, .002, 0, -.004), .0040, .0022, "brass", .0006, 2)
    shape.lathe([(-.018, .0042), (-.0175, .0048), (.0175, .0048), (.018, .0042)], "brass", (0, 0, .0055), sides=16)
    shape.loop((0, -.001, .0185), .0085, .0105, .0012, "brass")
    return shape.finish("Clip")


def luggage_tag():
    shape = Shape()
    shape.slab(soften([(.070, -.064), (.070, -.016), (.046, .013), (-.046, .013), (-.070, -.016), (-.070, -.064)], .004), .0011, -.0011, "card", .0005, 2)
    ring = [[(math.cos(a) * r, math.sin(a) * r) for a in (2 * math.pi * i / 20 for i in range(20))] for r in (.0092, .0042)]
    shape.frame(*ring, -.0008, -.0017, "washer", .0003)
    shape.slab(ring[1], -.0008, -.0012, "hole", .0001, 1, False)
    for phase in (0, math.pi):  # Two strands twisted around each other
        strand = []
        for i in range(43):
            t = i / 42
            a = phase + t * 26
            strand.append((.0011 * math.cos(a) + .004 * math.sin(t * 3.1), -.0024 + .0011 * math.sin(a), -.002 + .050 * t))
        shape.wire(strand, .0011, "twine", 5)
    shape.ball((.0005, -.0026, .010), .0030, "twine", "Z", 10)
    return shape.finish("LuggageTag")


def robot_sign():
    """Origin: the grip on the stick."""
    shape = Shape()
    shape.lathe([(-.048, .005), (-.0465, .0066), (.06, .0068), (.175, .0064), (.300, .0062)], "woodZ", (0, .0062, 0), "Z", 16)
    shape.slab(rounded(.32, .14, .016, z=.24), .0005, -.003, "enamelTeal", .0013, 2)
    shape.frame(rounded(.32, .14, .016, z=.24), rounded(.306, .126, .010, z=.24), -.001, -.0042, "enamelSand", .0009)
    for z in (.1835, .2965):
        shape.screw(0, z, -.003, .0038)
    return shape.finish("RobotSign")


def signpost():
    pole = Shape()
    pole.slab(soften([(.024, -1.5), (.0245, -.6), (.0235, .064), (-.0235, .064), (-.024, -.6), (-.0245, -1.5)], .003), .024, -.024, "poleZ", .0045)
    arrow = Shape()
    line = [(.215, -.056), (.215, .056), (-.150, .056), (-.215, 0), (-.150, -.056)]
    arrow.slab(soften(line, .004), -.0245, -.0400, "paintSand", .0022)
    arrow.slab(soften(shrink(line, .0085), .003), -.0385, -.0412, "paintCoral", .0008, 2, False)
    for x, z in ((.012, .030), (-.010, -.031)):
        arrow.screw(x, z, -.0412, .0044, "iron", False)
    plate = Shape()
    plate.slab(rounded(.24, .070, .010), -.0245, -.0280, "enamelSand", .0012, 2)
    for x in (.106, -.106):
        plate.screw(x, 0, -.028, .0042, "iron")
    ground = Shape()
    rows = []
    for radius, height in ((.215, -.012), (.17, .012), (.12, .034), (.07, .056), (.036, .066), (.028, .060)):
        rows.append([(math.cos(a) * radius * (1 + .10 * math.sin(a * 3 + 1) + .05 * math.sin(a * 7)), math.sin(a) * radius * (1 + .08 * math.sin(a * 2)),
                      height * (1 + .16 * math.sin(a * 2 + .6))) for a in (2 * math.pi * i / 30 for i in range(30))])
    ground.rings(rows, "dust")
    for _ in range(9):
        a, far, size = random.uniform(0, 6.3), random.uniform(.10, .21), random.uniform(.007, .022)
        ground.ball((math.cos(a) * far, math.sin(a) * far, size * .3 + max(0, .05 - far * .23)), size, "dust", random.choice("XYZ"), 7, random.uniform(.6, 1.1))
    return [pole.finish("SignpostPole"), arrow.finish("SignpostArrow"), plate.finish("SignpostPlate"), ground.finish("SignpostGround")]


# --- Bake and save ------------------------------------------------------------------------------------------------
def unwrap(things):
    choose(things)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin=.0022, margin_method="FRACTION")
    bpy.ops.object.mode_set(mode="OBJECT")


def choose(things):
    bpy.ops.object.select_all(action="DESELECT")
    for thing in things:
        thing.select_set(True)
    bpy.context.view_layer.objects.active = things[0]


def bake(things):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    found = bpy.context.preferences.addons["cycles"].preferences
    found.compute_device_type = "METAL"
    found.get_devices()
    for device in found.devices:
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
    scene.render.bake.margin = max(4, SIZE // 256)
    scene.render.bake.use_clear = False
    for name in ("Color", "Surface", "Normal"):
        start = time.time()
        picture = bpy.data.images.new("Props_" + name, SIZE, SIZE, alpha=False, float_buffer=False)
        if name != "Color":
            picture.colorspace_settings.name = "Non-Color"
        if name == "Normal":
            picture.generated_color = (.5, .5, 1, 1)
        for n, ends, end, target in OUTPUTS.values():
            target.image = picture
            n.tree.nodes.active = target
            n.put(end.inputs["Surface"], ends[name].outputs[0])
        scene.cycles.samples = SAMPLES if name != "Normal" else 16
        choose(things)
        bpy.ops.object.bake(type="NORMAL" if name == "Normal" else "EMIT")
        picture.filepath_raw = os.path.join(TEXTURES, picture.name + ".png")
        picture.file_format = "PNG"
        picture.save()
        print("BAKED", name, round(time.time() - start, 1), "s", flush=True)


def export(things, name):
    choose(things)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", bake_anim=False, mesh_smooth_type="FACE")


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
parts = {"Poster": poster(), "Keys": keys(), "Stamp": [stamp(), clip()], "LuggageTag": [luggage_tag()], "RobotSign": [robot_sign()],
         "Signpost": signpost()}
everything = [thing for things in parts.values() for thing in things]
sand = [thing for thing in everything if thing.name == "SignpostGround"]  # Wears the material of the planet's own ground
baked = [thing for thing in everything if thing not in sand]
unwrap(sand)
unwrap(baked)
bake(baked)
one = bpy.data.materials.new("Props")
for thing in everything:
    thing.data.materials.clear()
    thing.data.materials.append(one)
    for face in thing.data.polygons:
        face.material_index = 0
for file, things in parts.items():
    if file != "Stamp":  # The game has the machine keys. The stamp keeps its place in the pictures
        export(things, file)
if len(ARGS) > 2:
    choose(everything)
    bpy.ops.export_scene.gltf(filepath=ARGS[2], export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True)
