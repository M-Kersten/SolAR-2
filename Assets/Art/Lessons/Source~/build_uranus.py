"""Draws the pictures for the lesson about Uranus. Run it from this folder:
   python3 build_uranus.py [nl] [name of one picture]
It writes ../Uranus/*.png, or with "nl" the ones with Dutch words in ../Uranus/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Uranus", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Star": "Ster", "Rings": "Ringen", "Day": "Dag", "Night": "Nacht", "Seen in 1986": "Gezien in 1986", "Clouds": "Wolken", "Hot soup": "Hete soep", "Rock": "Steen",
    "Diamonds?": "Diamanten?", "We stopped here": "Wij stopten hier", "12 minutes": "12 minuten", "Everest": "Everest"}}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("1b4347", "071a1c")
SEA, STEEL, WOOD = ("c4f0ea", "3f97a0"), ("f4ead0", "8a7a66"), ("b8743c", "5a2c14")


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def label(p, words, x, y, size=50, colour=INK):
    """A strip of paper, for words on a busy place. `x` and `y` are its middle, but long words stay away from the edge."""
    wide, high = font(size).getlength(say(words)) / SCALE / 2 + 22, size * .72
    x = min(max(x, 44 + wide), 956 - wide)
    p.ink(Mask().shape([(x - wide, y - high), (x + wide - 3, y - high + 3), (x + wide, y + high - 2), (x - wide + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(say(words), x, y - 1, size, "mm"), colour)


def stars(p, seed, count, keep=lambda x, y: True, inside=None):
    random, mask = np.random.default_rng(seed), Mask()
    for _ in range(count):
        x, y = random.uniform(0, 1000, 2)
        if keep(x, y):
            mask.circle(x, y, random.choice([2, 2.6, 3.6]))
    p.flat(mask.within(inside) if inside else mask, CREAM)


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def sideways(p, x, y, r, axis, sun, inks=SEA, rings=((1.62, 5), (1.74, 4), (1.92, 7)), ring_ink="e8dcc0", dot=True, bands=True):
    """A ball that lies on its side. `axis` points to its north pole and `sun` to the light; both as right, up and towards the reader."""
    axis, sun = unit(axis), unit(sun)
    a = unit(np.cross(axis, (0, 0, 1)))
    b = np.cross(axis, a)
    turn = np.linspace(0, 2 * math.pi, 240)

    def ring(front):
        mask = Mask()
        for size, wide in rings:
            points = [size * r * (a * math.cos(t) + b * math.sin(t)) for t in turn]
            part = []
            for q in points:
                if (q[2] > 0) == front:
                    part.append((x + q[0], y - q[1]))
                else:
                    if len(part) > 1:
                        mask.line(part, wide)
                    part = []
            if len(part) > 1:
                mask.line(part, wide)
        p.flat(mask, ring_ink)

    ring(False)
    u, v = (X - x) / r, (y - Y) / r
    w = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    light = np.clip(u * sun[0] + v * sun[1] + w * sun[2], -1, 1)
    globe = Mask().circle(x, y, r)
    # The night side stays visible, or the pole would get lost there
    dark = np.clip(.58 - light * .55, 0, 1)
    p.ink(globe, *inks, dark)
    if bands:
        high = u * axis[0] + v * axis[1] + w * axis[2]
        for middle, wide, cover in ((.52, .10, .30), (-.18, .13, .24), (-.62, .10, .30)):
            p.ink(globe, "f0fffa", "5fb4ba", dark, cover=(cover * smooth(wide - np.abs(high - middle), 0, .06))[..., None])
    p.ink(globe, "164048", "0a2226", np.clip(.55 - light * .4, 0, 1), cover=(.86 * (1 - smooth(light, -.10, .10)))[..., None])
    ring(True)
    if dot and axis[2] > -.2:
        spot = axis * r * .97
        p.flat(Mask().circle(x + spot[0], y - spot[1], r * .135), "fff4d8")
        p.flat(Mask().circle(x + spot[0], y - spot[1], r * .10), "d8402a")
    return globe


def voyager(p, x, y, u, turn=0.):
    """A white dish, a body with ten sides, and long thin arms. `u` is half a metre."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda points: [(x + (a * c - b * s) * u, y + (a * s + b * c) * u) for a, b in points]
    light = lambda size: np.clip(.4 + ((X - x) * .8 + (Y - y) * .5) / (size * u), 0, 1)
    p.ink(Mask().line(at([(1, 1.2), (24, 6.6)]), .34 * u).line(at([(-.8, 2), (-13, 12)]), .22 * u).line(at([(.4, 2), (-3, 18)]), .22 * u), *STEEL, .3)
    p.ink(Mask().line(at([(-1, 1.2), (-6, 1.4)]), .4 * u).line(at([(1, 1.6), (4.6, 3.8)]), .4 * u), *STEEL, .35)
    p.ink(Mask().shape(at([(-4.2, .7), (-8.4, .8), (-8.4, 2.2), (-4.2, 2.1)])), "8a7a66", "2c241c", light(8))  # Its power plants
    p.ink(Mask().shape(at([(4.0, 3.0), (6.2, 3.4), (6.0, 5.4), (3.8, 5.0)])), "f0ddb0", "7a5c34", light(8))  # The cameras
    p.flat(Mask().circle(*at([(5.6, 4.9)])[0], .5 * u), "14282a")
    p.ink(Mask().shape(at([(-1.8, .2), (1.8, .2), (1.8, 2.4), (-1.8, 2.4)])), "ffd88a", "8a5420", light(6))
    p.ink(Mask().shape(at([(-3.7, -1.5), (3.7, -1.5), (1.8, .3), (-1.8, .3)])), "e8e0c8", "9a9080", light(10))
    p.ink(Mask().shape(at([(3.7 * math.cos(t), -1.5 + 1.25 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)])), "fffdf2", "c0b89e", light(12))
    p.ink(Mask().line(at([(0, -1.4), (0, -4)]), .34 * u), *STEEL, .4)
    p.ink(Mask().circle(*at([(0, -4)])[0], .8 * u, .5 * u), *STEEL, .35)


def shining(p, x, y, r, far=2.6, light="ffe9b0"):
    away = np.hypot(X - x, Y - y) / r
    p.ink(None, light, light, 0, cover=(np.clip(1 - away / far, 0, 1) ** 2 * .75)[..., None])


def photo():
    """A picture from the game itself: Voyager 2 above the clouds."""
    p = Print(141)
    p.photo(os.path.join(HERE, "Uranus_Voyager.jpg"))
    p.save(os.path.join(OUT, "Uranus_Voyager.png"))


def blink():
    """The star goes behind the rings and the planet, and below is how bright it was. The places where the line goes down are calculated."""
    p, x, y, r = Print(143), 500, 280, 114
    p.ink(None, *NIGHT, np.clip(.25 + Y / 1300, 0, 1))
    stars(p, 43, 110, lambda a, b: b < 560 and math.hypot(a - x, b - y) > 2.3 * r and abs(b - 306) > 26)
    # The five rings that they found first. They are a bit further apart here
    sizes, opening, tilt, track = (1.66, 1.82, 2.02, 2.18, 2.42), .80, -.5, 38
    c, s = math.cos(tilt), math.sin(tilt)
    turn = np.linspace(0, 2 * math.pi, 200)
    crossing = []
    for size in sizes:
        points = [(x + size * r * (math.cos(t) * c - math.sin(t) * opening * s), y + size * r * (math.cos(t) * s + math.sin(t) * opening * c)) for t in turn]
        p.flat(Mask().line(points, 7 if size > 2.3 else 5), "e8dcc0")
        far = np.linspace(-330, 330, 6601)
        inside = np.hypot((far * c + track * s) / (size * r), (-far * s + track * c) / (size * r * opening)) - 1
        crossing += [x + far[i] for i in range(len(far) - 1) if inside[i] * inside[i + 1] <= 0]
    half = math.sqrt(r * r - track * track)
    p.ink(Mask().circle(x, y, r), *SEA, np.clip(.36 + ((X - x) * .5 + (Y - y) * .7) / (2.4 * r), 0, 1))
    line = y + track
    p.flat(Mask().dashes([(a, line) for a in np.linspace(118, x - half - 10, 200)], 6, 18, 14).dashes([(a, line) for a in np.linspace(x + half + 10, 900, 200)], 6, 18, 14)
           .arrow([(896, line), (916, line)], 9), YELLOW)
    shining(p, 92, line, 34, 2.4)
    star = [(92 + (40 if k % 2 == 0 else 13) * math.sin(k * math.pi / 4), line - (40 if k % 2 == 0 else 13) * math.cos(k * math.pi / 4)) for k in range(8)]
    p.flat(Mask().shape(star), "fff6d8")
    # The strip of paper with the line of the measurement
    top, bottom = 574, 944
    p.ink(Mask().shape([(34, top), (968, top + 5), (964, bottom), (38, bottom - 4)]), "fbf0d6", "ecd9b0", .22)
    grid = Mask()
    for a in range(70, 960, 52):
        grid.line([(a, top + 16), (a, bottom - 16)], 2)
    for b in range(top + 40, bottom, 52):
        grid.line([(50, b), (950, b)], 2)
    p.flat(grid, "d8c8a0")
    high, low = 668, 872
    far = np.linspace(58, 944, 2400)
    bright = np.ones_like(far)
    for a in crossing:
        bright = np.minimum(bright, 1 - .74 * np.exp(-((far - a) / 5.2) ** 4))
    bright = np.minimum(bright, 1 - smooth(half - np.abs(far - x), -3, 5))
    random = np.random.default_rng(5)
    wobble = np.convolve(random.standard_normal(len(far)), np.ones(9) / 9, "same") * .035
    p.flat(Mask().line([(a, low + (high - low) * (b + w)) for a, b, w in zip(far, bright, wobble)], 6), "c23a22")
    helps = Mask()
    for a in (min(crossing), max(crossing), x - half, x + half):
        helps.dashes([(a, b) for b in np.linspace(line + 16, high - 8, 120)], 3, 10, 12)
    p.flat(helps, YELLOW)
    label(p, "Star", 116, line - 92, 48)
    label(p, "Rings", 280, 902, 46)
    label(p, "Uranus", x, 742, 46)
    p.save(os.path.join(OUT, "Uranus_Blink.png"))


def tilt():
    """Uranus on its way around the Sun. Its axis always points the same way, so the light and the dark on it are calculated. The Sun and the planet are far too large."""
    p, x, y, wide, lift = Print(145), 500, 486, 336, math.radians(46)
    p.ink(None, *NIGHT, np.clip(.2 + np.hypot(X - x, Y - y) / 900, 0, 1))
    turn = math.radians(24)
    axis = np.array([math.cos(turn), .135, -math.sin(turn)])  # Right, up, away
    places = {"1986": axis * (1, 0, 1), "2007": np.array([math.sin(turn), 0, math.cos(turn)]), "2030": -axis * (1, 0, 1), "2050": -np.array([math.sin(turn), 0, math.cos(turn)])}
    seen = lambda v: np.array([v[0], v[1] * math.cos(lift) + v[2] * math.sin(lift), v[1] * math.sin(lift) - v[2] * math.cos(lift)])  # For the reader, who looks from above
    spot = lambda v: (x + seen(v)[0] * wide, y - seen(v)[1] * wide)
    path = [spot((math.cos(a), 0, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 300)]
    stars(p, 45, 120, lambda a, b: min(math.dist((a, b), q) for q in path[::6]) > 60 and math.dist((a, b), (x, y)) > 110)
    p.flat(Mask().line(path, 5), "3f7f82")
    # Which way it goes
    for a in (24, 113, 204, 294):
        q = [spot((math.cos(math.radians(k)), 0, math.sin(math.radians(k)))) for k in np.linspace(a - 14, a + 6, 12)]
        p.flat(Mask().arrow(q, 8), YELLOW)
    shining(p, x, y, 70, 3)
    p.ink(Mask().circle(x, y, 58), "fff0b0", "f2a640", shade(x, y, 58))
    for year in ("2007", "2030", "1986", "2050"):
        v = unit(places[year])
        a, b = spot(v)
        sideways(p, a, b, 74 - 8 * v[2], seen(axis), seen(-v), rings=((1.50, 4), (1.66, 6)))
    for year, dx, dy in (("2007", 172, -34), ("2030", -36, 172), ("1986", 26, 172), ("2050", -178, 40)):
        a, b = spot(unit(places[year]))
        label(p, year, a + dx, b + dy, 52)
    p.save(os.path.join(OUT, "Uranus_Tilt.png"))


def half():
    """Miranda: at the left what Voyager 2 saw, at the right an empty map."""
    p, x, y, r = Print(147), 520, 510, 372
    p.ink(None, *NIGHT, np.clip(.2 + np.hypot(X - x, Y - y) / 1000, 0, 1))
    stars(p, 47, 130, lambda a, b: math.hypot(a - x, b - y) > r + 30)
    globe = Mask().circle(x, y, r)
    edge = [(x + 20 + 13 * math.sin(k * 2.1) + (9 if k % 2 else -9), y - r - 10 + k * (2 * r + 20) / 26) for k in range(27)]
    left = Mask().shape([*edge, (x - r - 20, y + r + 20), (x - r - 20, y - r - 20)]).within(globe)
    right = Mask().circle(x, y, r).cut(left)
    # What we know: old ground with craters, and three places with long grooves
    u, v = (X - x) / r, (Y - y) / r
    dark = np.clip(.34 + .30 * (u + .9) + .22 * v + .34 * (cloud(22, 5) - .5), 0, 1)
    p.ink(left, "f0f4ec", "58777c", dark)
    random = np.random.default_rng(11)
    for _ in range(46):
        a, size = random.uniform(0, 2 * math.pi), random.choice([7, 9, 12, 16, 24])
        far = math.sqrt(random.uniform(0, 1)) * (r - size - 12)
        cx, cy = x + math.cos(a) * far, y + math.sin(a) * far
        p.ink(Mask().circle(cx, cy, size, size * .92).within(left), "3f5c62", "dce8e4", np.clip(.5 + ((X - cx) + (Y - cy)) / (2.4 * size), 0, 1), cover=.8)

    def grooves(cx, cy, sizes, wide, high, lean, corner=2.4):
        c, s = math.cos(lean), math.sin(lean)
        for i, k in enumerate(sizes):
            points = []
            for t in np.linspace(0, 2 * math.pi, 90, endpoint=False):
                a, b = np.sign(math.cos(t)) * abs(math.cos(t)) ** (2 / corner) * wide * k, np.sign(math.sin(t)) * abs(math.sin(t)) ** (2 / corner) * high * k
                points.append((cx + a * c - b * s, cy + a * s + b * c))
            p.ink(Mask().shape(points).within(left), *(("6f9298", "3a565c") if i % 2 == 0 else ("e4eee8", "86a4a6")), .30 + .1 * (i % 3))
    grooves(x - 236, y - 40, (1, .86, .74, .60, .48, .34, .22), 92, 168, .18)
    grooves(x - 34, y + 236, (1, .85, .72, .57, .44, .30), 176, 92, -.16, 3.2)
    grooves(x - 62, y - 218, (1, .82, .66, .48, .30), 122, 78, .34, 3)
    chevron = Mask()  # The bright corner that everybody remembers
    for k in (0, 30, 60):
        chevron.line([(x - 118 + k, y + 96), (x - 118 + k, y - 40 + k), (x + 60, y - 40 + k)], 14)
    p.ink(chevron.within(left), "ffffff", "c8dcd8", .25)
    p.ink(left, "0c2428", "0c2428", .5, cover=(.55 * smooth(np.hypot(u, v), .82, 1.0))[..., None])
    # What we don't know
    p.ink(right, "fbf0d6", "e4d0a4", np.clip(.12 + .55 * smooth(np.hypot(u, v), .72, 1.02) + .2 * (cloud(14, 9) - .5), 0, 1))
    grid = Mask()
    for k in (-.75, -.5, -.25, 0, .25, .5, .75):
        grid.line([(x + a * r, y + k * r + .05 * r * a * a * np.sign(k)) for a in np.linspace(-.05, math.sqrt(1 - k * k), 30)], 3)
    for k in (.32, .60, .82):
        grid.line([(x + math.cos(t) * k * r, y + math.sin(t) * r) for t in np.linspace(-math.pi / 2, math.pi / 2, 60)], 3)
    p.flat(grid.within(right), "b8a478")
    p.flat(Mask().dashes(curve(edge), 8, 20, 13).within(globe), "c23a22")
    p.flat(Mask().text("?", x + 196, y - 6, 330, "mm"), "a8441f")
    # Its only visitor
    p.flat(Mask().dashes([(24 + 250 * t, 300 - 268 * t ** 1.3) for t in np.linspace(0, 1, 160)], 6, 18, 14), YELLOW)
    voyager(p, 134, 172, 9.6, -.95)
    label(p, "Seen in 1986", 250, 928, 50)
    p.save(os.path.join(OUT, "Uranus_Half.png"))


def diamond(p, x, y, size, seed=0):
    """Cut like the one that the player caught, but smaller."""
    tilt_ = (seed % 5 - 2) * .16
    c, s = math.cos(tilt_), math.sin(tilt_)
    at = lambda points: [(x + (a * c - b * s) * size, y + (a * s + b * c) * size) for a, b in points]
    p.ink(Mask().shape(at([(-1, -.25), (-.55, -.8), (.55, -.8), (1, -.25), (0, 1.05)])), "ffffff", "8fd4e4", .35)
    p.ink(Mask().shape(at([(-1, -.25), (-.36, -.25), (0, 1.05)])), "e8fbff", "5fb0c8", .55)
    p.ink(Mask().shape(at([(.36, -.25), (1, -.25), (0, 1.05)])), "ffffff", "a8e0ee", .25)
    p.flat(Mask().line(at([(-1, -.25), (1, -.25)]), size * .07).line(at([(-.55, -.8), (-.36, -.25), (0, 1.05), (.36, -.25), (.55, -.8)]), size * .06), "2f7f98")


def diamonds():
    """Uranus, cut open. How thick the layers are is about right; the diamonds are very much too large."""
    p, x, y, r = Print(149), 404, 530, 372
    p.ink(None, *NIGHT, np.clip(.2 + np.hypot(X - x, Y - y) / 1000, 0, 1))
    stars(p, 49, 110, lambda a, b: math.hypot(a - x, b - y) > r + 24)
    u, v = (X - x) / r, (Y - y) / r
    far = np.hypot(u, v)
    globe = Mask().circle(x, y, r)
    p.ink(globe, *SEA, np.clip(.30 + (u * .5 + v * .62) / 1.7, 0, 1))
    for middle, wide, cover in ((-.58, .10, .34), (-.10, .12, .26), (.44, .10, .34)):  # It lies on its side, so the bands stand up
        p.ink(globe, "f0fffa", "5fb4ba", np.clip(.30 + (u * .5 + v * .62) / 1.7, 0, 1), cover=(1.6 * cover * smooth(wide - np.abs(u + .10 * v - middle), 0, .06))[..., None])
    a, b = -58, 64  # Of the piece that is taken out, in degrees
    corner = lambda size, low=a, high=b: Mask().shape([(x, y), *[(x + size * r * math.cos(math.radians(k)), y + size * r * math.sin(math.radians(k))) for k in np.linspace(low, high, 80)]])
    p.ink(corner(1.0), "a8e4e0", "2f7f8a", np.clip((1 - far) * 3.2, 0, 1))
    soup = np.clip(1.06 - (far - .20) / .62, 0, 1)
    p.ink(corner(.80), "2f7f8a", "123f58", np.clip(.25 + .5 * soup + .5 * (cloud(12, 3) - .5), 0, 1))
    p.ink(corner(.80), "f6b070", "c8502c", np.clip(.3 + .5 * (cloud(16, 8) - .5), 0, 1), cover=(.92 * smooth(soup + .22 * (cloud(20, 6) - .5), .34, 1.02))[..., None])
    p.ink(corner(.20), "a8683c", "3a1a0e", np.clip(.2 + far * 3 + .3 * (cloud(9, 9) - .5), 0, 1))
    rim = Mask()
    for k in (a, b):
        rim.line([(x, y), (x + r * math.cos(math.radians(k)), y + r * math.sin(math.radians(k)))], 5)
    p.flat(rim, "e8fbf4")
    for i, (away, way, size) in enumerate(((.70, -44, 19), (.62, -20, 25), (.73, -2, 21), (.60, 22, 23), (.71, 47, 20), (.47, -34, 17), (.45, 4, 19), (.46, 40, 16), (.33, -14, 13), (.33, 22, 13))):
        diamond(p, x + away * r * math.cos(math.radians(way)), y + away * r * math.sin(math.radians(way)), size, i)
    lines = Mask()
    for (ax, ay), (bx, by) in (((x + .91 * r * math.cos(math.radians(-14)), y + .91 * r * math.sin(math.radians(-14))), (840, 400)), ((x + .70 * r * math.cos(math.radians(-40)), y + .70 * r * math.sin(math.radians(-40)) - 6), (724, 130)),
                               ((x + .56 * r * math.cos(math.radians(32)), y + .56 * r * math.sin(math.radians(32))), (830, 730)), ((x + .10 * r, y + .10 * r), (560, 930))):
        lines.line([(ax, ay), (bx, by)], 6)
    p.flat(lines, CREAM)
    label(p, "Clouds", 866, 396, 48)
    label(p, "Diamonds?", 790, 110, 50, "17687a")
    label(p, "Hot soup", 850, 754, 48)
    label(p, "Rock", 590, 934, 50)
    p.save(os.path.join(OUT, "Uranus_Diamonds.png"))


def cliff():
    """The cliff of Miranda and Mount Everest, to scale. The dots are where somebody is after every minute, calculated."""
    p, top, foot = Print(151), 128, 888
    km = (foot - top) / 20
    p.ink(None, *NIGHT, down(-200, 1100))
    stars(p, 51, 120, lambda a, b: b < foot - 20 and a > 400)
    # Uranus above it
    sideways(p, 800, 356, 96, (.62, .34, .71), (-.72, .52, .46), rings=((1.44, 4), (1.62, 6)), dot=False)
    ground = curve([(330, foot + 8), (470, foot - 4), (640, foot + 10), (820, foot), (1030, foot + 8)])
    p.ink(Mask().shape([*ground, (1030, 1030), (300, 1030)]), "e4eee8", "6f9298", np.clip(down(foot - 10, 1030) + .3 * (cloud(12, 7) - .5), 0, 1))
    # Everest: 8.85 km above the sea
    peak, base = 690, foot + 4
    side = lambda k: base - k * 8.85 * km
    mountain = [(452, base), (500, side(.18)), (536, side(.26)), (580, side(.52)), (612, side(.60)), (652, side(.88)), (peak, side(1)), (724, side(.84)), (752, side(.74)), (792, side(.48)), (836, side(.36)), (884, side(.14)), (930, base)]
    whole = Mask().shape(mountain)
    p.ink(whole, "b8906a", "4a2c1c", np.clip(.30 + (X - peak) / 300 + .4 * (cloud(9, 13) - .5), 0, 1))
    snow = Mask().shape([(612, side(.60)), (652, side(.88)), (peak, side(1)), (724, side(.84)), (752, side(.74)), (770, side(.61)), (744, side(.66)), (722, side(.56)), (700, side(.68)), (676, side(.54)), (654, side(.66)), (632, side(.55))])
    p.ink(snow.within(whole), "ffffff", "b8c8c8", np.clip(.2 + (X - peak) / 200, 0, 1))
    # The wall of ice
    random = np.random.default_rng(4)
    wall = [(300 + 12 * math.sin(k * 1.7) + random.uniform(-7, 7), top + (foot + 20 - top) * k / 24) for k in range(25)]
    ice = Mask().shape([(-20, top - 16), (90, top - 6), (200, top - 12), (304, top), *wall, (330, 1030), (-20, 1030)])
    p.ink(ice, "f4fbf6", "5f8e98", np.clip(.12 + (X / 330) ** 2 * .7 + .4 * (cloud(18, 4) - .5), 0, 1))
    marks = Mask()
    for k in range(15):
        a = 18 + k * 20 + random.uniform(-5, 5)
        marks.line(curve([(a, top + 24 + random.uniform(0, 90)), (a + random.uniform(-8, 8), top + 300), (a + random.uniform(-12, 12), foot - random.uniform(0, 200))]), random.choice([3, 4, 6]))
    p.flat(marks.within(ice), "86b0b8")
    p.ink(Mask().shape([(-20, top - 16), (90, top - 6), (200, top - 12), (304, top), (306, top + 16), (200, top + 8), (90, top + 14), (-20, top + 6)]), "ffffff", "dfeee8", .2)
    # Our deck at the edge, much too large, and the way down
    fall = lambda minutes: .0395 * (minutes * 60) ** 2 / 1000 * km
    x = 372
    p.flat(Mask().dashes([(x, top + 10 + k * (foot - top - 30)) for k in np.linspace(0, 1, 400)], 6, 18, 14).arrow([(x, foot - 34), (x, foot - 14)], 9), YELLOW)
    dots = Mask()
    for minute in range(1, 12):
        dots.circle(x, top + fall(minute), 10)
    p.flat(dots, "f0835c")
    p.ink(Mask().shape([(x - 44, top - 8), (x + 44, top - 8), (x + 38, top + 6), (x - 38, top + 6)]), *WOOD, .4)
    rail = Mask().line([(x - 42, top - 34), (x + 42, top - 34)], 5)
    for k in (-42, -14, 14, 42):
        rail.line([(x + k, top - 34), (x + k, top - 8)], 4)
    p.flat(rail, "f6c679")
    p.flat(Mask().arrow([(488, top - 22), (440, top - 22)], 9), YELLOW)
    label(p, "We stopped here", 700, top - 24, 46)
    label(p, "12 minutes", 520, 944, 50)
    label(p, "Everest", 720, foot - 74, 48)
    p.save(os.path.join(OUT, "Uranus_Cliff.png"))


def home():
    """An orange on its side goes around a lamp, and what somebody sees with binoculars."""
    p = Print(153)
    p.ink(None, "2f5a5e", "0f2a2e", np.clip(.2 + (400 - Y) / 700, 0, 1))
    p.ink(Mask().shape([(-20, 452), (1020, 440), (1020, 1020), (-20, 1020)]), *WOOD, np.clip(.42 + .13 * np.sin(Y / 12 + np.sin(X / 130) * 1.5) + np.hypot(X - 430, (Y - 700) * 1.4) / 1500 - .18, 0, 1))
    # The lamp and its light on the table
    lx, ly, wide, flat = 430, 690, 318, .50
    p.ink(None, "ffe6a8", "ffd070", .2, cover=(np.clip(1 - np.hypot(X - lx, (Y - ly) / .55) / 520, 0, 1) ** 1.5 * .62 * (Y > 446))[..., None])
    path = [(lx + wide * math.cos(t), ly + 40 + wide * flat * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 400)]
    p.flat(Mask().dashes(path, 7, 22, 17), CREAM)
    # Where it comes later: only lines. The skewer always points the same way
    way = np.array([.90, .16, .42])  # Right, up, towards the reader
    for t in (-128, -14):
        a, b = lx + wide * math.cos(math.radians(t)), ly + 40 + wide * flat * math.sin(math.radians(t)) - 34
        r = 58 if t == -128 else 66
        ghost = Mask().dashes([(a + r * math.cos(k), b + r * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 160)], 6, 16, 12)
        ghost.line([(a - way[0] * r * 1.8, b + way[1] * r * 1.8), (a - way[0] * r * 1.05, b + way[1] * r * 1.05)], 6).line([(a + way[0] * r * 1.05, b - way[1] * r * 1.05), (a + way[0] * r * 1.8, b - way[1] * r * 1.8)], 6)
        p.flat(ghost, CREAM)
    p.ink(Mask().circle(lx, ly + 62, 78, 26), "5a6a68", "1c3032", np.clip(.3 + (X - lx) / 200, 0, 1))
    p.ink(Mask().shape([(lx - 13, ly + 56), (lx - 13, ly - 60), (lx + 13, ly - 60), (lx + 13, ly + 56)]), "8a9a96", "2c4042", np.clip(.5 + (X - lx) / 30, 0, 1))
    shining(p, lx, ly - 118, 74, 3.4, "fff0c0")
    p.ink(Mask().circle(lx, ly - 118, 68), "fffbe4", "ffd070", np.clip(.05 + np.hypot(X - lx, Y - ly + 118) / 160, 0, 1))
    p.ink(Mask().shape([(lx - 26, ly - 60), (lx + 26, ly - 60), (lx + 22, ly - 34), (lx - 22, ly - 34)]), "c8a060", "6a4424", np.clip(.5 + (X - lx) / 60, 0, 1))
    # The orange itself
    a, b, r = lx - wide * .80, ly + 40 + wide * flat * .60 - 40, 88
    p.ink(Mask().circle(a + 18, b + 84, 96, 24), "2a1208", "1c0c06", .5, cover=.5)
    p.flat(Mask().line([(a - way[0] * r * 1.85, b + way[1] * r * 1.85), (a, b)], 9), "f0d8a4")
    sun = unit((lx - a, (b - ly + 118) * .5, -60))
    u, v = (X - a) / r, (b - Y) / r
    w = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    light = u * sun[0] + v * sun[1] + w * sun[2]
    p.ink(Mask().circle(a, b, r), "ffb04c", "8a3410", np.clip(.52 - light * .55 + .16 * (cloud(3, 4) - .5), 0, 1))
    tip = (a + way[0] * r * .97, b - way[1] * r * .97)
    p.flat(Mask().line([tip, (a + way[0] * r * 1.95, b - way[1] * r * 1.95)], 9), "fff0cc")
    p.flat(Mask().circle(a + r * .66, b - r * .38, 12), "9c2418")
    p.flat(Mask().arrow([path[i] for i in range(118, 100, -1)], 8), YELLOW)
    # Binoculars: two circles that overlap, with a small blue-green dot between the stars
    see = Mask().circle(660, 206, 160).circle(800, 206, 160)
    p.ink(Mask().circle(660, 206, 176).circle(800, 206, 176), "3f5254", "0c1a1c", np.clip(.2 + Y / 460, 0, 1))
    p.ink(see, "143a40", "040e10", np.clip(.3 + np.hypot(X - 730, Y - 206) / 420, 0, 1))
    stars(p, 63, 160, lambda c, d: math.hypot(c - 730, d - 206) > 40, see)
    p.flat(Mask().circle(600, 152, 7).circle(800, 298, 8).circle(864, 138, 6).within(see), CREAM)
    p.ink(Mask().circle(730, 206, 30), "7fe0dc", "7fe0dc", 0, cover=np.clip(1 - np.hypot(X - 730, Y - 206) / 30, 0, 1)[..., None] * .6)
    p.flat(Mask().circle(730, 206, 9), "a8f4ec")
    p.save(os.path.join(OUT, "Uranus_Home.png"))


pictures = {"voyager": photo, "blink": blink, "tilt": tilt, "half": half, "diamonds": diamonds, "cliff": cliff, "home": home}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("voyager", "tilt", "home")]:
        pictures[name]()
