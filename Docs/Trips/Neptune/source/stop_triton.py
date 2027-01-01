"""Triton, the big moon of Neptune, close to its south pole. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Triton 8192 96 OUT
Frozen nitrogen, a bit pink, in hollows with round edges like the skin of a melon. The dark streaks are what older geysers blew out: the thin wind took all
of it the same way (+X here). In the game the ice breaks along FAULT, from the deck to VENT, and there the next one starts.
The sky is black here: paint_neptune.cpp makes the real one, and ready_neptune.py puts them together. The game adds Neptune."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import build_stops as b
import far_tools as far
from build_stops import land, paint, rgb, smooth, fbm

SUN = (-64, 11.5, .35, 6.6, (1, .975, .94))
NEPTUNE = (-7, 25)
MOON_RADIUS = 1353e3
VENT = (15, 72)   # Yaw and distance
# Where the ice breaks: seen from the deck a crooked line to the vent. Yaw and distance
FAULT = ((3, 2.2), (9, 4.6), (5, 8.2), (12, 13), (9.5, 19), (15, 27), (12.4, 37), (16.6, 50), (14.2, 61), VENT)
# Old streaks: yaw and distance of where they start, how long, how wide at the end
STREAKS = ((-34, 34, 62, 7.5), (-58, 70, 150, 17), (-20, 150, 210, 26), (46, 120, 260, 32), (-82, 26, 40, 5), (-44, 330, 620, 70), (8, 300, 520, 60), (-104, 60, 90, 12), (150, 40, 70, 9), (-150, 90, 150, 18), (28, 640, 900, 110), (-66, 900, 1500, 160))
# Blocks of clear ice: yaw, distance, (wide, deep, high), turn, seed, triangles
BLOCKS = ((-47, 5.6, (1.5, 1.2, 1.0), .5, 141, 1500), (-70, 8.4, (2.2, 1.6, 3.4), 1.4, 142, 2300), (-96, 5.4, (1.4, 1.1, .8), 2.4, 143, 1000), (-124, 7.8, (2.6, 1.9, 3.0), .2, 144, 2200), (-162, 6.6, (1.9, 1.5, 1.1), 1.7, 145, 1100),
          (52, 5.8, (1.3, 1.1, .8), 2.7, 146, 1200), (74, 8.6, (2.0, 1.5, 3.1), .9, 147, 1900), (108, 6.4, (2.1, 1.7, 1.4), 2.0, 148, 1400), (143, 8.2, (3.1, 2.5, 1.9), 1.1, 149, 1500), (174, 6.0, (1.4, 1.1, .8), .4, 150, 800),
          (-30, 17, (1.9, 1.5, 2.7), .8, 151, 900), (33, 19, (2.8, 2.2, 1.5), 1.9, 152, 800), (-52, 27, (3.8, 2.8, 6.2), .3, 153, 900), (48, 32, (3.0, 2.4, 4.6), 2.2, 154, 700))

land.PITS = []
land.LEVEL = 0.
land.EXPOSURE = 1.16


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def only(where, make, *values):
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def hollows(x, y, size, seed):
    """Shallow bowls next to each other with a round edge between them, like the skin of a cantaloupe. 1 on the edge, 0 in the middle."""
    wx, wy = x + size * .34 * fbm(x, y, size * 1.7, 3, seed=seed), y + size * .34 * fbm(x, y, size * 1.7, 3, seed=seed + 1)
    edge, own = land.cells(wx, wy, size, seed)
    up = 1 - np.clip(edge / (size * .21), 0, 1)
    # On the edge itself both sides are equally high, or it would be a wall with teeth. Only the bottoms differ
    return .92 * up * up * (3 - 2 * up) - .55 * own[..., 0] * (1 - up) ** 2


def streaks(x, y):
    """How much dark dust lies here, from 0 to 1."""
    much = np.zeros(np.shape(x), np.float32)
    for i, (yaw, away, long, wide) in enumerate(STREAKS):
        sx, sy = at_flat(yaw, away)
        along, across = (x - sx) / long, y - sy
        part = (along > -.06) & (along < 1.25) & (np.abs(across) < wide * 3)

        def make(along, across, x, y):
            spread = wide * (.10 + .90 * np.clip(along, 0, 1) ** .8)
            wave = wide * .5 * np.sin(along * 4.2 + i) * along
            body = np.exp(-np.abs((across - wave) / spread) ** 2.2) * smooth(-.05, .02, along) * smooth(1.2, .25, along)
            torn = np.clip(.5 + 1.5 * fbm(x * .28, y, wide * .5, 5, .55, seed=300 + i), 0, 1)
            return body * (.35 + .75 * torn)
        much = np.maximum(much, only(part, make, along, across, x, y))
    return np.clip(much, 0, 1)


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    near = away < 260
    z = .09 * fbm(x, y, 2.4, 4, .45, seed=107) * smooth(1.5, 5.5, away) + .36 * fbm(x, y, 12, 4, .45, seed=112) * smooth(3, 11, away) + 1.5 * fbm(x, y, 85, 5, .46, seed=113) * smooth(18, 100, away) + 15 * fbm(x, y, 1100, 5, .46, seed=114) * smooth(250, 1500, away)
    # The way of the crack stays low, so that you see all of it
    vx, vy = at_flat(*VENT)
    beside = np.abs(x * vy - y * vx) / math.hypot(vx, vy)
    clear = smooth(2.5, 11, beside + np.clip(away - 80, 0, None) * .5 + np.where(y < 0, 20, 0))
    z = z + (.40 * only(near, lambda x, y: hollows(x, y, 6.4, 131), x, y) * smooth(4.5, 11, away) + 2.1 * only(near, lambda x, y: hollows(x, y, 24, 134), x, y) * smooth(13, 34, away)) * smooth(260, 120, away) * (.16 + .84 * clear)
    z = z + 15 * only((away > 90) & (away < 5000), lambda x, y: hollows(x, y, 210, 137), x, y) * smooth(110, 380, away) * smooth(5000, 2500, away) * (.30 + .70 * smooth(60, 260, beside))
    # Long walls of ice at the horizon
    z = z + 95 * only(away > 900, lambda x, y: hollows(x, y, 1900, 139), x, y) * smooth(900, 2600, away)
    for yaw, far_, size, turn, *_ in BLOCKS:
        cx, cy = at_flat(yaw, far_)
        z = z + .24 * size[2] * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (.62 * max(size[:2])) ** 2)
    # Around the vent the ice has been pushed up a little
    z = z + 1.1 * np.exp(-(np.hypot(x - vx, y - vy) / 6.5) ** 2)
    fresh = np.clip(.5 + 1.2 * only(near, lambda x, y: fbm(x, y, 3.4, 4, .5, seed=128), x, y) + .8 * fbm(x, y, 70, 4, .5, seed=129), 0, 1)
    edge = only(near, lambda x, y: np.maximum(hollows(x, y, 6.4, 131) * smooth(4.5, 11, np.hypot(x, y)), hollows(x, y, 24, 134)), x, y)
    number = lambda v: np.asarray(v, np.float32)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * MOON_RADIUS), {"fresh": number(fresh), "dust": number(streaks(x, y)), "edge": number(np.clip(edge, 0, 1))}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW


def sky():
    # Hardly any air: only a thin blue haze above the horizon gives light
    b.sky_picture(lambda d, up, yaw: np.stack([v * np.exp(-np.clip(up, 0, None) / 9) for v in (.0045, .0085, .0165)], -1).astype(np.float32), 1., SUN)
    for name, way, power, tint in (("Neptune", NEPTUNE, .20, (.42, .66, 1)), ("Back", (SUN[0] + 180, 52), .40, (.72, .78, 1))):
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.use_shadow, light.angle = power, tint, name == "Neptune", math.radians(25)
        made = bpy.data.objects.new(name, light)
        made.rotation_euler = Vector(-land.direction(*way)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)


# --- What it is made of --------------------------------------------------------------------------------------------------
def soil(n):
    p = n.place()
    fresh, dust, edge = n.number("fresh"), n.number("dust"), n.number("edge")
    grit, dirt, wide = n.noise(p, 90, 7, .7), n.noise(p, 7.0, 7, .56), n.noise(p, .16, 7, .56)
    c = n.mix(n.step(wide, .30, .70), rgb("e4bfb0"), rgb("f3ddd1"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", fresh, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .7)), .50, .18), .55), c, rgb("d6a794"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", edge, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .8)), .34, .82), .70), c, rgb("eef1f4"))
    # The dust lies in the hollows, and the wind left the tops clean
    lies = n.step(n.math("ADD", n.math("SUBTRACT", dust, n.math("MULTIPLY", edge, .30)), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .75)), .16, .62)
    c = n.mix(n.math("MULTIPLY", lies, .86), c, rgb("5b423d"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .74), .25), c, rgb("fbf4f0"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.3)), .0075)
    land.finish(n, c, .62, up, (0, 0, 0), .8)


def ice(n):
    """A block of clear ice: blue inside, with pink frost on top."""
    p = n.local()
    grit, dirt = n.noise(p, 30, 7, .68), n.noise(p, 3.6, 7, .58)
    layers = n.noise(p, 1.4, 6, .62, (.55, .55, 2.8))
    c = n.mix(n.step(layers, .32, .68), rgb("8ba6ba"), rgb("cfdce5"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .55, .74), .45), c, rgb("7890a6"))
    top = n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .7))
    c = n.mix(n.step(top, .30, .62), c, rgb("efdcd2"))
    land.finish(n, c, .42, n.bump(grit, .010, n.bump(dirt, .06, n.bump(n.noise(p, 1.4, 5, .55), .16))), (.004, .012, .022), .9)


def crumbs(n):
    p = n.local()
    grit, dirt = n.noise(p, 24, 7, .66), n.noise(p, 3.0, 7, .58)
    c = n.mix(n.step(dirt, .3, .7), rgb("cfd9e2"), rgb("eddcd3"))
    c = n.mix(n.math("MULTIPLY", n.step(n.upward(), -.2, .3), .9), c, rgb("f2e2d9"))
    land.finish(n, c, .6, n.bump(grit, .02, n.bump(dirt, .06)), (.055, .060, .072))


def build():
    skin_ = paint("Ice", ice)
    for yaw, away, size, turn, seed, faces in BLOCKS:
        r = b.random.Random(seed * 17)
        start = r.uniform(0, 360)
        cuts = [((r.gauss(0, .28), r.gauss(0, .28), 1.), r.uniform(.70, .88))] + [((math.cos(a), math.sin(a), r.gauss(.12, .18)), r.uniform(.72, .98)) for a in (math.radians(start + 90 * k + r.uniform(-30, 30)) for k in range(4))] + [((math.cos(a), math.sin(a), r.uniform(.5, .95)), r.uniform(.62, .84)) for a in (math.radians(start + 72 * k + r.uniform(-30, 30)) for k in range(5))]
        mesh = far.boulder(f"Block{seed}", seed, [v * 1.25 for v in size], 6 if away < 9 and b.FINE else 5, cuts=cuts, rough=.16, slices=9)
        mesh.materials.append(skin_)
        far.stand(f"Block{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .30, faces)
    stones = [land.rock(i, 5) for i in range(8)]
    clear = [(0, 0, 1.9)] + [(*at_flat(yaw, away), max(size[:2]) * .5) for yaw, away, size, *_ in BLOCKS]
    line = [at_flat(*p) for p in FAULT]

    def off_line(px, py):
        best = np.full(np.shape(px), 1e4)
        for (ax, ay), (cx, cy) in zip(line, line[1:]):
            t = np.clip(((px - ax) * (cx - ax) + (py - ay) * (cy - ay)) / ((cx - ax) ** 2 + (cy - ay) ** 2), 0, 1)
            best = np.minimum(best, np.hypot(px - ax - t * (cx - ax), py - ay - t * (cy - ay)))
        return best

    def keep(px, py, s):
        yaw = np.degrees(np.arctan2(px, py))
        in_view = (np.abs(yaw) < 32) & (np.hypot(px, py) < 9)
        return np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & (off_line(px, py) > .45 + s) & ((s < .05) | ~in_view) & (s < .004 + .010 * np.hypot(px, py) ** 1.25)
    land.scatter(stones, paint("crumbs", crumbs), 460, .03, 1.2, 500, 9, sink=.62, keep=keep)
    count = len(land.NEAR)
    pebbles = [mesh.copy() for mesh in stones[:6]]
    for mesh in pebbles:
        mesh.materials.clear()
    land.scatter(pebbles, paint("grains", crumbs), 480, .008, .040, 12, 0, sink=.6, keep=keep, smallest=.0035)
    del land.NEAR[count:]
    places()


def places():
    """For Unity: where things are, measured from the eyes of the painter, with y up."""
    turned = lambda way: [round(float(v), 5) for v in land.direction(*way)[[0, 2, 1]]]
    fault = []
    # Many points close together, so that the crack in the game follows the ground
    points = [at_flat(*p) for p in FAULT]
    for (ax, ay), (cx, cy) in zip(points, points[1:]):
        steps = max(3, int(math.hypot(cx - ax, cy - ay) / 1.2))
        for i in range(steps):
            t = i / steps
            x, y = ax + (cx - ax) * t, ay + (cy - ay) * t
            fault += [round(x, 3), round(float(b.level(x, y)[0]) - land.EYE, 3), round(y, 3)]
    vx, vy = at_flat(*VENT)
    fault += [round(vx, 3), round(float(b.level(vx, vy)[0]) - land.EYE, 3), round(vy, 3)]
    json.dump({"neptune": turned(NEPTUNE), "sun": turned(SUN[:2]), "fault": fault, "vent": fault[-3:], "below": round(land.EYE + b.BELOW, 4)}, open(os.path.join(b.OUT, "Triton_places.json"), "w"))


far.install()
