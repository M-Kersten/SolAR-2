"""Iapetus, the moon of Saturn that is half black and half white: a plain at its equator, where black and white meet. build_stops.py of the trips from
Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Iapetus 8192 96 OUT
Black dust from another moon, Phoebe, falls on one side of Iapetus. Black gets warm in the Sun, so there the ice slowly turns into gas and leaves, and
it freezes again where it is cold. So white gets whiter, black gets blacker, and there is no grey: the border between them is sharp.
Along the equator runs a ridge of mountains of 13 km high and more. Nobody knows for sure how it got there.
The player looks to the south-east. So east is at yaw -45, where Saturn stands, and the ridge runs along the horizon from there to the right.
The sky is black here: paint_saturn.cpp makes the real one, and ready_saturn.py puts them together."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import build_stops as b
import far_tools as far
from build_stops import land, paint, rgb, smooth, fbm

SUN = (117, 25, .06, 5.2, (1, .985, .955))   # In the west
SATURN = (-38, 27)
MOON_RADIUS = 734.5e3
SPOT = (4.5, 3.05, 1.45)   # Where the player sprinkles dust: yaw, distance, and how far the white ice goes around it
RIDGE = (45, 35000, 19500, 13800)   # Yaw and distance of its crest where it is closest, half as wide, and height
# Blocks of ice: yaw, distance, (wide, deep, high), turn, seed, triangles
BLOCKS = ((-58, 5.6, (1.5, 1.2, .95), .5, 61, 1500), (-84, 6.6, (2.6, 2.0, 1.8), 1.4, 62, 2200), (-120, 5.4, (1.4, 1.1, .8), 2.4, 63, 1000), (-150, 7.6, (3.0, 2.3, 2.0), .2, 64, 1800), (64, 6.4, (1.7, 1.3, 1.1), 1.7, 65, 1300), (88, 5.2, (1.1, .9, .6), 2.7, 66, 900),
          (124, 7.2, (2.4, 1.9, 1.5), .9, 67, 1700), (166, 5.8, (1.6, 1.2, 1.0), 2.0, 68, 1100), (-31, 12.5, (1.9, 1.5, 1.2), 1.1, 69, 800), (29, 17, (2.8, 2.2, 1.7), .4, 70, 800), (52, 27, (4.2, 3.4, 2.7), .8, 71, 700), (-48, 24, (3.4, 2.7, 2.3), 1.9, 72, 700))

land.HAZE["mars"] = 1e9
land.BANDS["mars"] = ((.3, 90000, 1), (2.0, 26, 3.4), (120, 1700, 1.7), (13000, 52000, 2.8))
land.EXPOSURE = 1.13


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def only(where, make, *values):
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def pits():
    out, r = [], np.random.default_rng(77)
    for low, high, reach, count in ((.25, 1.6, 45, 150), (1.6, 13, 520, 330), (13, 120, 4200, 330), (120, 1100, 24000, 260)):
        for _ in range(count):
            size = 1 / (1 / low + (1 / high - 1 / low) * r.random())
            away, angle = reach * math.sqrt(r.random()), r.random() * 2 * math.pi
            x, y = away * math.sin(angle), away * math.cos(angle)
            clear = [(0, 0, 2.6), (*at_flat(*SPOT[:2]), SPOT[2])] + [(*at_flat(yaw, far_), max(size_[:2]) * .6) for yaw, far_, size_, *_ in BLOCKS]
            if (size > 160 and away < 5200) or any(math.hypot(x - cx, y - cy) < size * 1.7 + free for cx, cy, free in clear):
                continue
            out.append((x, y, size, .25 + .6 * r.random() ** 1.6))
    return out + [(*at_flat(13, 47), 11.5, .8), (*at_flat(-17, 120), 26, .7), (*at_flat(38, 210), 45, .75), (*at_flat(-3, 560), 95, .6), (*at_flat(-76, 26), 6, .8), (*at_flat(98, 38), 9, .7)]


land.PITS = pits()
land.LEVEL = land.craters(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]


def ridge(x, y):
    """The mountains along the equator: a wall with a sharp crest, and deep valleys that ran out at its foot. In the east it falls apart in separate mountains."""
    yaw, away, wide, high = RIDGE
    nx, ny = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    south, east = x * nx + y * ny, -x * ny + y * nx

    def make(x, y, south, east):
        south = south + 3600 * fbm(x, y, 52000, 3, .5, seed=81) + 900 * fbm(x, y, 9000, 4, .5, seed=82)
        across = np.abs(south - away) / wide
        tops = .80 + .55 * fbm(east, np.zeros_like(east), 23000, 4, .55, seed=83)
        broken = smooth(34000, 88000, east)
        tops = tops * (1 - broken) + broken * np.clip(-.10 + 2.6 * fbm(east, np.zeros_like(east), 17000, 3, .5, seed=84), 0, 1.0)
        wall = np.clip(1 - across, 0, 1)
        gully = fbm(east + 1500 * fbm(x, y, 6000, 3, seed=85), south * .34, 5200, 6, .56, True, seed=86)
        shape = wall ** 1.12 * (1 + .30 * gully * smooth(0, .35, wall)) + .05 * fbm(x, y, 2600, 5, .55, seed=87) * smooth(0, .2, wall)
        return high * np.maximum(shape, 0) * np.clip(tops, 0, 1.45)
    return only((np.abs(south - away) < wide * 1.35), make, x, y, south, east), south


def is_dark(x, y, away, low, slope_to_pole):
    """How much black dust lies there: above 0 it is black. In low places there is more of it, and on slopes that look away from the equator less."""
    near = away < 140
    left = (-2.35 - .16 * y - x) * .42                                       # The border runs past the deck on the left
    back = (-1.9 - y) * .30
    here = np.maximum(left, back) + 1.05 * only(near, lambda x, y: fbm(x, y, 2.6, 6, .60, seed=91), x, y) + .55 * only(near, lambda x, y: fbm(x, y, 9, 4, .5, seed=92), x, y)
    wide = 1.5 * fbm(x, y, 62, 6, .60, seed=93) + 1.2 * fbm(x, y, 520, 6, .58, seed=94) + .9 * fbm(x, y, 6200, 6, .58, seed=95) + .10
    t = smooth(9, 42, away)
    value = here * (1 - t) + wide * t + low * 1.5 * smooth(3, 12, away) - slope_to_pole
    cx, cy = at_flat(*SPOT[:2])
    free = np.hypot((x - cx) / 1.15, y - cy) / SPOT[2] + .20 * fbm(x, y, .8, 4, .55, seed=96)
    return value - 2.2 * smooth(1.35, .8, free) - 1.2 * smooth(2.7, 1.9, away) * smooth(-1.4, -.4, x)


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    stand = smooth(1.5, 5, away)
    holes, _ = land.craters(x, y, rings)
    z = .085 * fbm(x, y, 2.4, 5, .5, seed=3) * stand + .30 * fbm(x, y, 9, 4, .48, seed=12) * smooth(3, 11, away) + 2.2 * fbm(x, y, 90, 5, .48, seed=13) * smooth(12, 90, away) + 26 * fbm(x, y, 1300, 5, .48, seed=14) * smooth(260, 1600, away) + 420 * fbm(x, y, 11000, 5, .5, seed=15) * smooth(4000, 15000, away)
    high, south = ridge(x, y)
    low = np.clip(-(holes - land.LEVEL * (np.shape(x) != (1, 1))) / np.maximum(.25, .012 * away), 0, 1)
    # The side of the mountains that the player sees looks at the pole: up there the ice stays
    pole = 1.9 * smooth(.16, .62, high / RIDGE[3] + .16 * fbm(x, y, 3000, 5, .6, seed=97))
    dark = is_dark(x, y, away, low, pole)
    black = smooth(-.05, .05, dark)
    z = z + (holes - land.LEVEL) * (.1 + .9 * stand) + high
    # Ice left from under the black dust, so it lies lower, and the white has a ragged edge
    z = z - .13 * smooth(-.10, .10, dark) * smooth(1.6, 3.4, away) * smooth(90, 30, away) - 1.2 * black * smooth(40, 120, away) * smooth(4000, 1500, away)
    # Where the ice comes down again, close to the black, lies fluffy new frost
    frost = np.exp(-np.clip(-dark, 0, 9) / .22) * (1 - black)
    z = z + .045 * frost * stand * smooth(60, 20, away) * (1 + .8 * only(away < 60, lambda x, y: fbm(x, y, .35, 4, .6, seed=98), x, y)) + .010 * only(away < 40, lambda x, y: fbm(x, y, .22, 4, .6, seed=9), x, y) * stand
    number = lambda v: np.asarray(v, np.float32)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * MOON_RADIUS), {"dark": number(np.clip(dark, -3, 3)), "frost": number(frost), "far": number(smooth(60, 600, away))}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW


def sky():
    b.sky_picture(lambda d, up, yaw: np.zeros((*np.shape(up), 3), np.float32), 1., SUN)
    # White ice lights up what stands in its shadow
    light = bpy.data.lights.new("Back", "SUN")
    light.energy, light.color, light.use_shadow = .34, (.82, .90, 1), False
    made = bpy.data.objects.new("Back", light)
    made.rotation_euler = Vector(-land.direction(SUN[0] + 180, 48)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(made)


# --- What it is made of --------------------------------------------------------------------------------------------------
def two_colours(n, dark, grit, dirt, soft):
    """White ice and black dust, with hardly anything in between. soft = how wide the border is."""
    white = n.mix(n.step(dirt, .30, .70), rgb("ddd8cc"), rgb("f1eee6"))
    black = n.mix(n.step(dirt, .30, .70), rgb("21160f"), rgb("38281c"))
    black = n.mix(n.math("MULTIPLY", n.step(grit, .57, .72), .5), black, rgb("4a3627"))
    ragged = n.math("ADD", dark, n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .42), n.math("MULTIPLY", n.math("SUBTRACT", grit, .5), .22)))
    return n.mix(n.step(ragged, -soft, soft), white, black)


def soil(n):
    p = n.place()
    dark, frost, away = n.number("dark"), n.number("frost"), n.number("far")
    grit, dirt = n.noise(p, 62, 8, .7), n.noise(p, 6.0, 8, .62)
    wide = n.noise(p, .020, 9, .62)
    c = two_colours(n, dark, grit, n.mix(away, dirt, wide), .035)
    c = n.mix(n.math("MULTIPLY", frost, .55), c, rgb("f7f7f5"))
    # The dust still falls: here and there lies a grain of it on the ice
    speck = n.math("MULTIPLY", n.step(n.noise(p, 95, 3, .55), .665, .70), n.math("SUBTRACT", 1., away))
    c = n.mix(n.math("MULTIPLY", speck, .8), c, rgb("2a1c13"))
    up = n.bump(n.math("ADD", n.math("MULTIPLY", grit, .8), n.math("MULTIPLY", dirt, 1.6)), .0055, n.bump(n.noise(p, 2.1, 5, .5), .020))
    land.finish(n, c, .85, up)


def ice(n):
    """A block of ice. The dust fell on top of it, and its steep sides stayed white."""
    p = n.local()
    own = n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 30, 7, .68), n.noise(p, 3.4, 7, .6)
    top = n.math("SUBTRACT", n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", own, .5), .9)), .45)
    c = two_colours(n, top, grit, dirt, .06)
    land.finish(n, c, .75, n.bump(grit, .014, n.bump(dirt, .05, n.bump(n.noise(p, 1.4, 5, .55), .13))))


def build():
    skin_ = paint("Ice", ice)
    for yaw, away, size, turn, seed, faces in BLOCKS:
        r = b.random.Random(seed * 17)
        start = r.uniform(0, 360)
        cuts = [((r.gauss(0, .22), r.gauss(0, .22), 1.), r.uniform(.70, .9))] + [((math.cos(a), math.sin(a), r.gauss(.12, .2)), r.uniform(.72, .98)) for a in (math.radians(start + 100 * k + r.uniform(-30, 30)) for k in range(3))]
        mesh = far.boulder(f"Block{seed}", seed, [v * 1.25 for v in size], 6 if away < 9 and b.FINE else 5, cuts=cuts, rough=.8, slices=9)
        mesh.materials.append(skin_)
        far.stand(f"Block{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .24, faces)
    stones = [land.rock(i, 5) for i in range(8)]
    clear = [(0, 0, 1.9), (*at_flat(*SPOT[:2]), SPOT[2] + .25)] + [(*at_flat(yaw, away), max(size[:2]) * .5) for yaw, away, size, *_ in BLOCKS]
    keep = lambda px, py, s: np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0)
    land.scatter(stones, paint("Stones", ice), 900, .035, .9, 260, 9, sink=.40, keep=keep)
    count = len(land.NEAR)
    small = [mesh.copy() for mesh in stones[:6]]
    for mesh in small:
        mesh.materials.clear()
    land.scatter(small, paint("Grains", ice), 1500, .007, .045, 13, 0, sink=.45, keep=keep, smallest=.0034)
    del land.NEAR[count:]
    places()


def places():
    """For Unity: where things are, measured from the eyes of the painter, with y up. And how high the ground is around the spot where the dust falls:
    49 rows of 49 points, from the left to the right and from close by to far away, 6 cm apart."""
    turned = lambda way: [round(float(v), 5) for v in land.direction(*way)[[0, 2, 1]]]
    cx, cy = at_flat(*SPOT[:2])
    across = (np.arange(49) - 24) * .06
    x, y = np.meshgrid(cx + across, cy + across)
    high = b.level(x.ravel(), y.ravel()) - land.EYE
    json.dump({"saturn": turned(SATURN), "sun": turned(SUN[:2]), "spot": [round(cx, 4), round(float(b.level(cx, cy)[0]) - land.EYE, 4), round(cy, 4)], "ground": [round(float(v), 4) for v in high], "below": round(land.EYE + b.BELOW, 4)}, open(os.path.join(b.OUT, "Iapetus_places.json"), "w"))


far.install()
