"""The shape of the land in the Mars trip: the river that dried up, the lake at its end, and where everything stands.
build_gale.py paints it and this file makes the 3D shapes, so both always agree. Run it alone for the shapes:
   python3 gale.py OUT [look]
With look it also draws the land from above, for a quick check.
Metres. x = right, y = ahead, z = up. The player lands at (0, 0) and looks ahead."""
import json
import math
import os
import sys

import numpy as np


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# --- Where everything stands ---------------------------------------------------------------------------------------------
# The four places where the player comes, and the way they look when they arrive (degrees, 0 = ahead, right is positive).
# The Sun is on the left everywhere, so nothing you have to look at stands in front of it.
STOPS = {"base": (0., 0., 6.), "stream": (5., 23.5, 12.), "downstream": (2.3, 49.3, -6.), "lake": (-15.3, 73.6, -36.)}
SUN = (-68, 14., .35)  # Way, height and width in degrees
RIVER = [(150, -46), (104, -24), (70, -9), (45, 4), (24, 13.5), (11, 20), (5, 24), (2.2, 31), (4.4, 40), (2.3, 49.3), (-4, 59), (-15.3, 73.6), (-27, 88), (-46, 112)]
SIDE_STREAMS = [[(3, 50.5), (13, 55.5), (27, 57), (46, 66), (75, 70)], [(1.5, 52.5), (2.5, 62), (9, 74), (8, 92), (20, 118)]]  # At the second stop: from the right, and from ahead
# Places that the player can visit on the side. They stand far apart, so that there is always something else to see in the distance.
SIGHTS = {"parachute": (-41.4, 19.7, -65.), "iron": (-4.6, -27.2, 200.), "devil": (50., 13., 73.), "lookout": (8.1, 107.6, 188.)}
PLACES = {**STOPS, **SIGHTS}
PARACHUTE, IRON, DEVIL = (-55., 26.), (-6., -31.), (60., 16.)
SHELL = (-53.5, 17., 24., 205.)  # The capsule that the parachute was packed in: x, y, how far it leans over, and to where
LOOKOUT = (8., 113., 14., 12.5, 22., .4, 9)  # A table mountain, as in build_gale.py: x, y, half width, half length, height, turn, seed
BALANCED = (4.8, 117.4, 1.75)  # The rock on top of it: x, y, half its height
DRIVEN = [(-46, 27.5), (-37, 19), (-28, 3), (-19.5, -12), (-12.5, -20.2), (-4.5, -22.8), (3.5, -20), (8.2, -11), (7.2, 2), (8.2, 13), (9.6, 21.5), (10.4, 26.5)]  # Where Curiosity came from
STONES = ((-21, 2.75), (1, 3.05), (22, 2.75))  # Seen from a stop: how far aside in degrees, and how far away
ROVER = (55, 4.9)
GUIDE = (-34, 1.2)


# Boulders close to the player that are not in the pictures: how far aside, how far away, size, how much taller, which shape and its turn.
# They stand beside what there is to see and never in front of a place that you can travel to. They are what the land slides behind
# when a head moves, and their shadows are real.
FRONT = {"base": ((43, 3.4, .42, 1., 0, .7), (-99, 3.7, .92, 1.3, 2, 2.1), (124, 3.3, .55, 1., 3, 4.)),
         "stream": ((-72, 3.5, .5, .9, 6, .4), (112, 3.3, .62, 1.1, 1, 3.3)),
         "downstream": ((-62, 3.2, .5, 1., 1, 5.2), (98, 3.6, .7, 1.15, 3, 1.2)),
         "lake": ((-72, 3.3, .42, 1., 4, 2.2), (94, 3.6, .55, 1., 0, 5.)),
         "parachute": ((-72, 3.1, .5, 1., 3, .9), (-118, 3.9, .95, 1.3, 1, 2.6)),
         "iron": ((-50, 3.3, .5, 1., 4, 3.1), (56, 3.7, .62, 1.1, 0, 1.9), (-104, 3.8, .95, 1.35, 2, .3)),
         "devil": ((-54, 3.1, .5, 1., 1, 4.4), (77, 3.8, .98, 1.3, 3, 2.9), (-150, 3.4, .6, 1., 0, .2)),
         "lookout": ((-64, 3.2, .42, 1., 3, 1.4), (82, 3.4, .5, 1.1, 2, 3.8))}


def spot(stop, turn, away):
    x, y, way = PLACES[stop]
    a = math.radians(way + turn)
    return x + math.sin(a) * away, y + math.cos(a) * away


def from_player(x, y):
    return np.min([np.hypot(x - sx, y - sy) for sx, sy, _ in PLACES.values()], 0)


# --- Noise, the same as in Docs/Planets/source/build_land.py. Only: the player can stand in four places ---------------------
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
    away, total, height = from_player(x, y) * .0042 + .002, 0., np.zeros(np.shape(x), np.float32)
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
def curve(points, step=.25):
    """A smooth line through these points (Catmull-Rom), with a point every quarter of a metre."""
    p = np.array([2 * np.array(points[0]) - points[1], *points, 2 * np.array(points[-1]) - points[-2]], float)
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / step)), endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    line = np.vstack([*out, p[-2]])
    return line, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])


LINE, ALONG = curve(RIVER)
SIDES = [curve(s) for s in SIDE_STREAMS]
DRIVE, DRIVE_ALONG = curve(DRIVEN)
STOP_ALONG = {k: float(ALONG[np.argmin(np.hypot(LINE[:, 0] - v[0], LINE[:, 1] - v[1]))]) for k, v in STOPS.items()}
BED = ([0, STOP_ALONG["stream"], STOP_ALONG["downstream"], STOP_ALONG["lake"], ALONG[-1]], [3.6, 0., -.75, -1.5, -3.2])  # The river goes down
LAKE = -1.36       # Height of the water: 14 cm above the ground at the last stop
DEEP = .30         # Of the river, in the middle. NASA: between ankle and hip deep
FLOOR = -3.6


def nearest(x, y, line, along=None):
    """Distance to a line. With along: also the height of the river there. Far away that is the average of the whole river, or
    the land would jump where the nearest part of the river changes."""
    points, pick = np.stack([x.ravel(), y.ravel()], -1).astype(np.float32), np.arange(0, len(line), 5)
    a = line[pick].astype(np.float32)
    piece = np.diff(a, axis=0)
    long = (piece ** 2).sum(1)
    away, low = np.empty(len(points), np.float32), np.empty(len(points), np.float32)
    levels = None if along is None else np.interp(along[pick], *BED).astype(np.float32)
    for i in range(0, len(points), 40000):
        to = points[i:i + 40000, None] - a[None, :-1]
        t = np.clip((to * piece).sum(-1) / long, 0, 1)
        d = np.hypot(to[..., 0] - t * piece[:, 0], to[..., 1] - t * piece[:, 1])
        away[i:i + 40000] = d.min(1)
        if levels is not None:
            weight = 1 / (d * d + .04) ** 2
            low[i:i + 40000] = (weight * (levels[:-1] + (levels[1:] - levels[:-1]) * t)).sum(1) / weight.sum(1)
    return away.reshape(x.shape), low.reshape(x.shape)


def tracks(x, y):
    """The wheels of Curiosity: how deep they pressed the sand (0 to 1). Each wheel left its bars in it."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    deep, pick = np.zeros(x.shape), np.arange(0, len(DRIVE), 3)
    around = (x > -52) & (x < 16) & (y > -36) & (y < 33)
    if not around.any():
        return deep
    a, along = DRIVE[pick], DRIVE_ALONG[pick]
    piece, points = np.diff(a, axis=0), np.stack([x[around], y[around]], -1)
    long, out = np.hypot(*piece.T), np.zeros(len(points))
    middle = (a[:-1] + a[1:]) / 2
    for i in range(0, len(points), 4000):
        some = points[i:i + 4000]
        low, high = some.min(0) - 2.5, some.max(0) + 2.5
        near = np.nonzero(((middle > low) & (middle < high)).all(1))[0]  # Only the piece of the route that is close by
        if not len(near):
            continue
        to = some[:, None] - a[None, near]
        t = np.clip((to * piece[near]).sum(-1) / long[near] ** 2, 0, 1)
        d = np.hypot(to[..., 0] - t * piece[near, 0], to[..., 1] - t * piece[near, 1])
        row, k = np.arange(len(some)), d.argmin(1)
        side, way = d[row, k], along[near[k]] + t[row, k] * long[near[k]]
        wheel = smooth(.20, .155, np.abs(side - 1.02))
        bars = .62 + .38 * smooth(.25, .75, np.abs((way / .115 + np.abs(side - 1.02) * 2.2) % 1 * 2 - 1))
        out[i:i + 4000] = wheel * bars * smooth(0, 5, way) * smooth(DRIVE_ALONG[-1], DRIVE_ALONG[-1] - .5, way)
    deep[around] = out
    return deep


def bed(along):
    return np.interp(along, *BED)


def into_lake(x, y):
    """Metres past the shore: below 0 is land."""
    sx, sy, way = STOPS["lake"]
    a = math.radians(way)
    ahead, aside = (x - sx) * math.sin(a) + (y - sy) * math.cos(a), (x - sx) * math.cos(a) - (y - sy) * math.sin(a)
    shore = 2.2 + 9 * grad(aside / 34 + .3, aside * 0 + 4.5, 2) * smooth(4, 30, np.abs(aside)) + (np.abs(aside) / 60) ** 2 * 7
    return np.where(ahead < 420, ahead - shore, 420 - shore) - np.maximum(0, ahead - 780)


def ground(x, y, small=True):
    """Height, and three numbers from 0 to 1 for the paint: gravel of the river, dried mud, and sand."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y - 40)
    close = away < 230
    distance, low = np.full(x.shape, 999., np.float32), np.zeros(x.shape, np.float32)
    if close.any():
        distance[close], low[close] = nearest(x[close], y[close], LINE, ALONG)
        gone = smooth(150, 215, away)  # Nobody comes there, so the river may fade out
        distance, low = distance + 160 * gone, low * (1 - gone)
    wander = distance + 1.5 * fbm(x, y, 11, 4, seed=21) + .45 * fbm(x, y, 2.4, 3, seed=22)
    wet = into_lake(x, y)
    beach = smooth(4, -46, wet)  # The banks get lower towards the lake
    bank = 1.35 * smooth(2.5, 7.6, wander) + .9 * smooth(8, 42, wander)
    land = low * smooth(150, 60, distance) + bank * (.16 + .84 * beach) + 1.5 * smooth(60, 160, distance)
    land = land + (2.6 * fbm(x, y, 62, 5, seed=8) * smooth(9, 60, distance) + 14 * fbm(x, y, 700, 6, seed=9) * smooth(140, 900, away)) * beach
    for line, _ in SIDES:  # Shallow side streams, that come together at the second stop
        if close.any():
            d = np.full(x.shape, 99.)
            d[close] = nearest(x[close], y[close], line)[0]
            cut = smooth(4.6, 1.4, d + .9 * fbm(x, y, 7, 3, seed=31))
            land = land - np.minimum(cut * .8, np.maximum(0, land - low - .06)) * smooth(60, 20, np.hypot(x - 2, y - 50))
            distance = np.minimum(distance, np.where(np.hypot(x - 2, y - 50) < 45, d + 1.4, 99))
    basin = np.minimum(low, STOPS_BED) + (FLOOR - STOPS_BED) * smooth(0, 52, wet) * (1 + .18 * fbm(x, y, 40, 4, seed=12))
    land = np.where(close, land, np.maximum(land, LAKE + .8))  # No puddles far away when the lake comes back
    z = land + (basin - land) * smooth(-7, 6, wet)
    gravel = smooth(3.9, 2.3, wander if small else distance) * smooth(5, -6, wet)
    gravel = np.maximum(gravel, smooth(3.2, 1.6, distance) * smooth(4, -6, wet))
    mud = smooth(-15, -4, wet)
    sand = np.clip(smooth(-.13, .19, fbm(x, y, 15, 4, seed=1) + .9 * fbm(x, y, 95, 5, seed=16) * smooth(30, 160, away) + .05), 0, 1) * (1 - gravel) * (1 - mud)
    if small:
        wave = (x * .55 + y * .83 + .9 * fbm(x, y, 4.2, 3, seed=2) + .12 * fbm(x, y, .6, 3, seed=3)) / .58
        crest = np.abs((wave % 1) - .62) / np.where((wave % 1) < .62, .62, .38)
        near = smooth(60, 12, from_player(x, y))
        edge, c = cells(x + .16 * fbm(x, y, .9, 4, seed=4), y + .16 * fbm(x, y, .9, 4, seed=5), .95, 3)
        plate = smooth(.0, .05, edge) * (.03 + .05 * c[..., 0])
        crack, k = cells(x + .07 * fbm(x, y, .4, 3, seed=6), y + .07 * fbm(x, y, .4, 3, seed=7), .34, 6)
        dry = smooth(.0, .030, crack) * .024 * (1 - .4 * smooth(.10, .0, crack)) + .010 * k[..., 0]  # Mud curls up at its edges
        bare = np.clip(1 - sand - gravel - mud, 0, 1)
        z = z + near * (sand * .045 * (1 - crest) ** 1.25 + bare * plate + mud * dry + gravel * .035 * fbm(x, y, .5, 5, .6, seed=14))
        z = z + .07 * fbm(x, y, 5, 5, seed=7) * (.3 + .7 * bare) - .026 * tracks(x, y)
    return z, gravel, mud, sand


STOPS_BED = -1.5


def pads():
    """Where wheels and stones stand, the ground is flat."""
    out = [(sx, sy, 1.0) for sx, sy, _ in STOPS.values()]
    out += [(*SIGHTS[k][:2], 1.0) for k in ("parachute", "iron", "devil")] + [(*IRON, 1.5)]
    for stop in ("stream", "downstream", "lake"):
        out.append((*spot(stop, *ROVER), 2.0))
        out += [(*spot(stop, *s), .55) for s in STONES]
    return out


_level = {}


def height(x, y, small=True):
    """The ground as it is in the game: with a flat place under everything that stands on it."""
    z, *paint = ground(x, y, small)
    for px, py, r in pads():
        d = np.hypot(x - px, y - py)
        if not (d < r * 2).any():
            continue
        if (px, py) not in _level:
            a = np.linspace(0, 6.28, 24)
            _level[px, py] = float(np.mean(ground(np.concatenate([px + r * .7 * np.cos(a), px + r * .2 * np.cos(a)]), np.concatenate([py + r * .7 * np.sin(a), py + r * .2 * np.sin(a)]), False)[0]))
        k = smooth(r * 1.7, r * .8, d) * .88  # Not quite flat: the small bumps stay
        z = z + (_level[px, py] - z) * k
    return (z, *paint)


def at(x, y):
    return float(height(np.array([[x]], float), np.array([[y]], float), False)[0][0, 0])


# --- The high rock ----------------------------------------------------------------------------------------------------
def fbm_near(x, y, size, octaves, gain=.5, ridged=False, seed=0):
    """The same hills on hills, but as sharp everywhere: for a shape that stands on the land."""
    total, height = 0., np.zeros(np.shape(x), np.float32)
    for i in range(octaves):
        layer = grad(x / size + i * 7.3, y / size - i * 3.1, seed + i)
        height += gain ** i * ((1 - np.abs(layer) * 2) if ridged else layer)
        total += gain ** i
        size /= 2.07
    return height / total


def outline(ca, sa, seed):
    """How far a table mountain sticks out on every side."""
    return 1 + .32 * fbm_near(ca * 2 + seed * 9, sa * 2, 1.3, 4, seed=seed) + .10 * fbm_near(ca * 9 + seed, sa * 9, 1.2, 4, seed=seed + 1)


def butte(x, y, wide, long, high, turn, seed, turns=1200, rows=360):
    """A table mountain: a flat cap, a wall of thin layers and a slope of rubble. From the middle to the foot, and around."""
    angle, t = np.arange(turns) / turns * 2 * np.pi, np.linspace(0, 1, rows)
    a, tt = np.meshgrid(angle, t)
    ca, sa = np.cos(a), np.sin(a)
    shape = 1 + .32 * fbm_near(ca * 2 + seed * 9, sa * 2, 1.3, 4, seed=seed) + .10 * fbm_near(ca * 9 + seed, sa * 9, 1.2, 4, seed=seed + 1)
    top, wall, slope = tt < .15, (tt >= .15) & (tt < .68), tt >= .68
    out = np.where(top, tt / .15 * .62, np.where(wall, .62 + (tt - .15) / .53 * .10, .72 + (np.maximum(0, tt - .68) / .32) ** 1.2 * .82))
    z = np.where(top, 1 - .03 * (tt / .15) ** 6, np.where(wall, .97 - (tt - .15) / .53 * .60, .37 * (1 - np.maximum(0, tt - .68) / .32) ** 1.35 - .03))
    zz = z * high
    tilt = zz + .03 * ca * wide + .25 * fbm_near(ca * 5 + seed, sa * 5, 1.0, 3, seed=seed + 3)
    ledge = grad(tilt / 1.7, np.full(tilt.shape, seed * 1.0), 3) * .55 + grad(tilt / .62, np.full(tilt.shape, 7.0 + seed), 5) * .34 + grad(tilt / .24, np.full(tilt.shape, 3.0 + seed), 8) * .15
    gully = fbm_near(ca * 6 + seed * 3 + zz * .012, sa * 6, 1.5, 5, .46, True, seed=seed + 4)
    on = np.where(wall, 1., np.where(top, smooth(.1, .15, tt), smooth(1, .68, tt) * .35))
    push = on * (1.1 * ledge + 2.6 * gully + .8 * fbm_near(ca * 16 + seed, zz * .5 + sa * 16, 1.4, 5, .5, seed=seed + 6))
    metres = out * shape
    px, py = ca * (metres * wide + push), sa * (metres * long + push)
    zz = zz + np.where(slope, .5 * fbm_near(px / 2, py / 2, 1.4, 5, .6, seed=seed + 7), 0) + np.where(top, .28 * fbm_near(px / 2, py / 2, 2.6, 5, .6, seed=seed + 8), 0)
    gx, gy = x + px * math.cos(turn) - py * math.sin(turn), y + px * math.sin(turn) + py * math.cos(turn)
    return np.stack([gx, gy, zz + at(x, y) - .5], -1)


_foot = {}


def cap(x, y, edge=1.):
    """The flat top of the lookout: its height, and how far out a place is (0 in the middle, 1 at the edge). edge: how much it bends down there."""
    mx, my, wide, long, high, turn, seed = LOOKOUT
    dx, dy = np.asarray(x, float) - mx, np.asarray(y, float) - my
    px, py = dx * math.cos(turn) + dy * math.sin(turn), dy * math.cos(turn) - dx * math.sin(turn)
    metres, a = np.hypot(px / wide, py / long), np.arctan2(py / long, px / wide)
    out = metres / outline(np.cos(a), np.sin(a), seed) / .62
    if not _foot:
        _foot[0] = at(mx, my) - .5
    return _foot[0] + high * (1 - .03 * edge * np.minimum(out, 1) ** 6) + .28 * fbm_near(px / 2, py / 2, 2.6, 5, .6, seed=seed + 8), out


def cap_detail(x, y):
    """Slabs and sand on that top, and how much sand."""
    edge, c = cells(x + .16 * fbm(x, y, .9, 4, seed=4), y + .16 * fbm(x, y, .9, 4, seed=5), 1.1, 11)
    sand = smooth(-.08, .16, fbm_near(np.asarray(x, float), np.asarray(y, float), 3.4, 4, seed=41))
    return smooth(0, .05, edge) * (.02 + .045 * c[..., 0]) * (1 - sand) + .03 * fbm(x, y, 1.1, 5, seed=42), sand


def leaning(points):
    """The shell where it came down: it leans over, and its edge is in the sand."""
    x, y, tilt, turn = SHELL
    a, b = math.radians(tilt), math.radians(turn)
    p = np.asarray(points, float)
    q = np.stack([p[:, 0], p[:, 1] * math.cos(a) - p[:, 2] * math.sin(a), p[:, 1] * math.sin(a) + p[:, 2] * math.cos(a)], -1)  # The dent is at -y, and that side goes down
    out = np.stack([q[:, 0] * math.cos(b) - q[:, 1] * math.sin(b) + x, q[:, 0] * math.sin(b) + q[:, 1] * math.cos(b) + y, q[:, 2]], -1)
    out[:, 2] += at(x, y) - out[:, 2].min() - .42
    return out


def stand(x, y):
    """Where the feet of the player are."""
    z, out = cap(np.array([[x]], float), np.array([[y]], float))
    return float(z[0, 0]) if out[0, 0] < 1 else at(x, y)


# --- Loose rocks ----------------------------------------------------------------------------------------------------------
def rocks():
    """The rocks that are real shapes: x, y, z, size, turn, tip, which shape (0-4 sharp, 5-8 round), and brighter or darker.
    Sharp ones lie on the banks and round ones in the river, but never where somebody stands or where you look at the stones."""
    rng, out, taken = np.random.default_rng(12), [], []
    clear = [(sx, sy, 1.5) for sx, sy, _ in STOPS.values()]
    for stop in ("stream", "downstream", "lake"):
        clear += [(*spot(stop, *ROVER), 2.5), (*spot(stop, *GUIDE), .9)] + [(*spot(stop, *s), .75) for s in STONES]
        clear += [(*spot(stop, turn, away), .55) for turn in (-30, -21, -10, 1, 11, 22, 30) for away in (1.2, 1.9)]
    clear += [(*spot("base", *GUIDE), .9), (*spot("base", 14, 1.3), .8)]
    clear = np.array(clear)
    for (sx, sy, _), many in zip(STOPS.values(), (170, 230, 230, 170)):
        away = np.exp(rng.uniform(math.log(1.7), math.log(52), many * 6))
        turn = rng.uniform(0, 2 * np.pi, len(away))
        x, y = sx + away * np.sin(turn), sy + away * np.cos(turn)
        least = np.maximum(.05, away * .011)
        size = least * (1 - rng.random(len(away))) ** (-1 / 1.45)
        z, gravel, mud, _ = height(x[None], y[None], False)
        z, gravel, mud = z[0], gravel[0], mud[0]
        count = 0
        for i in range(len(away)):
            s, bed_ = float(size[i]), gravel[i] > .5
            if s > (.17 if bed_ else .95) or (mud[i] > .5 and (s > .3 or rng.random() < .75)) or count == many:
                continue
            if (np.hypot(clear[:, 0] - x[i], clear[:, 1] - y[i]) < clear[:, 2] + s).any():
                continue
            if any(math.hypot(x[i] - a, y[i] - b) < (s + c) * .9 for a, b, c in taken):
                continue
            if min(math.hypot(x[i] - a, y[i] - b) for a, b, _ in STOPS.values()) < away[i] * .6:  # Another stop already takes care of this place
                continue
            taken.append((x[i], y[i], s))
            count += 1
            shape = int(rng.integers(5, 9)) if bed_ else int(rng.integers(0, 5))
            out.append((x[i], y[i], z[i] + s * .16, s, rng.uniform(0, 6.28), rng.normal(0, .2), shape, rng.uniform(.8, 1.12)))
    every = np.vstack([[r for r in out if is_free(*r[:2], r[3])], more_rocks(taken)])
    # The iron has to shine in the eyes of who lands, so no big rocks stand in between
    (ax, ay, _), (bx, by) = STOPS["base"], IRON
    far = math.hypot(bx - ax, by - ay)
    along = ((every[:, 0] - ax) * (bx - ax) + (every[:, 1] - ay) * (by - ay)) / far
    aside = np.abs((every[:, 0] - ax) * (by - ay) - (every[:, 1] - ay) * (bx - ax)) / far
    return every[~((every[:, 3] > .5) & (along > 0) & (along < far) & (aside < 1.2 + every[:, 3]))]


def is_free(x, y, s):
    """Not on the tracks, and not where something else stands."""
    if any(math.hypot(x - a, y - b) < c + s for a, b, c in ((*SIGHTS["parachute"][:2], 1.6), (*SIGHTS["iron"][:2], 1.5), (*SIGHTS["devil"][:2], 1.5), (*IRON, 1.9), (*SHELL[:2], 2.7))):
        return False
    return abs(np.hypot(DRIVE[:, 0] - x, DRIVE[:, 1] - y).min() - .6) > .8 + s and math.hypot((x - LOOKOUT[0]) / 22, (y - LOOKOUT[1]) / 20) > 1


def more_rocks(taken):
    """Around the places on the side. They have their own dice, so the rocks along the river stay where they are painted."""
    rng, out = np.random.default_rng(31), []
    for name, many in (("parachute", 130), ("iron", 120), ("devil", 120), ("lookout", 26)):
        sx, sy, _ = SIGHTS[name]
        top, count = name == "lookout", 0
        ahead = [spot(name, turn, away) for turn in (-30, -15, 0, 15, 30) for away in (1.2, 2.2, 3.2)]
        away = np.exp(rng.uniform(math.log(1.7), math.log(14 if top else 40), many * 6))
        turn = rng.uniform(0, 2 * np.pi, len(away))
        x, y = sx + away * np.sin(turn), sy + away * np.cos(turn)
        size = np.maximum(.05, away * .011) * (1 - rng.random(len(away))) ** (-1 / 1.45)
        z, gravel, mud, _ = height(x[None], y[None], False)
        tops, edge = cap(x, y)
        for i in range(len(away)):
            s = float(size[i])
            bad = s > .4 or edge[i] > .9 or math.hypot(x[i] - BALANCED[0], y[i] - BALANCED[1]) < 2.2 + s if top else s > 1.1 or gravel[0, i] > .4 or mud[0, i] > .4 or not is_free(x[i], y[i], s) or math.hypot(x[i] - PARACHUTE[0], y[i] - PARACHUTE[1]) < 10.5
            if bad or count == many or any(math.hypot(x[i] - a, y[i] - b) < .5 + s for a, b in ahead) or any(math.hypot(x[i] - a, y[i] - b) < (s + c) * .9 for a, b, c in taken):
                continue
            if not top and min(math.hypot(x[i] - a, y[i] - b) for a, b, _ in STOPS.values()) < 24:
                continue
            taken.append((x[i], y[i], s))
            count += 1
            out.append((x[i], y[i], float(tops[i] if top else z[0, i]) + s * .16, s, rng.uniform(0, 6.28), rng.normal(0, .2), int(rng.integers(0, 5)), rng.uniform(.8, 1.12)))
    return np.array(out)


def make_rocks(out):
    r = rocks()
    print(f"rocks.bin: {len(r)} rocks")
    np.stack([r[:, 0], r[:, 2], -r[:, 1], *r[:, 3:].T], -1).astype("<f4").tofile(f"{out}/rocks.bin")


# --- What the page reads ----------------------------------------------------------------------------------------------
def write(path, vertices, faces, columns):
    """A shape as plain numbers: how many points, how many numbers for each, how many corners, then all of it."""
    v = np.ascontiguousarray(vertices, "<f4")
    assert v.shape[1] == columns
    with open(path, "wb") as f:
        f.write(np.array([len(v), columns, faces.size], "<u4").tobytes() + v.tobytes() + np.ascontiguousarray(faces, "<u4").tobytes())
    print(f"{os.path.basename(path)}: {len(v)} points, {faces.size // 3} triangles")


def sheet_faces(rows, columns, keep=None, around=False):
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(columns if around else columns - 1), indexing="ij")
    k = (j + 1) % columns
    q = np.stack([i * columns + j, i * columns + k, (i + 1) * columns + k, (i + 1) * columns + j], -1)
    if keep is not None:
        q = q[keep]
    q = q.reshape(-1, 4)
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


MIDDLE, HALF = (-5., 45.), 80.   # The part with a picture of its own: 160 x 160 m
PATCH = 14                       # And around every stop 14 x 14 m, much sharper
WIDE = {"lookout": 22}           # The whole top of the high rock
FAR = 1000.


def corner(stop):
    """The patches lie on whole metres, so their edges fit in the big sheet."""
    sx, sy, _ = PLACES[stop] if stop != "lookout" else (*LOOKOUT[:2], 0)
    half = WIDE.get(stop, PATCH) // 2
    return round(sx) - half, round(sy) - half


def coarse(x, y, table):
    """The height of the big sheet between its points, along the same triangles."""
    u, v = x - (MIDDLE[0] - HALF), y - (MIDDLE[1] - HALF)
    i, j = np.minimum(u.astype(int), int(2 * HALF) - 1), np.minimum(v.astype(int), int(2 * HALF) - 1)
    fu, fv = u - i, v - j
    a, b, c, d = table[j, i], table[j, i + 1], table[j + 1, i + 1], table[j + 1, i]
    return np.where(fu >= fv, a + (b - a) * fu + (c - b) * fv, a + (c - d) * fu + (d - a) * fv)


def big_sheet():
    n = int(2 * HALF) + 1
    xs, ys = np.meshgrid(MIDDLE[0] - HALF + np.arange(n), MIDDLE[1] - HALF + np.arange(n))
    return n, xs, ys, height(xs, ys, False)[0]


def make_patch(out, stop):
    table = big_sheet()[3]
    cx, cy = corner(stop)
    m = PATCH * 8 + 1
    px, py = np.meshgrid(cx + np.arange(m) / 8, cy + np.arange(m) / 8)
    z = height(px, py)[0]
    edge = np.minimum.reduce([px - cx, py - cy, cx + PATCH - px, cy + PATCH - py])
    z = coarse(px, py, table) + (z - coarse(px, py, table)) * smooth(0, 1.6, edge)
    write(f"{out}/ground_{stop}.bin", np.stack([px, z, -py], -1).reshape(-1, 3), sheet_faces(m, m), 3)


def make_big(out):
    n, xs, ys, table = big_sheet()
    keep = np.ones((n - 1, n - 1), bool)
    for stop in STOPS:
        cx, cy = corner(stop)
        i, j = int(cx - xs[0, 0]), int(cy - ys[0, 0])
        keep[j:j + PATCH, i:i + PATCH] = False
    write(f"{out}/ground.bin", np.stack([xs, table, -ys], -1).reshape(-1, 3), sheet_faces(n, n, keep), 3)


def make_far(out):
    turns, rows = 160, 46  # A round sheet up to a kilometre away
    ring = np.exp(np.linspace(math.log(66), math.log(FAR), rows))
    a = np.arange(turns) / turns * 2 * np.pi
    fx, fy = MIDDLE[0] + np.outer(ring, np.sin(a)), MIDDLE[1] + np.outer(ring, np.cos(a))
    fz = height(fx, fy, False)[0]
    inside = np.maximum(np.abs(fx - MIDDLE[0]), np.abs(fy - MIDDLE[1])) < HALF
    fz = fz - np.where(inside, .8, 0)
    write(f"{out}/ground_far.bin", np.stack([fx, fz, -fy], -1).reshape(-1, 3), sheet_faces(rows, turns, None, True), 3)


RIVER_END = int(np.argmin(np.abs(ALONG - (STOP_ALONG["lake"] + 7))))


def make_river(out):
    """A ribbon that is wider than the bed, so the banks cut it off. With every point: how high the ground is there, and how far along the river."""
    pick = np.arange(int(np.argmin(np.abs(ALONG - 95))), RIVER_END, 2)
    p, way = LINE[pick], np.gradient(LINE, axis=0)[pick]
    way /= np.hypot(*way.T)[:, None]
    across = np.linspace(-6, 6, 25)
    rx, ry = p[:, :1] + way[:, 1:] * across, p[:, 1:] - way[:, :1] * across
    level = np.maximum(bed(ALONG[pick]) + DEEP, LAKE)[:, None] + 0 * rx
    rz = height(rx, ry, False)[0]
    write(f"{out}/river.bin", np.stack([rx, level, -ry, rz, np.repeat(ALONG[pick, None], 25, 1)], -1).reshape(-1, 5), sheet_faces(len(pick), 25), 5)


def make_lake(out):
    ring = np.concatenate([[0], np.linspace(.8, 26, 34), np.exp(np.linspace(math.log(28), math.log(FAR * .96), 46))])
    turns = 150
    sx, sy, _ = STOPS["lake"]
    a = np.arange(turns) / turns * 2 * np.pi
    lx, ly = sx + np.outer(ring, np.sin(a)), sy + np.outer(ring, np.cos(a))
    lz = height(lx, ly, False)[0]
    faces = sheet_faces(len(ring), turns, None, True)
    under = (lz < LAKE + .25).ravel()  # Only where there can be water
    faces = faces[under[faces].any(1)]
    write(f"{out}/lake.bin", np.stack([lx, 0 * lx + LAKE, -ly, lz, np.hypot(lx - sx, ly - sy)], -1).reshape(-1, 5), faces, 5)


def make_place(out):
    place = {"stops": {}, "sun": SUN, "lake": LAKE, "map": {"middle": [MIDDLE[0], -MIDDLE[1]], "half": HALF, "patch": PATCH, "far": FAR},
             "along": STOP_ALONG, "river": [95, round(float(ALONG[RIVER_END]), 2)]}
    for stop, (x, y, way) in STOPS.items():
        cx, cy = corner(stop)
        here = place["stops"][stop] = {"at": [x, round(at(x, y), 3), -y], "way": way, "corner": [cx, -cy]}
        if stop != "base":
            here["stones"] = [[round(v, 3) for v in (q[0], at(*q), -q[1])] for q in (spot(stop, *s) for s in STONES)]
            q = spot(stop, *ROVER)
            here["rover"] = [round(v, 3) for v in (q[0], at(*q), -q[1])]
    with open(f"{out}/place.json", "w") as f:
        json.dump(place, f, indent=1)


def look(path, middle, half, size=1100):
    """The land from above, for a quick check."""
    from PIL import Image
    xs, ys = np.meshgrid(middle[0] - half + (np.arange(size) + .5) / size * 2 * half, middle[1] + half - (np.arange(size) + .5) / size * 2 * half)
    z, gravel, mud, sand = height(xs, ys)
    gy, gx = np.gradient(z, 2 * half / size)
    a = math.radians(SUN[0])
    light = np.clip(.55 + 1.3 * (-gx * math.sin(a) + gy * math.cos(a)), .1, 1.4)[..., None]
    c = np.array([.62, .42, .30]) * light + (sand[..., None] * [.10, 0, -.05] + gravel[..., None] * [-.12, -.02, .06] + mud[..., None] * [.05, .08, .08])
    c = c * (1 - .4 * tracks(xs, ys))[..., None]
    wet = z < LAKE
    c = np.where(wet[..., None], c * .6 + np.array([.05, .16, .24]), c)
    for (x, y, r), tint in zip(pads(), [(1, 1, 0)] * 8 + [(0, 1, 1), (1, 1, 1), (1, 1, 1), (1, 1, 1)] * 3):
        c[np.abs(np.hypot(xs - x, ys - y) - r) < half / 300] = tint
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(path)


def job(task):
    what, out, *more = task
    return {"patch": make_patch, "big": make_big, "far": make_far, "river": make_river, "lake": make_lake, "place": make_place, "rocks": make_rocks, "look": lambda o, name, *a: look(f"{o}/_look_{name}.png", *a)}[what](out, *more)


if __name__ == "__main__":
    from multiprocessing import Pool
    folder = sys.argv[1]
    os.makedirs(folder, exist_ok=True)
    tasks = [("patch", folder, s) for s in STOPS] + [(w, folder) for w in ("big", "far", "river", "lake", "place", "rocks")]
    if "look" in sys.argv:
        tasks += [("look", folder, "all", MIDDLE, HALF, 800), ("look", folder, "far", MIDDLE, 700, 700)] + [("look", folder, s, STOPS[s][:2], 9, 700) for s in STOPS]
    with Pool(4) as pool:
        pool.map(job, tasks, 1)
