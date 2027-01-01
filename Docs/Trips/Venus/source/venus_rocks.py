"""The rocks on the plains of Venus, as Venera 13 and 14 photographed them: plates of layered rock with dark fine soil in between, ledges where
more layers are left, loose slabs, and the steep edge of a tongue of thick lava. Only numbers here: build_places.py makes shapes of it.

The land is cut up into plates like rock that shrinks when it cools down: again and again in two, mostly across the long side. Every plate is a
stack of the same layers, and its top is at the height that the land has there (`rise`). So where that height goes up by a metre, the plates
make a ledge with steps by themselves. Hard layers stick out and soft ones lie back: those are the dark lines under every edge.

Metres, in the same world as venus_land.py. Three places lie close together on one plain, and they see the same rocks."""
import glob
import hashlib
import math
import multiprocessing
import os
import pickle
import random
import sys

import numpy as np

import venus_land as world
from venus_land import smooth, toward

EYE = world.EYE
REACH = 23.          # So far around the player every plate has a real shape. Further away venus_land.plain() has flat ones
LEDGES = 48.         # Ledges are seen from further away
KNEE = .17           # From this height a plate is a thing of its own in the headset, when it is close by
CLOSE = 7.5          # Closer than this

# The layers of the plain, from the bottom up: how thick, and how soft from 0 to 1. A thick hard one, and a thin soft one on top of it
LAYERS = [(.050, .5), (.042, .2), (.058, .1), (.026, 1.), (.085, .1), (.030, .9), (.120, .0), (.040, 1.), (.070, .3), (.028, .9), (.145, .05), (.036, 1.),
          (.095, .15), (.030, .8), (.130, .0), (.045, 1.), (.090, .2), (.030, .9), (.160, .0), (.040, 1.), (.120, .1), (.040, .9), (.200, .0)]
# Thick lava is one mass. It only cracks where the skin gets cold, so it has a few rough bands and no layers
LAVA = [(.34, .25), (.05, .9), (.46, .1), (.04, .7), (.40, .2), (.05, .8), (.42, .1), (.05, .7), (.5, .2)]


# --- Noise -----------------------------------------------------------------------------------------------------------------
def rough(x, y, size, octaves=4, gain=.5, seed=0):
    """Hills on hills, from about -.5 to .5."""
    total, height = 0., 0.
    for i in range(octaves):
        height = height + gain ** i * world.grad(x / size + i * 7.3, y / size - i * 3.1, seed + i)
        total += gain ** i
        size /= 2.07
    return height / total


def lumps(x, y, size, seed=0):
    """For every point: how far the middle of its lump is, compared to the size, and four random numbers of that lump."""
    px, py = x / size, y / size
    xi, yi = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64)
    first, who = np.full(px.shape, 9.), np.zeros(px.shape, np.int32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            h = world._order[(world._order[(xi + i + seed * 17) & 255] + yi + j) & 255]
            d = np.hypot(px - (xi + i + .5 + .45 * world._gx[h]), py - (yi + j + .5 + .45 * world._gy[h]))
            who, first = np.where(d < first, h, who), np.minimum(first, d)
    return first, np.random.default_rng(seed + 5).random((256, 4))[who]


def bend(x, y):
    """Cracks are never quite straight. Both sides of a crack move along, so they still fit together."""
    dx = .16 * rough(x, y, 1.7, 3, .5, 201) + .030 * rough(x, y, .21, 3, .55, 205)
    dy = .16 * rough(x, y, 1.7, 3, .5, 211) + .030 * rough(x, y, .21, 3, .55, 215)
    return dx, dy


# --- Plates ----------------------------------------------------------------------------------------------------------------
def area(p):
    x, y = p[:, 0], p[:, 1]
    return .5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def middle(p):
    x, y, nx, ny = p[:, 0], p[:, 1], np.roll(p[:, 0], -1), np.roll(p[:, 1], -1)
    c = x * ny - nx * y
    return np.array([np.sum((x + nx) * c), np.sum((y + ny) * c)]) / (3 * np.sum(c))


def halves(p, at, way):
    """Cuts a plate in two along a line through a point."""
    side = (p - at) @ way
    parts = []
    for sign in (1, -1):
        s, out = side * sign, []
        for i in range(len(p)):
            j = (i + 1) % len(p)
            if s[i] >= 0:
                out.append(p[i])
            if (s[i] >= 0) != (s[j] >= 0):
                out.append(p[i] + (p[j] - p[i]) * (s[i] / (s[i] - s[j])))
        parts.append(np.array(out))
    return parts


def cut_up(corner, size, seed, wanted, sheet=9.):
    """Plates over a square of land: (the plate, a number for the larger sheet that it broke off from). wanted(x, y) = their area there."""
    r = random.Random(seed)
    (x, y), done, sheets = corner, [], 0
    todo = [(np.array([(x, y), (x + size, y), (x + size, y + size), (x, y + size)], float), 0)]
    while todo:
        p, of = todo.pop()
        now, mid = area(p), middle(p)
        if of == 0 and now < sheet * r.uniform(.7, 1.6):
            sheets += 1
            of = sheets
        if now < wanted(*mid) * r.uniform(.45, 1.7):
            done.append((p, of))
            continue
        spread = np.linalg.eigh(np.cov((p - mid).T))
        along = spread[1][:, 1]
        for _ in range(8):
            turn = r.gauss(0, .28)
            way = np.array([along[0] * math.cos(turn) - along[1] * math.sin(turn), along[0] * math.sin(turn) + along[1] * math.cos(turn)])
            a, b = halves(p, mid + along * r.uniform(-.22, .22) * math.sqrt(spread[0][1]) * 2, way)
            if len(a) > 2 and len(b) > 2 and min(area(a), area(b)) > now * .24:
                break
        todo += [(a, of), (b, of)]
    return done


def soften(v, w):
    """A moving average around a closed line."""
    if w < 1:
        return v
    n = len(v)
    long = np.concatenate([v[-w:], v, v[:w]])
    total = np.cumsum(np.concatenate([np.zeros((1, v.shape[1])), long]), 0)
    return (total[2 * w + 1:2 * w + 1 + n] - total[:n]) / (2 * w + 1)


# Up the side of one layer: where, how much of the hollow under its edge there is, and how round the edge is
SIDE = np.array([(0., 1., 0.), (.09, .92, 0.), (.16, .25, 0.), (.24, .04, 0.), (.42, 0., 0.), (.62, 0., 0.), (.80, 0., .04), (.92, 0., .30), (1., 0., 1.)])
SIDE_FAR = np.array([(0., 1., 0.), (.16, .15, 0.), (.80, 0., .04), (1., 0., 1.)])
RINGS = np.array([.012, .035, .075, .14, .23, .34, .47, .61, .76, .9])
RINGS_FAR = np.array([.04, .14, .34, .62, .85])


def plate(p, low, top, away, own, step, layers=LAYERS, worn=.05, gap=.012, closed=False, coarse=False, lumpy=0., soft_edge=.011):
    """One plate as a net of points: the rows go up its side and then inwards over its top. low and top = the height of its bottom and its top.
    step = from one point to the next. worn = how far its upper layers broke off, lumpy = how far its sides wave in and out as a whole. Returns points (rows, around, 3), its height without tilt, and how deep
    every point lies under its top."""
    r = random.Random(own * 9176 + 13)
    line = np.vstack([p, p[:1]])
    parts = np.hypot(*np.diff(line, axis=0).T)
    long = parts.sum()
    n = int(np.clip(long / step, 14, 1100))
    t, at = np.arange(n) / n * long, np.concatenate([[0], np.cumsum(parts)])
    edge = np.stack([np.interp(t, at, line[:, 0]), np.interp(t, at, line[:, 1])], 1)
    edge = soften(edge, int(round(.05 / (long / n))))
    d = np.roll(edge, -1, 0) - np.roll(edge, 1, 0)
    out = np.stack([d[:, 1], -d[:, 0]], 1)
    out = soften(out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9), int(round(.05 / (long / n))))
    mid = middle(p)
    room = float(np.min(np.sum((edge - mid) * out, 1)))  # From the middle to the nearest side
    x, y = edge[:, 0], edge[:, 1]
    dx, dy = bend(x, y)
    bent, mid = edge + np.stack([dx, dy], 1), mid + np.array([float(v) for v in bend(*mid)])

    # Which layers it has. The highest ones are the most broken
    floors = np.concatenate([[0], np.cumsum([thick for thick, _ in layers])])
    spans, k = [], 0
    while k < len(layers) and floors[k] < top - .004:
        if floors[k + 1] > low:
            spans.append((max(low, floors[k]), min(top, floors[k + 1]), layers[k][1], k))
        k += 1
    if not spans:
        spans = [(low, top, .3, 0)]
    side = SIDE_FAR if coarse else SIDE
    zs, insets, before, back = [], [], None, r.uniform(0, .26) * lumpy
    for i, (zb, zt, soft, k) in enumerate(spans):
        from_top = len(spans) - 1 - i
        most = worn * (.74 ** from_top) * r.uniform(.3, 1.8)
        size = r.uniform(.28, .62)
        _, one = lumps(x, y, size, 31 + k)
        bite, two = lumps(x, y, size * 1.7, 61 + k)
        broken = np.where(one[:, 1] > .45, one[:, 0], 0) ** 1.6 * 1.5
        scallop = np.clip(1 - bite / .62, 0, 1) * (two[:, 1] > .5) * 1.3
        inset = gap / 2 + most * (.25 + broken + scallop + .7 * np.clip(rough(x, y, .19, 3, .55, 81 + k) + .2, 0, 1))
        if lumpy:  # Weather eats a rock from all sides, whatever layer it is
            z = (zb + zt) / 2
            inset = inset + lumpy * np.clip(.35 + 1.5 * rough(x + z * .55, y - z * .4, .85, 3, .5, 141), 0, 1.4) + back * i
        if before is not None:  # It may stick out over the one below, but not far
            inset = np.maximum(inset, before - .03 - .04 * (1 - soft))
        before = inset
        hollow = (.006 + .040 * soft) * (.6 + .8 * r.random())
        thick = zt - zb
        for up, deep, roundness in side:
            z = zb + thick * up
            grain = 0. if coarse else .010 * rough(t / 1 + own * 7.1, np.full(n, z * 3.1 + own), .085, 3, .6, 91)
            zs.append(z)
            insets.append(inset + hollow * deep + min(soft_edge, thick * .3) * roundness + soft * .012 * (roundness == 0) - grain)
    # Every side moves straight to the middle. Then it can never cross another side at a sharp corner, and nothing gets so thin that it is gone
    inwards = mid - bent
    far = np.linalg.norm(inwards, axis=1)
    inwards /= far[:, None]
    zs, insets = np.array(zs), np.array(insets) / np.maximum(.45, -(inwards * out).sum(1))
    most = .62 * np.minimum(far, room * 1.6 + .10)
    insets = np.where(insets > 0, most * np.tanh(insets / most), insets)
    rows = bent[None] + inwards[None] * insets[..., None]
    height = np.repeat(zs[:, None], n, 1)
    # Over the top, inwards
    rings = RINGS_FAR if coarse else RINGS
    last = rows[-1]
    inner = last[None] + (mid - last)[None] * rings[:, None, None]
    px, py = inner[..., 0], inner[..., 1]
    skin = .012 * rough(px, py, .42, 3, .5, 97) + .004 * rough(px, py, .11, 3, .55, 99)
    peel = smooth(.0, .02, rough(px, py, .55, 3, .5, 103)) * .006  # A thin sheet that came off here and there
    inner_z = top + (skin - peel) * smooth(0, .12, rings)[:, None] * (0 if closed else 1) + .004
    points = np.concatenate([np.concatenate([rows, height[..., None]], 2), np.concatenate([inner, inner_z[..., None]], 2)])
    middle_z = float(inner_z[-1].mean())
    points = np.concatenate([points, np.broadcast_to(np.array([*mid, middle_z]), (1, n, 3))])
    if closed:  # A loose slab also has a bottom
        under = np.concatenate([rows[0] + (mid - rows[0]) * .55, np.full((n, 1), zs[0] + .004)], 1)[None]
        points = np.concatenate([np.broadcast_to(np.array([*mid, zs[0] + .006]), (1, n, 3)), under, points])
    return points


def tilt(points, pivot, axis, angle):
    """Turns points around a horizontal line through the pivot."""
    c, s = math.cos(angle), math.sin(angle)
    a = np.array([math.cos(axis), math.sin(axis), 0.])
    v = points - pivot
    return pivot + v * c + np.cross(a, v) * s + a * (v @ a)[..., None] * (1 - c)


# --- What stands where -----------------------------------------------------------------------------------------------------
def at(spot, yaw, distance):
    """A place in the world, seen from a spot."""
    place, heading = world.SPOTS[spot]
    return toward(yaw + heading, distance, place)


def ledge(spot, yaw, distance, deep, wide, high, slope=.35, turn=0.):
    """A place where more layers are left. deep and wide = half of its size, seen from the spot. slope = the part of it that goes up."""
    _, heading = world.SPOTS[spot]
    return (*at(spot, yaw, distance), deep, wide, math.radians(yaw + heading + turn), high, slope)


PLAIN = [
    # The landing: a gate of two ledges, and between them a lane of soil that goes to Venera 13
    ledge("Landing", -66, 4.5, 1.5, 2.7, 1.04, .42), ledge("Landing", -112, 5.4, 1.5, 2.2, .58, .5), ledge("Landing", 64, 4.1, 1.1, 1.7, .80, .4),
    ledge("Landing", 170, 4.6, 1.2, 2.6, .46, .5), ledge("Landing", -31, 11.5, 1.7, 2.9, 1.28, .35), ledge("Landing", 38, 9.6, 1.4, 2.3, .84, .4),
    # Venera 13: stairs on the right, a low step on the left, and more behind you
    ledge("DrillSite", 66, 4.5, 1.6, 2.1, .92, .75), ledge("DrillSite", -40, 5.6, 1.1, 2.0, .34, .5), ledge("DrillSite", -134, 5.3, 1.3, 1.7, .72, .4),
    ledge("DrillSite", 52, 11.5, 1.7, 2.6, 1.02, .4), ledge("DrillSite", 124, 5.8, 1.4, 2.2, .62, .5),
    # The twin: the steps of a wide bowl, all rock
    ledge("Twin", -84, 6.4, 4.2, 4.6, 1.16, .92), ledge("Twin", 12, 13.5, 1.6, 3.2, .92, .4), ledge("Twin", 54, 10.5, 1.4, 2.4, .70, .4),
    ledge("Twin", 104, 5.6, 1.4, 2.0, .48, .6),
]
# Broken plates that were pushed up, like ice on a river: where, how wide, and how steep they lie
RAFTS = [(*at("DrillSite", -96, 4.0), 1.5, 19.), (*at("DrillSite", -31, 14.5), 2.6, 24.), (*at("Landing", 92, 6.5), 1.5, 13.)]
# Lanes of soil without plates: from, to, half of the width
LANES = [(world.LANDING, world.VENERA, 1.05)]
# Flat ground for the feet of who stands there: where, how far around, and how high its top is
FEET = [(*world.VENERA, 1.15, .030), (*world.TWIN, .92, .006)]
STANDS = [world.SPOTS[spot][0] for spot in ("Landing", "DrillSite", "Twin")]


def away_from(points, x, y):
    return np.min([np.hypot(x - px, y - py) for px, py in points], 0)


def rise(x, y, ledges):
    """How high the top of the rock is above the soil, and how much of that is a ledge."""
    high = np.zeros(np.shape(x))
    wavy = .22 * rough(x, y, 1.3, 3, .5, 301)
    for lx, ly, deep, wide, turn, most, slope in ledges:
        dx, dy = x - lx, y - ly
        ahead, right = dx * math.sin(turn) + dy * math.cos(turn), dx * math.cos(turn) - dy * math.sin(turn)
        q = np.hypot(ahead / deep, right / wide) + wavy
        high = np.maximum(high, most * smooth(1.08, 1.08 - slope, q) * (1 + .16 * rough(x, y, .9, 2, .5, 307)))
    return high


def lane(x, y):
    """How far a place is into a lane of soil: 1 in the middle, 0 beside it."""
    inside = np.zeros(np.shape(x))
    for (ax, ay), (bx, by), half in LANES:
        long = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / long, (by - ay) / long
        along, side = (x - ax) * ux + (y - ay) * uy, (x - ax) * uy - (y - ay) * ux
        side = side + .9 * np.sin(along / 2.6) + .5 * rough(x, y, 1.6, 2, .5, 311)
        inside = np.maximum(inside, smooth(half * 1.25, half * .8, np.abs(side)) * smooth(1.5, 2.8, along) * smooth(long - .6, long - 2.4, along))
    return inside


# The edge of thick lava beside the place of the pancakes, in the directions of the player there: right and ahead
TONGUE = (7.8, 2.9, 5.7, 6.5)      # Its middle, and half of its size
VENT = (0., 4.6, 1.75)             # Soil around the crack where lava comes out in the game: its middle, and how far around
TONGUE_HIGH = (1.78, 1.02)         # Where it comes closest, and behind the player, where the volcano has to stay in view
YARD = [ledge("Pancakes", -60, 4.4, 1.2, 2.1, .52, .45), ledge("Pancakes", -100, 5.0, 1.2, 1.8, .34, .5), ledge("Pancakes", 176, 4.8, 1.2, 2.4, .40, .5),
        ledge("Pancakes", -28, 11.5, 1.5, 3.0, .75, .4)]
# Small round hills of the same lava, between the player and the large ones: yaw, distance, radius and height
BUNS = [(-49, 27, 8.5, 2.1), (-22, 62, 17., 3.6), (31, 48, 13., 3.2), (12, 118, 26., 5.0)]


def inwards(spot, x, y):
    """From the directions of a spot to the world."""
    (sx, sy), heading = world.SPOTS[spot]
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    return sx + x * c + y * s, sy - x * s + y * c


def outwards(spot, x, y):
    """From the world to the directions of a spot."""
    (sx, sy), heading = world.SPOTS[spot]
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    return (x - sx) * c - (y - sy) * s, (x - sx) * s + (y - sy) * c


def tongue(x, y):
    """The thick lava, in the directions of the player: how high it is there. 0 is beside it."""
    cx, cy, wide, long = TONGUE
    q = np.hypot((x - cx) / wide, (y - cy) / long) + .10 * rough(x, y, 3.1, 3, .5, 401)
    behind = smooth(2.2, -1.2, y)
    high = TONGUE_HIGH[0] + (TONGUE_HIGH[1] - TONGUE_HIGH[0]) * behind
    return high * smooth(1.0, .96, q) * (.90 + .16 * smooth(1., .5, q)) * (1 + .13 * rough(x, y, 1.4, 2, .5, 403)), q


def buns(x, y):
    """Small pancakes, in the directions of the player: height, and how much of one a place is."""
    high, share = np.zeros(np.shape(x)), np.zeros(np.shape(x))
    for i, (yaw, distance, radius, most) in enumerate(BUNS):
        px, py = x - distance * math.sin(math.radians(yaw)), y - distance * math.cos(math.radians(yaw))
        a = np.arctan2(px, py)
        q = np.hypot(px, py) / (radius * (1 + .05 * np.sin(a * 2 + i) + .025 * np.sin(a * 5 + i * 2))) + .05 * rough(px, py, radius * .34, 4, .55, 411 + i)
        side = np.clip(1 - np.clip(q, 0, 1) ** 8, 0, 1) ** .5
        cracks = smooth(.07, .0, np.abs(((a / (2 * np.pi) * 11 + .16 * np.sin(q * 7 + i) + .1 * rough(px, py, radius * .3, 3, .5, 421 + i)) % 1) - .5) * q) * smooth(.3, .6, q)
        high = np.maximum(high, most * (side * (1 - .16 * cracks) + .10 * rough(px, py, radius * .16, 4, .6, 431 + i) * side) + most * .13 * smooth(1.20, .98, q) * (1 + 1.3 * rough(px, py, radius * .13, 3, .5, 441 + i)))
        share = np.maximum(share, smooth(1.04, .98, q))
    return high, share


# Low folds in the plain, where it was pushed together: middle, direction, half of its length, height and width. In the world of the drill site
FOLDS = [((-40, 105), 78, 120, 3.4, 11), ((110, 60), 20, 90, 2.8, 9), ((-150, -20), 172, 150, 4.6, 14), ((60, -140), 95, 170, 5.0, 16),
         ((40, 390), 96, 420, 10.5, 34), ((-380, 120), 25, 380, 10., 32), ((330, -230), 150, 380, 11., 34), ((-90, 1050), 84, 900, 26., 80),
         ((-900, -40), 160, 520, 20., 70), ((820, 300), 12, 800, 26., 80), ((300, -950), 100, 900, 27., 85)]


def folds(x, y):
    """Low ridges in the plain. Between them hangs haze, so the player sees how far away everything is."""
    high = np.zeros(np.shape(x))
    for i, ((cx, cy), way, half, most, wide) in enumerate(FOLDS):
        ux, uy = math.sin(math.radians(way)), math.cos(math.radians(way))
        along, side = (x - cx) * ux + (y - cy) * uy, (x - cx) * uy - (y - cy) * ux
        near = (np.abs(side) < wide * 6) & (np.abs(along) < half * 1.1)
        if not np.any(near):
            continue
        s = side + wide * 1.8 * rough(along, along * 0 + i * 9.7, half * .36, 3, .5, 501 + i)
        arch = np.where(s > 0, np.exp(-(s / (wide * .62)) ** 2), np.exp(-(s / (wide * 1.7)) ** 2))  # One side is steep
        crest = 1 + .40 * rough(x, y, wide * 3.2, 3, .45, 511 + i)
        high = np.maximum(high, most * arch * crest * smooth(1.08, .72, np.abs(along) / half + .2 * rough(x, y, half * .3, 2, .5, 521 + i)) * near)
    return high


PLACES = ("Landing", "DrillSite", "Twin", "Pancakes")


def soil(x, y, seed=0):
    """Fine dark soil: soft swells, and low ripples where the wind reaches it."""
    ripple = np.sin((x * .8 + y * .6 + .10 * rough(x, y, .5, 2, .5, 601)) * 2 * np.pi / .105)
    return -.020 + .034 * rough(x, y, 3.1, 3, .5, 603 + seed) + .0032 * ripple * smooth(.0, .22, rough(x, y, 1.9, 3, .5, 607 + seed)) + .006 * rough(x, y, .16, 3, .55, 609)


def ground(spot, x, y):
    """Like venus_land.ground(), but the plates around the player are things of their own. Here is only the soil between them."""
    (sx, sy), heading = world.SPOTS[spot]
    x, y = np.asarray(x, float), np.asarray(y, float)
    X, Y = inwards(spot, x, y)
    away = np.hypot(x, y)
    world._away = away
    z, made = world.big(X, Y)
    world._away = np.zeros((1, 1)) + 3.
    level = world.big(np.array([[sx]]), np.array([[sy]]))[0][0, 0]
    world._away = away
    near, far = world.FLAT[spot]
    z = (z - level) * (smooth(near, far, away) if far else 1.)
    flat, share = world.plain(X, Y, away)
    share = share + (.62 - share) * smooth(50, 200, away)  # Far away a plate is smaller than a point of the picture
    bare = np.clip(np.maximum(made["black"], made["rock"]), 0, 1)
    own = smooth(REACH + 1.2, REACH - 2.4, away + 2.4 * rough(X, Y, 2.6, 2, .5, 611))
    flat = flat * (1 - own) + soil(X, Y) * own
    z = z + flat * (1 - bare) + world.ropes(X, Y, away) * bare * (1 - made["ember"])
    z = z + 2.6 * world.fbm(X, Y, 85, 6, .5, seed=7) * smooth(9, 120, away) * (1 - .6 * bare)
    if spot == "Pancakes":
        z = z * (.25 + .75 * smooth(VENT[2] - .4, VENT[2] + 1.2, np.hypot(x - VENT[0], y - VENT[1])))
        bun, cake = buns(x, y)
        z, made["cake"] = z + bun, np.maximum(made["cake"], cake)
    else:
        z = z + folds(X, Y) * (1 - bare)
        if spot == "Landing":  # Room for the feet of Venera 13
            z = z * (.3 + .7 * smooth(1.4, 3.2, np.hypot(X - world.VENERA[0], Y - world.VENERA[1])))
    return z - away ** 2 / (2 * 6.05e6), made | {"plate": share * (1 - own)}


def lay(spot, fine=1.):
    """Every plate around a spot, in the directions of the player there. fine = how far apart the points are, 1 for a painting of 8192 pixels.
    Gives a list of (points, own, layer, kind): kind is None for the flat ones, and a number for a thing of its own."""
    (sx, sy), _ = world.SPOTS[spot]
    lava = spot == "Pancakes"
    ledges = YARD if lava else PLAIN
    seed, half = (23, 24.) if lava else (5, 29.)
    corner = (sx - half, sy - half) if lava else (-37., -31.)
    wanted = lambda x, y: .95 + .5 * float(rough(np.array([x]), np.array([y]), 6., 2, .5, 321)[0])
    made = []
    r = random.Random(77)
    for number, (p, sheet) in enumerate(cut_up(corner, half * 2, seed, wanted)):
        x, y = middle(p)
        lx, ly = outwards(spot, x, y)
        away = math.hypot(lx, ly)
        chance = [r.random() for _ in range(6)]
        own_sheet = random.Random(sheet * 31 + 7)
        if away > LEDGES:
            continue
        X, Y = np.array([x]), np.array([y])
        high = float(rise(X, Y, ledges)[0])
        if away > REACH + .5 and high < .2:
            continue
        in_lane = float(lane(X, Y)[0]) if not lava else 0.
        if lava and tongue(np.array([lx]), np.array([ly]))[0][0] > .1:
            continue  # That is a thing of its own, see wall()
        if lava and math.hypot(lx - VENT[0], ly - VENT[1]) < VENT[2] + .5 * math.sqrt(area(p)):
            continue
        stand = float(away_from(STANDS if not lava else [(sx, sy)], X, Y)[0])
        foot = next((top for fx, fy, around, top in FEET if not lava and math.hypot(x - fx, y - fy) < around + .25), None)
        # Flat plates: some places have many and some have few, and a sheet that broke off somewhere is lower than the one beside it
        many = float(rough(X, Y, 5.2, 2, .5, 331)[0])
        rocky = {"Pancakes": .02, "Twin": .5}.get(spot, .16) + (.5 if not lava and math.hypot(x - world.TWIN[0], y - world.TWIN[1]) < 9 else 0)
        top = [.050, .092, .092, .150, .176][min(4, int(own_sheet.random() * 5))]
        if chance[0] < .16:
            top = max(.050, top - .06)
        if high > .12:
            top = max(top, high + (chance[1] - .62) * (.10 + .22 * high))
        elif many + rocky < -.02 or chance[2] < .07 or in_lane > .5:
            continue
        top *= .30 + .70 * float(smooth(.9, 2.6, stand))
        if foot is not None:
            top = foot
        floors = np.concatenate([[0], np.cumsum([thick for thick, _ in LAYERS])])
        if top > .16:  # The top is where a hard layer ends
            hard = [f for f, (_, soft) in zip(floors[1:], LAYERS) if soft < .4]
            top = min(hard, key=lambda f: abs(f - top))
        near = away < CLOSE and top > KNEE
        step = max(.0070, .0045 * away) * fine
        worn = .035 + .07 * min(1, max(0, top - .10) / .55)
        gap = .010 + .016 * chance[3] + .03 * (top > .4) * chance[4]
        # Some plates came loose and lie a bit tilted, and in a raft all of them do
        raft = next((steep for rx, ry, around, steep in RAFTS if not lava and math.hypot(x - rx, y - ry) < around), 0)
        loose = raft or (foot is None and stand > 1.7 and high < .12 and chance[5] < .10)
        if loose:
            thick = .09 + .08 * chance[1]
            points = plate(p, 0., thick, away, .001 + number * .37 % 1, step, [(thick * .55, .2), (thick * .45, .1)], .05, gap + .02, True, away > 6.5)
            angle = math.radians((raft or 5.) * (.55 + .9 * chance[4]))
            layer = points[..., 2] + .3
            reach = math.sqrt(area(p)) * .55
            points = tilt(points, np.array([x, y, thick / 2]), chance[3] * 2 * math.pi, angle)
            points[..., 2] += math.sin(angle) * reach * .5 - .02
            near = away < CLOSE and bool(raft)
        else:
            points = plate(p, -.07, top, away, .001 + number * .37 % 1, step, LAYERS, worn, gap, False, away > 6.5, .075 * float(smooth(.15, .6, top)))
            layer = points[..., 2].copy()
            if high > .12:
                points[..., 2] += dip(points, ledges[nearest(x, y, ledges, 0, spot)])
        made.append((points, .001 + number * .37 % 1, layer, nearest(x, y, ledges, raft, spot) if near else None))
    return made


def dip(points, of):
    """The layers of a ledge don't lie level: long ago the land was pushed up on one side. More for what is higher, so its feet stay where they are."""
    lx, ly, _, _, turn, high, _ = of
    way, steep = turn * 7.3 + high * 5, .055 + .06 * ((lx * 3.7 + ly * 1.9) % 1)
    return steep * ((points[..., 0] - lx) * math.cos(way) + (points[..., 1] - ly) * math.sin(way)) * smooth(-.02, .30, points[..., 2])


def nearest(x, y, ledges, raft, spot):
    """The number of the ledge or the raft that a plate belongs to."""
    if raft:
        return 100 + int(np.argmin([math.hypot(x - rx, y - ry) for rx, ry, _, _ in RAFTS]))
    return int(np.argmin([math.hypot(x - lx, y - ly) - .5 * (deep + wide) for lx, ly, deep, wide, *_ in ledges]))


def wall(fine=1.):
    """The steep edge of thick lava beside the place of the pancakes: high blocks between deep cracks, that lean out a bit."""
    (sx, sy), _ = world.SPOTS["Pancakes"]
    made = []
    r = random.Random(5)
    cx, cy, wide, long = TONGUE
    corner = (cx - 9., cy - 9.)
    for number, (p, _) in enumerate(cut_up(corner, 18., 41, lambda x, y: .80 + .5 * smooth(.9, .5, float(tongue(np.array([x]), np.array([y]))[1][0])), 3.)):
        x, y = middle(p)
        high, q = (float(v[0]) for v in tongue(np.array([x]), np.array([y])))
        if high < .2 or q < .62:
            continue
        away = math.hypot(x, y)
        own = .001 + number * .37 % 1
        chance = [r.random() for _ in range(4)]
        step = max(.0080, .0042 * away) * fine
        edge = smooth(.80, .98, q)  # Close to the edge they lean outwards
        points = plate(p, -.10, high * (1 + .26 * (chance[0] - .55)), away, own, step, LAVA, .075, .012 + .045 * chance[1] ** 2 * edge, False, False, .13 * edge + .05, .06)
        layer = points[..., 2].copy()
        out = math.atan2(x - cx, y - cy)
        points = tilt(points, np.array([x, y, 0.]), -out, -math.radians(13. * edge * chance[2] ** 1.5))
        made.append((points, own, layer, 200))
    return made


def slab(size, thick, seed, step, layers=None, worn=.05):
    """A loose slab around its own middle, with its bottom on 0."""
    r = random.Random(seed)
    n = r.choice((5, 6, 6, 7))
    turns = sorted((i + r.uniform(-.28, .28)) / n * 2 * math.pi for i in range(n))
    p = np.array([(math.cos(a) * size[0] * r.uniform(.8, 1.05), math.sin(a) * size[1] * r.uniform(.8, 1.05)) for a in turns])
    # A corner that points inwards makes a fold in the side, so leave those out
    keep = [i for i in range(n) if (lambda a, b, c: (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))(p[i - 1], p[i], p[(i + 1) % n]) > 0]
    p = p[keep]
    if layers is None:
        layers = [(thick * .30, .3), (thick * .12, 1.), (thick * .58, .1)] if thick > .10 else [(thick * .55, .3), (thick * .45, .1)]
    return plate(p - middle(p), 0., thick, 2., .001 + seed * .37 % 1, step, layers, worn, 0., True)


def ready(spot, fine, folder):
    """All plates around a spot, and the edge of lava. Working them out takes a minute, so the result stays in a file until these numbers change.
    python3 venus_rocks.py OUT FINE SPOT... makes them beforehand, for more places at the same time."""
    mark = hashlib.md5(b"".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), "rb").read() for name in ("venus_rocks.py", "venus_land.py"))).hexdigest()[:8]
    path = os.path.join(folder, f"_rocks_{spot}_{fine}_{mark}.pickle")
    if not os.path.exists(path):
        for old in glob.glob(os.path.join(folder, f"_rocks_{spot}_{fine}_*.pickle")):
            os.remove(old)
        shrink = lambda parts: [(net.astype(np.float32), own, layer.astype(np.float32), kind) for net, own, layer, kind in parts]
        with open(path + ".new", "wb") as f:
            pickle.dump((shrink(lay(spot, fine)), shrink(wall(fine)) if spot == "Pancakes" else []), f, 4)
        os.replace(path + ".new", path)
    with open(path, "rb") as f:
        return pickle.load(f)


def make(job):
    ready(*job)


if __name__ == "__main__" and len(sys.argv) > 3:
    with multiprocessing.Pool(3) as pool:
        pool.map(make, [(spot, float(fine), sys.argv[1]) for spot in sys.argv[3:] for fine in sys.argv[2].split(",")], 1)
elif __name__ == "__main__":  # What the player sees where
    for spot in PLACES:
        print(spot)
        for i, (x, y, deep, wide, turn, high, slope) in enumerate(YARD if spot == "Pancakes" else PLAIN):
            yaw, _, far = world.seen_from(spot, (x, y))
            if far < LEDGES:
                hides = high * 0 + (far * EYE / (EYE - high) if high < EYE else 1e9)
                print("   ledge %2d  yaw %6.1f +- %4.1f  %5.1f m  %.2f high, hides the ground up to %.0f m" % (i, yaw, math.degrees(math.atan2(max(deep, wide), far)), far, high, hides))
        if spot != "Pancakes":
            for i, (x, y, around, _) in enumerate(RAFTS):
                yaw, _, far = world.seen_from(spot, (x, y))
                print("   raft %2d   yaw %6.1f +- %4.1f  %5.1f m" % (i, yaw, math.degrees(math.atan2(around, far)), far))
