"""Europa, the moon of Jupiter with a sea under its ice. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Europa 8192 96 OUT
A deep crack comes from the horizon to the deck, and Jupiter hangs above it as a real ball in the game. With "hits" as the last word it only writes
OUT/Europa_hits.ppm: the ground in front of the deck after the crack has torn further, past the deck on both sides.
The ice is old and white. What came up out of the cracks is brown, probably salt that turned brown in the radiation of Jupiter. No air: the sky is
black, and nothing gets paler in the distance."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import at, land, paint, rgb, smooth, fbm

SUN = (-112, 19, .10, 6.4, (1, .985, .96))
JUPITER = (14., 26., 12.2)       # Yaw, height and how wide it is, in degrees
IO = ((29.5, 21.5), .84)
# The crack in the ice: points on the ground, and half as wide as it is there. It goes on to the horizon below Jupiter
GORGE = ((.35, 3.25, .10), (.50, 4.4, .30), (1.0, 6., .56), (.8, 8., .82), (1.95, 11., 1.05), (1.6, 15., 1.4), (3.7, 21., 1.8), (4.2, 29., 2.4), (8., 41., 3.2), (10.5, 60., 4.3), (19., 88., 6.), (26., 130., 8.), (48., 210., 12.), (96., 400., 19.), (205., 830., 30.))
# What tears open when Jupiter pulls: from the end of the crack around the deck, with side cracks. Points, half as wide
TEARS = (((.35, 3.25, .34), (1.4, 2.85, .40), (2.45, 3.05, .37), (3.1, 2.0, .31), (4.2, 1.3, .25), (4.6, -.2, .17), (6.3, -1.4, .10), (7.2, -3.0, .02)),
         ((.35, 3.25, .34), (-.75, 2.85, .40), (-1.7, 3.2, .36), (-2.6, 2.3, .30), (-3.8, 2.1, .24), (-4.5, .7, .16), (-6.4, .1, .08), (-7.6, -1.5, .02)),
         ((-1.7, 3.2, .20), (-2.2, 4.7, .17), (-3.7, 5.6, .12), (-4.3, 7.9, .03)), ((2.45, 3.05, .22), (3.7, 4.2, .18), (5.3, 4.3, .12), (7.6, 5.6, .03)))
TORN_WIDER = .13  # And the crack itself gets so much wider close to the deck
HIT_PART = (-90., 110., -44., -6.)   # The part of the painting around those, in degrees: left, right, below and above
# Double ridges, as Europa has everywhere: yaw and distance of its nearest point, the way that it goes, its height, half as far apart, as thick
RIDGES = ((-24, 1050, 74, 62, 88, 50, 1), (66, 330, 24, 14, 25, 14, 2), (-66, 27, 14, 1.7, 2.3, 1.3, 3), (168, 150, 97, 8, 13, 7.5, 4), (118, 2900, 38, 170, 210, 120, 5), (-128, 1900, -34, 120, 160, 90, 6), (-151, 46, -66, 2.4, 4.2, 2.2, 7))
# Long brown lines, that Europa is known for: yaw and distance of the nearest point, the way that it goes, half as wide
LINES = ((-38, 6.2, 78, .30), (24, 7.6, -52, .42), (58, 13., 5, .7), (-10, 19., 84, .9), (150, 5.4, 62, .34), (-120, 8.5, 28, .5), (95, 24., -30, 1.2), (-60, 48., 100, 1.8), (20, 62., 66, 2.4), (175, 34., 88, 1.6), (-150, 70., 40, 3.), (120, 95., 70, 4.), (0, 170., 98, 6.), (40, 420., 80, 14.))
# Broken blocks of ice: yaw, distance, (wide, deep, high), turn, seed, triangles
# Low on the left: the sun is there, and the ground in front of the deck has to stay in its light
BLOCKS = ((-141, 6.0, (2.9, 2.1, 2.35), .5, 41, 4200), (-100, 6.4, (3.4, 2.5, 1.05), 1.4, 42, 2400), (-62, 6.6, (1.7, 1.2, .70), 2.4, 43, 1300), (-104, 4.0, (1.0, .8, .45), .2, 44, 900), (60, 4.9, (1.5, 1.1, .95), 1.7, 45, 1400),
          (81, 5.4, (3.1, 2.2, 2.7), 2.7, 46, 4000), (99, 4.4, (1.3, 1.0, .75), .9, 47, 1100), (113, 7.2, (3.8, 2.6, 2.2), 2.0, 48, 2200), (-124, 4.4, (1.7, 1.3, .80), 1.1, 49, 1300),
          (146, 6.4, (2.2, 1.7, 1.5), .4, 50, 1500), (177, 8.8, (3.4, 2.5, 2.1), 2.9, 51, 1600), (-168, 5.6, (1.1, .9, .65), 1.9, 52, 900), (-37, 11.5, (2.4, 1.7, 1.2), .8, 53, 1100), (38, 10.8, (2.6, 1.8, 1.5), 2.2, 54, 1200))

land.PITS = []
land.LEVEL = 0.
land.BANDS["mercury"] = ((.3, 34000, 1), (2.4, 34, 3.0), (700, 1500, 1.6), (2000, 4200, 1.4))
land.EXPOSURE = 1.10
TORN = "hits" in b.ARGS


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def only(where, make, *values):
    """make(...) for the points where it matters. Everywhere else 0."""
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def to_line(x, y, points):
    """How far a place is from a crack, in metres from its edge. Below 0 is in it. Also how far along the crack, in metres."""
    best, along, total = np.full(np.shape(x), 1e4), np.zeros(np.shape(x)), 0.
    for (ax, ay, aw), (cx, cy, cw) in zip(points, points[1:]):
        long = math.hypot(cx - ax, cy - ay)
        t = np.clip(((x - ax) * (cx - ax) + (y - ay) * (cy - ay)) / long ** 2, 0, 1)
        d = np.hypot(x - ax - t * (cx - ax), y - ay - t * (cy - ay)) - (aw + (cw - aw) * t)
        nearer = d < best
        best, along = np.where(nearer, d, best), np.where(nearer, total + t * long, along)
        total += long
    return best, along


def crack(x, y, away):
    """The distance to the edge of the nearest crack. Its edge is broken, not straight."""
    px = x + .30 * fbm(x, y, 2.1, 4, .6, seed=61) + .10 * fbm(x, y, .5, 4, .6, seed=62) * smooth(60, 15, away) + 5 * fbm(x, y, 60, 4, .5, seed=63) * smooth(25, 120, away)
    py = y + .30 * fbm(x, y, 2.1, 4, .6, seed=64) + .10 * fbm(x, y, .5, 4, .6, seed=65) * smooth(60, 15, away)
    return to_line(px, py, GORGE)[0] - (TORN_WIDER * smooth(11, 5, away) if TORN else 0)


def torn(x, y):
    """The same for what tears open while the player looks. This ice broke just now, so its edges are sharp."""
    px = x + .13 * fbm(x, y, .9, 4, .6, seed=66) + .05 * fbm(x, y, .22, 3, .6, seed=68)
    py = y + .13 * fbm(x, y, .9, 4, .6, seed=67) + .05 * fbm(x, y, .22, 3, .6, seed=69)
    return np.minimum.reduce([to_line(px, py, tear)[0] for tear in TEARS])


def ridge(x, y, yaw, away, way, high, apart, thick, seed):
    """Two walls of broken ice with a valley between them."""
    cx, cy = at_flat(yaw, away)
    sx, sy = math.sin(math.radians(way)), math.cos(math.radians(way))
    far_ = np.hypot(x - cx, y - cy)

    def make(x, y):
        along, across = (x - cx) * sx + (y - cy) * sy, (x - cx) * sy - (y - cy) * sx
        across = across + apart * (1.1 * np.sin(along / (apart * 9.)) + .55 * np.sin(along / (apart * 3.7) + seed)) + apart * .5 * fbm(x, y, apart * 3, 4, .55, seed=seed * 7)
        rough = 1 + .30 * fbm(x, y, apart * 3.2, 4, .5, seed=seed * 7 + 1) + .13 * fbm(x, y, apart * .8, 5, .55, True, seed=seed * 7 + 2)
        two = np.exp(-(np.abs(np.abs(across) - apart) / thick) ** 1.35) * rough + .10 * np.exp(-(across / (apart * 2.4)) ** 2)
        return np.stack([high * two, np.exp(-(across / (apart * 1.7)) ** 2)], -1)
    # Only where it is: a belt that is some times as wide as the ridge
    across = np.abs((x - cx) * sy - (y - cy) * sx)
    part = (across < apart * 7.5) & (far_ < max(4200., away * 6))
    out = np.zeros((*np.shape(x), 2), np.float32)
    if np.any(part):
        out[part] = make(x[part], y[part])
    return out


def plates(x, y, away):
    """The surface close by: plates of ice at different heights, with old cracks, and grains of frost."""
    wx, wy = x + .55 * fbm(x, y, 3.4, 4, seed=4), y + .55 * fbm(x, y, 3.4, 4, seed=5)
    edge, own = land.cells(wx, wy * 1.12, 4.6, 3)
    small, tiny = land.cells(wx + .2 * fbm(x, y, .7, 3, seed=6), wy, 1.25, 5)
    step = (own[..., 0] - .5) * .34 + ((x - 0) * (own[..., 1] - .5) + y * (own[..., 2] - .5)) * .0
    z = step * smooth(.0, .16, edge) - .16 * smooth(.14, .0, edge) + .018 * (tiny[..., 1] - .5) * smooth(0, .03, small) - .035 * smooth(.035, .0, small)
    z = z + .055 * fbm(x, y, 1.6, 6, .56, seed=8) + .030 * fbm(x, y, .34, 5, .62, True, seed=9) + .012 * fbm(x, y, .11, 4, .6, seed=10)
    return z * smooth(1.4, 4.4, away) * smooth(260, 60, away) + .010 * fbm(x, y, .16, 4, .6, seed=11)


def lines(x, y, away):
    """Where the ice is brown: old cracks that filled up again, long and straight."""
    wx, wy = x + .55 * fbm(x, y, 3.4, 4, seed=4), y + .55 * fbm(x, y, 3.4, 4, seed=5)
    edge, _ = land.cells(wx, wy * 1.12, 4.6, 3)
    return smooth(.32, .02, edge) * smooth(260, 60, away)


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    near = away < 265
    z = only(near, plates, x, y, away)
    z = z + .32 * fbm(x, y, 9, 5, .5, seed=12) * smooth(2.5, 10, away) + 1.6 * fbm(x, y, 70, 6, .5, seed=13) * smooth(12, 90, away) + 14 * fbm(x, y, 1100, 6, .5, seed=14) * smooth(200, 1500, away)
    stain = only(near, lines, x, y, away) * .75
    for spec in RIDGES:
        up = ridge(x, y, *spec)
        z, stain = z + up[..., 0], np.maximum(stain, up[..., 1])
    for yaw, far_, way, wide in LINES:
        cx, cy = at_flat(yaw, far_)
        sx, sy = math.sin(math.radians(way)), math.cos(math.radians(way))
        across = np.abs((x - cx) * sy - (y - cy) * sx + wide * 2.2 * np.sin(((x - cx) * sx + (y - cy) * sy) / (wide * 26 + 9) + yaw))
        part = across < wide * 6
        if np.any(part):
            d = across[part] / wide + .7 * fbm(x[part], y[part], wide * 3, 5, .6, seed=int(abs(yaw)) + 80)
            stain[part] = np.maximum(stain[part], .92 * smooth(1.5, .5, d))
            z[part] += wide * (.13 * np.exp(-((d - 1.1) / .5) ** 2) - .06 * np.exp(-(d / .5) ** 2)) * smooth(1.2, 3.5, away[part])
    # The deep crack. Its edges stand up a little, and are brown
    edge = np.full(np.shape(x), 1e4)
    part = (y > -9) & (away < 1100)
    if np.any(part):
        edge[part] = crack(x[part], y[part], away[part])
    size = np.clip(.10 + away * .010, .1, 6)
    deep = smooth(.10, -.16 - away * .002, edge)
    split = only(near & (away < 14), torn, x, y) if TORN else np.full(np.shape(x), 1e4)
    split = np.where(near & (away < 14), split, 1e4)
    fresh = smooth(.30, .02, split) * smooth(-.05, .12, edge)
    crisp = smooth(.015, -.07, split)
    wall = only((edge < .5) & near, lambda x, y: fbm(x * 1.0, y * 1.0, .55, 5, .6, True, seed=71), x, y)
    z = z + .16 * np.exp(-(np.clip(edge, 0, None) / (size * 1.6)) ** 1.4) * smooth(1.2, 3, away) - deep * (np.minimum(12., .7 + 13. * np.clip(-edge, 0, 4)) + .42 * wall)
    stain = np.maximum(stain, .95 * np.exp(-(np.clip(edge, 0, None) / (.5 + away * .035)) ** 1.2))
    if TORN:
        z = np.minimum(z + .05 * np.exp(-(np.clip(split, 0, None) / .22) ** 1.5) * (split < 9), np.where(crisp > 0, z - crisp * (.5 + 8. * np.clip(-split, 0, 1)), 1e4) + .22 * crisp * only(near, lambda x, y: fbm(x, y, .42, 5, .6, True, seed=72), x, y))
    frost = np.clip(.5 + 1.3 * only(near, lambda x, y: fbm(x, y, 2.7, 5, .55, seed=28), x, y) + .8 * fbm(x, y, 60, 5, .5, seed=29), 0, 1)
    number = lambda v: np.asarray(v, np.float32)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * 1.561e6), {"stain": number(np.clip(stain, 0, 1)), "frost": number(frost), "deep": number(deep), "fresh": number(fresh), "edge": number(np.clip(edge, -9, 9))}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW


def sky():
    def colour(d, up, yaw):
        """Black. Jupiter hangs in it as a real ball."""
        turn = np.degrees(np.arccos(np.clip(d @ land.direction(*SUN[:2]), -1, 1)))
        c = np.array([1, .97, .92]) * (60 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .03, turn) + .55 * np.exp(-turn / .55) + .03 * np.exp(-turn / 3.2))[..., None]
        middle, sun = land.direction(*IO[0]), land.direction(*SUN[:2])
        side = np.cross(middle, (0, 0, 1.))
        side /= np.linalg.norm(side)
        up_ = np.cross(side, middle)
        u, v = d @ side / math.radians(IO[1] / 2), d @ up_ / math.radians(IO[1] / 2)
        r2 = u * u + v * v
        out = np.sqrt(np.clip(1 - r2, 0, 1))
        light = np.clip(u * (sun @ side) + v * (sun @ up_) - out * (sun @ middle), 0, 1) ** .7
        return c + np.array([.93, .76, .34]) * (light * smooth(1.10, .92, np.sqrt(r2)) * (d @ middle > 0) * (1 - .35 * (np.sin(u * 7 + 1) * np.sin(v * 6) > .55)))[..., None]
    b.sky_picture(colour, 1., SUN)
    for name, way, power, tint in (("Jupiter", JUPITER[:2], .15, (1, .92, .80)), ("Back", (SUN[0] + 160, 45), .16, (.80, .92, 1))):  # Snow and ice light up each other
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.use_shadow, light.angle = power, tint, name == "Jupiter", math.radians(12)
        made = bpy.data.objects.new(name, light)
        made.rotation_euler = Vector(-land.direction(*way)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)


# --- What it is made of --------------------------------------------------------------------------------------------------
def soil(n):
    p = n.place()
    stain, frost, deep = n.number("stain"), n.number("frost"), n.number("deep")
    grit, dirt, wide = n.noise(p, 85, 8, .72), n.noise(p, 5.5, 8, .6), n.noise(p, .19, 8, .6)
    c = n.mix(n.step(wide, .30, .70), rgb("cfdae1"), rgb("e9eef0"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", frost, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .8)), .52, .30), .75), c, rgb("a9c7d8"))  # Where the frost is gone, clear ice is blue
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .010, 9, .62), .48, .66), .45), c, rgb("b9b2a6"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .0011, 7, .6), .50, .62), .5), c, rgb("c9b7a1"))
    much = n.step(n.math("ADD", stain, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 1.9, 8, .66), .5), 1.0)), .34, 1.02)
    c = n.mix(n.math("MULTIPLY", much, .84), c, n.mix(n.step(dirt, .3, .7), rgb("7c4a2e"), rgb("a8764f")))
    # Inside the crack the light comes through the ice, bluer the deeper it is
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    ragged = n.math("ADD", split.outputs[2], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 1.1, 7, .64), .5), 2.6))
    down = n.step(ragged, -.7, -4.6)
    layers = n.noise(p, 1.3, 7, .68, (.30, .30, 2.6))
    wall = n.mix(down, n.mix(n.step(layers, .36, .62), rgb("6fa9c6"), rgb("e6f1f5")), n.mix(n.step(layers, .36, .62), rgb("123f5c"), rgb("3f8db3")))
    wall = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 2.4, 7, .66, (1.4, 1.4, .35)), .52, .70), .55), wall, rgb("f0f7f9"))  # Ribs of ice that hang down
    wall = n.mix(n.math("MULTIPLY", n.step(ragged, -1.9, -.5), .55), wall, rgb("a87150"))  # What ran down from the brown edge
    wall = n.mix(n.step(ragged, -3.2, -9.0), wall, (.0006, .004, .010))
    c = n.mix(n.step(split.outputs[2], -.46, -.95), c, wall)
    # Ice that broke just now: white where it splintered, and clear blue below that
    fresh = n.number("fresh")
    new = n.step(n.math("ADD", split.outputs[2], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 3.4, 7, .66), .5), .55)), -.52, -1.45)
    clean = n.mix(new, n.mix(n.step(layers, .36, .62), rgb("a4dcf0"), rgb("f7fcfd")), n.mix(n.step(layers, .36, .62), rgb("0f6f9c"), rgb("49b4dc")))
    clean = n.mix(n.step(split.outputs[2], -1.7, -4.6), clean, (.001, .010, .022))
    inside = n.math("MULTIPLY", fresh, n.step(split.outputs[2], -.36, -.47))
    c = n.mix(inside, c, clean)
    c = n.mix(n.math("MULTIPLY", n.step(grit, .60, .74), .25), c, rgb("f6fafb"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.4)), .011, n.bump(n.math("MULTIPLY", n.math("ADD", layers, n.noise(p, 2.4, 7, .66, (1.4, 1.4, .35))), n.step(split.outputs[2], -.5, -1.0)), .35))
    shine = n.mix(n.math("MULTIPLY", n.step(ragged, -.9, -2.8), n.step(ragged, -7.5, -2.8)), (0, 0, 0), n.mix(n.step(layers, .36, .62), (.002, .020, .040), (.010, .085, .140)))
    glow = n.mix(n.math("MULTIPLY", n.step(split.outputs[2], -.40, -1.1), n.step(split.outputs[2], -4.2, -1.6)), (0, 0, 0), n.mix(n.step(layers, .36, .62), (.004, .075, .13), (.02, .20, .30)))
    shine = n.mix(inside, shine, glow)
    land.finish(n, c, .62, up, shine, 1.)


def ice(n):
    """A broken block: frost on top, and clear blue ice with layers where it broke."""
    p = n.local()
    grit, dirt = n.noise(p, 34, 8, .7), n.noise(p, 4.6, 8, .62)
    layers = n.noise(p, 1.5, 6, .66, (.55, .55, 3.0))
    c = n.mix(n.step(layers, .30, .70), rgb("96c2d8"), rgb("d9e8ef"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .55, .74), .55), c, rgb("7fb4ce"))
    top = n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .9))
    c = n.mix(n.math("MULTIPLY", n.step(top, .46, .86), .95), c, rgb("eef3f5"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 1.2, 7, .64), .57, .70), .62), c, rgb("a87653"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 2.7, 9, .72), .55, .64), .35), c, rgb("8fb6c8"))
    land.finish(n, c, .42, n.bump(grit, .022, n.bump(dirt, .11, n.bump(n.noise(p, 1.5, 6, .6), .22))), (.006, .022, .034), 1.)


def crumbs(n):
    p, own = n.local(), n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    c = n.mix(n.step(dirt, .3, .7), rgb("a9cadb"), rgb("e6eef1"))
    c = n.mix(n.step(own, .80, .95), c, rgb("a27a5c"))
    c = n.mix(n.math("MULTIPLY", n.step(n.upward(), .3, .8), .7), c, rgb("eff4f6"))
    land.finish(n, c, .5, n.bump(grit, .03, n.bump(dirt, .08)))


def floe(name, seed, wide, deep, high):
    """A plate of ice that broke loose and tilted: flat above, with straight broken sides."""
    r = b.random.Random(seed)
    turns = 14
    angles = sorted(r.uniform(0, 6.283) for _ in range(turns))
    rim = [(math.cos(a) * r.uniform(.72, 1.1), math.sin(a) * r.uniform(.72, 1.1)) for a in angles]
    shape = b.bmesh.new()
    above, below = [shape.verts.new((x * wide / 2, y * deep / 2, high)) for x, y in rim], [shape.verts.new((x * wide / 2 * .96, y * deep / 2 * .96, 0)) for x, y in rim]
    shape.faces.new(above)
    shape.faces.new(below[::-1])
    for k in range(turns):
        shape.faces.new((below[k], below[(k + 1) % turns], above[(k + 1) % turns], above[k]))
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    return mesh


def build():
    skin_, detail = paint("Ice", ice), 7 if b.FINE else 6
    for yaw, away, size, turn, seed, faces in BLOCKS:
        r = b.random.Random(seed * 17)
        # Ice breaks along flat faces: a tilted top, and sides that stand nearly straight
        start = r.uniform(0, 360)
        cuts = [((r.gauss(0, .22), r.gauss(0, .22), 1.), r.uniform(.50, .66))]
        cuts += [((math.cos(a), math.sin(a), r.gauss(.05, .16)), r.uniform(.54, .74)) for a in (math.radians(start + 72 * k + r.uniform(-20, 20)) for k in range(5))]
        mesh = far.boulder(f"Block{seed}", seed, [v * 1.32 for v in size], detail if away < 5.6 and size[0] > 1.5 else 6 if away < 9 else 5, cuts=cuts, rough=.45, slices=10)
        mesh.materials.append(skin_)
        far.stand(f"Block{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .16, faces)
    stones = [land.rock(i, 5) for i in range(10)]
    clear = [(0, 0, 1.8)] + [(*at_flat(yaw, away), max(size[:2]) * .55) for yaw, away, size, *_ in BLOCKS]

    def dry(px, py, s):
        near = np.minimum.reduce([to_line(px, py, GORGE)[0], *(to_line(px, py, tear)[0] for tear in TEARS)])
        return near > .25 + s

    def keep(px, py, s):
        yaw = np.degrees(np.arctan2(px, py))
        in_view = (np.abs(yaw) < 33) & (np.hypot(px, py) < 12)
        return np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & dry(px, py, s) & ((s < .08) | ~in_view) & (s < .004 + .012 * np.hypot(px, py) ** 1.25)
    land.scatter(stones, paint("crumbs", crumbs), 1700, .022, 1.3, 700, 11, keep=keep)
    count = len(land.NEAR)
    pebbles = [mesh.copy() for mesh in stones[:6]]
    for mesh in pebbles:
        mesh.materials.clear()
    land.scatter(pebbles, paint("grains", crumbs), 2600, .008, .05, 14, 0, sink=.12, keep=keep, smallest=.0035)
    along = [mesh.copy() for mesh in stones[:5]]
    for mesh in along:
        mesh.materials.clear()
    edge = lambda px, py, s: (np.hypot(px, py) > 9) & (np.abs(to_line(px, py, GORGE)[0] - .9 - .02 * np.hypot(px, py)) < .7 + .03 * np.hypot(px, py)) & (s < .03 * np.hypot(px, py))
    land.scatter(along, paint("broken", crumbs), 9000, .08, 4., 700, 0, keep=edge, smallest=.003)  # Along the crack
    # Fields where the ice broke in plates that froze again, tilted
    r, plates_ = b.random.Random(5), []
    for i in range(7):
        mesh = floe(f"Floe{i}", i + 60, 1., .8, .30)
        mesh.materials.append(skin_)
        plates_.append(mesh)
    for _ in range(420):
        yaw, away = r.choice((r.uniform(42, 128), r.uniform(-150, -48))), math.exp(r.uniform(math.log(15), math.log(420)))
        x, y = at_flat(yaw, away)
        size = r.uniform(.05, .13) * away ** .82 + .8
        made = b.put("Floe", plates_[r.randrange(7)], (x, y, float(b.level(x, y)[0]) - size * .10), (r.gauss(0, .26), r.gauss(0, .26), r.uniform(0, 6.283)), size)
        made.scale = (size, size * r.uniform(.7, 1.2), size * r.uniform(.8, 1.5))
    del land.NEAR[count:]
    places()


def places():
    """For Unity: where things are, measured from the eyes of the painter, with y up."""
    unity = lambda p: [round(float(v), 4) for v in (p[0], p[2] - land.EYE, p[1])]
    turned = lambda way: [round(float(v), 5) for v in land.direction(*way)[[0, 2, 1]]]
    out = {"jupiter": turned(JUPITER[:2]), "sun": turned(SUN[:2]), "io": turned(IO[0]), "gorge": [1.0, round(-(land.EYE + b.BELOW), 3), 6.0]}
    # The sheet over the ground where the crack tears further. With every point goes when that is: from 0 at the end of the crack to 1
    yaws, pitches = np.radians(np.linspace(HIT_PART[0], HIT_PART[1], 72)), np.radians(np.linspace(HIT_PART[2], HIT_PART[3], 34))
    turn, tilt = np.meshgrid(yaws, pitches)
    level = -(land.EYE + b.BELOW)
    away = level / np.tan(tilt)
    x, y = away * np.sin(turn), away * np.cos(turn)
    z = ground(x, y)[0] - land.EYE
    z = np.where(np.minimum(crack(x, y, np.hypot(x, y)), torn(x, y)) < .3, level, z)
    points = np.stack([x, z, y], -1) * .982
    total, when = 19., np.full(x.shape, 9.)
    starts = (5.5, 5.5, 7.2, 7.8)  # Where the side cracks leave the first one, in metres
    for start, tear in zip(starts, TEARS):
        d, along = to_line(x, y, tear)
        when = np.where(d < np.minimum.reduce([to_line(x, y, other)[0] for other in TEARS]) + 1e-6, (start + along + .5 * np.maximum(d, 0)) / total, when)
    d, along = to_line(x, y, GORGE)
    when = np.where(d < 1.2, np.minimum(when, np.clip(7.5 - along, 0, 7.5) / total * .75), when)  # The tear starts in the distance and comes to the deck
    out["sheet"] = {"columns": 72, "rows": 34, "points": np.round(points, 4).ravel().tolist(), "when": np.round(np.clip(when, 0, 1), 3).ravel().tolist()}
    out["part"] = [(HIT_PART[0] + 180) / 360, (HIT_PART[2] + 90) / 180, (HIT_PART[1] - HIT_PART[0]) / 360, (HIT_PART[3] - HIT_PART[2]) / 180]
    out["tears"] = [[unity((px, py, float(b.level(px, py)[0]))) if not TORN else [px, 0, py] for px, py, _ in tear] for tear in TEARS]
    # When every crack starts to tear and when it is at its end, for the crystals that jump out
    out["starts"] = [round(start / total, 4) for start in starts]
    out["ends"] = [round((start + sum(math.dist(a[:2], c[:2]) for a, c in zip(tear, tear[1:]))) / total, 4) for start, tear in zip(starts, TEARS)]
    with open(os.path.join(b.OUT, "Europa_places.json"), "w") as f:
        json.dump(out, f)


far.install()
