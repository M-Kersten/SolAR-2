"""The land around the landing place on Venus, and the places where the player can stand. One landscape for all of them, so what they
see in the distance is really where they get to. Only numbers here: build_places.py paints it.
Metres. X = right, Y = ahead and z = up, seen from the drill site: where the player meets Venera 13."""
import math

import numpy as np

EYE = 1.45


def toward(yaw, distance, start=(0., 0.)):
    """A place in a direction. 0 = ahead, 90 = right."""
    return start[0] + distance * math.sin(math.radians(yaw)), start[1] + distance * math.cos(math.radians(yaw))


def yaw_to(start, end):
    return math.degrees(math.atan2(end[0] - start[0], end[1] - start[1]))


DRILL_SITE = (0., 0.)
VENERA = (1.04, 2.87)                    # Venera 13, as in the game
LANDING = toward(12 + 180, 16, VENERA)   # From here the player sees it at work, a bit to the right

# A volcano with a lake of lava. It is lower on the side of the drill site, and there the lava runs out
VOLCANO = toward(-5, 6300)
RIM, LAKE = 158., 134.       # From the middle to the edge of the crater, and to the shore of the lake
LAKE_BELOW_RIM = 34.
OUTFLOW = yaw_to(VOLCANO, DRILL_SITE)

# Flat round hills of thick lava, some on top of each other: place, radius, height, and the height of what it lies on
def pile(yaw, distance, *layers):
    """Pancakes on top of each other, each a bit aside: radius, height, and how far aside to the right and ahead. None sticks out over
    the one below: that would make a straight wall, with stripes in the painting."""
    x, y = toward(yaw, distance)
    out, on = [], 0.
    for radius, high, right, ahead in layers:
        out.append((x + right, y + ahead, radius, high, on))
        on += high * .97
    return out


PILES = [pile(-118, 1900, (430., 66., 0, 0), (365., 60., -34, 22), (300., 56., 0, 0)), pile(-143, 1760, (330., 62., 0, 0), (262., 52., 30, 24)), pile(-100, 1720, (250., 58., 0, 0)),
         pile(-107, 2900, (480., 88., 0, 0), (390., 74., 40, 0)), pile(-130, 2900, (470., 92., 0, 0)), pile(-155, 2700, (400., 84., 0, 0))]
PANCAKES = [cake for some in PILES for cake in some]
MAIN_PANCAKE = PILES[0][0]

# The high mountain with a top of metal frost
MOUNTAIN = toward(141, 5600)
SNOW_LINE = 1180.

TWIN = toward(-60, 24)       # Venera 14
BALLOON = toward(75, 40)

# Every place looks in such a direction that the robot has room on the left: he may not stand in front of another place to go to
SPOTS = {
    "Landing": (LANDING, 0.),
    "DrillSite": (DRILL_SITE, 0.),
    "Twin": (toward(-35 + 180, 3.7, TWIN), -35.),
    "Volcano": (VOLCANO, 0.),  # On the edge of the crater, see below
    "Pancakes": (toward(yaw_to(MAIN_PANCAKE, DRILL_SITE) + 9, 430 + 400, MAIN_PANCAKE), yaw_to(MAIN_PANCAKE, DRILL_SITE) + 9 + 180),
    "Summit": (toward(-80, 1000, MOUNTAIN), 59.),
}

# --- Noise -----------------------------------------------------------------------------------------------------------
_order = np.random.default_rng(99).permutation(256).astype(np.int32)
_angle = np.arange(256) / 256 * 2 * np.pi
_gx, _gy = np.cos(_angle), np.sin(_angle)
_away = 0.  # From the eyes to every point. What is too small to see from there is left out, or the far ground would sparkle


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grad(x, y, seed=0):
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    xi, yi = xi.astype(np.int64) + seed * 37, yi.astype(np.int64) + seed * 91
    u, v = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)

    def corner(i, j):
        h = _order[(_order[(xi + i) & 255] + yi + j) & 255]
        return _gx[h] * (fx - i) + _gy[h] * (fy - j)
    a, b, c, d = corner(0, 0), corner(1, 0), corner(0, 1), corner(1, 1)
    top, bottom = a + (b - a) * u, c + (d - c) * u
    return (top + (bottom - top) * v) * 1.5


def fbm(x, y, size, octaves, gain=.5, ridged=False, seed=0):
    """Hills on hills."""
    seen, total, height = _away * .0042 + .002, 0., np.zeros(np.shape(x))
    for i in range(octaves):
        amount, fade = gain ** i, np.clip(size / seen / 2 - 1, 0, 1)
        layer = grad(x / size + i * 7.3, y / size - i * 3.1, seed + i)
        height += amount * fade * ((1 - np.abs(layer) * 2) if ridged else layer)
        total += amount
        size /= 2.07
    return height / total


def cells(x, y, size, seed=0):
    """For every point: distance to the edge of its cell, and four random numbers of that cell. For plates of rock."""
    px, py = x / size, y / size
    xi, yi = np.floor(px).astype(np.int64), np.floor(py).astype(np.int64)
    first, second = np.full(px.shape, 9.), np.full(px.shape, 9.)
    who = np.zeros(px.shape, np.int32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            h = _order[(_order[(xi + i + seed * 17) & 255] + yi + j) & 255]
            d = np.hypot(px - (xi + i + .5 + .42 * _gx[h]), py - (yi + j + .5 + .42 * _gy[h]))
            nearer = d < first
            second = np.where(nearer, first, np.minimum(second, d))
            who = np.where(nearer, h, who)
            first = np.where(nearer, d, first)
    r = np.random.default_rng(seed + 5).random((256, 4))
    return (second - first) * size, r[who]


# --- The land --------------------------------------------------------------------------------------------------------
def volcano(X, Y):
    """Height, how fresh and black its lava is, and how much it glows."""
    x, y = X - VOLCANO[0], Y - VOLCANO[1]
    d, a = np.hypot(x, y), np.arctan2(x, y)
    out = math.radians(OUTFLOW)
    aside = (a - out + np.pi) % (2 * np.pi) - np.pi
    rim = RIM * (1 + .022 * np.sin(a * 3 + 1) + .014 * np.sin(a * 7 + 2) + .008 * np.sin(a * 13))
    shore = LAKE * (1 + .030 * np.sin(a * 3 + 1.4) + .02 * np.sin(a * 5) + .012 * np.sin(a * 11 + 1))
    wide = np.clip(1 - d / 5400, 0, 1) ** 1.35 * 780
    cone = np.clip(1 - d / 1650, 0, 1) ** 1.12 * 760
    rough = smooth(5400, 3000, d) * smooth(rim * 1.5, rim * 4.5, d)
    z = wide + cone + rough * (52 * fbm(X, Y, 760, 7, .55, True, seed=13) + 9 * fbm(X, Y, 90, 6, .55, seed=17))
    top = np.clip(1 - RIM / 5400, 0, 1) ** 1.35 * 780 + np.clip(1 - RIM / 1650, 0, 1) ** 1.12 * 760
    # The crater: a wall of old flows on top of each other, in steps, and a flat floor that the lake covers. Pieces of the edge fell in,
    # but not where the player stands
    other = smooth(20, 45, np.abs((np.degrees(a) - BESIDE + 180) % 360 - 180))
    rim = rim * (1 - other * .055 * smooth(-.05, .30, fbm(a * 150, a * 0, 70, 3, .5, True, seed=91)))
    inside = smooth(rim * 1.012, rim * .985, d)
    down = np.clip((rim - d) / np.maximum(rim - shore, 1), 0, 2.2)
    ledges = .16 * np.sin(down * 13 + 1.2 * np.sin(a * 4)) * smooth(0, .15, down) * smooth(1.25, .9, down)
    flows = down * 7 + 1.1 * fbm(a * 150, d * 0, 60, 4, seed=92)
    flows = (np.floor(flows) + smooth(.30, .62, flows % 1) - flows) / 7 * smooth(1.3, 1., down) * other
    gullies = (4.5 - 1.9 * other) * fbm(a * 170, d * .5, 24, 5, .55, True, seed=23) * smooth(0, .3, down) * smooth(1.3, .8, down)
    wall = top - LAKE_BELOW_RIM * (down ** .9 + ledges * .5 * (1 - .6 * other) + flows * .85) - 9 * smooth(1, 1.7, down) + gullies
    lip = top + 1.6 * fbm(X, Y, 40, 5, .5, seed=29) + other * 6.5 * np.maximum(-.2, fbm(a * 150, a * 0, 46, 4, .55, True, seed=93))
    z = np.where(d < rim * 1.25, np.minimum(np.maximum(z, lip - 70 * smooth(rim * 1.02, rim * 1.16, d)), lip + 1.5), z)
    z = z * (1 - inside) + np.minimum(wall, lip) * inside
    # The river of lava: down the slope to the landing place, with a branch
    along, side = d * np.cos(aside), d * np.sin(aside)
    bend = 26 * np.sin(along / 160) * smooth(200, 600, along) + 95 * np.sin(along / 520 + .4) * smooth(400, 1800, along)
    river = np.zeros(d.shape)
    for start, end, shift, width in ((LAKE * .97, 4300, 0, 1.), (1500, 3500, .20, .7), (2300, 5000, -.13, .6)):
        middle = bend + shift * np.maximum(0, along - start)
        w = width * (7 + .013 * along) * (1 + .35 * fbm(X, Y, 130, 4, seed=31))
        river = np.maximum(river, smooth(w, w * .45, np.abs(side - middle)) * smooth(start * .96, start * 1.02, along) * smooth(end, end * .7, along))
    # Here the edge is broken, and the lava runs out as high as the lake
    main = np.abs(side - bend)
    gap = top - LAKE_BELOW_RIM + .6 + 38 * smooth(9, 88, main + 5 * fbm(X, Y, 22, 4, seed=33)) - .30 * np.maximum(0, along - RIM)
    z = np.where((along > LAKE * .8) & (along < RIM * 2.4) & (main < 100), np.minimum(z, gap), z)
    z = z - river * (3 + 3 * smooth(200, 900, along)) * smooth(RIM * 1.1, RIM * 2.2, d)
    black = np.maximum(smooth(3600, 1200, d + 700 * fbm(X, Y, 900, 5, seed=37)), river)
    return z, black, river * (aside > -1.5) * (aside < 1.5) * (along > 0)


def pancakes(X, Y):
    """Height, and how much of a pancake a place is."""
    z, share = np.zeros(X.shape), np.zeros(X.shape)
    for i, (x, y, radius, high, on) in enumerate(PANCAKES):
        px, py = X - x, Y - y
        if np.min(np.hypot(px, py)) > radius * 1.4:
            continue
        a = np.arctan2(px, py)
        q = np.hypot(px, py) / (radius * (1 + .020 * np.sin(a * 3 + i) + .010 * np.sin(a * 7 + i * 2)))
        side = np.clip(1 - np.clip(q, 0, 1) ** 11, 0, 1) ** .5  # Flat on top, with a round edge
        crack = np.abs(((a / (2 * np.pi) * 9 + .10 * np.sin(q * 9 + i)) % 1) - .5) * 2  # Cracks from the middle to the edge
        cracks = smooth(.06, .0, (1 - crack) * q) * smooth(.2, .45, q) * smooth(1.0, .9, q)
        top = 1 + .04 * smooth(.0, .85, q) - .05 * cracks
        rubble = .07 * smooth(1.13, .99, q) * (1 + .6 * fbm(X, Y, 34, 5, .55, seed=41 + i)) * (on == 0)
        here = on * (q < 1) + high * np.maximum(side * top, rubble) + 2.2 * fbm(X, Y, 45, 6, .5, seed=47) * side
        z = np.maximum(z, here * (q < 1.15))
        share = np.maximum(share, smooth(1.05, .97, q))
    return z, share


def round_ridges(X, Y):
    """Hills on hills with a crest, like fbm with ridged, but the crest is round."""
    height, total, size = np.zeros(X.shape), 0., 1500.
    seen = _away * .0042 + .002
    for i in range(4):
        layer = grad(X / size + i * 7.3, Y / size - i * 3.1, 53 + i)
        height += .52 ** i * np.clip(size / seen / 2 - 1, 0, 1) * (1 - np.sqrt(4 * layer ** 2 + .03) + .06)
        total += .52 ** i
        size /= 2.07
    return height / total


def mountain(X, Y):
    """Height, and how much frost there is."""
    x, y = X - MOUNTAIN[0], Y - MOUNTAIN[1]
    a = np.arctan2(x, y)
    d = np.hypot(x * 1.12, y) * (1 + .10 * np.sin(a * 3 + .6) + .06 * np.sin(a * 5 + 2))
    q = np.clip(1 - d / 3700, 0, 1)
    if not np.any(q > 0):
        return np.zeros(X.shape), np.zeros(X.shape)
    # The smallest folds are 160 metres wide: on a slope as steep as this, smaller ones become a curtain of thin pillars
    # The crests wind and are round. A sharp straight one that runs towards the player looks like a folded card
    ridges = round_ridges(X + 110 * fbm(X, Y, 520, 2, seed=54), Y + 110 * fbm(X, Y, 520, 2, seed=55)) * .930 + .035
    # Real rocks stick out here too (high_places.py)
    small = (fbm(X, Y, 330, 2, .55, True, seed=59) * 1.55 + fbm(X, Y, 18, 5, .5, seed=62) * .035) / 2.2
    z = 1950 * q ** 1.45 + (430 * ridges + 120 * small) * smooth(0, .25, q) * (1 - .35 * smooth(.8, 1, q))
    frost = smooth(SNOW_LINE - 110, SNOW_LINE + 170, z + 210 * fbm(X, Y, 420, 6, .6, seed=61))
    return np.maximum(z, 0) * smooth(0, .06, q), frost


def plain(X, Y, away):
    """The flat ground: plates of lava rock with grit in between."""
    stand = smooth(.7, 4.5, away)
    wx, wy = X + .30 * fbm(X, Y, 1.6, 4, seed=1), Y + .30 * fbm(X, Y, 1.6, 4, seed=2)
    big, a = cells(wx, wy * 1.25, 1.75, 1)
    small, b = cells(wx + .1 * fbm(X, Y, .3, 3, seed=4), wy, .52, 2)
    plate = smooth(.02, .085, big) * (a[..., 0] > .22)
    lift = .035 + .075 * a[..., 1]
    cracked = smooth(.0, .022, small) * (b[..., 0] > .12)
    z = plate * (lift + .030 * b[..., 1] * cracked + .010 * fbm(X, Y, .5, 5, .6, seed=5) - .03 * (1 - cracked))
    z = z * smooth(700, 60, away) + .05 * fbm(X, Y, 4, 6, .5, seed=6) * stand + (1 - plate) * .012 * fbm(X, Y, .12, 4, .6, seed=8)
    return z * (.45 + .55 * stand), plate * cracked


def ropes(X, Y, away):
    """Black lava: round folds like a rug where it was still soft when it stopped, and loose blocks where it was already hard."""
    stand = smooth(.7, 4.5, away)
    # Every fold is a line of the same height on a slope with soft hills, so the folds bend around those
    along = .8 * X + .6 * Y + 2.6 * fbm(X, Y, 3.4, 2, .45, seed=71) + .10 * fbm(X, Y, .7, 3, seed=72)
    wide = .23
    folds = np.abs(np.sin(along / wide * np.pi)) ** .6 * (.65 + .7 * np.clip(.5 + fbm(X, Y, 1.1, 3, seed=74), 0, 1))
    patch = smooth(-.10, .10, fbm(X, Y, 3.4, 4, seed=73))
    edge, r = cells(X + .07 * fbm(X, Y, .5, 3, seed=76), Y + .07 * fbm(X, Y, .5, 3, seed=78), .46, 6)
    blocks = smooth(.0, .06, edge) * (.03 + .12 * r[..., 0] ** 2)
    z = patch * .036 * folds * smooth(13, 6, away) + (1 - patch) * blocks * smooth(60, 16, away)
    return z * (.35 + .65 * stand) + .08 * fbm(X, Y, 4, 5, .5, seed=75) * stand + .006 * fbm(X, Y, .22, 3, .5, seed=77)


def fresh_ropes(X, Y, away):
    """At the edge of the crater: thick ropes of lava in lobes that flowed over each other. Also where it is still hot in between."""
    lobe, r = cells(X + .5 * fbm(X, Y, 1.9, 3, seed=83), Y + .5 * fbm(X, Y, 1.9, 3, seed=84), 1.7, 9)
    turn = r[..., 0] * 2 * np.pi
    along = X * np.cos(turn) + Y * np.sin(turn) + .55 * fbm(X, Y, 1.6, 3, .5, seed=85)
    folds = np.abs(np.sin(along / (.15 + .10 * r[..., 1]) * np.pi)) ** .55 * smooth(-.25, .15, fbm(X, Y, 1.5, 3, seed=86))
    round_ = smooth(.0, .34, lobe) ** .5
    z = (.075 * folds * round_ + .10 * round_ + .10 * r[..., 2]) * smooth(24, 9, away)
    return z, smooth(.045, .0, lobe) * smooth(-.05, .12, fbm(X, Y, 2.4, 3, seed=87))


def big(X, Y):
    """What the player sees from far away."""
    rolling = 26 * fbm(X, Y, 1300, 6, .52, seed=9) * smooth(200, 1500, np.hypot(X, Y))
    v, black, river = volcano(X, Y)
    p, cake = pancakes(X, Y)
    m, frost = mountain(X, Y)
    return rolling * (1 - np.clip(cake, 0, 1)) + v + p + m, {"black": black, "ember": river, "cake": cake, "frost": frost, "rock": smooth(60, 500, m)}


def edge_of_crater(yaw):
    a = math.radians(yaw)
    return RIM * (1 + .022 * math.sin(a * 3 + 1) + .014 * math.sin(a * 7 + 2) + .008 * math.sin(a * 13))


# Beside the place where the lava runs out: the lake is ahead, and to the right the player sees the lava run down to where they landed
BESIDE = OUTFLOW + 62
SPOTS["Volcano"] = (toward(BESIDE, edge_of_crater(BESIDE) + 2.6, VOLCANO), BESIDE + 180)
FLAT = {"Landing": (0, 0), "DrillSite": (0, 0), "Twin": (0, 0), "Volcano": (1.3, 3.4), "Pancakes": (4, 60), "Summit": (3.2, 30)}  # From here to there the ground becomes flat for the player


def ground(spot, x, y):
    """Seen from a spot: x = right, y = ahead. Height above the feet of the player, and what the ground is made of."""
    global _away
    (sx, sy), heading = SPOTS[spot]
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    x, y = np.asarray(x, float), np.asarray(y, float)
    X, Y, away = sx + x * c + y * s, sy - x * s + y * c, np.hypot(x, y)
    _away = away
    z, made = big(X, Y)
    _away = np.zeros((1, 1)) + 3.
    level = big(np.array([[sx]]), np.array([[sy]]))[0][0, 0]
    _away = away
    near, far = FLAT[spot]
    z = (z - level) * (smooth(near, far, away) if far else 1.)
    flat, plate = plain(X, Y, away)
    folds = ropes(X, Y, away)
    bare = np.clip(np.maximum(made["black"], made["rock"]), 0, 1)
    z = z + flat * (1 - bare) + folds * bare * (1 - made["ember"]) + 2.6 * fbm(X, Y, 85, 6, .5, seed=7) * smooth(6, 120, away) * (1 - .6 * bare)
    if spot == "Volcano":  # The lava around the player is fresh, and it is still hot in the seams beside the place where the words stand
        near_, seam = fresh_ropes(X, Y, away)
        share = smooth(17, 9, away) * made["black"]
        yaw = np.abs(np.degrees(np.arctan2(x, y)))
        z = z + (near_ * (.30 + .70 * smooth(.8, 2.6, away)) - .10 - folds * .8) * share
        made["ember"] = np.maximum(made["ember"], .8 * seam * share * smooth(19, 30, yaw) * smooth(118, 96, yaw) * smooth(1.5, 2.2, away) * smooth(7, 4, away))
    if spot == "Landing":  # Room for the feet of Venera 13
        z = z * (.3 + .7 * smooth(1.4, 3.2, np.hypot(X - VENERA[0], Y - VENERA[1])))
    if spot == "Summit":
        flat_part = folds * bare
        lumps = flat * (1 - bare) + folds * bare
        # Frost lies like a thin blanket over the rock: it fills up the small lumps, and leaves the slope as it is
        drift = smooth(-.24, .02, fbm(X, Y, 2.6, 5, .55, seed=81)) * made["frost"]
        drift = np.maximum(drift, smooth(2.3, 1.3, np.hypot(x, y - 3.4) + .5 * fbm(X, Y, 1.1, 4, seed=82)))  # Enough for a snowman
        z = z - lumps * .55 * drift * smooth(40, 8, away) + .07 * drift * smooth(60, 10, away)
        # Further from the feet and from the snowman the blanket is as thick as a hand, with an edge, and the wind made ripples in it
        room = smooth(1.7, 2.8, away) * smooth(2.0, 2.9, np.hypot(x, y - 3.4)) * smooth(60, 12, away)
        waves = np.abs(np.sin((X * .75 + Y * .66 + .9 * fbm(X, Y, 2.6, 3, seed=88)) / .42 * np.pi)) ** .8
        z = z + room * (smooth(.18, .42, drift) * (.15 + .10 * fbm(X, Y, 1.7, 4, seed=89) + .025 * waves) - .45 * flat_part * drift)
        drift = np.maximum(drift, smooth(7, 15, away))  # On the slope the frost lies everywhere but on the steep rock: the painter leaves it out there
        made["frost"] = np.where(away < 90, np.maximum(drift, made["frost"] * smooth(20, 90, away)), made["frost"])
    return z - away ** 2 / (2 * 6.05e6), made | {"plate": plate}


def seen_from(spot, place, height=0.):
    """Yaw, pitch and distance to a place in the world, from the eyes of a player who stands at a spot."""
    (sx, sy), heading = SPOTS[spot]
    yaw = (yaw_to((sx, sy), place) - heading + 180) % 360 - 180
    far = math.hypot(place[0] - sx, place[1] - sy)
    x, y = far * math.sin(math.radians(yaw)), far * math.cos(math.radians(yaw))
    z = float(ground(spot, np.array([[x]]), np.array([[y]]))[0][0, 0]) + height - EYE
    return yaw, math.degrees(math.atan2(z, far)), math.hypot(far, z)


PLACES = {"DrillSite": (DRILL_SITE, 1.), "Twin": (TWIN, 1.), "Volcano": (VOLCANO, 0.), "Pancakes": (MAIN_PANCAKE[:2], 0.), "Summit": (MOUNTAIN, 0.), "Balloon": (BALLOON, 6.)}

if __name__ == "__main__":
    for spot in SPOTS:
        print(spot, [round(v, 1) for v in SPOTS[spot][0]], "heading", round(SPOTS[spot][1], 1))
        for name, (place, height) in PLACES.items():
            if name != spot:
                print("   %-9s yaw %6.1f  pitch %5.1f  %7.0f m" % (name, *seen_from(spot, place, height)))
