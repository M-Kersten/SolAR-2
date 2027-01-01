"""The land around the places in the distance on Mercury. The cliff, the hollows, the crater of MESSENGER and the black rocks lie in the same
land as the landing place, where the player already sees them from the crater of Mariner 10. The sunrise is far away, on the other side of the
morning, and has a land of its own. Only numbers here: build_places.py paints it.
Metres. In the world X = right and Y = ahead, seen from where the player lands. For a painter x = right and y = ahead of them. z = up."""
import math

import numpy as np

EYE = 1.45
SUN_YAW, SUN_PITCH, SUN_WIDE = -50., 15., 1.65     # In the world, the same as in build_land.py


def toward(yaw, distance, start=(0., 0.)):
    """A place in a direction. 0 = ahead, 90 = right."""
    return start[0] + distance * math.sin(math.radians(yaw)), start[1] + distance * math.cos(math.radians(yaw))


def yaw_to(start, end):
    return math.degrees(math.atan2(end[0] - start[0], end[1] - start[1]))


MARINER = (9.5, 11.8)                       # The edge of the crater, where the player meets Mariner 10
MESSENGER = toward(-97.1, 1150, MARINER)    # The middle of an old crater with a flat floor, where MESSENGER came down
FLOOR = 112.                                # How far its edge is from there
BRIGHT = toward(118.2, 2986, MARINER)       # A crater that is white from here: it is full of hollows

# Where the player stands, and in which direction they look. The Sun is never in front of them, except where it rises
SPOTS = {
    "Cliff": (toward(72, 3290, MARINER), 66.),
    "Hollows": (toward(-88, 56, BRIGHT), 88.),
    "Messenger": (toward(40 + 180, FLOOR, MESSENGER), 40.),
    "Pencil": (toward(-16, 25.5, MARINER), 78.),
    "Sunrise": ((0., 0.), 0.),
}

# --- Noise -----------------------------------------------------------------------------------------------------------
_order = np.random.default_rng(99).permutation(256).astype(np.int32)
_angle = np.arange(256) / 256 * 2 * np.pi
_gx, _gy = np.cos(_angle).astype(np.float32), np.sin(_angle).astype(np.float32)
_away = 0.  # From the player to every point. What is too small to see from there is left out, or the far ground would sparkle


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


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
    """Hills on hills, the same ones as in build_land.py."""
    seen, total, height = _away * .0042 + .002, 0., np.zeros(np.broadcast(x, y).shape, np.float32)
    for i in range(octaves):
        amount, fade = gain ** i, np.clip(size / seen / 2 - 1, 0, 1)
        layer = grad(x / size + i * 7.3, y / size - i * 3.1, seed + i)
        height += (amount * fade * ((1 - np.abs(layer) * 2) if ridged else layer)).astype(np.float32)
        total += amount
        size /= 2.07
    return height / total


# --- The large land, as in build_land.py -------------------------------------------------------------------------------
def world_of(spot, x, y):
    (wx, wy), heading = SPOTS[spot]
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    return wx + x * c + y * s, wy - x * s + y * c


def seen_from(spot, place):
    """Where a place in the world is for a painter: x and y in metres."""
    (wx, wy), heading = SPOTS[spot]
    yaw, far = yaw_to((wx, wy), place) - heading, math.hypot(place[0] - wx, place[1] - wy)
    return far * math.sin(math.radians(yaw)), far * math.cos(math.radians(yaw))


def cliff_line(X, Y):
    """How far a point is behind the top edge of the great cliff. Negative is in front of it."""
    along, inland = X * .42 - Y * .91, X * .91 + Y * .42
    return inland - (3300 + 750 * np.sin(along / 2100 + .6) + 300 * np.sin(along / 830 + 2) + 210 * fbm(X, Y, 900, 5, .55, seed=6)), along


def world_pits():
    """The craters of the land around the landing place, from a list with the same chances as the one in build_land.py. Only the large
    ones: the small ones lie around the player there."""
    rng, pits = np.random.default_rng(3), []
    for low, high, reach, count in ((.10, .5, 14, 620), (.5, 3, 90, 420), (3, 30, 900, 420), (30, 300, 6000, 300), (300, 1800, 26000, 90)):
        for _ in range(count):
            size = 1 / (1 / low + (1 / high - 1 / low) * rng.random())
            away, angle = reach * math.sqrt(rng.random()), rng.random() * 2 * math.pi
            if away < size * 1.7 + 1.6 or (size > 3 and away < size * 2.6 + 6) or (size > 200 and 2000 < away * math.cos(angle - 1.138) < 6000):
                continue
            young = rng.random() ** 1.6
            if size > 3:
                pits.append((away * math.sin(angle), away * math.cos(angle), size, young))
    return pits


def own_pits(seed, clear, few=1.):
    """Small ones around a player who stands somewhere else. clear = circles that stay empty: x, y and radius"""
    rng, pits = np.random.default_rng(seed), []
    for low, high, reach, count in ((.10, .5, 16, 700), (.5, 3, 95, 420), (3, 28, 900, 330)):
        for _ in range(int(count * few)):
            size = 1 / (1 / low + (1 / high - 1 / low) * rng.random())
            away, angle = reach * math.sqrt(rng.random()), rng.random() * 2 * math.pi
            x, y, young = away * math.sin(angle), away * math.cos(angle), rng.random() ** 1.6
            if away < size * 1.7 + 1.7 or (size > 3 and away < size * 2.6 + 8):
                continue
            if any(math.hypot(x - cx, y - cy) < cr + size * 1.6 for cx, cy, cr in clear):
                continue
            pits.append((x, y, size, young))
    return pits


def pits_of(spot):
    """Every crater around one place, for its painter: x, y, how far the edge is from the middle, and how young it is (0 to 1)."""
    clear = {"Hollows": [(2.45, 3.1, 5.5), (0, 0, 34)], "Messenger": [(0, 60, 62)], "Pencil": [(0, 0, 3), (2, 6, 6)], "Cliff": [(0, 2, 4)], "Sunrise": [(0, 2, 5)]}[spot]
    pits = own_pits({"Cliff": 21, "Hollows": 22, "Messenger": 23, "Pencil": 24, "Sunrise": 25}[spot], clear, {"Hollows": .55, "Messenger": .8}.get(spot, 1.))
    if spot == "Sunrise":
        rng = np.random.default_rng(31)
        for low, high, reach, count in ((28, 300, 6000, 240), (300, 1500, 26000, 70)):
            for _ in range(count):
                size = 1 / (1 / low + (1 / high - 1 / low) * rng.random())
                away, angle = reach * math.sqrt(rng.random()), rng.random() * 2 * math.pi
                if away > size * 2.8 + 30 and not (abs(math.degrees(angle) - 9) < 14 and size > 120):
                    pits.append((away * math.sin(angle), away * math.cos(angle), size, rng.random() ** 1.6))
        return pits
    gone = {"Cliff": [], "Hollows": [(*BRIGHT, 200.)], "Messenger": [(*MESSENGER, 170.)], "Pencil": []}[spot]
    for X, Y, size, young in world_pits():
        x, y = seen_from(spot, (X, Y))
        if math.hypot(x, y) < size * 1.5 + 14 or any(math.hypot(X - gx, Y - gy) < far for gx, gy, far in gone):
            continue
        pits.append((x, y, size, young))
    return pits


# --- What is special about every place ---------------------------------------------------------------------------------
def blobs(seed, count, inside, sizes):
    """Round spots that melt together: x, y and radius. inside(rng) gives a place."""
    rng = np.random.default_rng(seed)
    found = []
    while len(found) < count:
        x, y = inside(rng)
        found.append((x, y, sizes[0] * (sizes[1] / sizes[0]) ** (rng.random() ** 1.5)))
    return found


def melt(x, y, spots, reach=4.):
    """How far a point is inside spots that melt together: 1 is their edge."""
    total = np.zeros(np.broadcast(x, y).shape, np.float32)
    for cx, cy, size in spots:
        part = np.nonzero((np.abs(x - cx) < size * reach) & (np.abs(y - cy) < size * reach))
        if part[0].size == 0:
            continue
        d = ((x[part] - cx) ** 2 + (y[part] - cy) ** 2) / size ** 2
        total[part] += np.maximum(1 / (d + .02) - 1 / reach ** 2, 0).astype(np.float32) ** 1.4
    return total


# Hollows are holes with a steep side and a flat floor, and without an edge that stands up
SHADOW_PLACE = (2.45, 3.1)   # The middle of the ground where the shadow of the player falls. It stays flat: there the game makes a hollow
SHADOW_REACH = 4.4
TERRACE = 13.                # How high the player stands above the floor of the crater, to look down into the holes


LEDGE = ((-1.0, -1.7), (4.6, 5.9))  # The terrace is a tongue of land that points the way of the shadows


def hollow_spots():
    def on_terrace(rng):  # On the tongue, but not where the player and the robot stand, or where the shadow falls
        while True:
            x, y = rng.uniform(-7, 8), rng.uniform(-7, 9)
            t = max(0., min(1., ((x + 1.) * 5.6 + (y + 1.7) * 7.6) / (5.6 ** 2 + 7.6 ** 2)))
            if math.hypot(x + 1. - t * 5.6, y + 1.7 - t * 7.6) < 2.2 and (y < -2.0 or x < -1.7):
                return x, y

    def on_floor(rng):
        away, angle = 24 + 100 * rng.random() ** .75, math.radians(rng.uniform(-85, 80))
        return away * math.sin(angle), away * math.cos(angle)

    def on_wall(rng):
        away, angle = rng.uniform(118, 205), math.radians(rng.uniform(-62, 58))
        return away * math.sin(angle), away * math.cos(angle)
    tiny = blobs(41, 13, on_terrace, (.20, .55))
    # A few places where many of them grew into each other, with single ones around
    floor = blobs(42, 60, on_floor, (1.6, 6.5))
    for i, (x, y, reach) in enumerate(((-11, 41, 10), (13, 46, 10), (-34, 36, 12), (3, 70, 17), (-36, 76, 17), (41, 72, 15), (-4, 106, 19), (35, 112, 17))):
        floor += blobs(61 + i, 17, lambda rng, x=x, y=y, reach=reach: (x + reach * rng.normal(0, .62) * 1.3, y + reach * rng.normal(0, .62)), (2.0, 7.2))
    return tiny, [spot for spot in floor if math.hypot(spot[0], spot[1]) > 22 + spot[2] * 1.4] + blobs(43, 42, on_wall, (3., 9.))


def hollows(x, y, away, z, made):
    """The bright crater from the inside: a floor full of holes, seen from a terrace at the foot of its wall."""
    cx, cy = seen_from("Hollows", BRIGHT)
    px, py = x - cx, y - cy
    turn = np.arctan2(px, py)
    aside, ahead = np.sin(turn), np.cos(turn)  # For what follows the wall all around: the angle itself jumps behind the player
    far = np.hypot(px, py) + 7 * fbm(x, y, 46, 4, .55, seed=51) + 2.2 * fbm(x, y, 9, 4, .55, seed=52) * smooth(10, 26, away)
    # The wall behind the player is low, or its shadow would fall over them
    sunny = smooth(-.55, .55, np.cos(turn - math.radians(4)))
    top = 12 + 27 * sunny
    t = np.clip((far - 84) / 58 + .12 * fbm(aside * 3.1, ahead * 3.1 + 2.2, 1, 4, .55, seed=39), 0, 1)
    ledges = np.interp(t, (0, .10, .34, .46, .74, .83, 1), (0, .045, .40, .45, .83, .865, 1.))
    # Gullies go down the wall, but never in a straight line. The low wall is close to the player, so there they are shallow
    across = 9 + far * .012
    wander, sway = .75 * fbm(x, y, 21, 5, .6, seed=61), .75 * fbm(x, y, 21, 5, .6, seed=62)
    gully = np.maximum(fbm(aside * across + wander, ahead * across + sway, 1, 5, .58, True, seed=53) - .15, 0) * (.35 + .65 * sunny)
    wall = top * (ledges + (.10 * gully + .055 * fbm(x, y, 33, 6, .58, seed=50)) * smooth(0, .2, t) * smooth(1.15, .8, t))
    outside = np.maximum(far - 142, 0)
    wall = np.where(far > 142, top * np.exp(-outside / 75) + z * smooth(0, 160, outside), wall)
    floor = .9 * fbm(x, y, 31, 6, .55, seed=54) * smooth(6, 26, away) + .05 * fbm(x, y, 2.4, 6, .55, seed=3)
    z = np.where(far > 84, wall + floor * smooth(112, 84, far), floor)
    # The terrace: flat where the shadow of the player falls, and then a slope with rubble
    (ax, ay), (bx, by) = LEDGE
    along = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    off = np.hypot(x - ax - along * (bx - ax), y - ay - along * (by - ay)) - 2.5
    off = off + (.55 * fbm(x, y, 2.6, 4, .55, seed=48) + 1.9 * fbm(x, y, 8, 4, .55, seed=45) * smooth(2, 7, off)) * smooth(-.6, 1.2, off)
    z = z + TERRACE * (1 - np.interp(off, (0, .5, 1.6, 4.5, 8.5, 13, 20), (0, .012, .085, .33, .66, .91, 1.))) * (1 + .06 * fbm(x, y, 3, 5, .6, seed=49) * smooth(1, 4, off))
    # The hollows themselves: a steep edge, and then a flat floor with lumps on it
    tiny, large = hollow_spots()
    warp = .30 + .010 * np.minimum(away, 90)
    bx, by = 1.9 * fbm(x, y, 7.5, 5, .58, seed=55), 1.9 * fbm(x, y, 7.5, 5, .58, seed=57)
    sx, sy = .20 * fbm(x, y, .9, 4, .58, seed=56), .20 * fbm(x, y, .9, 4, .58, seed=58)
    near = smooth(16, 10, away)
    in_tiny, in_large = melt(x + sx, y + sy, tiny, 3.) * near, melt(x + bx, y + by, large) * (1 - near)
    deep_tiny, deep_large = smooth(.92, 1.32, in_tiny), smooth(.95, 1.16, in_large)
    depth = (2.7 + 1.5 * fbm(x, y, 34, 2, seed=59)) * (.62 + .38 * smooth(1.1, 2.4, in_large))
    z = z - .15 * deep_tiny - depth * deep_large
    inside = np.maximum(deep_tiny, deep_large)
    z = z + (.05 * fbm(x, y, .9, 5, .6, seed=59) * deep_tiny + .55 * np.maximum(fbm(x, y, 3.1, 5, .6, seed=47), 0) * deep_large)
    # Light floors, and light dust in rags around every hole
    rags = .5 + .9 * fbm(x, y, 3.3, 6, .62, seed=60) * (1 - near) + .9 * fbm(x, y, .7, 5, .62, seed=60) * near
    ring = np.maximum(smooth(.45, 1.0, in_tiny), smooth(.42, 1.0, in_large)) * np.clip(rags, 0, 1) * .62
    made["bright"] = np.clip(np.maximum(ring, inside * (.80 + .35 * fbm(x, y, 1.6, 5, .6, seed=46))), 0, 1)
    made["dark"] = np.zeros(z.shape, np.float32)
    return z


def cliff(X, Y, x, y, away, z, made):
    """The foot of the great cliff. The player stands on a low hill in front of it."""
    line, along = cliff_line(X, Y)
    # A heap of fallen rock, a steep wall with ribs, and the top edge
    bend = along + 85 * fbm(X, Y, 330, 4, .55, seed=79)
    ribs = 74 * fbm(bend, line * .22, 210, 6, .56, True, seed=61) + 24 * fbm(bend, line * .60, 58, 5, .58, True, seed=62) + 7 * fbm(along, line * .9, 15, 4, .6, seed=63)
    t = line + 300
    t = t + ribs * smooth(-10, 130, t)  # Rubble lies smooth against its foot, and the ribs begin above that
    high = 1 + .10 * fbm(along, along * 0 + 3.3, 900, 3, seed=64)
    wall = np.interp(t, (-150, -60, 0, 70, 118, 150, 205, 238, 300, 420, 1200), (0, 14, 46, 112, 236, 262, 412, 446, 560, 585, 600)) * high
    # Layers: hard ones stick out
    ledge = grad(wall / 23 + .3 * fbm(along, line, 160, 3, seed=65), along / 420, 66) + .6 * grad(wall / 8.5, along / 170 + 4, 67)
    wall = wall + 7.5 * ledge * smooth(40, 150, wall) * smooth(575, 500, wall)
    # Rock that came down spreads out over the plain like dough
    lobe = 0.
    for middle, reach, wide, high_ in ((-420, 210, 190, 22), (520, 150, 150, 15), (930, 240, 210, 26)):
        off = (along - LINE_HERE - middle) / wide
        edge = reach * np.sqrt(np.clip(1 - off ** 2, 0, 1)) * (1 + .16 * fbm(X, Y, 60, 4, .55, seed=68))
        into = np.clip((t + 60 + edge) / 26, 0, 1) * (np.abs(off) < 1) * (t < 40)
        lobe = np.maximum(lobe, high_ * into ** .55 * (1 + .30 * fbm(X, Y, 21, 5, .58, True, seed=69)))
    z = z * smooth(-40, -260, t) + np.maximum(wall, lobe)
    made["scarp"] = smooth(18, 70, wall) * smooth(640, 560, wall)
    made["bright"] = np.maximum(made["bright"] * (1 - made["scarp"]), .32 * smooth(.1, .5, fbm(along, line * .15, 95, 5, .6, seed=70)) * made["scarp"])
    hill = 15.5 * np.exp(-(np.hypot(x * .8, y + 9) / 50) ** 2.6)  # Of the player
    return z + hill


LINE_HERE = 0.  # Where the player at the cliff stands along it


def messenger(x, y, away, z, made):
    """An old crater with a flat floor of lava, seen from its edge. MESSENGER made the small fresh one in the middle."""
    cx, cy = 0., FLOOR
    far = np.hypot(x - cx, y - cy)
    turn = np.arctan2(x - cx, cy - y)
    edge = FLOOR * (1 + .045 * fbm(np.cos(turn) * 3, np.sin(turn) * 3, 1.3, 4, .55, seed=71)) - 2.5 + 1.6 * fbm(x, y, 5.5, 4, .55, seed=72) * smooth(1.2, 5, away)
    inward = edge - far
    steps = np.interp(inward, (-4, 0, .5, 1.6, 3.4, 4.6, 8.2, 9.8, 14.5, 17, 25, 34, 200), (0, -.05, -.5, -2.6, -3.2, -5.6, -6.6, -9.4, -11.1, -13.0, -15.2, -15.9, -16.1))
    rough = smooth(0, 1.5, inward) * smooth(36, 18, inward)
    z = z * smooth(2.4, -.8, inward) + steps + (.55 * fbm(x, y, 3.6, 5, .58, seed=73) + .9 * fbm(x, y, 12, 4, .55, seed=74)) * rough
    floor = smooth(24, 36, inward)
    z = z + (.16 * fbm(x, y, 14, 5, .5, seed=75) + .07 * fbm(x, y, 2.6, 5, .55, seed=3)) * floor
    # Low wrinkles in the lava
    z = z + 1.0 * np.maximum(fbm(x, y, 58, 4, .5, True, seed=76) - .52, 0) * 2.2 * floor
    q = np.hypot(x - WRECK[0], y - WRECK[1])
    angle = np.arctan2(x - WRECK[0], y - WRECK[1])
    part = q / (WRECK_SIZE * (1 + .05 * np.sin(angle * 5 + 1) + .03 * np.sin(angle * 11)))
    bowl = np.where(part < 1, -WRECK_SIZE * .36 * (1 - part ** 2.2) + WRECK_SIZE * .10, WRECK_SIZE * .10 * np.maximum(part, .01) ** -3.2) * smooth(3.6, 2.1, part)
    z = z + bowl * floor
    rays = np.clip(.45 + .75 * grad(angle * 2.6 + 3, q * 0 + 1.7, 77) + .35 * grad(angle * 7.1, q * 0 + 5.2, 78), 0, 1)
    made["bright"] = np.maximum(made["bright"], np.where(part < 1.15, .75, rays * smooth(6.8, 1.1, part)) * floor * .95)
    made["dark"] = .32 * floor
    return z


WRECK, WRECK_SIZE = (-9., 47.), 8.   # The crater of MESSENGER: its middle, seen by the player, and how far its edge is from there
CREST = [(-14, 7.6), (-9.5, 6.4), (-5.6, 7.0), (-2.6, 5.5), (.4, 5.9), (3.2, 4.4), (6.2, 5.2), (8.4, 3.0), (10.6, 3.4), (13.5, .4), (17, -1.5), (24, -3.4)]
# The foot of the black wall, from the left to the right


def wall_line(x, y):
    """How far a point is behind the foot of the black wall, and how far along it. Beyond both ends the line goes straight on."""
    best, where = np.full(np.broadcast(x, y).shape, 1e9), np.zeros(np.broadcast(x, y).shape)
    side = np.ones(best.shape)
    run = 0.
    for i, ((ax, ay), (bx, by)) in enumerate(zip(CREST, CREST[1:])):
        long = math.hypot(bx - ax, by - ay)
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / long ** 2, 0 if i else -np.inf, 1 if i + 2 < len(CREST) else np.inf)
        d = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
        behind = (y - ay) * (bx - ax) - (x - ax) * (by - ay) > 0
        nearer = d < best
        best, where, side = np.where(nearer, d, best), np.where(nearer, run + t * long, where), np.where(nearer, np.where(behind, 1., -1.), side)
        run += long
    return best * side, where


def pencil(x, y, away, z, made):
    """A step in the land, a few metres high, where black rock comes out of the ground: it is full of graphite."""
    inside, along = wall_line(x, y)
    inside = inside + .55 * fbm(x, y, 2.3, 4, .55, seed=81) * smooth(2.2, 4.2, away) + .16 * fbm(x, y, .5, 3, .55, seed=82)
    high = 3.5 + 1.15 * fbm(along, along * 0 + 1.3, 9, 4, .55, seed=83) + .5 * fbm(along, along * 0, 1.9, 3, .55, seed=84)
    ends = smooth(-1.5, 3.5, along) * smooth(66, 43, along)
    high = high * ends * (.55 + .45 * smooth(39, 27, along))
    lean = .22 * along + .55 * fbm(along, inside, 5.5, 3, .55, seed=91)  # The layers do not lie flat
    where = inside + .20 * smooth(1, 7, along) * np.abs(fbm(along * 1.0, inside * .3, 1.35, 3, .6, seed=92)) ** .7 * smooth(-.3, .2, inside)
    up = np.interp(where, (-1.5, -.40, 0, .20, .44, .62, .80, 1.05, 1.45, 2.1, 4.5), (0, .045, .11, .34, .47, .70, .79, .925, .965, 1., 1.))
    level = up * high + lean
    ledge = .085 * grad(level / .52, along / 6.5 + 3, 86) + .040 * grad(level / .19, along / 3.1, 85) + .06 * fbm(along, level, .42, 4, .6, seed=93)
    wall = high * up + ledge * smooth(.08, .25, up) * smooth(1, .90, up) * ends
    back = np.maximum(inside - 2, 0)
    # Behind the wall the land is flat, or it would stick out above it. Beyond its ends and far away it is the same land as everywhere
    flat = smooth(-34, -3, along) * smooth(95, 55, along) * smooth(420, 160, inside)
    wall = wall * np.exp(-back / 46) + .35 * fbm(x, y, 7, 5, .55, seed=87) * smooth(.4, 4, inside) * flat
    dark = smooth(-.9, .1, inside + .5 * fbm(x, y, 1.1, 5, .6, seed=88)) * smooth(9, 2.6, inside + 1.6 * fbm(x, y, 3.2, 4, .6, seed=89)) * smooth(-2, 1.5, along) * smooth(64, 48, along)
    # Black crumbs fell down in front of it
    spill = smooth(-3.4, -.4, inside + 1.1 * fbm(x, y, 1.4, 5, .62, seed=90)) * smooth(-2, 2, along) * smooth(62, 46, along)
    made["dark"] = np.maximum(dark, .62 * spill)
    made["bright"] = made["bright"] * (1 - made["dark"])
    return z * (1 - flat * smooth(.5, 3.5, np.maximum(inside + 3, 0))) + wall


def sunrise(x, y, away, z, made):
    """The edge of the night. High mountains on both sides, because those see the Sun first, and a low horizon where it comes up."""
    turn, far = np.degrees(np.arctan2(x, y)), away
    ridge = 0.
    # Where a chain of mountains runs (degrees), how far away (metres), how wide it is across, and how high
    for middle, spread, distance, across, high, seed in ((-66, 42, 4300, 1050, 900, 91), (84, 47, 4700, 1150, 1020, 97), (41, 12, 7800, 1200, 540, 93), (-27, 8, 9400, 1300, 430, 94), (158, 44, 6200, 1500, 1100, 95), (-140, 38, 5600, 1400, 950, 96)):
        off = (turn - middle + 180) % 360 - 180
        part = smooth(1, .35, np.abs(off) / spread) * np.exp(-((far - distance * (1 + .10 * fbm(turn / 9, turn * 0 + seed, 1, 3, seed=seed))) / across) ** 2)
        if np.max(part) < 1e-3:
            continue
        rough = .60 + .62 * fbm(x, y, 1700, 8, .50, True, seed=seed)
        ridge = np.maximum(ridge, high * part * np.maximum(rough, .05))
    clear = smooth(16, 26, np.abs((turn - SUNRISE_YAW + 180) % 360 - 180))
    z = z * (.35 + .65 * np.maximum(clear, smooth(1800, 600, far))) + ridge
    hill = 6.5 * np.exp(-(np.hypot(x, y + 14) / 46) ** 2.4)  # The player stands a bit higher, and looks out over the land
    return z + hill


SUNRISE_YAW, SUNRISE_HIGH = 9., 8.   # Where the Sun comes up: to the right of the robot. And how high it is when it stands still


def ground(spot, x, y, craters, level):
    """Height, and what the ground is made of. x and y are metres from the player, craters gives the height of all craters."""
    global _away
    _away = np.hypot(x, y)
    away = _away
    stand = smooth(.7, 4.5, away)  # Flat where the player stands
    X, Y = world_of(spot, x, y)
    pits, fresh = craters
    pits = pits - level
    if spot == "Sunrise":
        X, Y = x + 5200, y - 8100
    z = 5.5 * fbm(X, Y, 260, 6, .5, seed=1) * smooth(3, 90, away) + 90 * fbm(X, Y, 5200, 5, .5, seed=2) * smooth(200, 5000, away)
    z = z + (.09 * fbm(X, Y, 2.6, 7, .55, seed=3) + .018 * fbm(X, Y, .22, 4, .6, seed=9)) * (.25 + .75 * stand) + pits * (.15 + .85 * stand)
    z = z + (.85 * fbm(X, Y, 11, 4, .5, seed=21) + .10) * smooth(3.2, 10, away) + 2.1 * fbm(X, Y, 38, 4, .5, seed=22) * smooth(12, 40, away)
    made = {"bright": fresh.astype(np.float32), "dark": np.zeros(z.shape, np.float32), "scarp": np.zeros(z.shape, np.float32)}
    if spot == "Cliff":
        z = cliff(X, Y, x, y, away, z, made)
    elif spot != "Sunrise":  # The cliff in the distance
        line, _ = cliff_line(X, Y)
        z = z + smooth(-420, 260, line) ** 1.25 * (560 + 90 * fbm(X, Y, 1500, 5, seed=7)) + 46 * fbm(X, Y, 420, 7, .56, True, seed=8) * np.exp(-(line / 420) ** 2)
    if spot == "Hollows":
        z = hollows(x, y, away, z, made)
    elif spot == "Messenger":
        z = messenger(x, y, away, z, made)
    elif spot == "Pencil":
        z = pencil(x, y, away, z, made)
    elif spot == "Sunrise":
        z = sunrise(x, y, away, z, made)
    lumps = .030 * fbm(x, y, .55, 5, .55, seed=41) + .055 * np.maximum(fbm(x, y, 1.15, 4, .55, seed=42), 0)
    z = z + lumps * (.18 + .82 * stand) * smooth(16, 7, away)
    return z - away ** 2 / (2 * 2.44e6), made


# --- Things that lie around -----------------------------------------------------------------------------------------------
# Large blocks: x, y, how wide, deep and high they are, how far they are turned and tilted (degrees), which one, and which part of it is in the
# ground. None stands between the player and the Sun, or they would be in the dark
BLOCKS = {
    "Cliff": [
        (2.65, 1.85, 1.5, 1.2, 1.75, 20, 10, 31, .24), (3.9, 3.3, .9, .7, .8, -35, 14, 32, .28), (1.55, 3.0, .44, .36, .34, 50, 12, 33, .25),
        (-3.0, 2.5, 1.3, 1.0, 1.0, -25, 12, 34, .26), (-4.6, 4.4, 1.5, 1.2, 1.35, 10, 15, 35, .26), (-1.75, 3.5, .40, .34, .30, 25, 12, 36, .25),
        (.9, -3.7, 1.9, 1.5, 1.7, 35, 10, 37, .24), (-2.7, -4.2, 1.1, .9, .9, -10, 14, 38, .28),
        (8.6, 13.5, 4.4, 3.4, 4.0, 15, 13, 39, .24), (-7.8, 17, 3.0, 2.4, 2.6, -30, 12, 40, .25), (3.2, 27, 5.6, 4.2, 4.6, 40, 14, 41, .25)],
    "Hollows": [
        (-3.4, 1.9, 1.4, 1.1, 1.25, -20, 10, 42, .25), (-4.9, 4.4, .9, .7, .7, 30, 14, 43, .28), (-1.9, -3.1, .9, .75, .7, 15, 12, 44, .28),
        (4.4, -2.6, 1.7, 1.3, 1.5, 25, 11, 45, .25), (2.2, -2.9, .6, .5, .45, -30, 12, 46, .28), (-2.6, 7.4, 1.3, 1.1, 1.05, 45, 13, 47, .27),
        (-13.5, 17, 2.6, 2.1, 2.2, 10, 12, 48, .25), (10.8, 13.4, 2.0, 1.7, 1.5, -15, 14, 49, .27), (6.5, 34, 3.4, 2.6, 2.6, 60, 13, 74, .27)],
    "Messenger": [
        (2.75, .9, 1.35, 1.1, 1.35, 20, 11, 50, .26), (3.6, -1.2, .8, .65, .6, -25, 13, 51, .28), (-3.3, -.5, 1.2, .95, 1.0, -15, 12, 52, .28),
        (-1.7, -3.5, 1.8, 1.4, 1.6, 30, 10, 53, .24), (2.2, -3.2, 1.0, .8, .8, 5, 14, 54, .28), (1.95, 2.1, .42, .36, .32, 40, 12, 55, .28),
        (-6.4, .9, 1.6, 1.3, 1.3, 60, 14, 56, .28), (8.5, 3.0, 2.1, 1.7, 1.8, -20, 12, 57, .27), (24, 33, 3.2, 2.6, 2.6, 25, 14, 58, .28), (-26, 41, 2.8, 2.3, 2.2, 50, 13, 59, .27)],
    "Pencil": [
        (-2.6, 2.2, 1.1, .9, .9, -20, 12, 60, .27), (2.9, 1.4, 1.0, .8, .75, 30, 13, 61, .28), (-3.4, -1.0, 1.5, 1.2, 1.2, 15, 11, 62, .26),
        (1.6, -3.4, 1.7, 1.3, 1.5, -25, 11, 63, .25), (3.3, 3.1, 1.2, 1.0, 1.1, 55, 14, 64, .27), (-1.3, 4.2, .7, .6, .5, 25, 13, 65, .28), (7.6, 1.2, 1.6, 1.3, 1.3, -40, 13, 66, .27)],
    "Sunrise": [
        (2.55, 2.0, 1.4, 1.1, 1.5, 25, 11, 67, .25), (3.9, 3.9, 1.0, .8, .8, -30, 14, 68, .28), (-3.1, 2.3, 1.2, 1.0, 1.05, -15, 12, 69, .27),
        (-1.4, -3.5, 1.7, 1.4, 1.5, 35, 11, 70, .25), (3.0, -2.2, 1.0, .8, .8, 10, 13, 71, .28), (5.8, 10.2, 2.9, 2.3, 2.6, -20, 12, 72, .25), (-6.8, 12.4, 2.4, 1.9, 2.0, 40, 13, 73, .26)],
}
DARK_BLOCKS = {60, 61, 64, 65, 66}  # Pieces that came out of the black wall
# A crater with loose stones around its edge: its middle and its radius
STONY = {"Messenger": (WRECK[0], WRECK[1], WRECK_SIZE)}
# The pale slab to draw on: where its middle is, how wide, high and thick it is, where it looks (degrees) and how far it leans back
SLAB = dict(at=(.47, .82), wide=.90, high=.84, thick=.15, looks=210., leans=26., middle=.99)
# Stones with a flat top, to put real things on: where they are, how wide and deep they are, how high their top is above the feet of the player, how
# far they are turned (degrees), and which one
TABLES = {"Cliff": [(.95, 1.45, .54, .46, .47, -26, 201)], "Pencil": [(1.10, .33, .60, .44, .62, -68, 205)]}


_away = np.zeros((1, 1)) + 3.
LINE_HERE = float(cliff_line(*(np.array([[v]]) for v in SPOTS["Cliff"][0]))[1][0, 0])
