"""The dish of 70 metres near Madrid, the part of that place that moves. Its picture and its shapes belong together, so this makes both.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_dish.py -- OUT
It writes OUT/EarthDish_Color.png, the only picture (alpha = how much light a spot gives itself), and OUT/EarthDish.mesh for Unity:
for DishFoot (stands still), DishFrame (turns around) and DishBowl (tips): points, normals, places in the picture and how much a lamp blinks.
stop_dish.py reads dish.npz and the picture, for the smaller neighbours in the painting and for the shadow on the ground.

What a player can see of it: one pixel of the headset is 8 to 15 cm at this distance. So seams are in the picture, and only what is
thicker than 20 cm has a shape. The shade is calculated once: how much of the air around a corner is free.
Metres. x = right, y = ahead, z = up. The bowl looks up, and its axle is the origin."""
import math
import os
import struct
import sys

import bpy  # noqa: F401  Only so that mathutils is there
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
R, AXLE = 35., 38.                 # Half as wide as it is, and how high its axle is
SIZE = 2048
WALL, WALL_LOW, WALL_HIGH = 13., -3., 6.2
RIBS = 32
rng = np.random.default_rng(12)
TURN = 2 * math.pi

# --- The picture ---------------------------------------------------------------------------------------------------------
# From below to above: colours that go from shade to light (rows 0 to 288), walls of rooms and girders, the wall of the foot, and in the
# upper half the front and the back of the bowl, seen from above
COLOURS = {"white": "e9e6de", "pale": "d3d0c8", "steel": "a5a7a8", "dark": "4a4c50", "concrete": "b4ab9b", "rust": "9a7a62", "lamp": "ffe2ac", "red": "ff3a26"}
RAMP = 288
STRIPS = {"girder": (300, 3.2), "room": (400, 5.4), "wall": (560, WALL_HIGH - WALL_LOW)}  # The first row, and how many metres high
PIXELS = {"girder": 25., "room": 25., "wall": SIZE / (TURN * WALL)}


def rgb(code):
    return np.array([int(code[i:i + 2], 16) for i in (0, 2, 4)], float)


def cloud(h, w, cells_h, cells_w, seed, octaves=4):
    """Soft noise between 0 and 1, that fits to itself from left to right."""
    r, total, out = np.random.default_rng(seed), 0., np.zeros((h, w))
    for k in range(octaves):
        a, b = max(2, int(cells_h * 2 ** k)), max(2, int(cells_w * 2 ** k))
        grid = r.random((a + 1, b))
        y, x = np.linspace(0, a - 1e-6, h), np.arange(w) / w * b
        i, j = y.astype(int), x.astype(int)
        fy, fx = (y - i)[:, None], (x - j)[None]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        g = lambda di, dj: grid[np.ix_(np.minimum(i + di, a), (j + dj) % b)]
        out += ((g(0, 0) * (1 - fx) + g(0, 1) * fx) * (1 - fy) + (g(1, 0) * (1 - fx) + g(1, 1) * fx) * fy) * .55 ** k
        total += .55 ** k
    return out / total


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


deep = lambda w: 6.2 + .150 * R * (w / R) ** 2 * 1.75   # How high the bowl is, from its middle to its edge
behind = lambda w: deep(w) - 1.1 - 6.6 * (1 - w / R) ** 1.25  # And the back of its ribs
RINGS = [4.6, 7., 9.4, 11.8, 14.2, 16.6, 19., 21.4, 23.8, 26.2, 28.6, 31., 33.2, R]
MANY = [24, 24, 24, 48, 48, 48, 48, 96, 96, 96, 96, 96, 96]
picture, glow = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))  # Row 0 is below


def bowl_pictures(free_front, free_back):
    """free = how much of the air every point of the bowl sees, on a grid seen from above."""
    n = SIZE // 2
    y, x = np.mgrid[0:n, 0:n]
    x, y = (x + .5) / n * 2 * R * 1.02 - R * 1.02, (y + .5) / n * 2 * R * 1.02 - R * 1.02
    away, a = np.hypot(x, y), np.arctan2(y, x) % TURN
    pixel = 2 * R * 1.02 / n

    def grown(free):
        g = np.linspace(-R * 1.02, R * 1.02, len(free))
        i = np.clip((x + R * 1.02) / (2 * R * 1.02) * (len(g) - 1), 0, len(g) - 1.001)
        j = np.clip((y + R * 1.02) / (2 * R * 1.02) * (len(g) - 1), 0, len(g) - 1.001)
        i0, j0 = i.astype(int), j.astype(int)
        fi, fj = i - i0, j - j0
        return (free[j0, i0] * (1 - fi) + free[j0, i0 + 1] * fi) * (1 - fj) + (free[j0 + 1, i0] * (1 - fi) + free[j0 + 1, i0 + 1] * fi) * fj

    # The front: white panels. Rain leaves dirt at the seams and runs to the edge, and some panels are newer than others
    ring = np.clip(np.searchsorted(RINGS, away) - 1, 0, len(MANY) - 1)
    many = np.array(MANY)[ring]
    place = a / TURN * many
    number = (place.astype(int) % many) + ring * 131
    dice = np.random.default_rng(5).normal(size=4096)
    tint = 1 + .030 * dice[number] + .075 * (dice[(number * 7 + 3) % 4096] > 1.9) - .10 * (dice[(number * 11 + 5) % 4096] > 2.1)
    side = np.abs((place + .5) % 1 - .5) / many * TURN * away
    edges = np.min(np.abs(away[..., None] - np.array(RINGS)), -1)
    seam = np.maximum(1 - smooth(.25 * pixel, 1.5 * pixel, side), 1 - smooth(.25 * pixel, 1.5 * pixel, edges))
    grime = np.exp(-np.minimum(side, edges) / .32)
    # Every fourth line of panels stands on a rib
    strong = np.abs((a / TURN * 24 + .5) % 1 - .5) / 24 * TURN * away
    streak = cloud(n, n, 5, 5, 3, 5)
    turned = cloud(64, 1024, 2, 90, 8, 3)
    runs = turned[np.clip((away / R * 63).astype(int), 0, 63), (a / TURN * 1023).astype(int)]
    front = rgb("ece9e2") * np.ones((n, n, 1))
    front *= (tint * (1 - .30 * seam) * (1 - .10 * grime) * (1 - .10 * np.exp(-strong / .25)) * (.93 + .13 * streak) * (1 - .16 * smooth(.5, .8, runs) * smooth(6, 30, away)))[..., None]
    front += (rgb("b59f80") - front) * (.22 * smooth(.55, .78, runs) * smooth(9, 26, away) * smooth(.45, .7, streak))[..., None]
    front[away < 4.6] = rgb("a9a8a4")
    front *= (.34 + .72 * grown(free_front) ** 1.05)[..., None]
    for k in range(4):  # Plates under the feet of the four legs
        c = math.pi / 4 + k * math.pi / 2
        d = np.maximum(np.abs((x - 17 * math.cos(c)) * math.cos(c) + (y - 17 * math.sin(c)) * math.sin(c)) - .5, np.abs(-(x - 17 * math.cos(c)) * math.sin(c) + (y - 17 * math.sin(c)) * math.cos(c)))
        front[d < 1.0] *= .74
    # The back: the panels lie on rings and between ribs of steel. The thin ones are only painted
    back = rgb("b9bab8") * np.ones((n, n, 1)) * (.86 + .22 * streak)[..., None] * (1 + .03 * dice[number])[..., None]
    between = np.abs((a / TURN * RIBS + .5) % 1 - .5) / RIBS * TURN * away     # Metres to a rib
    third = np.abs((a / TURN * RIBS * 2 + .5) % 1 - .5) / RIBS / 2 * TURN * away
    beams = np.maximum(1 - smooth(.10, .24, third), 1 - smooth(.10, .26, edges))
    zig = (a / TURN * RIBS) % 1
    span = (away - np.array(RINGS)[ring]) / np.diff(RINGS)[ring]
    cross = np.minimum(np.abs(zig - span), np.abs(1 - zig - span)) * 2.4
    back = back * (1 - .42 * np.exp(-between / .5) - .16 * np.exp(-third / .45))[..., None]
    back += (rgb("dad9d3") - back) * (.75 * beams)[..., None]
    back += (rgb("c4c4c0") - back) * (.55 * (1 - smooth(.10, .26, cross)) * (away > 7))[..., None]
    back *= (.30 + .90 * grown(free_back))[..., None]
    picture[n:, :n], picture[n:, n:] = front, back
    glow[n:, n:] = .16 * smooth(30, 8, away)  # The lamps at its foot shine up


def strip(name):
    low, high = STRIPS[name]
    rows = int(round(high * PIXELS[name]))
    y, x = np.mgrid[0:rows, 0:SIZE]
    return slice(low, low + rows), (x + .5) / PIXELS[name], (y + .5) / PIXELS[name], rows


def wall_pictures():
    # Girders: plates of steel with stiffeners and bolts, and rust where the water stands
    part, x, y, rows = strip("girder")
    patches = cloud(rows, SIZE, 2, 60, 21, 5)
    c = rgb("d6d3cb") * (.90 + .16 * patches)[..., None]
    c *= (1 - .30 * np.exp(-(np.abs((x + 1) % 2 - 1) / .07) ** 2) - .42 * np.exp(-(y / .16) ** 2) - .32 * np.exp(-((y - 3.2) / .14) ** 2))[..., None]
    c *= (1 - .28 * np.exp(-(np.abs((x + 4) % 8 - 4) / .10) ** 2))[..., None]
    c += (rgb("8a5f43") - c) * (.55 * smooth(.62, .85, patches) * smooth(1.6, .2, y))[..., None]
    picture[part], glow[part] = c, .20 * smooth(3.4, 0, y) + .12
    # Rooms on the frame: ribbed white sheet, doors, grilles and a few windows with light
    part, x, y, rows = strip("room")
    patches = cloud(rows, SIZE, 2, 50, 22, 5)
    c = rgb("e3e0d7") * (.92 + .13 * patches)[..., None] * (1 - .13 * (np.sin(x * TURN / .5) > .55))[..., None]
    light = np.zeros_like(x)
    for k in range(10):
        left = 1.2 + k * 8.0
        door = (np.abs(x - left - .7) < .5) & (y < 2.2)
        c[door] = rgb("5f6b70")
        c[(np.abs(x - left - .7) < .6) & (y < 2.32) & ~door] *= .55
        vent = (np.abs(x - left - 3.) < .8) & (np.abs(y - 3.4) < .8)
        c[vent] = (rgb("6d7072") * (.55 + .5 * ((y * 6.5) % 1))[..., None])[vent]
        pane = (np.abs(x - left - 5.4) < .75) & (np.abs(y - 1.9) < .55)
        c[(np.abs(x - left - 5.4) < .9) & (np.abs(y - 1.9) < .70)] *= .6
        if k % 3 != 1:
            c[pane] = rgb("ffd58a")
            light[pane] = 1.
        else:
            c[pane] = rgb("39434d")
        light = np.maximum(light, .5 * np.exp(-np.hypot((x - left - .7) / 1.1, (y - 2.0) / 1.3) ** 2))
    c *= (1 - .35 * np.exp(-(y / .3) ** 2) - .25 * np.exp(-((y - 5.4) / .3) ** 2))[..., None]
    picture[part], glow[part] = c, light
    # The round wall: concrete, with the seams of its planks, and lamps on the ground that shine up
    part, x, y, rows = strip("wall")
    around = TURN * WALL
    patches, stains = cloud(rows, SIZE, 3, 34, 23, 5), cloud(rows, SIZE, 1, 160, 24, 3)
    c = rgb("c2b8a5") * (.84 + .26 * patches)[..., None]
    segment = around / 24
    c *= (1 - .34 * np.exp(-(np.abs((x + segment / 2) % segment - segment / 2) / .06) ** 2))[..., None]
    for h in (2.9, 5.6, 8.1):
        c *= (1 - .22 * np.exp(-((y - h) / .06) ** 2))[..., None]
    c += (rgb("6f6455") - c) * (.50 * smooth(.52, .80, stains) * smooth(1., 8.5, y))[..., None]
    c *= (1 - .48 * smooth(8.0, 9.0, y) - .35 * np.exp(-(y / .5) ** 2))[..., None]
    light = np.zeros_like(x)
    floor = -WALL_LOW  # Where the ground is on this wall
    at = lambda middle: (x - middle * segment + around / 2) % around - around / 2
    for k in range(24):
        if k % 4 == 1:  # A steel door with a lamp above it
            d = at(k + .5)
            c[(np.abs(d) < 1.35) & (y < floor + 3.05)] *= .62
            c[(np.abs(d) < 1.15) & (y < floor + 2.85)] = rgb("56707a")
            c[(np.abs(d) < .04) & (y < floor + 2.85)] *= .6
            light = np.maximum(light, .85 * np.exp(-np.hypot(d / 1.7, (y - floor - 3.2) / 1.5) ** 2))
        elif k % 4 == 3:  # Two windows of the room with the machines
            for m in (-.75, .75):
                d = at(k + .5) - m
                c[(np.abs(d) < .62) & (np.abs(y - floor - 3.6) < .72)] *= .55
                pane = (np.abs(d) < .50) & (np.abs(y - floor - 3.6) < .60)
                c[pane] = rgb("ffd58a")
                light[pane] = 1.
        elif k % 4 == 2:  # A grille
            d = at(k + .5)
            hole = (np.abs(d) < .95) & (np.abs(y - floor - 1.8) < .75)
            c[hole] = (rgb("6b6a68") * (.5 + .55 * ((y * 5.5) % 1))[..., None])[hole]
        if k % 3 == 0:
            d, up = at(k), np.maximum(y - floor + .4, 0)
            light = np.maximum(light, .95 * np.exp(-(d / (.75 + .40 * up)) ** 2) * np.exp(-up / 3.6))
    picture[part], glow[part] = c, light


def ramp_picture():
    v = np.linspace(.20, 1.06, RAMP)[:, None, None]
    wide = SIZE // len(COLOURS)
    for i, (name, code) in enumerate(COLOURS.items()):
        part = slice(i * wide, (i + 1) * wide)
        picture[:RAMP, part] = rgb(code) * v
        # From left to right more of the light of the lamps on the ground
        glow[:RAMP, part] = 1. if name in ("lamp", "red") else np.clip((np.arange(wide) / wide - .1) / .8, 0, 1)


# --- The shapes ------------------------------------------------------------------------------------------------------------
class Shape:
    def __init__(self, name):
        self.name, self.parts = name, []

    def add(self, points, faces, colour, out, soft=False, lit=0., places=None, blink=0.):
        """out(p) = the way that the outside looks at p. places = where in the picture every corner of every face is, or a colour does it."""
        points = np.array([tuple(p) for p in points], float)
        three = [(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)]
        spots = None if places is None else [(q[0], q[i], q[i + 1]) for q in places for i in range(1, len(q) - 1)]
        kept, where = [], []
        for k, t in enumerate(three):
            a, b, c = points[list(t)]
            normal = np.cross(b - a, c - a)
            if np.linalg.norm(normal) < 1e-7:
                continue
            turned = np.dot(normal, np.array(out(Vector((a + b + c) / 3)))) < 0
            kept.append(t[::-1] if turned else t)
            if spots:
                where.append(spots[k][::-1] if turned else spots[k])
        self.parts.append((points, np.array(kept), colour, soft, lit, np.array(where) if spots else None, blink))

    def tube(self, points, wide, colour, n=4, lit=0., soft=None):
        points, rings, last = [Vector(p) for p in points], [], None
        for i, p in enumerate(points):
            along = (points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]).normalized()
            side = (last - along * last.dot(along)) if last else along.orthogonal()
            last = side.normalized()
            w, up = wide if np.isscalar(wide) else wide[i], along.cross(last)
            rings += [p + (last * math.cos((k + .5) / n * TURN) + up * math.sin((k + .5) / n * TURN)) * w for k in range(n)]
        for i in range(len(points) - 1):
            a, b = points[i], points[i + 1]
            along = (b - a).normalized()
            self.add(rings[i * n:(i + 2) * n], [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], colour, lambda p, a=a, along=along: (p - a) - along * (p - a).dot(along), n > 5 if soft is None else soft, lit)

    def lathe(self, rows, colour, n=32, out=1, lit=0., soft=True, at=(0, 0), blink=0.):
        points = [(at[0] + w * math.cos(k / n * TURN), at[1] + w * math.sin(k / n * TURN), z) for w, z in rows for k in range(n)]
        for i in range(len(rows) - 1):
            way = Vector((rows[i + 1][1] - rows[i][1], 0, rows[i][0] - rows[i + 1][0])) * out  # Upwards along a wall: the outside is outside
            def side(p, way=way):
                flat = Vector((p.x - at[0], p.y - at[1], 0))
                return flat.normalized() * way.x + Vector((0, 0, way.z))
            self.add(points[i * n:(i + 2) * n], [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)], colour, side, soft, lit, None, blink)

    def block(self, x0, x1, y0, y1, z0, z1, colour, lit=0., frame=None, sheet=None, start=0.):
        """sheet = the strip of the picture for its four sides."""
        p = [Vector((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        middle = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
        if frame:
            p, middle = [frame @ v for v in p], frame @ middle
        out = lambda q: q - middle
        self.add(p, [(3, 2, 1, 0), (4, 5, 6, 7)], colour, lambda q: (q - middle).project(p[4] - p[0]), False, lit)
        sides = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if not sheet:
            self.add(p, sides, colour, out, False, lit)
            return
        low, high = STRIPS[sheet]
        places = []
        for k, (a, b, _, _) in enumerate(sides):
            long, begin = (p[b] - p[a]).length * PIXELS[sheet], (start + k * 11.3) * PIXELS[sheet] % (SIZE * .6)
            top = min(high, z1 - z0) * PIXELS[sheet]
            places.append([((u + .5) / SIZE, (low + v) / SIZE) for u, v in ((begin, .8), (begin + long, .8), (begin + long, top - .8), (begin, top - .8))])
        self.add(p, sides, colour, out, False, lit, places)

    def rail(self, points, colour="steel", high=1.1, step=2.6, lit=0.):
        """A handrail along a line."""
        points = [Vector(p) for p in points]
        self.tube([p + Vector((0, 0, high)) for p in points], .075, colour, 4, lit)
        self.tube([p + Vector((0, 0, high * .52)) for p in points], .05, colour, 3, lit)
        for a, b in zip(points, points[1:]):
            count = max(1, round((b - a).length / step))
            for k in range(count + 1):
                q = a.lerp(b, k / count)
                self.tube([q, q + Vector((0, 0, high))], .06, colour, 3, lit)

    def finish(self, air):
        """air(points, normals) = how much of the air around them is free."""
        points, normals, places, blinks, faces, start = [], [], [], [], [], 0
        names = list(COLOURS)
        for p, t, colour, soft, lit, where, blink in self.parts:
            corners = p[t]
            flat = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
            if soft:
                normal = np.zeros_like(p)
                for k in range(3):
                    np.add.at(normal, t[:, k], flat)
                normal /= np.maximum(1e-9, np.linalg.norm(normal, axis=1, keepdims=True))
                q, index = p, t
                place = None
            else:
                q, index = corners.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3)
                normal = np.repeat(flat / np.linalg.norm(flat, axis=1, keepdims=True), 3, 0)
            if where is not None:
                place = where.reshape(-1, 2)
                assert not soft
            elif callable(colour):
                place = colour(q)
            else:
                free = air(q, normal)
                u = names.index(colour) + .1 + .8 * np.clip(lit(q) if callable(lit) else np.full(len(q), lit), 0, 1)
                place = np.c_[u / len(names), (3 + free * (RAMP - 6)) / SIZE]
            # Corners that are the same are only there once
            _, first, back = np.unique(np.round(np.c_[q, normal, place], 4), axis=0, return_index=True, return_inverse=True)
            points.append(q[first]); normals.append(normal[first]); places.append(place[first]); blinks.append(np.full(len(first), blink))
            faces.append(back.reshape(-1)[index] + start)
            start += len(first)
        return [np.concatenate(a) for a in (points, normals, places, blinks, faces)]

    def tree(self, matrix=Matrix()):
        points, faces, start = [], [], 0
        for p, t, *_ in self.parts:
            points += [matrix @ Vector(v) for v in p]
            faces += (t + start).tolist()
            start += len(p)
        return points, faces


def rays(count):
    i = np.arange(count) + .5
    z, a = np.sqrt(1 - i / count), i * 2.39996
    w = np.sqrt(1 - z * z)
    return np.stack([w * np.cos(a), w * np.sin(a), z], -1)


def air_of(shapes, reach=16., count=40):
    """Light comes from all sides. How much of it gets to a corner of these shapes?"""
    points, faces = [], []
    for p, f in shapes:
        faces += [[i + len(points) for i in t] for t in f]
        points += p
    tree, ways, known = BVHTree.FromPolygons(points, faces), rays(count), {}

    def air(q, normals):
        out = np.empty(len(q))
        for k, (p, n) in enumerate(zip(q, normals)):
            key = tuple(np.round((*p, *n), 2))
            if key not in known:
                n = Vector(n)
                side = n.orthogonal().normalized()
                up, start, open_ = n.cross(side), Vector(p) + n * .12, 0.
                for a, b, c in ways:
                    hit = tree.ray_cast(start, side * a + up * b + n * c, reach)
                    open_ += 1. if hit[0] is None else .22 + .5 * hit[3] / reach  # White steel gives light back
                known[key] = open_ / count
            out[k] = known[key]
        return out
    return air


# The foot: a round building with the machines in it, and a floor on top where the frame turns around
floodlight = lambda q: .9 * np.exp(-np.maximum(q[:, 2] - 6, 0) / 9.)
foot = Shape("DishFoot")


n = 48
for k in range(n):
    a, b = k / n * TURN, (k + 1) / n * TURN
    p = [(WALL * math.cos(c), WALL * math.sin(c), z) for z in (WALL_LOW, WALL_HIGH - .5) for c in (a, b)]
    low, _ = STRIPS["wall"]
    top = low + (WALL_HIGH - .5 - WALL_LOW) * PIXELS["wall"]
    foot.add(p, [(0, 1, 3, 2)], "concrete", lambda q: Vector((q.x, q.y, 0)), False, 0, [[(k / n, (low + 1) / SIZE), ((k + 1) / n, (low + 1) / SIZE), ((k + 1) / n, top / SIZE), (k / n, top / SIZE)]])
foot.lathe([(WALL, WALL_HIGH - .5), (WALL + 1.1, WALL_HIGH - .5), (WALL + 1.1, WALL_HIGH), (11.9, WALL_HIGH)], "concrete", 48, soft=False, lit=.35)
foot.rail([(14 * math.cos(k / 32 * TURN), 14 * math.sin(k / 32 * TURN), WALL_HIGH) for k in range(33)], "pale", 1.1, 3., .35)
ground = 0.   # The yard
for s in (-1, 1):  # Stairs that go up along the wall, on two sides
    steps, start = 14, math.radians(-90 + s * 14)
    line = [((WALL + .95) * math.cos(start + s * k / steps * .82), (WALL + .95) * math.sin(start + s * k / steps * .82), ground + (WALL_HIGH - ground) * k / steps) for k in range(steps + 1)]
    for k in range(steps):
        a, b = Vector(line[k]), Vector(line[k + 1])
        out = Vector((a.x, a.y, 0)).normalized() * .85
        foot.add([a - out, a + out, b + out, b - out], [(0, 1, 2, 3)], "pale", lambda q: Vector((0, 0, 1)), False, .5)
        foot.add([a - out - Vector((0, 0, .3)), a + out - Vector((0, 0, .3)), b + out - Vector((0, 0, .3)), b - out - Vector((0, 0, .3))], [(0, 1, 2, 3)], "steel", lambda q: Vector((0, 0, -1)), False, .5)
    outer = [Vector(p) + Vector((p[0], p[1], 0)).normalized() * .85 for p in line]
    foot.tube([p - Vector((0, 0, .15)) for p in outer], .17, "steel", 4, .5)
    foot.rail(outer[::2], "pale", 1.1, 3., .4)
foot.block(-6., 6., -18.5, -12.4, 0, 3.3, "pale", .3, None, "room", 0.)  # The room with the pumps, in front
foot.block(-6.3, 6.3, -18.8, -12.4, 3.3, 3.65, "pale", .35)
for x, y, w, h in ((-3.8, -15.5, 1.3, 1.3), (-.6, -16.2, 1.0, 1.0), (2.9, -15.2, 1.6, 1.5)):  # Coolers on its roof
    foot.block(x - w, x + w, y - w * .8, y + w * .8, 3.65, 3.65 + h, "steel", .25)
    foot.lathe([(w * .62, 3.65 + h), (w * .62, 3.9 + h), (.01, 3.9 + h)], "dark", 12, at=(x, y), soft=False)
for k in range(8):  # The lamps on the ground
    a = k / 8 * TURN
    foot.lathe([(.01, ground + .1), (.42, ground + .25), (.42, ground + .6), (.01, ground + .85)], "lamp", 8, at=((WALL + 2.6) * math.cos(a), (WALL + 2.6) * math.sin(a)))

# The frame turns around on a ring of steel
frame = Shape("DishFrame")
frame.lathe([(11.9, WALL_HIGH), (11.9, WALL_HIGH + .75), (9.6, WALL_HIGH + .75)], "dark", 48, soft=False, lit=.3)
for k in range(24):  # Its wheels
    a = k / 24 * TURN
    frame.block(-.42, .42, -.30, .30, 6.3, 7.1, "steel", .5, Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((11.2, 0, 0)))
B = 10.6
for s in (-1, 1):  # A square of girders
    frame.block(-B - 1.1, B + 1.1, s * B - 1.1, s * B + 1.1, 6.95, 9.75, "white", .8, None, "girder", 5. + s)
    frame.block(s * B - 1.1, s * B + 1.1, -B + 1.1, B - 1.1, 6.95, 9.75, "white", .8, None, "girder", 9. + s)
    frame.block(s * 3.4 - .5, s * 3.4 + .5, -B + 1.1, B - 1.1, 7.6, 9.6, "pale", .5)
frame.block(-B, B, -B, B, 9.55, 9.75, "steel", .6)
frame.rail([(-B - .9, -B - .9, 9.75), (B + .9, -B - .9, 9.75), (B + .9, B + .9, 9.75), (-B - .9, B + .9, 9.75), (-B - .9, -B - .9, 9.75)], "pale", 1.1, 3., .7)
box = lambda a, b, w, colour="white": frame.tube([a, b], w * 1.414, colour, 4, floodlight, False)
for s in (-1, 1):  # Two towers carry the axle
    top = Vector((s * 11.6, 0, AXLE))
    leg = lambda y, z: Vector((s * 10.6, y, 9.4)).lerp(Vector((s * 11.5, y * .16, AXLE - 1.6)), (z - 9.4) / (AXLE - 11.))
    for y in (-B, B):
        box(leg(y, 9.4), leg(y, AXLE - 1.6), .92)
        for z in (15.6, 22., 28.4):  # Plates where the pipes meet
            q = leg(y, z)
            frame.block(q.x - 1.05, q.x + 1.05, q.y - 1.15, q.y + 1.15, z - .75, z + .75, "pale", .45)
    levels = [9.6, 15.6, 22., 28.4, 34.]
    for low, high in zip(levels, levels[1:]):
        frame.tube([leg(-B, high), leg(B, high)], .52, "white", 4, floodlight)
        frame.tube([leg(-B, low), leg(B, high)], .34, "pale", 4, floodlight)
        frame.tube([leg(B, low), leg(-B, high)], .34, "pale", 4, floodlight)
    frame.block(top.x - 2.3, top.x + 2.3, -3.3, 3.3, AXLE - 2.9, AXLE - 1.9, "pale", .1)  # The bed of the bearing
    frame.block(top.x - 1.7, top.x + 1.7, -2.2, 2.2, AXLE - 1.9, AXLE + 1.2, "white", .06)
    turned = Matrix.Translation(top) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    for rows, colour in (([(1.95, -2.1), (1.95, 2.1)], "white"), ([(1.95, 2.1), (.01, 2.1)], "steel"), ([(.01, -2.1), (1.95, -2.1)], "steel"), ([(1.1, 2.1), (1.1, 2.7), (.01, 2.7)], "dark"), ([(.01, -2.7), (1.1, -2.7), (1.1, -2.1)], "dark")):
        points = [turned @ Vector((w * math.cos(k / 20 * TURN), w * math.sin(k / 20 * TURN), z)) for w, z in rows for k in range(20)]
        for i in range(len(rows) - 1):
            way = Vector((rows[i + 1][1] - rows[i][1], 0, rows[i][0] - rows[i + 1][0]))
            def side(p, way=way, back=turned.inverted(), ahead=turned.to_3x3()):
                q = back @ p
                return ahead @ (Vector((q.x, q.y, 0)).normalized() * way.x + Vector((0, 0, way.z)))
            frame.add(points[i * 20:(i + 2) * 20], [(k, (k + 1) % 20, (k + 1) % 20 + 20, k + 20) for k in range(20)], colour, side, len(rows) == 2 and rows[0][0] == rows[1][0], .06)
    x0, x1 = top.x - 3.2, top.x + 3.2  # A floor around the bearing, to grease it
    frame.block(x0, x1, -5.2, 5.2, AXLE - 3.15, AXLE - 2.95, "steel", .1)
    frame.rail([(x0, -5.2, AXLE - 2.95), (x1, -5.2, AXLE - 2.95), (x1, 5.2, AXLE - 2.95), (x0, 5.2, AXLE - 2.95)], "pale", 1.1, 2.6, .1)
    # Stairs along the outside of the tower
    out, z, flight = s * 13.1, 9.75, 0
    while z < AXLE - 3.4:
        high = min(z + 3.15, AXLE - 2.95)
        y0, y1 = (-3.6, 3.6) if flight % 2 == 0 else (3.6, -3.6)
        for edge in (-.55, .55):
            frame.tube([(out + edge, y0, z), (out + edge, y1, high)], .13, "pale", 4, floodlight)
            frame.tube([(out + edge, y0, z + 1.1), (out + edge, y1, high + 1.1)], .07, "pale", 3, floodlight)
        frame.add([(out - .55, y0, z), (out + .55, y0, z), (out + .55, y1, high), (out - .55, y1, high)], [(0, 1, 2, 3)], "steel", lambda q: Vector((0, 0, 1)), False, floodlight)
        frame.add([(out - .55, y0, z - .1), (out + .55, y0, z - .1), (out + .55, y1, high - .1), (out - .55, y1, high - .1)], [(0, 1, 2, 3)], "steel", lambda q: Vector((0, 0, -1)), False, floodlight)
        far = y1 + math.copysign(1.0, y1)
        frame.block(out - .75, out + .75, min(y1, far), max(y1, far), high - .12, high + .02, "steel", floodlight)
        frame.rail([(out + s * .75, y1, high), (out + s * .75, far, high)], "pale", 1.1, 2., .4)
        frame.tube([(s * 11., (y1 + far) / 2, high - .1), (out, (y1 + far) / 2, high - .1)], .12, "steel", 4, floodlight)
        z, flight = high, flight + 1
for y, z in ((-7.6, 15.6), (7.6, 15.6), (-5.6, 22.)):  # Beams from tower to tower
    frame.tube([(-10.9, y, z), (10.9, y, z)], .62, "white", 4, floodlight)
frame.block(-2.6, 2.6, -7.4, -4.2, 16.0, 19.4, "white", .5, None, "room", 24.)  # The motor that tips the bowl
frame.block(-3.4, 3.4, -8.2, -3.6, 15.8, 16.0, "steel", .5)
frame.block(-7.6, 7.6, -9.6, -4.4, 9.75, 14.9, "white", .5, None, "room", 8.)  # Rooms that turn along
frame.block(-7.9, 7.9, -9.9, -4.1, 14.9, 15.2, "pale", .35)
frame.block(-6.4, -1., 3.4, 8.8, 9.75, 13.2, "white", .5, None, "room", 40.)
frame.block(1.8, 6.8, 4.2, 8.6, 9.75, 12.6, "steel", .5)
for x in (-5.4, -3.6, 3.8):  # Coolers on the roof
    frame.block(x - .75, x + .75, -8.6, -6.9, 15.2, 16.4, "steel", .3)
for x, y in ((-9.4, -9.4), (9.4, -9.4), (-9.4, 9.4), (9.4, 9.4)):
    frame.lathe([(.01, 9.8), (.38, 9.95), (.38, 10.3), (.01, 10.5)], "lamp", 8, at=(x, y))

# The bowl
bowl = Shape("DishBowl")
half = SIZE // 2
planar = lambda left: (lambda q: np.c_[((q[:, 0] / (2 * R * 1.02) + .5) * half + left) / SIZE, ((q[:, 1] / (2 * R * 1.02) + .5) * half + half) / SIZE])
rows = [.01, 2.4, 4.6, 7, 9.4, 11.8, 14.2, 16.6, 19, 21.4, 23.8, 26.2, 28.6, 31, 33.2, R]
turns = 96
sheet = [(w * math.cos(k / turns * TURN), w * math.sin(k / turns * TURN), deep(w)) for w in rows for k in range(turns)]
quads = [(i * turns + k, i * turns + (k + 1) % turns, (i + 1) * turns + (k + 1) % turns, (i + 1) * turns + k) for i in range(len(rows) - 1) for k in range(turns)]
bowl.add(sheet, quads, planar(0), lambda p: Vector((0, 0, 1)), True)
bowl.add([(x, y, z - .32) for x, y, z in sheet], quads, planar(half), lambda p: Vector((0, 0, -1)), True)
bowl.lathe([(R, deep(R) - .32), (R + .22, deep(R) - .30), (R + .22, deep(R) + .12), (R, deep(R) + .12), (R, deep(R))], "white", turns, soft=False)
direction = lambda a: Vector((math.cos(a), math.sin(a), 0))
JOINTS = [7.2, 11.8, 16.6, 21.4, 26.2, 31., 34.6]
for k in range(RIBS):  # Every rib is a truss
    d = direction((k + .5) / RIBS * TURN)
    above, below = [d * w + Vector((0, 0, deep(w) - .5)) for w in JOINTS], [d * w + Vector((0, 0, behind(w))) for w in JOINTS]
    bowl.tube(below, [.24, .24, .22, .20, .18, .16, .14], "pale", 4)
    for i in range(len(JOINTS) - 1):
        bowl.tube([below[i], above[i]], .13, "steel", 3)
        bowl.tube([above[i], below[i + 1]] if i % 2 else [below[i], above[i + 1]], .13, "steel", 3)
for i, w in enumerate(JOINTS):  # And rings keep the ribs apart
    if i in (0, 2, 4, 5, 6):
        bowl.tube([direction((k + .5) / RIBS * TURN) * w + Vector((0, 0, behind(w))) for k in range(RIBS + 1)], .17, "pale", 4)
for k in range(0, RIBS, 2):  # Crosses between them
    for i in (2, 4):
        a, b = direction((k + .5) / RIBS * TURN), direction((k + 1.5) / RIBS * TURN)
        p = lambda d, w: d * w + Vector((0, 0, behind(w)))
        bowl.tube([p(a, JOINTS[i]), p(b, JOINTS[i + 1])], .12, "steel", 3)
        bowl.tube([p(b, JOINTS[i]), p(a, JOINTS[i + 1])], .12, "steel", 3)
hub = behind(7.2)
bowl.lathe([(.01, hub - 1.2), (7.4, hub - 1.2), (7.6, hub - .2), (7.6, hub + 1.0), (5.2, deep(5) - .5)], "pale", 32, soft=False)
for s in (-1, 1):  # Arms to the axle
    bowl.block(s * 9.3 - 1.0, s * 9.3 + 1.0, -2.6, 2.6, -2.4, 2.4, "white")
    for y in (-5.6, 5.6):
        bowl.tube([(s * 9.0, y * .3, 0), (s * 6.2, y, hub + .3), (s * 13.5, y * 1.5, behind(16.6))], .62, "white", 4)
        bowl.tube([(s * 9.0, y * .3, 0), (s * 13.5, y * 1.5, behind(16.6))], .44, "pale", 4)
    bowl.tube([(s * 9., 0, 1), (s * 21.4, 0, behind(21.4))], .5, "white", 4)
bowl.tube([(-9.3, 0, 0), (9.3, 0, 0)], 1.25, "steel", 10)
# The large wheel with teeth that tips it, with weights that hold the bowl in balance
G = 16.
arc = [math.radians(-90 + t) for t in np.linspace(-78, 78, 27)]
for x in (-.62, .62):
    points = [(x + e, r_ * math.cos(t), r_ * math.sin(t)) for t in arc for e, r_ in ((-.22, G), (.22, G), (.22, G - 1.5), (-.22, G - 1.5))]
    for m, way in enumerate((lambda q: Vector((0, q.y, q.z)), lambda q: Vector((1, 0, 0)), lambda q: Vector((0, -q.y, -q.z)), lambda q: Vector((-1, 0, 0)))):
        bowl.add(points, [(4 * i + m, 4 * i + (m + 1) % 4, 4 * i + 4 + (m + 1) % 4, 4 * i + 4 + m) for i in range(len(arc) - 1)], "rust" if m == 0 else "pale", way)
bowl.add([(x, (G - .1) * math.cos(t), (G - .1) * math.sin(t)) for t in arc for x in (-.4, .4)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(arc) - 1)], "dark", lambda q: Vector((0, q.y, q.z)))
for t in (-78, -52, -26, 0, 26, 52, 78):
    c = math.radians(-90 + t)
    rim = Vector((0, (G - 1.4) * math.cos(c), (G - 1.4) * math.sin(c)))
    for s in (-1, 1):
        bowl.tube([(s * 8.4, 0, -.8), rim + Vector((s * .6, 0, 0))], .34, "white", 4)
for s in (-1, 1):
    end = Vector((0, s * (G - .7) * math.cos(math.radians(12)), -(G - .7) * math.sin(math.radians(12))))
    bowl.tube([end, (0, s * 14.2, behind(14.2))], .5, "white", 4)
for x in (-3.9, 3.9):  # The weights
    bowl.block(x - 1.9, x + 1.9, -5.4, 5.4, -10.4, -7.2, "pale", 0., None, "girder", 3. + x)
    for y in (-4.4, 4.4):
        bowl.tube([(x, y, -7.2), (x * 2., y * .4, -1.5)], .4, "white", 4)
# Three cones in the middle catch the radio waves
bowl.lathe([(4.9, deep(4.6) - .2), (4.6, 7.6), (4.3, 7.7), (.01, 7.7)], "pale", 28, soft=False)
for a, w, h in ((1.57, 1.75, 15.6), (3.67, 1.5, 14.4), (5.76, 1.5, 14.9)):
    x, y = 2.35 * math.cos(a), 2.35 * math.sin(a)
    bowl.lathe([(w * 1.18, 7.7), (w, h - 1.6), (w * .72, h - .5), (w * .72, h)], "white", 20, at=(x, y))
    bowl.lathe([(w * .72, h), (.01, h - .2)], "dark", 20, at=(x, y), soft=False)
    bowl.lathe([(w * 1.10, 9.7), (w * 1.24, 9.75), (w * 1.24, 9.95), (w * 1.06, 10.)], "steel", 20, at=(x, y), soft=False)
# Four legs hold a mirror of eight metres in the focus
FOCUS = 27.5
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    d, side = direction(a), direction(a + math.pi / 2)
    foot_, top_ = d * 17 + Vector((0, 0, deep(17))), d * 3.5 + Vector((0, 0, FOCUS + .4))
    inward = (Vector((0, 0, 1)) - d * .5).normalized() * 1.5
    lines = []
    for s in (-1, 1):
        a_, b_ = foot_ + side * (.85 * s), top_ + side * (.45 * s)
        bowl.tube([a_, b_], .24, "white", 5)
        lines.append((a_, b_))
    c_, e_ = foot_ + inward * 1.1 - d * .4, top_ + inward * .25
    bowl.tube([foot_, c_, e_], .17, "white", 4)
    for i in range(9):
        t0, t1 = i / 9, (i + 1) / 9
        spine = lambda t: c_.lerp(e_, t)
        left, right = lines[0][0].lerp(lines[0][1], t0), lines[1][0].lerp(lines[1][1], t0)
        bowl.tube([left, lines[1][0].lerp(lines[1][1], t1)], .10, "pale", 3)
        bowl.tube([left if i % 2 else right, spine(t1)], .10, "pale", 3)
bowl.lathe([(.01, FOCUS - 1.25), (1.4, FOCUS - 1.0), (2.8, FOCUS - .35), (3.95, FOCUS + .55)], "white", 28, out=1)
bowl.lathe([(3.95, FOCUS + .55), (4.0, FOCUS + .9), (3.4, FOCUS + 1.0)], "pale", 28, soft=False)
bowl.lathe([(3.4, FOCUS + 1.0), (2.5, FOCUS + 1.2), (2.3, FOCUS + 3.1), (.01, FOCUS + 3.2)], "white", 12, soft=False)
bowl.rail([(3.1 * math.cos(k / 8 * TURN), 3.1 * math.sin(k / 8 * TURN), FOCUS + 1.0) for k in range(9)], "steel", 1.1, 3.)
bowl.lathe([(.01, FOCUS + 3.2), (.42, FOCUS + 3.4), (.42, FOCUS + 4.0), (.01, FOCUS + 4.3)], "red", 8, blink=1.)
for k in (0, 2):  # Two more red lamps for aeroplanes, at its edge
    d = direction(math.pi / 4 * (1 + 4 * k / 2))
    bowl.lathe([(.01, deep(R) + .1), (.36, deep(R) + .3), (.36, deep(R) + .8), (.01, deep(R) + 1.1)], "red", 8, at=(d.x * R, d.y * R), blink=1.)

# --- Shade, and writing it down ---------------------------------------------------------------------------------------------
tipped = Matrix.Translation((0, 0, AXLE)) @ Matrix.Rotation(-math.radians(48), 4, "X")
yard = ([Vector(p) for p in ((-60, -60, ground), (60, -60, ground), (60, 60, ground), (-60, 60, ground))], [[0, 1, 2], [0, 2, 3]])
airs = [air_of([foot.tree(), frame.tree(), yard]), air_of([foot.tree(), frame.tree(), bowl.tree(tipped)]), air_of([bowl.tree()])]
wide = np.linspace(-R * 1.02, R * 1.02, 81)
gx, gy = np.meshgrid(wide, wide)
away = np.minimum(np.hypot(gx, gy), R - .2)
turn = np.arctan2(gy, gx)
flat = np.stack([away * np.cos(turn), away * np.sin(turn), deep(away)], -1).reshape(-1, 3)
slope = 2 * .150 * 1.75 / R * away
normal = np.stack([-slope * np.cos(turn), -slope * np.sin(turn), np.ones_like(turn)], -1).reshape(-1, 3)
normal /= np.linalg.norm(normal, axis=1, keepdims=True)
front = airs[2](flat, normal).reshape(81, 81)
back = airs[2](flat - [0, 0, .32], -normal).reshape(81, 81)
bowl_pictures(front, back)
wall_pictures()
ramp_picture()
image = bpy.data.images.new("Dish", SIZE, SIZE, alpha=True)
image.alpha_mode = "CHANNEL_PACKED"
image.pixels.foreach_set(np.concatenate([np.clip(picture / 255, 0, 1), np.clip(glow, 0, 1)[..., None]], -1).astype(np.float32).ravel())
image.filepath_raw, image.file_format = os.path.join(OUT, "EarthDish_Color.png"), "PNG"
image.save()
solid = {}
with open(os.path.join(OUT, "EarthDish.mesh"), "wb") as f:
    f.write(struct.pack("<i", 3))
    for shape, air in zip((foot, frame, bowl), airs):
        points, normals, places, blinks, faces = shape.finish(air)
        print(f"{shape.name}: {len(faces):,} triangles, {len(points):,} points", flush=True)
        f.write(struct.pack("<i", len(shape.name)) + shape.name.encode() + struct.pack("<ii", len(points), len(faces) * 3))
        f.write(np.c_[points[:, [0, 2, 1]], normals[:, [0, 2, 1]], places, blinks].astype("<f4").tobytes())  # Unity: y is up
        f.write(faces[:, [0, 2, 1]].astype("<i4").tobytes())
        solid[shape.name + "_points"], solid[shape.name + "_faces"], solid[shape.name + "_places"] = points, faces, places
np.savez_compressed(os.path.join(OUT, "dish.npz"), **solid)
