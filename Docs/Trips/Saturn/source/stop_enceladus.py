"""Enceladus, the small white moon of Saturn with fountains. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Enceladus 8192 96 OUT
This is close to the south pole. What the fountains throw up falls back as powder snow, day and night, so everything is round and white: it is the
whitest world that we know. One of the four long cracks runs past the deck and away to the horizon, below Saturn. In the game the fountains come out of it.
The sky is black here: paint_saturn.cpp makes the real one, with Saturn, and ready_saturn.py puts them together."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import build_stops as b
import far_tools as far
from build_stops import land, paint, rgb, smooth, fbm

SUN = (45, 14, .5, 5.6, (1, .985, .955))
SATURN = (-9, 15.5)
MOON_RADIUS = 252.1e3
# The crack: points on the ground, and half as wide as it is there
CRACK = ((190, -62, 3.0), (92, -27, 1.5), (47, -7, .9), (27, 2.2, .66), (17, 6.0, .60), (10, 8.4, .60), (5.2, 9.9, .64), (1.4, 11.8, .74), (-1.4, 15.6, .92), (-4.4, 22, 1.2), (-8.6, 33, 1.7), (-16, 52, 2.4), (-25, 86, 3.4), (-48, 150, 5.5),
         (-80, 270, 8), (-168, 480, 12), (-300, 900, 20), (-520, 1700, 30))
# Long hills on both sides of the other cracks: yaw and distance of the nearest point, the way that they go, height, half as far apart, as thick
RIDGES = ((-30, 1150, 58, 46, 140, 95, 1), (30, 900, 71, 26, 90, 70, 2), (72, 640, 30, 22, 70, 52, 3), (-78, 760, 12, 30, 90, 66, 4), (150, 700, 80, 24, 80, 60, 5), (-140, 900, -40, 36, 110, 80, 6))
# Blocks of ice under the snow: yaw, distance, (wide, deep, high), turn, seed, triangles
BLOCKS = ((-50, 5.4, (1.5, 1.2, 1.0), .5, 41, 1600), (-66, 7.6, (3.0, 2.4, 2.1), 1.4, 42, 2600), (-88, 5.2, (1.3, 1.0, .7), 2.4, 43, 1000), (-112, 7.4, (3.4, 2.6, 2.4), .2, 44, 2400), (-150, 6.4, (2.0, 1.6, 1.2), 1.7, 45, 1200),
          (61, 5.6, (1.2, 1.0, .75), 2.7, 46, 1200), (80, 8.2, (2.8, 2.3, 1.7), .9, 47, 1900), (118, 6.2, (2.2, 1.7, 1.5), 2.0, 48, 1500), (152, 8.4, (3.2, 2.6, 2.0), 1.1, 49, 1600), (178, 5.8, (1.4, 1.1, .8), .4, 50, 800),
          (-38, 13.5, (2.2, 1.7, 1.3), .8, 51, 900), (35, 15, (2.4, 1.9, 1.2), 1.9, 52, 800), (-58, 21, (4.4, 3.4, 3.2), .3, 53, 900), (52, 24, (3.8, 3.0, 2.3), 2.2, 54, 700))
JETS = (4, 5.45, 6.4, 7.6, 8.7, 9.8, 11.2, 12.6, 13.8, 15, 16)   # Where along the crack, as the number of the point

land.PITS = []
land.LEVEL = 0.
land.EXPOSURE = 1.46


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def only(where, make, *values):
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def to_line(x, y, points):
    """How far a place is from the edge of a crack, in metres. Below 0 is in it. Also how wide the crack is there, and how far that is from the deck."""
    best, wide, away = np.full(np.shape(x), 1e4), np.ones(np.shape(x)), np.zeros(np.shape(x))
    for (ax, ay, aw), (cx, cy, cw) in zip(points, points[1:]):
        t = np.clip(((x - ax) * (cx - ax) + (y - ay) * (cy - ay)) / ((cx - ax) ** 2 + (cy - ay) ** 2), 0, 1)
        w = aw + (cw - aw) * t
        qx, qy = ax + t * (cx - ax), ay + t * (cy - ay)
        d = np.hypot(x - qx, y - qy) - w
        nearer = d < best
        best, wide, away = np.where(nearer, d, best), np.where(nearer, w, wide), np.where(nearer, np.hypot(qx, qy), away)
    return best, wide, away


def ridge(x, y, yaw, away, way, high, apart, thick, seed):
    """Two long round hills with a valley between them."""
    cx, cy = at_flat(yaw, away)
    sx, sy = math.sin(math.radians(way)), math.cos(math.radians(way))
    across = (x - cx) * sy - (y - cy) * sx
    part = np.abs(across) < apart * 7

    def make(x, y):
        along, across = (x - cx) * sx + (y - cy) * sy, (x - cx) * sy - (y - cy) * sx
        across = across + apart * (1.2 * np.sin(along / (apart * 9.)) + .5 * np.sin(along / (apart * 3.7) + seed)) + apart * .55 * fbm(x, y, apart * 3, 4, .5, seed=seed * 7)
        soft = 1 + .34 * fbm(x, y, apart * 2.6, 4, .48, seed=seed * 7 + 1)
        return high * (np.exp(-(np.abs(np.abs(across) - apart) / thick) ** 2) * soft + .16 * np.exp(-(across / (apart * 2.6)) ** 2))
    return only(part, make, x, y)


def pillows(x, y, size, seed):
    """Snow over a field of lumps: round tops, with soft folds between them."""
    wx, wy = x + size * .30 * fbm(x, y, size * 1.6, 3, seed=seed), y + size * .30 * fbm(x, y, size * 1.6, 3, seed=seed + 1)
    edge, own = land.cells(wx, wy, size, seed)
    up = np.clip(edge / .46, 0, 1)
    return np.sqrt(np.clip(1 - (1 - up) ** 2, 0, 1)) * (.25 + 1.0 * own[..., 0]) * smooth(0, .10, edge)


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    near = away < 230
    calm = smooth(1.5, 5.5, away)
    z = .10 * fbm(x, y, 2.6, 4, .45, seed=7) * calm + .42 * fbm(x, y, 11, 4, .45, seed=12) * smooth(2.5, 10, away) + 2.0 * fbm(x, y, 75, 5, .46, seed=13) * smooth(14, 90, away) + 12 * fbm(x, y, 900, 5, .46, seed=14) * smooth(180, 1300, away)
    many = np.clip(.25 + 1.6 * only(near, lambda x, y: fbm(x, y, 17, 3, .5, seed=21), x, y), 0, 1) * smooth(230, 90, away)
    z = z + many * (.34 * only(near, lambda x, y: pillows(x, y, 2.3, 31), x, y) * smooth(3.0, 7.5, away) + .85 * only(near, lambda x, y: pillows(x, y, 7.5, 34), x, y) * smooth(9, 22, away))
    for spec in RIDGES:
        z = z + ridge(x, y, *spec)
    # Snow against the blocks
    for yaw, far_, size, turn, *_ in BLOCKS:
        cx, cy = at_flat(yaw, far_)
        z = z + .30 * size[2] * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (.62 * max(size[:2])) ** 2)
    # The crack: round banks, and then straight down
    part = away < 2100
    px, py = x + .5 * only(near, lambda x, y: fbm(x, y, 3.2, 4, .5, seed=61), x, y) + 6 * fbm(x, y, 90, 4, .5, seed=63) * smooth(30, 150, away), y + .5 * only(near, lambda x, y: fbm(x, y, 3.2, 4, .5, seed=64), x, y) + 6 * fbm(x, y, 90, 4, .5, seed=65) * smooth(30, 150, away)
    edge, wide, line = to_line(px, py, CRACK)
    out = np.clip(edge, 0, None)
    bank = (.34 + .62 * wide) * np.exp(-(out / (1.1 + 1.9 * wide)) ** 1.7) * smooth(3.5, 8, away) * (.08 + .92 * smooth(-.3 * wide, 1.2 * wide, np.hypot(px, py) - line))   # Low on this side, so that you can look into it
    fold = .5 + .5 * np.tanh((edge + .16 * wide) / (.13 * wide + .02))   # 0 in the crack, 1 on the snow, and a round edge between them
    deep = np.minimum(14. + 3 * wide, 1.0 + 9. * np.clip(-edge, 0, 4)) * (1 + .12 * only(near & (edge < .4), lambda x, y: fbm(x, y, .8, 5, .55, seed=71), x, y))
    z = np.where(part, (z + bank) * 1. - (1 - fold) * deep, z)
    fresh = np.clip(.5 + 1.2 * only(near, lambda x, y: fbm(x, y, 3.1, 4, .5, seed=28), x, y) + .8 * fbm(x, y, 60, 4, .5, seed=29), 0, 1)
    number = lambda v: np.asarray(v, np.float32)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * MOON_RADIUS), {"fresh": number(fresh), "edge": number(np.clip(edge, -9, 9)), "inside": number(1 - fold)}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW


def sky():
    b.sky_picture(lambda d, up, yaw: np.zeros((*np.shape(up), 3), np.float32), 1., SUN)
    # A thick crescent of Saturn, and snow that lights up other snow
    for name, way, power, tint in (("Saturn", SATURN, .34, (1, .90, .74)), ("Back", (SUN[0] + 180, 58), .62, (.60, .78, 1))):
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.use_shadow, light.angle = power, tint, name == "Saturn", math.radians(25)
        made = bpy.data.objects.new(name, light)
        made.rotation_euler = Vector(-land.direction(*way)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)


# --- What it is made of --------------------------------------------------------------------------------------------------
def soil(n):
    p = n.place()
    fresh, inside = n.number("fresh"), n.number("inside")
    grit, dirt, wide = n.noise(p, 95, 7, .7), n.noise(p, 7.5, 7, .56), n.noise(p, .17, 7, .56)
    c = n.mix(n.step(wide, .32, .68), rgb("e3ebf1"), rgb("f3f6f7"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", fresh, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .6)), .50, .16), .30), c, rgb("cfe0ea"))
    # In the crack: old ice with layers, a pale green-blue, and then dark
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    ragged = n.math("ADD", split.outputs[2], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 1.0, 6, .6), .5), 2.2))
    layers = n.noise(p, 1.1, 6, .62, (.35, .35, 2.4))
    wall = n.mix(n.step(ragged, -1.2, -5.5), n.mix(n.step(layers, .36, .62), rgb("a9d3d8"), rgb("eef6f7")), n.mix(n.step(layers, .36, .62), rgb("2f7f8c"), rgb("7fc1c8")))
    wall = n.mix(n.step(ragged, -4.5, -11.5), wall, (.001, .008, .011))
    c = n.mix(n.math("MULTIPLY", inside, n.step(split.outputs[2], -.55, -1.5)), c, wall)
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .72), .35), c, rgb("fbfcfc"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.1)), .0065, n.bump(n.math("MULTIPLY", layers, inside), .28))
    shine = n.mix(n.math("MULTIPLY", inside, n.math("MULTIPLY", n.step(ragged, -1.0, -3.2), n.step(ragged, -9, -3.6))), (0, 0, 0), n.mix(n.step(layers, .36, .62), (.002, .022, .026), (.010, .075, .085)))
    land.finish(n, c, .7, up, shine, .8)


def ice(n):
    """A block of ice with a thick cap of snow."""
    p = n.local()
    grit, dirt = n.noise(p, 30, 7, .68), n.noise(p, 3.6, 7, .58)
    layers = n.noise(p, 1.4, 6, .62, (.55, .55, 2.8))
    c = n.mix(n.step(layers, .32, .68), rgb("a3c6d5"), rgb("d3e2e9"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .55, .74), .45), c, rgb("8bb7c8"))
    top = n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .7))
    c = n.mix(n.step(top, .08, .40), c, rgb("eff3f6"))
    land.finish(n, c, .55, n.bump(grit, .012, n.bump(dirt, .06, n.bump(n.noise(p, 1.4, 5, .55), .16))), (.004, .014, .018), .9)


def crumbs(n):
    p = n.local()
    grit, dirt = n.noise(p, 24, 7, .66), n.noise(p, 3.0, 7, .58)
    c = n.mix(n.step(dirt, .3, .7), rgb("dbe7ee"), rgb("f1f5f7"))
    c = n.mix(n.math("MULTIPLY", n.step(n.upward(), -.2, .3), .95), c, rgb("f3f6f7"))
    land.finish(n, c, .6, n.bump(grit, .02, n.bump(dirt, .06)), (.085, .105, .125))  # Light that comes through the snow


def build():
    skin_ = paint("Ice", ice)
    for yaw, away, size, turn, seed, faces in BLOCKS:
        r = b.random.Random(seed * 17)
        start = r.uniform(0, 360)
        cuts = [((r.gauss(0, .22), r.gauss(0, .22), 1.), r.uniform(.74, .90))] + [((math.cos(a), math.sin(a), r.gauss(.16, .16)), r.uniform(.76, 1.0)) for a in (math.radians(start + 120 * k + r.uniform(-34, 34)) for k in range(3))]
        mesh = far.boulder(f"Block{seed}", seed, [v * 1.25 for v in size], 6 if away < 9 and b.FINE else 5, cuts=cuts, rough=.42, slices=7)
        mesh.materials.append(skin_)
        far.stand(f"Block{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .30, faces)
    stones = [land.rock(i, 5) for i in range(8)]
    clear = [(0, 0, 1.9)] + [(*at_flat(yaw, away), max(size[:2]) * .5) for yaw, away, size, *_ in BLOCKS]

    def keep(px, py, s):
        yaw = np.degrees(np.arctan2(px, py))
        in_view = (np.abs(yaw) < 30) & (np.hypot(px, py) < 9)
        return np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & (to_line(px, py, CRACK)[0] > .5 + s) & ((s < .05) | ~in_view) & (s < .004 + .010 * np.hypot(px, py) ** 1.25)
    land.scatter(stones, paint("crumbs", crumbs), 620, .03, 1.5, 500, 9, sink=.62, keep=keep)
    count = len(land.NEAR)
    pebbles = [mesh.copy() for mesh in stones[:6]]
    for mesh in pebbles:
        mesh.materials.clear()
    land.scatter(pebbles, paint("grains", crumbs), 520, .008, .040, 12, 0, sink=.6, keep=keep, smallest=.0035)
    del land.NEAR[count:]
    places()


def places():
    """For Unity: where things are, measured from the eyes of the painter, with y up."""
    turned = lambda way: [round(float(v), 5) for v in land.direction(*way)[[0, 2, 1]]]
    jets = []
    for where in JETS:
        i = min(int(where), len(CRACK) - 2)
        (ax, ay, aw), (cx, cy, cw), t = CRACK[i], CRACK[i + 1], where - i
        x, y = ax + (cx - ax) * t, ay + (cy - ay) * t
        # The bank is higher than the middle of the crack, so the mouth of the fountain is somewhat below it
        bank = max(float(b.level(x + dx, y + dy)[0]) for dx in (-2.5 * aw, 0, 2.5 * aw) for dy in (-2.5 * aw, 0, 2.5 * aw))
        jets += [round(x, 3), round(bank - .5 * aw - land.EYE, 3), round(y, 3)]
    json.dump({"saturn": turned(SATURN), "sun": turned(SUN[:2]), "jets": jets, "below": round(land.EYE + b.BELOW, 4)}, open(os.path.join(b.OUT, "Enceladus_places.json"), "w"))


far.install()
