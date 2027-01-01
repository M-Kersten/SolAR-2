"""Io, the moon of Jupiter with about 400 volcanoes: the shore of a lake of lava. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Io 8192 96 OUT
The deck stands on a low shelf of old lava with sulphur and frost on it. In the game a moving lake lies over the painted one (IoLake.shader), Jupiter
is a real ball, and the cloud of the volcano is a shader. "glow" at the end writes only the light of the lava.
There is no air here, so nothing gets paler in the distance, the sky is black and shadows are sharp. And there is not one impact crater: the
volcanoes cover everything within a short time."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import at, land, paint, rgb, smooth, fbm

SUN = (-126, 23, .10, 5.0, (1, .985, .95))  # Behind the player on the left: it is five times as far as from Earth, so only a very bright star
JUPITER = (31., 33., 19.5)                  # Yaw, height and how wide it is, in degrees
LAKE = -5.6                                 # How far the lava is below the ground at the shore
MIDDLE, WIDE = (70., 453.), 444.            # The lake
ISLANDS = ((-13., 74., 9., 3.4), (3., 150., 17., 6.), (-28., 235., 34., 12.), (17., 330., 26., 7.))  # Yaw, distance, half as wide as, high
CHIMNEYS = ((-49., 6.6, 2.55, 1.05, 3), (-61., 8.9, 1.7, .8, 4), (24.5, 8.2, 2.0, .92, 7), (34., 10.6, 1.25, .62, 9))  # Of lava that splashed: yaw, distance, height, foot, seed
VENT = (76., 4.5)                           # Where gas comes out, with crystals of sulphur around it
FLOW = ((-15., -9.), (-8.6, -7.4), (-4.2, -5.6), (.4, -5.0), (4.6, -5.9), (8.6, -8.6), (15., -10.2))  # A tongue of fresh lava behind the player
# Broken pieces of old lava: yaw, distance, (wide, deep, high), turn, seed, triangles
BLOCKS = ((-83, 4.5, (2.6, 2.1, 2.5), .4, 21, 4200), (-98, 6.4, (3.4, 2.4, 1.7), 1.2, 22, 2400), (-71, 5.6, (1.2, .9, .7), 2.1, 23, 1100), (-109, 4.1, (1.0, .8, .55), .3, 24, 900),
          (55, 5.2, (.95, .8, .6), 1.6, 25, 900), (97, 6.3, (2.6, 2.0, 1.55), 2.5, 26, 2200), (112, 4.4, (1.2, 1.0, .8), .8, 27, 1100), (129, 7.6, (3.2, 2.3, 2.1), 1.9, 28, 2200),
          (-134, 4.7, (1.5, 1.2, 1.0), 1.0, 29, 1300), (171, 10.5, (3.0, 2.4, 1.9), .2, 30, 1500), (-160, 12., (4.0, 2.6, 2.6), 2.8, 31, 1600), (8.5, 8.0, (.8, .6, .42), .6, 32, 600))

land.PITS = []
land.LEVEL = 0.
land.BANDS["mercury"] = ((.3, 34000, 1), (2.5, 24, 2.6), (430, 1500, 2.6), (6000, 26000, 3))
land.EXPOSURE = 1.38


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def inside(x, y, away=None):
    """How far a place is from the shore, in metres. Above 0 is lava."""
    away = np.hypot(x, y) if away is None else away
    edge = WIDE - np.hypot(x - MIDDLE[0], y - MIDDLE[1])
    edge = edge + 2.2 * fbm(x, y, 9, 4, .5, seed=31) + .55 * fbm(x, y, 1.7, 4, .55, seed=32) + 14 * fbm(x, y, 48, 4, .5, seed=33) * smooth(14, 70, away) + 60 * fbm(x, y, 210, 5, .5, seed=34) * smooth(40, 260, away)
    edge = np.maximum(edge, -900.)
    for i, (yaw, far_, wide, _) in enumerate(ISLANDS):
        cx, cy = at_flat(yaw, far_)
        around = np.hypot((x - cx) / 1.5, y - cy) - wide * (1 + .55 * fbm(x, y, wide * 1.1, 5, .55, seed=40 + i))
        edge = np.minimum(edge, around)
    return edge


FISSURE = ((-9.5, 8.6), (-6.4, 7.0), (-3.4, 6.6), (-1.0, 5.7), (1.6, 6.1), (3.6, 5.3), (5.6, 5.9), (7.8, 7.6))  # A crack in the ground, along the shore


def fissure(x, y):
    """The distance to the crack, in half widths. It is widest in the middle."""
    px, py = x + .16 * fbm(x, y, .8, 4, .6, seed=81), y + .16 * fbm(x, y, .8, 4, .6, seed=82)
    out = np.full(np.shape(x), 99., np.float32)
    for (ax, ay), (cx, cy) in zip(FISSURE, FISSURE[1:]):
        t = np.clip(((px - ax) * (cx - ax) + (py - ay) * (cy - ay)) / ((cx - ax) ** 2 + (cy - ay) ** 2), 0, 1)
        out = np.minimum(out, np.hypot(px - ax - t * (cx - ax), py - ay - t * (cy - ay)))
    return out / (.045 + .085 * np.exp(-((x - .3) / 4.6) ** 2))


def way_to_flow(x, y):
    """The distance to the middle of the tongue of lava, how wide it is there, and how far along it."""
    near, wide, along, total = np.full(np.shape(x), 99., np.float32), np.ones(np.shape(x), np.float32), np.zeros(np.shape(x), np.float32), 0.
    for i, (p, q) in enumerate(zip(FLOW, FLOW[1:])):
        way = np.array(q) - np.array(p)
        long = math.hypot(*way)
        t = np.clip(((x - p[0]) * way[0] + (y - p[1]) * way[1]) / long ** 2, 0, 1)
        d = np.hypot(x - p[0] - t * way[0], y - p[1] - t * way[1])
        nearer = d < near
        near, along = np.where(nearer, d, near), np.where(nearer, total + t * long, along)
        total += long
    return near, 1.55 + .35 * np.sin(along * .55 + 1) + .22 * np.sin(along * 1.3), along


def mountain(x, y, yaw, away, wide, deep, high, turn, seed):
    """The mountains of Io are no volcanoes, but blocks of the crust that were pushed up: a steep wall on one side, a long slope on the other.
    turn: 0 = the wall looks at the player."""
    cx, cy = at_flat(yaw, away)
    a = math.radians(-yaw + turn)
    dx, dy = x - cx, y - cy
    u, v = (dx * math.cos(a) + dy * math.sin(a)) / wide, (-dx * math.sin(a) + dy * math.cos(a)) / deep
    return only((np.abs(u) < 1.45) & (np.abs(v) < 1.6), lambda x, y, u, v: block(x, y, u, v, wide, deep, high, seed), x, y, u, v)


def block(x, y, u, v, wide, deep, high, seed):
    u = u + .17 * fbm(x, y, wide * .62, 4, .55, seed=seed) + .05 * fbm(x, y, wide * .13, 5, .6, seed=seed + 4)
    v = v + .20 * fbm(x, y, wide * .70, 4, .55, seed=seed + 5) + .07 * fbm(x, y, wide * .16, 5, .6, seed=seed + 6)
    crest = np.clip(1 - np.abs(u) ** 2.3, 0, 1) * (.74 + .62 * fbm(x, y, wide * .42, 3, .5, seed=seed + 7))
    # The wall has deep grooves of slides. The slope behind it is the old ground, tilted, with cracks along it
    grooves = fbm(u * wide / (wide * .11), v * deep / (wide * .55), 1., 5, .58, True, seed=seed + 1)
    front = (v + .98 - .10 * grooves) / .40
    back = 1 - ((v + .58) / 1.52)
    roof = np.minimum(front, np.maximum(back, 0) ** .9)
    h = high * np.minimum(np.clip(roof, 0, 1.2), 1.15 * crest + .10 * roof) * (crest > 0)
    rough = high * smooth(.0, .12, h / high) * (.11 * fbm(x, y, wide * .24, 8, .57, True, seed=seed + 2) + .05 * fbm(u * 9, v * 2.2, 1., 4, .6, seed=seed + 3))
    return np.maximum(h + rough, 0)


MOUNTAINS = ((-36, 15500, 4300, 3000, 2350, 18, 51), (-14, 23500, 4200, 3300, 1650, -20, 53), (55, 14000, 4700, 2900, 2550, -14, 55), (92, 19000, 5200, 3600, 2300, 24, 57), (141, 12500, 3700, 2600, 1750, 8, 59),
             (-172, 21000, 6000, 3800, 2500, -28, 61), (-126, 16500, 4800, 3200, 1900, 15, 63), (-84, 22500, 5600, 3400, 2900, -10, 65), (21, 25500, 3500, 3000, 1500, 30, 67))


def only(where, make, *values):
    """make(...) for the points where it matters. Everywhere else 0. That saves most of the time."""
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def crust(x, y, lake, away):
    """The ground close by: sulphur and frost that cracked in plates, like dry mud, and bare old lava."""
    wx, wy = x + .16 * fbm(x, y, .9, 4, seed=4), y + .16 * fbm(x, y, .9, 4, seed=5)
    edge, own = land.cells(wx, wy * 1.1, 1.05, 3)
    small, tiny = land.cells(wx + .1 * fbm(x, y, .3, 3, seed=6), wy, .31, 5)
    plate = smooth(.0, .055, edge) * (.030 + .055 * own[..., 0]) + .010 * smooth(0, .02, small) * tiny[..., 1]
    plate = plate + (own[..., 1] - .5) * .05 * np.clip(edge / .4, 0, 1)
    rough = .042 * fbm(x, y, 1.1, 6, .58, seed=8) + .055 * fbm(x, y, .42, 5, .6, True, seed=9)
    old = bare(x, y, lake)
    return (((1 - old) * plate + old * rough) * (.25 + .75 * smooth(1.5, 4.2, away)) + .012 * fbm(x, y, .16, 4, .6, seed=10)) * smooth(160, 25, away)


def bare(x, y, lake):
    """Where the old lava shows. More of it near the shore."""
    return smooth(-.10, .16, fbm(x, y, 6.5, 4, .55, seed=7) + .30 * smooth(9, 0, -lake) * smooth(2, -3, lake) - .10)


def tongue(x, y):
    """Fresh lava behind the player: how high it is, how hot, and whether it is there. It has a round edge, and ropes in its skin that lie
    across the way that it went."""
    flow, breadth, along = way_to_flow(x, y)
    q = flow / (breadth * (1 + .24 * fbm(x, y, 1.1, 4, .55, seed=20)))
    body = np.sqrt(np.clip(1 - np.clip(q, 0, 1) ** 2.6, 0, 1))
    bow = along * 1.0 - 1.9 * np.clip(1 - q, 0, 1) ** .7 + .30 * fbm(x, y, .8, 4, .55, seed=21)
    ropes = (np.abs(np.sin(bow * 8.3 + 1.3 * fbm(x, y, 1.6, 3, seed=22))) ** .7 - .5) * .062 + .022 * fbm(x, y, .17, 4, .6, seed=23)
    lobe = .30 + .14 * fbm(x, y, 1.9, 3, seed=24)
    hot = np.exp(-((q - .97) / .05) ** 2) * smooth(-.10, .16, fbm(x, y, 1.3, 3, seed=25)) + .85 * smooth(.050, .008, np.abs(fbm(x, y, 1.7, 4, .55, seed=26))) * (q < .93) * smooth(-.04, .14, fbm(x, y, 2.6, 3, seed=27))
    return np.stack([body * (lobe + ropes) - .05 * hot * (q < 1.05), hot * (q < 1.2), smooth(1.02, .94, q), body > .05], -1)


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    lake = inside(x, y, away)
    near, here = away < 165, away < 26
    old = only(near, bare, x, y, lake)
    z = only(near, crust, x, y, lake, away)
    z = z + .30 * only(near, lambda x, y: fbm(x, y, 7.5, 5, .5, seed=11), x, y) * smooth(2.5, 9, away) * smooth(160, 100, away) + 1.7 * fbm(x, y, 60, 6, .5, seed=12) * smooth(9, 90, away) + 16 * fbm(x, y, 900, 6, .5, seed=13) * smooth(150, 1200, away)

    # The far side of the crater: a wall with ledges of old floods of lava, and pieces that slid down
    def cliff(x, y, lake):
        back = smooth(-.55, .22, (y - MIDDLE[1]) / WIDE + .12 * fbm(x, y, 260, 3, seed=14))
        climb = np.clip((np.maximum(-lake, 0) - 6) / (165 + 70 * fbm(x, y, 170, 4, seed=15)), 0, 1) * smooth(500, 900, y + 900 * smooth(300, 520, np.abs(x)) + 420)
        steps = climb * 6 + .5 * fbm(x, y, 120, 4, .5, seed=16)
        ledge = (np.floor(steps) + smooth(.12, .80, steps % 1)) / 6
        return np.stack([118 * back * np.clip(.75 * ledge + .25 * climb, 0, 1.1) * (1 + .10 * fbm(x, y, 40, 6, .6, True, seed=17)), np.clip(back * climb * 1.6, 0, 1)], -1)
    behind = (lake < -5) & (away > 150)
    wall = np.zeros((*np.shape(x), 2), np.float32)
    if np.any(behind):
        wall[behind] = cliff(x[behind], y[behind], lake[behind])
    z = z + wall[..., 0]
    # The shore: a broken step of a few metres. Under the lava it goes on
    shore = lake > -1.7

    def step(z, x, y, lake, away):
        cut = smooth(-1.05, .35, lake + .35 * fbm(x, y, 1.3, 4, .6, True, seed=18) * smooth(120, 12, away))
        return z * (1 - cut) + cut * (LAKE - .1 + .55 * smooth(.95, .35, cut) * fbm(x, y, .8, 5, .6, True, seed=19)) - 7 * smooth(.35, 3.2, lake)
    if np.any(shore):
        z[shore] = step(z[shore], x[shore], y[shore], lake[shore], away[shore])
    for i, (yaw, far_, wide, high) in enumerate(ISLANDS):
        cx, cy = at_flat(yaw, far_)
        q = np.hypot((x - cx) / 1.5, y - cy) / wide
        part = q < 2.3
        if np.any(part):
            q, px, py = q[part], x[part], y[part]
            top = smooth(1.55, .35, q) * high * (.85 + .55 * fbm(px, py, wide * .9, 4, .5, seed=70 + i) + .16 * fbm(px, py, wide * .24, 6, .6, True, seed=75 + i))
            there = smooth(2.3, 1.9, q)
            z[part] = z[part] * (1 - there) + there * (LAKE - .3 * high + 1.25 * top - 5 * smooth(1.3, 1.9, q))
    lava = np.zeros((*np.shape(x), 4), np.float32)
    if np.any(here):
        lava[here] = tongue(x[here], y[here])
    crack = np.full(np.shape(x), 99., np.float32)
    if np.any(here):
        crack[here] = fissure(x[here], y[here])
    split = smooth(1.35, .35, crack)
    z = z + lava[..., 0] - .42 * split * smooth(8., 1., np.abs(x - .5) - 1.) + .05 * np.exp(-((crack - 2.2) / 1.0) ** 2)
    hot = np.maximum(lava[..., 1], 1.3 * smooth(1.32, .78, crack))
    for spec in MOUNTAINS:
        z = z + mountain(x, y, *spec)
    # Around the hole where the gas comes out, the ground bulges
    vx, vy = at_flat(*VENT)
    d = np.hypot(x - vx, y - vy)
    z = z + .34 * np.exp(-(d / .85) ** 2) - .62 * np.exp(-(d / .20) ** 4)
    frost = np.clip(.5 + 1.5 * only(near, lambda x, y: fbm(x, y, 3.4, 5, .55, seed=28), x, y) + .9 * fbm(x, y, 46, 5, .5, seed=29) - .4 * smooth(-14, 0, lake), 0, 1)
    dark = np.maximum(np.maximum(old * smooth(160, 25, away), smooth(-1.7, -.6, lake) * smooth(500, 60, away)), lava[..., 2])
    red = np.maximum(np.exp(-(d / 1.05) ** 2) * .9, only(near, lambda x, y, lake: smooth(.75, .1, np.abs(lake + 6 + 3 * fbm(x, y, 9, 4, seed=30)) / 9), x, y, lake) * smooth(160, 20, away) * .55)
    high = np.clip((z - 150) / 700, 0, 1)
    number = lambda v: np.asarray(v, np.float32)
    # Moons are round: what is far away sinks behind the horizon
    return z - FLOOR - b.BELOW - away ** 2 / (2 * 1.821e6), {"frost": number(frost), "dark": number(np.clip(dark, 0, 1)), "red": number(np.clip(red, 0, 1)), "hot": number(np.clip(hot, 0, 1.3)), "high": number(high),
                                                           "rope": number(lava[..., 3]), "wall": number(wall[..., 1] * smooth(2100, 1300, away)), "lake": number(np.clip(lake, -30, 30))}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW
SURFACE = LAKE - FLOOR - b.BELOW  # Of the lava, as high as the ground is counted


def sky():
    def colour(d, up, yaw):
        """Black. Jupiter hangs in it as a real ball."""
        turn = np.degrees(np.arccos(np.clip(d @ land.direction(*SUN[:2]), -1, 1)))
        c = np.array([1, .97, .92]) * (60 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .03, turn) + .55 * np.exp(-turn / .55) + .03 * np.exp(-turn / 3.2))[..., None]
        for (y, p), size, tint, power in MOONS:  # Other moons of Jupiter, as small discs
            c = c + moon(d, y, p, size, tint, power)
        return c
    b.sky_picture(colour, 1., SUN)
    for name, way, power, tint in (("Jupiter", JUPITER[:2], .34, (1, .90, .76)), ("Back", (SUN[0] + 165, 50), .12, (1, .94, .80))):  # Jupiter is large and bright, so nothing is ever really dark
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.use_shadow, light.angle = power, tint, name == "Jupiter", math.radians(19)
        made = bpy.data.objects.new(name, light)
        made.rotation_euler = Vector(-land.direction(*way)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)


MOONS = (((-17., 25.), .72, (.96, .95, .92), .85), ((58., 14.), .45, (.70, .64, .56), .55))  # Europa and Ganymede


def moon(d, yaw, pitch, size, tint, power):
    middle, sun = land.direction(yaw, pitch), land.direction(*SUN[:2])
    side = np.cross(middle, (0, 0, 1.))
    side /= np.linalg.norm(side)
    up = np.cross(side, middle)
    u, v = d @ side / math.radians(size / 2), d @ up / math.radians(size / 2)
    r2 = u * u + v * v
    out = np.sqrt(np.clip(1 - r2, 0, 1))
    light = np.clip(u * (sun @ side) + v * (sun @ up) - out * (sun @ middle), 0, 1) ** .7
    return np.array(tint) * (light * power * smooth(1.10, .92, np.sqrt(r2)) * (d @ middle > 0) * (1 + .25 * np.sin(u * 5 + v * 3) * np.sin(v * 7 - u * 2)))[..., None]


# --- What it is made of --------------------------------------------------------------------------------------------------
def heat(n, amount):
    """The colour of something that glows, from dark red to yellow."""
    c = n.mix(n.step(amount, .0, .45), (0, 0, 0), (.62, .028, .004))
    c = n.mix(n.step(amount, .35, .80), c, (1.0, .165, .018))
    return n.mix(n.step(amount, .75, 1.25), c, (1.0, .52, .12))


SOURCES = ("Lake", "Chimneys", "Crack", "Tongue")  # What gives light, each with its own switch in the materials, for the picture of the light


def switch(n, source, colour):
    """A colour that is only there when this source burns."""
    made = n.add("ShaderNodeValue")
    made.label = source
    made.outputs[0].default_value = 1.
    return n.mix(made.outputs[0], (0, 0, 0), colour)


def soil(n):
    p = n.place()
    frost, dark, red, hot, high, wall, rope = (n.number(name) for name in ("frost", "dark", "red", "hot", "high", "wall", "rope"))
    grit, dirt, wide = n.noise(p, 78, 8, .70), n.noise(p, 5.5, 8, .6), n.noise(p, .19, 8, .6)
    c = n.mix(n.step(wide, .30, .70), rgb("d9ba5c"), rgb("efdf9c"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .011, 9, .62), .40, .62), .60), c, rgb("d19a45"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .031, 8, .6), .54, .70), .45), c, rgb("b9b983"))  # Sulphur on lava turns green
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .50, .80), .40), c, rgb("f6edc4"))
    white = n.step(n.math("ADD", frost, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .9)), .50, .74)
    c = n.mix(n.math("MULTIPLY", white, .90), c, rgb("f6f3e9"))
    c = n.mix(n.math("MULTIPLY", red, n.step(dirt, .25, .65)), c, rgb("b9552a"))
    # The mountains: grey and yellow, in layers, with white frost that slid down
    layers = n.noise(p, .0030, 7, .62, (.45, .6, 1.7))
    slope = n.mix(n.step(layers, .36, .62), rgb("b39c6c"), rgb("e4d5a8"))
    slope = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .0019, 9, .66), .50, .64), .7), slope, rgb("957850"))
    slope = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .0060, 8, .64), .55, .70), .6), slope, rgb("f7f2e4"))
    c = n.mix(n.step(high, .0, .35), c, slope)
    # The wall behind the lake: floods of black lava on top of each other, with sulphur on the ledges
    lines = n.noise(p, .060, 8, .66, (.22, .22, 2.6))
    rock = n.mix(n.step(lines, .38, .62), rgb("2f2822"), rgb("6b5137"))
    ledges = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", n.noise(p, .09, 6, .6), .35)), .92, 1.12)
    c = n.mix(n.step(wall, .02, .22), c, n.mix(ledges, rock, rgb("cfae55")))
    # Bare lava
    lava = n.mix(n.step(dirt, .35, .7), rgb("241f1d"), rgb("463b34"))
    lava = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 17, 6, .62), .56, .68), .5), lava, rgb("8d7440"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), 1.12, 1.30)
    lava = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", dust, .62), n.math("SUBTRACT", 1., rope)), lava, rgb("c9a549"))
    c = n.mix(n.step(n.math("ADD", dark, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .55)), .42, .66), c, lava)
    c = n.mix(n.math("MULTIPLY", n.step(grit, .57, .72), .30), c, rgb("5e4a26"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.5)), .013)
    fine = n.noise(p, 11, 6, .62)
    glow = n.math("MULTIPLY", n.step(n.math("ADD", hot, n.math("MULTIPLY", n.math("SUBTRACT", fine, .5), 1.5)), .30, 1.10), n.math("ADD", .55, n.math("MULTIPLY", grit, .6)))
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    behind = n.step(split.outputs[1], -2.4, -2.6)  # The tongue of lava lies behind the player, the crack in front of them
    lit = heat(n, glow)
    land.finish(n, c, .93, up, n.mix(behind, switch(n, "Crack", lit), switch(n, "Tongue", lit)), LIT[0])


LIT = [2.4]  # How bright the lava is


def molten(n):
    """The lake as it is when nothing happens: a black skin in plates, with fire in the cracks, and a hot ring along the shore, where the skin breaks
    against the rocks. The spacecraft Juno saw such rings in 2024."""
    p = n.place()
    bent = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bent.inputs[0], p)
    twist = n.add("ShaderNodeTexNoise")
    n.put(twist.inputs["Vector"], p)
    twist.inputs["Scale"].default_value = .16
    much = n.add("ShaderNodeVectorMath", operation="SCALE")
    n.put(much.inputs[0], twist.outputs["Color"])
    much.inputs["Scale"].default_value = 5.
    n.put(bent.inputs[1], much.outputs[0])
    seams = []
    for scale, wide in ((.085, .055), (.34, .05)):
        cell = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
        n.put(cell.inputs["Vector"], bent.outputs[0])
        cell.inputs["Scale"].default_value = scale
        seams.append(n.math("SUBTRACT", 1., n.step(cell.outputs["Distance"], .0, wide)))
    grit, open_ = n.noise(p, 1.3, 7, .65), n.noise(p, .045, 4, .55)
    ring = n.math("SUBTRACT", 1., n.step(n.math("ADD", n.number("lake"), n.math("MULTIPLY", n.math("SUBTRACT", grit, .5), 1.8)), .2, 1.9))
    fire = n.math("MAXIMUM", n.math("MULTIPLY", seams[0], n.math("ADD", .45, n.math("MULTIPLY", open_, .75))), n.math("MULTIPLY", seams[1], n.math("MULTIPLY", n.step(open_, .42, .70), .85)))
    fire = n.math("MAXIMUM", fire, ring)
    crust = n.mix(n.step(grit, .35, .70), rgb("1c1816"), rgb("3a312c"))
    crust = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .11, 7, .6), .55, .70), .5), crust, rgb("7a6438"))
    land.finish(n, crust, .55, n.bump(grit, .12), switch(n, "Lake", heat(n, n.math("MULTIPLY", fire, 1.05))), LIT[0])


def lake_sheet():
    """The surface of the lava: a net of rings around the player, only where there is lava."""
    turns, rows = (900, 420) if b.FINE else (520, 240)
    yaw, away = np.radians(np.linspace(-88, 88, turns)), np.exp(np.linspace(math.log(6.5), math.log(1500), rows))
    x, y = np.outer(away, np.sin(yaw)), np.outer(away, np.cos(yaw))
    deep = inside(x, y)
    points = np.stack([x, y, np.full(x.shape, SURFACE) - (x * x + y * y) / (2 * 1.821e6)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns - 1), indexing="ij")
    k = lambda a, c: (a * turns + c)
    quads = np.stack([k(i, j), k(i, j + 1), k(i + 1, j + 1), k(i + 1, j)], -1)
    there = np.maximum.reduce([deep[:-1, :-1], deep[1:, :-1], deep[:-1, 1:], deep[1:, 1:]]) > -.6
    mesh = bpy.data.meshes.new("Lake")
    mesh.from_pydata([tuple(p) for p in points], [], [tuple(int(v) for v in q) for q in quads[there]])
    mesh.attributes.new("lake", "FLOAT", "POINT").data.foreach_set("value", np.clip(deep, -30, 30).astype(np.float32).ravel())
    mesh.materials.append(paint("Molten", molten))
    return b.put("Lake", b.rounded(mesh))


AIR = ("Lake",)  # It gets no shape: the game lays its own moving lake there


def basalt(n):
    """Old lava, with holes of gas in it. Sulphur and frost lie on top."""
    p = n.local()
    grit, dirt = n.noise(p, 30, 8, .7), n.noise(p, 4.4, 8, .62)
    lines = n.noise(p, 1.7, 6, .66, (.35, .35, 3.4))
    c = n.mix(n.step(lines, .36, .64), rgb("2b2522"), rgb("5a4a3f"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .52, .74), .55), c, rgb("7b5a34"))
    holes = n.step(n.noise(p, 44, 2, .5), .63, .72)
    c = n.mix(n.math("MULTIPLY", holes, .6), c, rgb("17120f"))
    top = n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .95))
    c = n.mix(n.math("MULTIPLY", n.step(top, .42, .78), .90), c, n.mix(n.step(n.noise(p, 2.1, 5, .6), .42, .60), rgb("d3ae4b"), rgb("ede7d2")))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 1.4, 6, .6), .58, .70), .45), c, rgb("a4602a"))
    land.finish(n, c, .9, n.bump(n.math("SUBTRACT", grit, holes), .022, n.bump(dirt, .07)))


def gravel(n):
    p, own = n.local(), n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    c = n.mix(n.step(dirt, .3, .7), rgb("352c28"), rgb("62503f"))
    c = n.mix(n.step(own, .55, .80), c, rgb("b9943f"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .75, 1.15), .85), c, rgb("d8bd69"))
    land.finish(n, c, .9, n.bump(grit, .035, n.bump(dirt, .09)))


def splash(n):
    """A chimney of drops of lava that stuck together. Its mouth is hot, and yellow and red sulphur grew around it."""
    p = n.local()
    grit, dirt = n.noise(p, 30, 8, .7), n.noise(p, 5, 7, .6)
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    tall = n.math("DIVIDE", split.outputs[2], n.number("tall"))
    c = n.mix(n.step(dirt, .3, .7), rgb("2a2320"), rgb("54453b"))
    ring = n.math("MULTIPLY", n.step(n.math("ADD", tall, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .5)), .62, .86), .95)
    c = n.mix(ring, c, n.mix(n.step(n.noise(p, 7, 4, .6), .40, .60), rgb("d9ab35"), rgb("b2521f")))
    top = n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .9))
    c = n.mix(n.math("MULTIPLY", n.step(top, .45, .8), .8), c, rgb("e2cd86"))
    land.finish(n, c, .85, n.bump(grit, .02, n.bump(dirt, .06)), switch(n, "Chimneys", heat(n, n.math("MULTIPLY", n.number("fire"), n.math("ADD", .75, n.math("MULTIPLY", dirt, .8))))), LIT[0] * 1.3)


def chimney(name, yaw, away, high, foot, seed):
    """Round, a bit crooked, and built of drops that ran down and got stiff."""
    r = b.random.Random(seed)
    turns, rows = (260, 190) if b.FINE else (130, 95)
    a, t = np.meshgrid(np.arange(turns) / turns * 2 * np.pi, np.linspace(0, 1, rows))
    inner = t > .80  # The last part goes down again, inside the mouth
    tt = np.where(inner, 1 - (t - .80) / .20 * .55, t / .80)
    mouth = .15 * foot + .05
    wide = mouth + (foot - mouth) * (1 - np.clip(tt, 0, 1)) ** 1.55 + .30 * foot * np.exp(-tt / .10)
    wide = np.where(inner, mouth * (.86 - .35 * (1 - tt)), wide)
    ca, sa = np.cos(a), np.sin(a)
    lumps = fbm((ca * 2.2 + seed) * 9, (sa * 2.2 + tt * high * 2.6) * 9, 8., 4, .55, seed=seed) * .30 + fbm((ca * 5 + seed) * 9, (sa * 5 + tt * high * 4.5) * 9, 9., 4, .6, True, seed=seed + 1) * .16
    drips = np.abs(np.sin(a * 7 + 2.2 * np.sin(tt * 4 + seed) + 3 * fbm(ca * 20 + seed, sa * 20, 14., 3, seed=seed + 2))) ** 1.6 * .11 * smooth(1.0, .75, tt)
    wide = wide * (1 + (lumps + drips) * np.where(inner, .4, 1))
    z = tt * high * (1 + .05 * np.sin(a * 2 + seed)) + np.where(inner, 0, .05 * lumps * high)
    lean = (r.uniform(-.16, .16), r.uniform(-.10, .10))
    px, py = ca * wide + lean[0] * high * tt ** 1.6, sa * wide + lean[1] * high * tt ** 1.6
    points = np.stack([px, py, z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(p) for p in points], [], [tuple(int(v) for v in q) for q in quads] + [tuple(int((rows - 1) * turns + v) for v in range(turns))])
    for label, values in (("tall", np.full(len(points), high)), ("fire", (np.clip((t - .775) / .06, 0, 1)).ravel())):
        mesh.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", values.astype(np.float32))
    mesh.materials.append(b.bpy.data.materials.get("Splash") or paint("Splash", splash))
    x, y = at_flat(yaw, away)
    made = far.stand(name, b.rounded(mesh), x, y, r.uniform(0, 6.283), .12, 2600 if away < 8 else 1500)
    top = Vector((lean[0] * high, lean[1] * high, high * .96))
    top.rotate(made.rotation_euler)
    b.lamp(name + "Fire", (made.location.x + top.x, made.location.y + top.y, made.location.z + top.z), 9 * foot ** 2, (1, .22, .03), mouth * .5)
    return made, made.location + top


def crystals():
    """Needles of sulphur around the hole where the gas comes out."""
    def yellow(n):
        p = n.local()
        c = n.mix(n.step(n.noise(p, 9, 4, .6), .35, .65), rgb("e6b91f"), rgb("f3e07a"))
        c = n.mix(n.math("MULTIPLY", n.number("red"), .9), c, rgb("b84417"))
        land.finish(n, c, .35, n.bump(n.noise(p, 60, 4, .6), .004))
    r, points, faces, warm = b.random.Random(12), [], [], []
    x, y = at_flat(*VENT)
    for cluster in range(64):
        away = .20 + .98 * r.random() ** 1.35
        turn, big = r.uniform(0, 6.283), r.uniform(.55, 1.25) * (1.25 - .55 * away)
        cx, cy = x + away * math.cos(turn), y + away * math.sin(turn)
        for _ in range(r.randint(7, 17)):
            a, out = r.uniform(0, 6.283), r.random()
            px, py = cx + .055 * big * out * math.cos(a), cy + .055 * big * out * math.sin(a)
            long, thick = r.uniform(.11, .27) * big * (1.1 - .5 * out), r.uniform(.008, .019) * big
            way = Vector((math.cos(a) * out * 1.1 + r.gauss(0, .16) + .3 * math.cos(turn), math.sin(a) * out * 1.1 + r.gauss(0, .16) + .3 * math.sin(turn), 1.)).normalized()
            side = way.orthogonal().normalized()
            up = way.cross(side)
            root, start = Vector((px, py, float(b.level(px, py)[0]) - .02)), len(points)
            for h, w in ((0, .8), (.74, 1.), (1., .06)):
                points += [root + way * long * h + (side * math.cos(t) + up * math.sin(t)) * thick * w for t in (0, 1.2566, 2.5133, 3.77, 5.0265)]
            faces += [(start + m * 5 + k, start + m * 5 + (k + 1) % 5, start + m * 5 + 5 + (k + 1) % 5, start + m * 5 + 5 + k) for m in (0, 1) for k in range(5)]
            warm += [max(0., 1 - away / .46) * r.random()] * 15
    mesh = bpy.data.meshes.new("Crystals")
    mesh.from_pydata([tuple(p) for p in points], [], faces)
    mesh.attributes.new("red", "FLOAT", "POINT").data.foreach_set("value", np.array(warm, np.float32))
    mesh.materials.append(paint("Sulphur", yellow))
    made = b.put("Crystals", mesh, near=True)
    made["faces"] = 5200
    b.lamp("VentFire", at(VENT[0], VENT[1], -.10), 1.6, (1, .20, .03), .05)


def stones_close():
    skin_, detail = paint("Basalt", basalt), 7 if b.FINE else 6
    for yaw, away, size, turn, seed, faces in BLOCKS:
        mesh = far.boulder(f"Block{seed}", seed, size, detail if away < 5 and size[0] > 1.5 else 6 if away < 8 else 5, slices=17)
        mesh.materials.append(skin_)
        far.stand(f"Block{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .16, faces)


def build():
    lake_sheet()
    stones = [land.rock(i, 5) for i in range(10)]
    clear = [(0, 0, 1.8), (*at_flat(*VENT), 1.25)] + [(*at_flat(yaw, away), max(size[:2]) * .55) for yaw, away, size, *_ in BLOCKS] + [(*at_flat(yaw, away), foot * 1.25) for yaw, away, _, foot, _ in CHIMNEYS]

    def keep(px, py, s):
        yaw = np.degrees(np.arctan2(px, py))
        in_view = (np.abs(yaw) < 33) & (np.hypot(px, py) < 12)
        flow, breadth, _ = way_to_flow(px, py)
        dry = (inside(px, py) < -.8) & (flow > breadth * 1.15)
        return np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & dry & ((s < .09) | ~in_view) & (s < .004 + .012 * np.hypot(px, py) ** 1.25)
    land.scatter(stones, paint("stone", gravel), 1900, .022, 1.2, 600, 11, keep=keep)
    count = len(land.NEAR)
    pebbles = [mesh.copy() for mesh in stones[:6]]
    for mesh in pebbles:
        mesh.materials.clear()
    land.scatter(pebbles, paint("pebble", gravel), 2600, .008, .05, 14, 0, sink=.12, keep=keep, smallest=.0035)
    rubble = [mesh.copy() for mesh in stones[:5]]
    for mesh in rubble:
        mesh.materials.clear()
    shore = lambda px, py, s: (np.hypot(px, py) > 9) & (inside(px, py) < .6) & (inside(px, py) > -9) & (s < .035 * np.hypot(px, py))
    land.scatter(rubble, paint("rubble", gravel), 9000, .10, 4., 900, 0, keep=shore, smallest=.003)  # Along the lake
    del land.NEAR[count:]
    stones_close()
    crystals()
    fires = [chimney(f"Chimney{i}", *spec)[1] for i, spec in enumerate(CHIMNEYS)]
    places(fires)


def places(fires):
    """For Unity: where things are, measured from the eyes of the painter, with y up."""
    unity = lambda p: [round(float(v), 4) for v in (p[0], p[2] - land.EYE, p[1])]
    out = {"jupiter": [round(float(v), 5) for v in land.direction(*JUPITER[:2])[[0, 2, 1]]], "sun": [round(float(v), 5) for v in land.direction(*SUN[:2])[[0, 2, 1]]],
           "fires": [unity(p) for p in fires], "vent": unity(at(*VENT)), "lake": round(SURFACE - land.EYE, 4)}
    # The surface of the lake for the game: rings around the player, with for every point how far from the shore it is
    turns, rows = 110, 44
    yaws = np.radians(np.linspace(-86, 86, turns))
    aways = np.exp(np.linspace(math.log(7.0), math.log(1150), rows))
    x, y = np.outer(aways, np.sin(yaws)), np.outer(aways, np.cos(yaws))
    out["sheet"] = {"columns": turns, "rows": rows, "points": np.round(np.stack([x, np.full(x.shape, SURFACE - land.EYE), y], -1), 3).ravel().tolist(), "shore": np.round(np.clip(inside(x, y), -20, 60), 2).ravel().tolist()}
    with open(os.path.join(b.OUT, "Io_places.json"), "w") as f:
        json.dump(out, f)


BRIGHTEST = 1.  # In the picture of the light: as bright as white paper in the sun


def glow():
    """Only the light of the lava, of each source apart: the lake, the chimneys, the crack along the shore, and the tongue of lava behind the player."""
    scene = bpy.context.scene
    for made in bpy.data.objects:
        if made.type == "LIGHT" and made.data.type == "SUN":
            made.hide_render = True
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            for link in list(node.inputs[1].links):
                scene.world.node_tree.links.remove(link)
            node.inputs[1].default_value = 0
    layers = []
    for source in SOURCES:
        for material in bpy.data.materials:
            for node in material.node_tree.nodes if material.use_nodes else ():
                if node.label in SOURCES:
                    node.outputs[0].default_value = float(node.label == source)
        for made in bpy.data.objects:
            if made.name.endswith("Fire"):
                made.hide_render = source != "Chimneys"
        layers.append(b.read_back().max(-1))
    # Where you see the lake, without the things close by: the game lays its own lake there
    for node in [node for material in bpy.data.materials if material.use_nodes for node in material.node_tree.nodes if node.label in SOURCES]:
        node.outputs[0].default_value = 0
    white = b.paint("White", lambda n: n.put(n.add("ShaderNodeOutputMaterial").inputs[0], n.add("ShaderNodeEmission").outputs[0]))
    bpy.data.objects["Lake"].data.materials[0] = white
    for made in bpy.data.objects:
        if made.name.endswith("Fire"):
            made.hide_render = True
    for thing in land.NEAR:
        thing.visible_camera = False
    scene.cycles.max_bounces = 0
    seen = np.clip(b.read_back()[..., 0], 0, 1)
    with open(os.path.join(b.OUT, "Io_lake.ppm"), "wb") as f:
        f.write(f"P6\n{seen.shape[1]} {seen.shape[0]}\n255\n".encode() + (np.repeat(seen[..., None], 3, 2) * 255 + .5).astype(np.uint8).tobytes())
    return layers


far.install()
