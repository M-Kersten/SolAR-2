"""Builds the ground at Mercury, Venus, Earth and Mars and the ice of Saturn's rings, and pictures it from the eyes of the player.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_land.py -- PLACE WIDTH SAMPLES OUT [night] [quick]
With "crater" at the end, mercury is painted from the edge of a crater near the landing place.
PLACE is mercury, venus, earth, mars or saturn (saturn needs OUT/saturn.ppm from paint_space). With "empty" at the end there is no spacecraft
in the picture. It writes
   OUT/PLACE_far.ppm   everything around the eye, without the things near you (their shadows are there)
   OUT/PLACE_near.ppm  the same with them
   OUT/PLACE.glb and OUT/PLACE.fbx   the simple shapes to lay both pictures over
   OUT/earth_open.ppm   only for earth: white where you see the sky, so that the stars set behind the mountains
Metres. x = right, y = ahead, z = up. The player stands on (0, 0, 0) with the eyes EYE higher."""
import math
import os
import random
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

ARGS = sys.argv[sys.argv.index("--") + 1:]
PLACE, WIDTH, SAMPLES, OUT = ARGS[0], int(ARGS[1]), int(ARGS[2]), ARGS[3]
NIGHT = "night" in ARGS
# Where the painter stands, measured from where the player lands: at the edge of a fresh crater, to meet Mariner 10
AT = (9.5, 11.8) if "crater" in ARGS else (0, 0)
SOURCE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(SOURCE)
EYE = 1.45
FINE = WIDTH >= 4096
SEED = {"mercury": 3, "venus": 11, "earth": 7, "mars": 5, "saturn": 8}[PLACE]
rng = np.random.default_rng(SEED)
random.seed(SEED)
START = time.time()
if PLACE == "earth":
    import build_meadow
if PLACE == "mercury":
    import mercury_land


def log(text):
    print(f"[{PLACE} {time.time() - START:5.1f}s] {text}", flush=True)


def rgb(code):
    values = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- Noise --------------------------------------------------------------------------------------------------------
_order = np.random.default_rng(99).permutation(256).astype(np.int32)
_angle = np.arange(256) / 256 * 2 * np.pi
_gx, _gy = np.cos(_angle).astype(np.float32), np.sin(_angle).astype(np.float32)


def grad(x, y, seed=0):
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = (x - xi).astype(np.float32), (y - yi).astype(np.float32)
    xi, yi = xi.astype(np.int64) + seed * 37, yi.astype(np.int64) + seed * 91
    u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)

    def corner(i, j):
        h = _order[(_order[(xi + i) & 255] + yi + j) & 255]
        return _gx[h] * (fx - i) + _gy[h] * (fy - j)
    a, b, c, d = corner(0, 0), corner(1, 0), corner(0, 1), corner(1, 1)
    top, bottom = a + (b - a) * u, c + (d - c) * u
    return (top + (bottom - top) * v) * 1.5


def fbm(x, y, size, octaves, gain=.5, ridged=False, seed=0):
    """Hills on hills. Bumps too small to see at their distance are left out, or the far ground would sparkle."""
    away, total, height = np.hypot(x, y) * .0042 + .002, 0., np.zeros(np.shape(x), np.float32)
    for i in range(octaves):
        fade = np.clip(size / away / 2 - 1, 0, 1).astype(np.float32)
        amount = gain ** i
        layer = grad(x / size + i * 7.3, y / size - i * 3.1, seed + i)
        height += amount * fade * ((1 - np.abs(layer) * 2) if ridged else layer)
        total += amount
        size /= 2.07
    return height / total


def cells(x, y, size, seed=0):
    """For every point: distance to the edge of its cell, and four random numbers of that cell. For slabs and mud cracks."""
    px, py = x / size, y / size
    xi, yi = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64)
    first, second = np.full(px.shape, 9.), np.full(px.shape, 9.)
    who = np.zeros(px.shape, np.int32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            h = _order[(_order[(xi + i + seed * 17) & 255] + yi + j) & 255]
            cx, cy = xi + i + .5 + .42 * _gx[h], yi + j + .5 + .42 * _gy[h]
            d = np.hypot(px - cx, py - cy)
            nearer = d < first
            second = np.where(nearer, first, np.minimum(second, d))
            who = np.where(nearer, h, who)
            first = np.where(nearer, d, first)
    r = np.random.default_rng(seed + 5).random((256, 4))
    return (second - first) * size, r[who]


# --- The ground ----------------------------------------------------------------------------------------------------
def pit_list():
    pits = []
    for low, high, reach, count in ((.10, .5, 14, 620), (.5, 3, 90, 420), (3, 30, 900, 420), (30, 300, 6000, 300), (300, 1800, 26000, 90)):
        for _ in range(count):
            size = 1 / (1 / low + (1 / high - 1 / low) * rng.random())
            away, angle = reach * math.sqrt(rng.random()), rng.random() * 2 * math.pi
            if away < size * 1.7 + 1.6 or (size > 3 and away < size * 2.6 + 6) or (size > 200 and 2000 < away * math.cos(angle - 1.138) < 6000):
                continue
            pits.append((away * math.sin(angle), away * math.cos(angle), size, rng.random() ** 1.6))
    pits += [(*mercury_land.SMALL, 1.), (*mercury_land.CRATER, mercury_land.SIZE, .95), (-30, 46, 17, .9)]  # Three fresh ones in good view
    if AT != (0, 0):  # Smaller ones would be under the feet of the player there
        pits = [(x - AT[0], y - AT[1], size, young) for x, y, size, young in pits]
        pits = [pit for pit in pits if math.hypot(*pit[:2]) > pit[2] * 1.2]
    return pits


PITS = pit_list() if PLACE == "mercury" else []


def craters(x, y, rings=None):
    height, fresh = np.zeros(x.shape, np.float32), np.zeros(x.shape, np.float32)
    turns = x.shape[1] if x.ndim == 2 else 0
    for cx, cy, size, young in PITS:
        away, wide = math.hypot(cx, cy), size * 3.4
        if rings is None:
            part = np.nonzero((np.abs(x - cx) < wide) & (np.abs(y - cy) < wide))
        else:
            a, b = np.searchsorted(rings, (away - wide, away + wide))
            if a >= b:
                continue
            if away > wide * 1.02:
                half, mid = math.asin(wide / away) / (2 * math.pi) * turns + 1, math.atan2(cx, cy) / (2 * math.pi) * turns
                cols = np.arange(math.floor(mid - half), math.ceil(mid + half) + 1) % turns
            else:
                cols = np.arange(turns)
            part = np.ix_(np.arange(a, b), cols)
        px, py = x[part] - cx, y[part] - cy
        if px.size == 0:
            continue
        angle = np.arctan2(py, px)
        ragged = 1 + .05 * np.sin(angle * 5 + cx) + .035 * np.sin(angle * 11 + cy) + .02 * np.sin(angle * 23 + size)
        q = np.hypot(px, py) / (size * ragged)
        deep, rim = size * (.10 + .28 * young), size * (.02 + .075 * young)
        bowl = np.where(q < 1, -deep * (1 - q ** 2.2) + rim, rim * np.maximum(q, .01) ** -3.2) * smooth(3.3, 2.0, q)
        height[part] += bowl.astype(np.float32)
        rays = .55 + .45 * np.sin(angle * 9 + 3 * np.sin(angle * 4 + cx))
        fresh[part] = np.maximum(fresh[part], (max(0, young - .45) * 1.8 * np.where(q < 1.1, .9, rays * smooth(3.3, 1.0, q))).astype(np.float32))
    return height, fresh


LEVEL = craters(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0] if PLACE == "mercury" else 0  # What far craters add to the height where the player stands


def ground(x, y, rings=None):
    """Height, and two numbers between 0 and 1 that the material uses."""
    away = np.hypot(x, y)
    stand = smooth(.7, 4.5, away)  # Flat where the player stands
    if PLACE == "mercury":
        pits, fresh = craters(x, y, rings)
        pits = pits - LEVEL
        px, py, x, y = x, y, x + AT[0], y + AT[1]  # The same landscape, seen from somewhere else
        z = 5.5 * fbm(x, y, 260, 6, .5, seed=1) * smooth(3, 90, away) + 90 * fbm(x, y, 5200, 5, .5, seed=2) * smooth(200, 5000, away)
        z = z + (.09 * fbm(x, y, 2.6, 7, .55, seed=3) + .018 * fbm(x, y, .22, 4, .6, seed=9)) * (.25 + .75 * stand) + pits * (.15 + .85 * stand)
        along, toward = x * .42 - y * .91, x * .91 + y * .42  # It stands on the right, where the Sun shines on it
        edge = 3300 + 750 * np.sin(along / 2100 + .6) + 300 * np.sin(along / 830 + 2) + 210 * fbm(x, y, 900, 5, .55, seed=6)
        inland = toward - edge  # A lobate scarp: a step in the crust, made when the planet shrank
        step = smooth(-420, 260, inland) ** 1.25
        z = z + step * (560 + 90 * fbm(x, y, 1500, 5, seed=7)) + 46 * fbm(x, y, 420, 7, .56, True, seed=8) * np.exp(-(inland / 420) ** 2)
        z, fresh = mercury_land.ground(x, y, z, fresh, away, fbm)
        z, fresh = mercury_land.walls(x, y, z, fresh, stand, fbm)
        z = z + mercury_land.crumbs(px, py, stand, fbm)
        return z - away ** 2 / (2 * 2.44e6), fresh, step * (1 - step) * 4
    if PLACE == "venus":
        wx, wy = x + .30 * fbm(x, y, 1.6, 4, seed=1), y + .30 * fbm(x, y, 1.6, 4, seed=2)
        big, a = cells(wx, wy * 1.25, 1.75, 1)
        small, b = cells(wx + .1 * fbm(x, y, .3, 3, seed=4), wy, .52, 2)
        plate = smooth(.02, .085, big) * (a[..., 0] > .22)  # Flat plates of lava rock, with grit in between
        lift = .035 + .075 * a[..., 1] + (x * (a[..., 2] - .5) + y * (a[..., 3] - .5)) * 0
        cracked = smooth(.0, .022, small) * (b[..., 0] > .12)
        z = plate * (lift + .030 * b[..., 1] * cracked + .010 * fbm(x, y, .5, 5, .6, seed=5) - .03 * (1 - cracked))
        z = z * smooth(700, 60, away) + .05 * fbm(x, y, 4, 6, .5, seed=6) * stand + (1 - plate) * .012 * fbm(x, y, .12, 4, .6, seed=8)
        z = z * (.45 + .55 * stand) + 2.6 * fbm(x, y, 85, 6, .5, seed=7) * smooth(6, 120, away) + 26 * fbm(x, y, 1300, 6, .52, seed=9) * smooth(200, 1500, away)
        vx, vy = x - 900, y - 8800  # A wide shield volcano
        q = np.hypot(vx / 1.25, vy) / 6400 * (1 + .10 * fbm(x, y, 3000, 5, seed=12))
        z = z + 1750 * np.clip(1 - q, 0, 1) ** 1.35 - 260 * smooth(.075, .045, q) + 60 * fbm(x, y, 900, 6, .55, True, seed=13) * smooth(1, .7, q) * smooth(.02, .2, q)
        return z - away ** 2 / (2 * 6.05e6), plate * cracked, smooth(1.0, .55, q)
    if PLACE == "mars":
        patch = smooth(-.12, .16, fbm(x, y, 9, 3, seed=1) + .16 * smooth(0, 9, x) - .10 * smooth(2, -8, x))  # Sand on the right, bare rock on the left
        wave = (x * .36 + y * .93 + .55 * fbm(x, y, 3.2, 3, seed=2) + .10 * fbm(x, y, .6, 3, seed=3)) / .62
        crest = np.abs((wave % 1) - .62) / np.where((wave % 1) < .62, .62, .38)
        ripple = (1 - crest) ** 1.25 * smooth(130, 20, away)
        edge, c = cells(x + .16 * fbm(x, y, .9, 4, seed=4), y + .16 * fbm(x, y, .9, 4, seed=5), .95, 3)
        slab = smooth(.0, .05, edge) * (.035 + .05 * c[..., 0]) * smooth(260, 30, away)
        z = patch * (.055 * ripple + .035) + (1 - patch) * (slab + .012 * fbm(x, y, .4, 4, .6, seed=6))
        z = z * (.35 + .65 * stand) + .06 * fbm(x, y, 5, 6, .5, seed=7) * stand + 1.9 * fbm(x, y, 60, 6, .5, seed=8) * smooth(7, 90, away) + 9 * fbm(x, y, 700, 6, .5, seed=9) * smooth(120, 900, away)
        rise = smooth(2500, 24000, y + .25 * x)  # Mount Sharp, 5 km high
        z = z + rise ** 1.15 * 5000 * np.exp(-((x + 2500) / 17000) ** 2) * (1 + .22 * fbm(x, y, 6500, 7, .56, True, seed=10)) + 260 * fbm(x, y, 2300, 7, .56, True, seed=11) * smooth(2500, 9000, away) * (rise > 0)
        rim = smooth(26000, 38000, away) * smooth(3000, -9000, y)  # Behind you: the wall of the crater
        z = z + rim * 1900 * (1 + .3 * fbm(x, y, 7000, 6, .55, True, seed=12))
        return z - away ** 2 / (2 * 3.39e6), patch, np.clip(z / 5000, 0, 1)
    if PLACE == "earth":
        return build_meadow.height(x, y, fbm)
    z = -5.4 + .5 * fbm(x, y, 40, 5, seed=1)
    return z - away * 0, np.ones(x.shape, np.float32), np.zeros(x.shape, np.float32)


BANDS = {  # Where the rings of points lie closer together: (from, to, how much closer)
    "mercury": ((.3, 30000, 1), (2300, 4600, 4)), "venus": ((.3, 17000, 1), (2400, 9500, 2.5)), "mars": ((.3, 42000, 1), (5000, 26000, 3)),
    "earth": ((.3, 40000, 1), (3000, 24000, 3)), "saturn": ((330, 60000, 1),)}


def rings_of(count, reach=None):
    r = np.exp(np.linspace(math.log(BANDS[PLACE][0][0]), math.log(reach or BANDS[PLACE][0][1]), 20000))
    weight = np.ones(r.shape)
    for low, high, more in BANDS[PLACE][1:]:
        weight += (more - 1) * ((r > low) & (r < high))
    total = np.cumsum(weight)
    return np.interp(np.linspace(total[0], total[-1], count), total, r)


def sheet(name, turns, count, reach=None, extra=True):
    """A round sheet of ground around the player. Its points lie close together near the feet and far apart at the horizon."""
    rings = rings_of(count, reach)
    angle = np.arange(turns) / turns * 2 * np.pi
    x, y = np.outer(rings, np.sin(angle)), np.outer(rings, np.cos(angle))
    z, one, two = ground(x, y, rings)
    points = np.stack([x, y, z], -1).reshape(-1, 3)
    points = np.vstack([points, [[0, 0, float(z[0].mean())]]])
    i, j = np.meshgrid(np.arange(count - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)  # Facing up
    fan = np.stack([np.full(turns, len(points) - 1), (np.arange(turns) + 1) % turns, np.arange(turns)], -1)
    if PLACE == "saturn":
        fan = fan[:0]
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
    corners = np.concatenate([quads.ravel(), fan.ravel()]).astype(np.int32)
    mesh.loops.add(len(corners))
    mesh.loops.foreach_set("vertex_index", corners)
    mesh.polygons.add(len(quads) + len(fan))
    mesh.polygons.foreach_set("loop_start", np.concatenate([np.arange(len(quads)) * 4, len(quads) * 4 + np.arange(len(fan)) * 3]).astype(np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads) + len(fan), bool))
    mesh.update()
    if extra:
        for label, values in (("one", one), ("two", two)):
            data = mesh.attributes.new(label, "FLOAT", "POINT").data
            data.foreach_set("value", np.append(values.ravel(), values[0].mean()).astype(np.float32))
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


# --- Materials -----------------------------------------------------------------------------------------------------
class Nodes:
    def __init__(self, tree):
        self.tree = tree
        tree.nodes.clear()

    def add(self, kind, **settings):
        node = self.tree.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        return node

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        elif hasattr(value, "__len__") and len(value) == 3 and socket.type == "RGBA":
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, how, a, b=0., clamp=False):
        node = self.add("ShaderNodeMath", operation=how, use_clamp=clamp)
        self.put(node.inputs[0], a)
        self.put(node.inputs[1], b)
        return node.outputs[0]

    def place(self):
        return self.add("ShaderNodeNewGeometry").outputs["Position"]

    def local(self):
        return self.add("ShaderNodeTexCoord").outputs["Object"]

    def noise(self, where, scale, detail=5, rough=.55, stretch=None):
        if stretch:
            wide = self.add("ShaderNodeVectorMath", operation="MULTIPLY")
            self.put(wide.inputs[0], where)
            wide.inputs[1].default_value = stretch
            where = wide.outputs[0]
        node = self.add("ShaderNodeTexNoise")
        self.put(node.inputs["Vector"], where)
        for key, value in (("Scale", scale), ("Detail", detail), ("Roughness", rough)):
            node.inputs[key].default_value = value
        return node.outputs["Fac"]

    def step(self, value, low, high):
        node = self.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(node.inputs["Value"], value)
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
        return node.outputs["Result"]

    def mix(self, amount, a, b):
        node = self.add("ShaderNodeMix", data_type="RGBA")
        for socket, value in zip((node.inputs[0], node.inputs[6], node.inputs[7]), (amount, a, b)):
            self.put(socket, value)
        return node.outputs[2]

    def number(self, name):
        return self.add("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def upward(self):
        split = self.add("ShaderNodeSeparateXYZ")
        self.put(split.inputs[0], self.add("ShaderNodeNewGeometry").outputs["Normal"])
        return split.outputs["Z"]

    def bump(self, height, distance, below=None):
        node = self.add("ShaderNodeBump")
        node.inputs["Distance"].default_value = distance
        self.put(node.inputs["Height"], height)
        if below:
            self.put(node.inputs["Normal"], below)
        return node.outputs[0]


HAZE = {"venus": 4200., "earth": 34000., "mars": 21000.}  # After this many metres two thirds of what you see is air
SKY = None


def through_air(n, last):
    """Air between you and the thing: it takes the colour of the sky in that direction."""
    if PLACE not in HAZE:
        return last
    ray = n.add("ShaderNodeLightPath")
    amount = n.math("SUBTRACT", 1., n.math("EXPONENT", n.math("DIVIDE", ray.outputs["Ray Length"], -HAZE[PLACE])))
    amount = n.math("MULTIPLY", amount, ray.outputs["Is Camera Ray"])
    split, join = n.add("ShaderNodeSeparateXYZ"), n.add("ShaderNodeCombineXYZ")
    n.put(split.inputs[0], n.add("ShaderNodeNewGeometry").outputs["Incoming"])
    n.put(join.inputs[0], n.math("MULTIPLY", split.outputs[0], -1.))
    n.put(join.inputs[1], n.math("MULTIPLY", split.outputs[1], -1.))
    n.put(join.inputs[2], n.math("MAXIMUM", n.math("MULTIPLY", split.outputs[2], -1.), .015 if PLACE != "earth" else .21))
    air = n.add("ShaderNodeTexEnvironment", image=SKY)
    n.put(air.inputs[0], join.outputs[0])
    shine, blend = n.add("ShaderNodeEmission"), n.add("ShaderNodeMixShader")
    n.put(shine.inputs[0], air.outputs[0])
    n.put(blend.inputs[0], amount)
    n.put(blend.inputs[1], last)
    n.put(blend.inputs[2], shine.outputs[0])
    return blend.outputs[0]


def finish(n, colour, rough, normal=None, glow=None, light=1.):
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], colour)
    n.put(skin.inputs["Roughness"], rough)
    skin.inputs["Specular IOR Level"].default_value = {"mercury": .05, "earth": .03, "mars": .08}.get(PLACE, .25)
    if normal:
        n.put(skin.inputs["Normal"], normal)
    if glow:
        n.put(skin.inputs["Emission Color"], glow)
        skin.inputs["Emission Strength"].default_value = light
    last = through_air(n, skin.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], last)


def soil():
    made = bpy.data.materials.new("Ground")
    made.use_nodes = True
    n = Nodes(made.node_tree)
    p, one, two = n.place(), n.number("one"), n.number("two")
    grit, dirt, wide = n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6), n.noise(p, .21, 8, .6)
    if PLACE == "earth":
        c, rough, up = build_meadow.soil(n, sys.modules[__name__])
    elif PLACE == "mercury":
        c, rough, up = mercury_land.soil(n, sys.modules[__name__])
    elif PLACE == "venus":
        rock = n.mix(n.step(n.noise(p, 1.3, 8, .62), .3, .7), rgb("4c4642"), rgb("7a7068"))
        rock = n.mix(n.math("MULTIPLY", n.step(dirt, .5, .8), .5), rock, rgb("948677"))
        c = n.mix(n.step(n.math("ADD", one, n.math("MULTIPLY", dirt, .3)), .35, .75), n.mix(grit, rgb("2e2925"), rgb("5a4f46")), rock)
        c = n.mix(n.math("MULTIPLY", n.step(grit, .6, .74), .55), c, rgb("25201d"))
        rough, up = n.math("ADD", .62, n.math("MULTIPLY", dirt, .3)), n.bump(n.math("ADD", grit, dirt), .010)
    elif PLACE == "mars":
        sand = n.mix(n.step(wide, .3, .7), rgb("8a5236"), rgb("a96a45"))
        rock = n.mix(n.step(n.noise(p, 1.7, 8, .6), .3, .7), rgb("9c7355"), rgb("c39a75"))
        c = n.mix(n.step(n.math("ADD", one, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .9)), .3, .7), rock, sand)
        c = n.mix(n.math("MULTIPLY", n.step(grit, .57, .72), .55), c, rgb("5a3322"))
        layers = n.noise(p, .012, 7, .62, (.12, .12, 1.))  # The rock of Mount Sharp lies in layers
        far = n.mix(n.step(layers, .4, .62), rgb("7f5339"), rgb("b98d68"))
        c = n.mix(n.step(two, .012, .06), c, far)
        rough, up = .93, n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, .8)), .011)
    else:
        c = n.mix(n.step(n.noise(p, .3, 10, .75), .35, .65), rgb("8d8478"), rgb("f4efe6"))
        rough, up = .8, n.bump(n.noise(p, .6, 12, .8), 2.4)
    finish(n, c, rough, up)
    return made


def stone(kind):
    made = bpy.data.materials.new(kind)
    made.use_nodes = True
    n = Nodes(made.node_tree)
    p = n.local()
    own = n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    if kind == "butte":  # Old dunes, turned into rock: thin tilted layers
        p = n.place()
        grit, dirt = n.noise(p, 9, 9, .68), n.noise(p, .7, 8, .62)
        lines = n.noise(p, 1.0, 6, .7, (.05, .08, 5.5))
        c = n.mix(n.step(lines, .38, .62), rgb("80492f"), rgb("c08c63"))
        c = n.mix(n.math("MULTIPLY", n.step(dirt, .45, .75), .4), c, rgb("5d3424"))
        c = n.mix(n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .35)), .78, 1.0), c, rgb("a26543"))
        up = n.bump(lines, .10, n.bump(grit, .05))
        finish(n, c, .95, up)
        return made
    pairs = {"mercury": ("5b534d", "857a70", "9c9186"), "venus": ("3e3834", "6e645c", "857767"), "mars": ("4d3327", "8a5f47", "aa6d49"), "saturn": ("d8d2c8", "fbf8f2", "ffffff")}[PLACE]
    c = n.mix(n.step(dirt, .3, .7), rgb(pairs[0]), rgb(pairs[1]))
    c = n.mix(n.math("MULTIPLY", own, .35), c, rgb(pairs[0]))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .45), c, rgb("a79b8c" if PLACE == "saturn" else pairs[0]))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .85, 1.25)
    c = n.mix(n.math("MULTIPLY", dust, .75 if PLACE == "mars" else .45), c, rgb(pairs[2]))
    finish(n, c, .55 if PLACE == "saturn" else .9, n.bump(grit, .035, n.bump(dirt, .09)))
    return made


# --- Rocks ---------------------------------------------------------------------------------------------------------
def rock(seed, detail=5, kind="sharp"):
    """A ball with random slices cut off is a broken stone. Several balls stuck together are a lump of ice."""
    r = random.Random(seed * 77 + 5)
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=detail, radius=1)
    stretch = Vector((r.uniform(.8, 1.35), r.uniform(.7, 1.1), r.uniform(.5, .85)))
    cuts = [(Vector([r.gauss(0, 1) for _ in "xyz"]).normalized(), r.uniform(.52, .9)) for _ in range(15 if kind == "sharp" else 7)]
    lumps = [(Vector([r.gauss(0, 1) for _ in "xyz"]).normalized() * r.uniform(.25, .75), r.uniform(.3, .62)) for _ in range(11)]
    shift = Vector((seed * 3.1, seed * 1.7, seed * .9))
    for v in shape.verts:
        p = v.co.copy()
        if kind == "ice":
            total = math.exp(14 * .46)
            for centre, radius in lumps:  # How far out the balls reach in this direction, with the seams filled up with snow
                b = p.dot(centre)
                q = radius ** 2 - (centre.length_squared - b * b)
                if q > 0:
                    t = min(1, q / .10)
                    total += math.exp(14 * (.42 + (b + math.sqrt(q) - .42) * t * t * (3 - 2 * t)))
            size = math.log(total) / 14
            p *= size * (1 + .055 * noise.fractal(p * 2.6 + shift, .9, 2.1, 5) + .022 * noise.fractal(p * 11 + shift, .7, 2.1, 4))
        else:
            for normal, reach in cuts:
                over = p.dot(normal) - reach
                if over > 0:
                    p -= normal * over
            p *= 1 + .10 * noise.fractal(p * 1.7 + shift, .9, 2.1, 5) + .030 * noise.fractal(p * 8 + shift, .6, 2.1, 4)
        v.co = Vector((p.x * stretch.x, p.y * stretch.y, p.z * (stretch.z if kind != "ice" else 1)))
    mesh = bpy.data.meshes.new(f"Rock{kind}{seed}")
    shape.to_mesh(mesh)
    shape.free()
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    return mesh


CLOSE = []  # Real plants and things, that are no part of the painting: see close_by.py
EXTRAS = []  # Meshes for shaders that move them: mist, leaves that fall
NEAR = []  # The things that get their own real shape and the second picture
FACES = ((3, 900), (6, 500), (1000, 200))  # Of a stone, closer than so many metres. An edge that is not the painted one shows a black rim when you lean
PLANTS = {"earth": 15}  # How wide the blades of grass are in the measured distances, in pixels


def scatter(meshes, material, count, low, high, reach, near, sink=.3, keep=None, power=2.3, smallest=.004):
    for mesh in meshes:
        mesh.materials.append(material)
    away = np.exp(rng.uniform(math.log(1.25), math.log(reach), count))
    angle = rng.uniform(0, 2 * np.pi, count)
    x, y = away * np.sin(angle), away * np.cos(angle)
    least = np.maximum(low, away * smallest)
    size = least * (1 - rng.random(count)) ** (-1 / (power - 1))
    good = (size < high) & (away > 1.15 + size * 2.2)
    if keep is not None:
        good &= keep(x, y, size)
    z, _, _ = ground(x[None], y[None])
    group = bpy.data.collections.new("Rocks")
    bpy.context.scene.collection.children.link(group)
    for i in np.nonzero(good)[0]:
        made = bpy.data.objects.new("Rock", meshes[int(rng.integers(len(meshes)))])
        s = float(size[i])
        made.location = (x[i], y[i], z[0, i] + s * (.5 - sink))
        made.rotation_euler = (rng.normal(0, .25), rng.normal(0, .25), rng.uniform(0, 6.3))
        made.scale = (s * rng.uniform(.8, 1.25), s * rng.uniform(.8, 1.25), s * rng.uniform(.7, 1.15))
        group.objects.link(made)
        if away[i] < near and s > .045 + .006 * away[i]:
            NEAR.append(made)
    log(f"{int(good.sum())} rocks, {len(NEAR)} near")


def butte(x, y, wide, long, high, turn, seed):
    """A table mountain: a flat cap, a wall of thin layers and a slope of rubble. Made around its own middle, so that the wall gets as much detail as the ground."""
    turns, rows = (1500, 420) if FINE else (700, 220)
    angle = np.arange(turns) / turns * 2 * np.pi
    t = np.linspace(0, 1, rows)
    a, tt = np.meshgrid(angle, t)
    ca, sa = np.cos(a), np.sin(a)
    r = random.Random(seed)
    shape = 1 + .16 * fbm(ca * 2 + seed * 9, sa * 2, 1.3, 4, seed=seed) * 2 + .10 * fbm(ca * 9 + seed, sa * 9, 1.2, 4, seed=seed + 1)
    # From the middle of the top (0) over the edge (.3) down the wall (.72) and out over the slope (1)
    top, wall, slope = tt < .3, (tt >= .3) & (tt < .74), tt >= .74
    out = np.where(top, tt / .3 * .62, np.where(wall, .62 + (tt - .3) / .44 * .10, .72 + ((tt - .74) / .26) ** 1.2 * .72))
    z = np.where(top, 1 - .03 * (tt / .3) ** 6, np.where(wall, .97 - (tt - .3) / .44 * .60, .37 * (1 - (tt - .74) / .26) ** 1.35 - .03))
    zz = z * high
    tilt = zz + .05 * (ca * wide) * .6 + .25 * fbm(ca * 5 + seed, sa * 5, 1.0, 3, seed=seed + 3)
    ledge = grad(tilt / .85, np.full(tilt.shape, seed * 1.0), 3) * .55 + grad(tilt / .31, np.full(tilt.shape, 7.0 + seed), 5) * .34 + grad(tilt / .12, np.full(tilt.shape, 3.0 + seed), 8) * .15
    gully = fbm(ca * 26 + seed * 3, sa * 26, 1.6, 5, .6, True, seed=seed + 4)
    on = np.where(wall, 1., np.where(top, smooth(.2, .3, tt), smooth(1, .74, tt) * .35))
    metres = out * shape
    push = on * (.62 * ledge + .75 * gully + .30 * fbm(ca * 60 + seed, zz * 1.1 + sa * 60, 1.4, 5, .6, seed=seed + 6))
    px, py = ca * (metres * wide + push), sa * (metres * long + push)
    zz = zz + np.where(slope, .35 * fbm(px, py, 1.4, 5, .6, seed=seed + 7), 0) + np.where(top, .28 * fbm(px, py, 2.6, 5, .6, seed=seed + 8), 0)
    gx, gy = x + px * math.cos(turn) - py * math.sin(turn), y + px * math.sin(turn) + py * math.cos(turn)
    base, _, _ = ground(np.array([[x]]), np.array([[float(y)]]))
    points = np.stack([gx, gy, zz + float(base[0, 0]) - .4], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, (i + 1) * turns + j, (i + 1) * turns + k, i * turns + k], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new("Butte")
    mesh.from_pydata([], [], [])
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
    mesh.loops.add(quads.size)
    mesh.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), bool))
    mesh.update()
    made = bpy.data.objects.new("Butte", mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


# --- Sky and sun ---------------------------------------------------------------------------------------------------
def direction(yaw, pitch):
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    return np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)])


SUN = {"mercury": (-50, 15, 1.65), "venus": (-60, 62, 80), "earth": (*(build_meadow.SUN if PLACE == "earth" else (0, 0)), 1), "mars": (-34, 9.0, .35), "saturn": (-117.7, 15.6, .056)}[PLACE]  # yaw, height, width in degrees


def sky_picture():
    global SKY
    if PLACE == "saturn" or PLACE == "mercury":
        raw = open(os.path.join(OUT, "saturn.ppm" if PLACE == "saturn" else "stars.ppm"), "rb").read()
        w, h = (int(v) for v in raw.split(b"\n", 3)[1].split())
        code = np.frombuffer(raw[-w * h * 3:], np.uint8).reshape(h, w, 3) / 255
        c = np.where(code <= .04045, code / 12.92, ((code + .055) / 1.055) ** 2.4)
    else:
        w, h = (4096, 2048) if FINE else (2048, 1024)
        yaw, pitch = np.meshgrid(((np.arange(w) + .5) / w - .5) * 2 * np.pi, (.5 - (np.arange(h) + .5) / h) * np.pi)
        d = np.stack([np.sin(yaw) * np.cos(pitch), np.cos(yaw) * np.cos(pitch), np.sin(pitch)], -1)
        up = np.degrees(pitch)
        turn = np.degrees(np.arccos(np.clip(d @ direction(*SUN[:2]), -1, 1)))
        mix = lambda a, b, t: np.asarray(a) + (np.asarray(b) - np.asarray(a)) * np.clip(t, 0, 1)[..., None]
        if PLACE == "earth":
            c = build_meadow.sky(d, up, (np.degrees(yaw) - SUN[0] + 180) % 360 - 180, mix, rgb, fbm)
        elif PLACE == "venus":  # Light from everywhere: the Sun itself is never seen
            c = mix(rgb("c9803a"), rgb("e9a95a"), smooth(-2, 26, up))
            c = mix(c, rgb("f6c67c"), smooth(20, 90, up))
            cloud = fbm(d[..., 0] / (np.abs(d[..., 2]) + .22) * 2, d[..., 1] / (np.abs(d[..., 2]) + .22) * 2, 1.7, 6, .55, seed=4)
            c = c * (1 + .28 * cloud * smooth(3, 25, up))[..., None] * 1.05
        else:  # Dust makes the sky brown, and blue around the low Sun
            c = mix(rgb("b98a66"), rgb("8d6448"), smooth(-1, 28, up))
            c = mix(c, rgb("4a3529"), smooth(18, 85, up)) * .62
            away = np.sqrt((turn / 1.0) ** 2 + (np.maximum(0, SUN[1] - up) * .35) ** 2)
            c = mix(c, np.array(rgb("8fb4cc")) * 1.05, np.exp(-(away / 23) ** 1.35) * .88)
            c = mix(c, np.array(rgb("cfe3ee")) * 1.45, np.exp(-(away / 7.5) ** 1.2) * .85)
            c = c + np.array([.9, .97, 1.])[None, None] * (3.0 * np.exp(-turn / .55) + 26 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .05, turn))[..., None]
            thin = fbm(d[..., 0] / (np.abs(d[..., 2]) + .12), d[..., 1] / (np.abs(d[..., 2]) + .12) * 4, 1.4, 6, .6, seed=3)
            c = c * (1 + .10 * thin * smooth(4, 16, up))[..., None]
    if PLACE == "mercury":
        yaw, pitch = np.meshgrid(((np.arange(w) + .5) / w - .5) * 2 * np.pi, (.5 - (np.arange(h) + .5) / h) * np.pi)
        d = np.stack([np.sin(yaw) * np.cos(pitch), np.cos(yaw) * np.cos(pitch), np.sin(pitch)], -1)
        if NIGHT:
            c = c * 3.0
            for where, size, tint in ((direction(15, 21), .16, (2.4, 2.3, 2.1)), (direction(-24, 27), .10, (1.0, 1.35, 2.1))):  # Venus and Earth are bright dots here
                q = np.degrees(np.arccos(np.clip(d @ where, -1, 1)))
                c = c + np.array(tint) * (np.exp(-(q / size) ** 2) * 1.6 + .05 * np.exp(-q / .5))[..., None]
        else:
            turn = np.degrees(np.arccos(np.clip(d @ direction(*SUN[:2]), -1, 1)))
            c = c * .12 + np.array([1, .965, .90]) * (40 * smooth(SUN[2] / 2 + .03, SUN[2] / 2 - .05, turn) + .55 * np.exp(-turn / 1.3) + .035 * np.exp(-turn / 7))[..., None]
    picture = bpy.data.images.new("Sky", w, h, alpha=False, float_buffer=True)
    picture.colorspace_settings.name = "Linear Rec.709"
    out = np.ones((h, w, 4), np.float32)
    out[..., :3] = np.roll(c[::-1], -w // 4, 1)  # Blender puts "right" in the middle of a picture of the sky, and we put "ahead" there
    picture.pixels.foreach_set(out.ravel())
    picture.pack()
    SKY = picture
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    n = Nodes(world.node_tree)
    env, back = n.add("ShaderNodeTexEnvironment", image=picture), n.add("ShaderNodeBackground")
    n.put(back.inputs[0], env.outputs[0])
    n.put(n.add("ShaderNodeOutputWorld").inputs[0], back.outputs[0])
    if PLACE == "earth":
        seen = n.add("ShaderNodeLightPath").outputs["Is Camera Ray"]
        n.put(back.inputs[1], n.math("SUBTRACT", build_meadow.GLOW, n.math("MULTIPLY", seen, build_meadow.GLOW - 1)))
    if NIGHT:  # Your eyes get used to the dark: starlight, made stronger
        back.inputs[1].default_value = 1.
    if PLACE == "earth":  # The Sun is under the horizon
        return
    power, tint = {"mercury": (7.5, (1, .96, .90)), "venus": (2.2, (1, .74, .42)), "mars": (4.4, (1, .90, .80)), "saturn": (4.6, (1, .97, .92))}[PLACE]
    if NIGHT:
        power, tint = .60, (.62, .76, 1)
    lamp = bpy.data.lights.new("Sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = power, tint, math.radians(SUN[2] if not NIGHT else 12)
    made = bpy.data.objects.new("Sun", lamp)
    made.rotation_euler = Vector(-direction(*(SUN[:2] if not NIGHT else (55, 38)))).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(made)


# --- The picture ---------------------------------------------------------------------------------------------------
EXPOSURE = {"mercury": 1.7 if not NIGHT else 1.9, "venus": 1.0, "earth": 1.0, "mars": 1.7, "saturn": 1.3}[PLACE]


def shoot(name):
    scene = bpy.context.scene
    path = os.path.join(OUT, f"_{name}.exr")
    scene.render.filepath = path
    w, h = WIDTH, WIDTH // 2
    c = np.empty((h, w, 3), np.float32)
    strips, margin = (8, 40) if FINE else (1, 0)  # In strips that overlap a little, because the whole picture at once takes 5 GB
    for strip in range(strips):
        top, bottom = h * strip // strips, h * (strip + 1) // strips
        first, last = max(0, top - margin), min(h, bottom + margin)
        scene.render.use_border = scene.render.use_crop_to_border = strips > 1
        scene.render.border_min_x, scene.render.border_max_x = 0, 1
        scene.render.border_min_y, scene.render.border_max_y = 1 - last / h, 1 - first / h
        bpy.ops.render.render(write_still=True)
        shot = bpy.data.images.load(path)
        data = np.empty(shot.size[0] * shot.size[1] * shot.channels, np.float32)
        shot.pixels.foreach_get(data)
        c[top:bottom] = data.reshape(shot.size[1], w, -1)[::-1, :, :3][top - first:bottom - first]
        bpy.data.images.remove(shot)
        os.remove(path)
        log(f"strip {strip + 1} of {strips}")
    c = np.maximum(c * EXPOSURE, 0)
    c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
    with open(os.path.join(OUT, f"{name}.ppm"), "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        f.write((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    log(f"picture {name}")


def camera():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y = WIDTH, WIDTH // 2
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.image_settings.color_depth = "16"
    lens = bpy.data.cameras.new("Eye")
    lens.type = "PANO"
    try:
        lens.panorama_type = "EQUIRECTANGULAR"
    except AttributeError:
        lens.cycles.panorama_type = "EQUIRECTANGULAR"
    lens.clip_start, lens.clip_end = .02, 100000
    made = bpy.data.objects.new("Eye", lens)
    made.location, made.rotation_euler = (0, 0, EYE), (math.radians(90), 0, 0)
    scene.collection.objects.link(made)
    scene.camera = made


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sky_picture()
    log("sky")
    land = sheet("Ground", *((1300, 800) if not FINE else (2600, 1700)))
    land.data.materials.append(soil())
    log("ground")
    if PLACE == "earth":
        build_meadow.build(sys.modules[__name__])
    elif PLACE == "saturn":
        lumps = [rock(i, 5 if FINE else 4, "ice") for i in range(9)]
        ice(lumps)
    else:
        stones = [rock(i, 5) for i in range(10)] if PLACE != "mercury" else mercury_land.chips(10)
        many = {"mercury": (900, .035, 1.5, 700), "venus": (900, .025, .5, 160), "mars": (5200, .03, 1.3, 420)}[PLACE]
        clear = [(0, 1.1, .75)] + {"venus": [(-2.4, 6.2, 1.6)], "mars": [(3.9, 7.4, 2.6), (2.0, 4.0, .9)], "mercury": [(1.9, 2.6, 1.1)] if AT != (0, 0) else []}.get(PLACE, [])  # Room for the robot, the signpost and the visitor
        keep = lambda x, y, s: np.all([np.hypot(x - cx, y - cy) > cr + s for cx, cy, cr in clear], 0) if clear else np.ones(x.shape, bool)
        scatter(stones, stone("stone"), many[0] * (1 if FINE else 1), many[1], many[2], many[3], 11, keep=keep)
    if PLACE == "mercury":
        mercury_land.fill(sys.modules[__name__], AT, stones, NEAR)
    if PLACE == "mars":
        skin = stone("butte")
        for spec in ((-6, 62, 17, 11, 13, .3, 1), (30, 78, 13, 16, 15, 1.1, 2), (-44, 74, 12, 17, 12, -.4, 3), (62, 60, 12, 10, 9, .6, 4), (12, 150, 26, 18, 17, .1, 5), (-88, 120, 24, 16, 16, .5, 6), (-60, -50, 15, 12, 13, .9, 7), (48, -66, 16, 13, 12, .2, 8)):
            butte(*(v * .62 for v in spec[:5]), *spec[5:]).data.materials.append(skin)  # The real Murray Buttes are 5 to 10 metres high
        log("buttes")
    if PLACE in ("venus", "mars") and "empty" not in ARGS:
        import build_craft
        made = build_craft.visitor(PLACE, ground, finish, Nodes, rgb, through_air)
        NEAR.extend(made)
        log("visitor")


def ice(lumps):
    """The B ring: a layer about ten metres thick of loose lumps of ice, from pebbles to small houses."""
    skin = stone("ice")
    for mesh in lumps:
        mesh.materials.append(skin)
    group = bpy.data.collections.new("Ice")
    bpy.context.scene.collection.children.link(group)
    count, taken = 15000 if FINE else 9000, []
    away = np.exp(rng.uniform(math.log(1.6), math.log(700), count))
    angle, deep = rng.uniform(0, 2 * np.pi, count), rng.random(count) ** 1.5
    size = np.maximum(.05, away * .012) * (1 - rng.random(count)) ** -.62
    for i in range(count):
        s = float(min(size[i], 3.4))
        z = -1.0 - s * .8 - deep[i] * 7.5
        if away[i] < 3.4 + s * 1.3 and z + s > -3.2:
            continue
        spot = Vector((away[i] * math.sin(angle[i]), away[i] * math.cos(angle[i]), EYE + z))
        if away[i] < 60:  # Loose lumps, with room between them
            if any((spot - other).length < (s + size_) * .92 for other, size_ in taken):
                continue
            taken.append((spot, s))
        made = bpy.data.objects.new("Lump", lumps[int(rng.integers(len(lumps)))])
        made.location = spot
        made.rotation_euler = rng.uniform(0, 6.3, 3)
        made.scale = s * rng.uniform(.75, 1.2, 3)
        group.objects.link(made)
        if away[i] < 14 and s > .035 * away[i]:
            NEAR.append(made)
    log(f"{len(group.objects)} lumps, {len(NEAR)} near")


def export(true=True, loose=(), plants=None):
    """The shapes for the headset: the ground, and simple versions of the things near you.
    true = the ground gets the shape of everything that is painted on it. Without it, it is a light sheet.
    loose = what gets no shape: it stays a picture on whatever is behind it."""
    scene = bpy.context.scene
    light = sheet("GroundLow", 160, 84, {"mercury": 160, "venus": 160, "earth": 160, "mars": 160}.get(PLACE), False) if PLACE != "saturn" else None
    rim = None
    if true and light:
        import relief
        light, rim = relief.over(light, PLACE + ("_crater" if AT != (0, 0) else ""), OUT, NEAR, loose, plants=PLANTS.get(PLACE, 0) if plants is None else plants)
    total, shapes = bmesh.new(), {}
    for made in NEAR:
        away = math.hypot(made.location.x, made.location.y)
        faces = made.get("faces") or (2400 if made.name.startswith("Boulder") else next(count for reach, count in FACES if away < reach))
        key = (made.data.name, faces) if made.name.startswith(("Rock", "Lump", "Boulder")) else (made.data.name, 0)
        if key not in shapes:
            helper = bpy.data.objects.new("Helper", made.data)
            scene.collection.objects.link(helper)
            cut = helper.modifiers.new("Less", "DECIMATE")
            goal = faces if key[1] else made.get("faces", 9000)
            cut.ratio = min(1, goal / max(1, sum(len(p.vertices) - 2 for p in made.data.polygons)))
            shapes[key] = bpy.data.meshes.new_from_object(helper.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            bpy.data.objects.remove(helper)
        part = shapes[key].copy()
        part.transform(made.matrix_world if made.matrix_world.translation.length > 0 else made.matrix_basis)
        total.from_mesh(part)
        bpy.data.meshes.remove(part)
    near = bpy.data.meshes.new("Near")
    total.to_mesh(near)
    near.materials.clear()
    near.polygons.foreach_set("material_index", np.zeros(len(near.polygons), np.int32))
    things = bpy.data.objects.new("Near", near)
    scene.collection.objects.link(things)
    for other in scene.objects:
        other.select_set(False)
    for made in filter(None, (light, rim, things)):
        made.data.transform(Matrix.Translation((0, 0, -EYE)))  # Measured from the eyes, like the picture
        made.select_set(True)
        while made.data.uv_layers:  # The picture is found by direction, so no UV map is needed
            made.data.uv_layers.remove(made.data.uv_layers[0])
    log(f"shapes: near {len(near.polygons):,} faces, ground {len(light.data.polygons) if light else 0:,}")
    where = os.path.join(OUT, PLACE + ("_crater" if AT != (0, 0) else ""))
    bpy.ops.export_scene.gltf(filepath=where + ".glb", use_selection=True, export_materials="NONE", export_apply=False, export_normals=False)
    bpy.ops.export_scene.fbx(filepath=where + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")


def main():
    build()
    camera()
    if "quick" in ARGS:  # One picture, to look at
        for heap in CLOSE:
            bpy.data.objects[heap.name].visible_camera = True
        shoot(PLACE + "_near")
        sys.exit()
    loose = [made for made in bpy.context.scene.objects if made.name.startswith("HayFluff")]  # Straw on a near thing is no thing of its own
    if not NIGHT:
        export(loose=loose)
        for low in ("GroundLow", "Rim", "Near"):
            if low in bpy.data.objects:
                bpy.data.objects[low].hide_render = True
        if CLOSE:
            import close_by
            close_by.write(os.path.join(OUT, PLACE), CLOSE, EXTRAS)
        if SAMPLES == 0:  # Only the shapes
            sys.exit()
    if "open" not in ARGS:  # That makes only the picture that says where the sky is
        for made in NEAR + loose:
            made.visible_camera = False
        name = PLACE + ("_night" if NIGHT else "") + ("_crater" if AT != (0, 0) else "")
        if not NIGHT:
            shoot(name + "_far")
        for made in NEAR + loose:
            made.visible_camera = True
        shoot(name + ("" if NIGHT else "_near"))
    if PLACE == "earth":  # Where the sky is: the stars and Sputnik go down behind the mountains
        scene = bpy.context.scene
        scene.render.use_border = scene.render.use_crop_to_border = False  # The last strip of the painting is still set
        scene.render.film_transparent, scene.render.image_settings.color_mode = True, "RGBA"
        scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising = 4096, 2048, 24, False
        scene.render.filepath = os.path.join(OUT, "_open.exr")
        bpy.ops.render.render(write_still=True)
        shot = bpy.data.images.load(scene.render.filepath)
        data = np.empty(4096 * 2048 * 4, np.float32)
        shot.pixels.foreach_get(data)
        sky = 1 - data.reshape(2048, 4096, 4)[::-1, :, 3]
        os.remove(scene.render.filepath)
        with open(os.path.join(OUT, "earth_open.ppm"), "wb") as f:
            f.write(b"P6\n4096 2048\n255\n" + np.repeat((np.clip(sky, 0, 1) * 255 + .5).astype(np.uint8)[..., None], 3, 2).tobytes())
        log("open sky")


if __name__ == "__main__":  # The places on Venus only use the tools
    main()
