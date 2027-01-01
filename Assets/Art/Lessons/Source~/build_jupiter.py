"""Draws the pictures for the lesson about Jupiter. Run it from this folder:
   python3 build_jupiter.py [nl] [name of one picture]
It writes ../Jupiter/*.png, or with "nl" the ones with Dutch words in ../Jupiter/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Jupiter", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Clouds": "Wolken", "Thicker gas": "Dikker gas", "Like a liquid": "Vloeibaar", "150 °C": "150 °C", "after 58 minutes": "na 58 minuten",
    "Ice": "IJs", "Sea?": "Zee?", "Rock": "Steen", "Jupiter": "Jupiter", "Europa": "Europa", "In our game": "In ons spel", "In real life": "In het echt",
    "Stretched": "Uitgerekt", "Round again": "Weer rond", "100 metres": "100 meter", "The next strip": "De volgende strook"}}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("1b4347", "071a1c")
SAND, RUST, STEEL = ("f6dcae", "b8712f"), ("e59a5c", "8a3c1c"), ("f4ead0", "8a7a66")


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def label(p, words, x, y, size=50):
    """A strip of paper, for words on a busy place. `x` and `y` are its middle, but long words stay away from the edge."""
    wide, high = font(size).getlength(say(words)) / SCALE / 2 + 22, size * .72
    x = min(max(x, 44 + wide), 956 - wide)
    p.ink(Mask().shape([(x - wide, y - high), (x + wide - 3, y - high + 3), (x + wide, y + high - 2), (x - wide + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(say(words), x, y - 1, size, "mm"), INK)


def stars(p, seed, count, keep=lambda x, y: True, inside=None):
    random, mask = np.random.default_rng(seed), Mask()
    for _ in range(count):
        x, y = random.uniform(0, 1000, 2)
        if keep(x, y):
            mask.circle(x, y, random.choice([2, 2.6, 3.6]))
    p.flat(mask.within(inside) if inside else mask, CREAM)


def jupiter(p, x, y, r, inside=None, tilt=0., spot=(.34, .30), light=(-.6, -.5)):
    """The planet with its bands, and the red spot. `spot` is where that is, as a part of the radius."""
    globe = Mask().circle(x, y, r)
    if inside:
        globe.within(inside)
    c, s = math.cos(tilt), math.sin(tilt)
    along, across = ((X - x) * c + (Y - y) * s) / r, (-(X - x) * s + (Y - y) * c) / r
    bend = np.sqrt(np.clip(1 - along ** 2, .02, 1))  # A band is round, because it goes around a ball
    high = across + .10 * (1 - bend) + .012 * np.sin(along * 17 + across * 9) + .035 * (cloud(9, 77) - .5)
    dark = np.clip(.52 + ((X - x) * -light[0] + (Y - y) * -light[1]) / (2.3 * r), 0, 1)
    p.ink(globe, "fbe7c0", "c98a4c", dark)
    for middle, wide, inks, cover in ((-.62, .10, ("d9a06a", "7a4426"), .5), (-.27, .13, ("d98a50", "7a3016"), .95), (.02, .05, ("e9c48c", "a8703c"), .4), (.24, .12, ("c8703c", "64260f"), .95), (.50, .05, ("d9a06a", "7a4426"), .6), (.70, .10, ("d9a06a", "7a4426"), .45)):
        p.ink(globe, *inks, dark, cover=(cover * smooth(wide - np.abs(high - middle), 0, .035))[..., None])
    if spot:
        px, py = x + (spot[0] * c - spot[1] * s) * r, y + (spot[0] * s + spot[1] * c) * r
        p.ink(Mask().circle(px, py, r * .215, r * .135).within(globe), "fbe7c0", "e0b27c", .2, cover=.9)
        p.ink(Mask().circle(px, py, r * .165, r * .095).within(globe), "e8683c", "8a2410", np.clip(.4 + (Y - py) / (.3 * r), 0, 1))
        p.ink(Mask().circle(px, py, r * .085, r * .042).within(globe), "f0a070", "b8391f", .3, cover=.8)
    return globe


def io(p, x, y, r, stretch=1., light=(-.6, -.5), plume=False):
    """The moon like a pizza."""
    if plume:
        for a, high in ((-62, .52),):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            at = lambda up, side: (x + (r * stretch * .97 + up * r) * c - side * r * s, y + (r + up * r) * s + side * r * c)
            fan = [at(0, -.05), at(high * .45, -.10), at(high * .86, -.26), at(high, -.12), at(high * 1.05, 0), at(high, .12), at(high * .86, .26), at(high * .45, .10), at(0, .05)]
            p.ink(Mask().shape(curve(fan, True)), "eef0e2", "8fa9a4", .35, cover=.85)
            for side in (-.22, -.10, .02, .12, .24):
                p.flat(Mask().line(curve([at(0, 0), at(high * .55, side * .5), at(high * .93, side), at(high * .55, side * 1.75)]), 3.4), "f0835c")
    ball = Mask().circle(x, y, r * stretch, r)
    dark = np.clip(.42 + ((X - x) * -light[0] + (Y - y) * -light[1]) / (2.2 * r), 0, 1)
    p.ink(ball, "fbe08a", "c8862c", dark)
    random = np.random.default_rng(21)
    for k in range(26):
        a, d, size = random.uniform(0, 2 * math.pi), r * math.sqrt(random.uniform(0, .86)), r * random.uniform(.03, .13)
        px, py = x + d * math.cos(a) * stretch, y + d * math.sin(a)
        ink = [("e8a050", "9c4a1c"), ("fff4c8", "e0c070"), ("b8582c", "4a1c0c")][k % 3]
        p.ink(Mask().circle(px, py, size * 1.2, size).within(ball), *ink, dark, cover=.85)
        if k % 3 == 2:
            p.flat(Mask().circle(px, py, size * .32).within(ball), "2c140c")
    return ball


def juno(p, x, y, u, turn=0.):
    """Three long panels around a six-sided body with a dish. `u` is one tenth of its width."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda points: [(x + (a * c - b * s) * u, y + (a * s + b * c) * u) for a, b in points]
    for k in range(3):
        a = turn + math.radians(-90 + 120 * k)
        ca, sa = math.cos(a), math.sin(a)
        put = lambda points: [(x + (d * ca - w * sa) * u, y + (d * sa + w * ca) * u) for d, w in points]
        p.ink(Mask().line(put([(.8, 0), (1.5, 0)]), .3 * u), *STEEL, .5)
        p.ink(Mask().shape(put([(1.35, -.62), (4.9, -.62), (4.9, .62), (1.35, .62)])), "3f8f94", "123f46", np.clip(.45 + (X - x + Y - y) / (14 * u), 0, 1))
        grid = Mask()
        for g in (2.24, 3.12, 4.0):
            grid.line(put([(g, -.62), (g, .62)]), .10 * u)
        p.flat(grid.line(put([(1.35, 0), (4.9, 0)]), .07 * u), "e9d3ae")
    p.ink(Mask().shape(at([(1.15 * math.cos(math.radians(30 + 60 * i)), 1.15 * math.sin(math.radians(30 + 60 * i))) for i in range(6)])), "f6c679", "a8602c", np.clip(.45 + (X - x + Y - y) / (4 * u), 0, 1))
    p.ink(Mask().circle(x, y, .92 * u), "fbf3e0", "a8a08a", np.clip(.4 + (X - x + Y - y) / (3 * u), 0, 1))
    p.ink(Mask().circle(x, y, .30 * u), "c8c0a8", "5a5648", .5)


def photo():
    """A picture from the game itself: Juno on the night side."""
    p = Print(81)
    p.photo(os.path.join(HERE, "Jupiter_Juno.jpg"))
    p.save(os.path.join(OUT, "Jupiter_Juno.png"))


def strips():
    """Juno turns, and its camera catches one narrow strip after the other."""
    p = Print(83)
    p.ink(None, *NIGHT, np.clip(.2 + Y / 1200, 0, 1))
    stars(p, 5, 60, lambda a, b: b < 420)
    # What the camera sees: a narrow fan of light from Juno to the strip that comes next
    left, top, wide, high, gap = 86, 470, 104, 440, 12
    ready, count = 5, 7
    jx, jy = 330, 205
    nx = left + ready * (wide + gap)
    p.ink(Mask().shape([(jx + 26, jy + 40), (nx + wide, top - 18), (nx, top - 18)]), YELLOW, "ec9a45", np.clip((Y - jy) / 330, 0, 1), cover=np.clip(1.05 - (Y - jy) / 420, .25, 1)[..., None] * .75)
    turn = Mask().arrow([(jx + 196 * math.cos(a), jy - 8 + 150 * math.sin(a)) for a in np.linspace(math.radians(-158), math.radians(-28), 40)], 13)
    juno(p, jx, jy + 6, 25, .42)
    p.flat(turn, YELLOW)
    # The photo on paper. Every strip is a bit higher or lower than the last one, because somebody puts them together by hand
    whole = Mask().shape([(left - 40, top - 44), (left + count * (wide + gap) + 28, top - 44), (left + count * (wide + gap) + 28, top + high + 44), (left - 40, top + high + 44)])
    p.ink(whole, "2b6a6e", "123a3e", .5, cover=.7)
    planet = Print(84)
    planet.ink(None, "0c2326", "040e10", .5)
    jupiter(planet, 470, 700, 330, spot=(.02, .26))
    for k in range(count):
        x0 = left + k * (wide + gap)
        y0 = top + [0, 7, -6, 4, -3, 0, 0][k]
        strip = Mask().shape([(x0, y0), (x0 + wide, y0), (x0 + wide, y0 + high), (x0, y0 + high)])
        if k < ready:
            rim = Mask().shape([(x0 - 6, y0 - 6), (x0 + wide + 6, y0 - 6), (x0 + wide + 6, y0 + high + 6), (x0 - 6, y0 + high + 6)])
            p.flat(rim, "fbf0d6")
            place = strip.pixels()[..., None]
            move = np.roll(planet.art, (round((y0 - top) * 1.024), round((k * gap) * 1.024)), (0, 1))
            p.art = p.art * (1 - place) + move * place
        else:
            edge = [(x0, y0), (x0 + wide, y0), (x0 + wide, y0 + high), (x0, y0 + high), (x0, y0)]
            line = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(edge, edge[1:]) for t in np.linspace(0, 1, 60, endpoint=False)]
            p.flat(Mask().dashes(line, 6, 22, 18), YELLOW if k == ready else "8fb8b0")
    label(p, "The next strip", 704, 330, 50)
    p.save(os.path.join(OUT, "Jupiter_Strips.png"))


def inside():
    """Down into the gas. The parachute is much too large, the rest gets thicker and hotter all the way."""
    p = Print(85)
    levels = [(0, "9fc4c0"), (170, "f6dcae"), (330, "e59a5c"), (560, "a8441c"), (760, "5a1a0c"), (1000, "2a0a06")]
    p.ink(None, "fbe7c0", "d9a06a", .3)
    for (a, _), (b, code), dark in zip(levels, levels[1:], ("d9a870", "a8602c", "6a2410", "340e08", "140403")):
        p.ink(None, code, dark, down(a, b), cover=smooth(Y + 26 * np.sin(X / 70) + 30 * (cloud(30, 3) - .5), a - 70, a + 90)[..., None])
    for seed, high, inks, cover in ((1, 150, ("fff6e0", "d9b888"), 1.), (2, 262, ("f6cf9a", "b8743c"), .9), (3, 390, ("e08a50", "8a3a18"), .75)):  # Three layers of cloud
        random = np.random.default_rng(seed)
        puffs = Mask()
        for k in range(26):
            x = k * 42 - 20 + random.uniform(-16, 16)
            r = random.uniform(24, 52) * (1 - .15 * seed)
            if not 395 < x < 625:
                puffs.circle(x, high + random.uniform(-12, 12), r * 1.35, r)
        p.ink(puffs, *inks, np.clip(.45 + (Y - high) / 90, 0, 1), cover=cover)
    sea = Mask().shape([*curve([(-20, 806), (120, 790), (260, 812), (400, 794), (540, 814), (690, 792), (840, 812), (1020, 796)]), (1020, 1020), (-20, 1020)])
    p.ink(sea, "7a2a12", "1c0604", down(780, 960), cover=.95)
    shine = Mask()
    for k in range(14):
        x, y = 70 * k + 20 * (k % 3), 838 + 34 * (k % 4)
        shine.line(curve([(x, y), (x + 26, y - 7), (x + 54, y + 1)]), 5)
    p.flat(shine, "c8582c")
    # The probe that fell in, on its way down
    fall = Mask().dashes([(510, y) for y in range(24, 236, 2)], 7, 22, 18)
    p.flat(fall, CREAM)
    x, y = 510, 610
    top = curve([(x - 116, y - 214), (x - 92, y - 292), (x, y - 332), (x + 92, y - 292), (x + 116, y - 214)])
    ropes = Mask()
    for k in (-112, -56, 0, 56, 112):
        ropes.line([(x + k, y - 214), (x, y - 44)], 4)
    p.flat(ropes, CREAM)
    p.ink(Mask().shape(top + [(x + 58, y - 230), (x, y - 212), (x - 58, y - 230)]), "fbf0d6", "c8703c", np.clip(.3 + (X - x) / 260, 0, 1))
    for k in (-1, 1):
        p.ink(Mask().shape(curve([(x + k * 30, y - 324), (x + k * 62, y - 280), (x + k * 58, y - 230)]) + curve([(x + k * 20, y - 216), (x + k * 24, y - 270), (x + k * 10, y - 330)])), "e8683c", "8a2410", .35)
    p.ink(Mask().circle(x, y, 54, 50), "f4ead0", "6a5a48", shade(x, y, 54))
    p.ink(Mask().shape([(x - 60, y - 8), (x + 60, y - 8), (x + 56, y + 12), (x - 56, y + 12)]), "c8a060", "6a4424", .4)
    hot = Mask()
    for k in (-1, 1):
        for d in (92, 122):
            hot.line(curve([(x + k * d, y + 40), (x + k * (d + 9), y + 14), (x + k * (d - 9), y - 14), (x + k * d, y - 40)]), 8)
    p.flat(hot, YELLOW)
    label(p, "Clouds", 190, 92, 50)
    label(p, "Thicker gas", 200, 505, 50)
    label(p, "150 °C", 808, 590, 58)
    label(p, "after 58 minutes", 768, 676, 46)
    label(p, "Like a liquid", 500, 918, 52)
    p.save(os.path.join(OUT, "Jupiter_Inside.png"))


def knead():
    """Io's orbit is a bit oval. Close to Jupiter it is stretched more than far away. Much more than it really is, or nobody would see it."""
    p = Print(87)
    p.ink(None, *NIGHT, np.clip(.25 + X / 1100, 0, 1))
    stars(p, 8, 80, lambda a, b: a > 430 and not (540 < a < 960 and (120 < b < 460 or 540 < b < 900)))
    jupiter(p, -250, 500, 560, spot=(.74, .27), light=(.7, -.5))
    way = curve([(330, 60), (470, 180), (560, 340), (590, 500), (560, 660), (470, 820), (330, 940)])
    p.flat(Mask().dashes(way, 5), "4f8f8e")
    io(p, 660, 285, 118, 1.26, plume=True)
    io(p, 760, 710, 128, 1.0)
    pull = Mask().arrow([(500, 285), (408, 285)], 17).arrow([(822, 285), (900, 285)], 17)
    p.flat(pull, "f0835c")
    small = Mask().arrow([(612, 710), (560, 710)], 9)
    p.flat(small, "f0835c")
    label(p, "Stretched", 690, 470, 52)
    label(p, "Round again", 740, 902, 52)
    label(p, "Jupiter", 168, 92, 52)
    p.save(os.path.join(OUT, "Jupiter_Knead.png"))


def sea():
    """Europa, cut open. The ice is drawn four times too thick, and so is the sea."""
    p, x, y, r = Print(89), 470, 560, 380
    p.ink(None, *NIGHT, np.clip(.25 + Y / 1200, 0, 1))
    stars(p, 11, 90, lambda a, b: math.hypot(a - x, b - y) > r + 20 and not (a > 640 and b < 260))
    ball = Mask().circle(x, y, r)
    dark = np.clip(.36 + ((X - x) * .6 + (Y - y) * .5) / (2.2 * r), 0, 1)
    p.ink(ball, "fbf6e8", "8fb0b0", dark)
    random = np.random.default_rng(4)
    lines = Mask()
    for k in range(17):  # Long red lines, where the ice has cracked
        a, b = random.uniform(0, 2 * math.pi), random.uniform(1.7, 3.6)
        one, two = (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + b), y + r * math.sin(a + b))
        middle = ((one[0] + two[0]) / 2 + random.uniform(-120, 120), (one[1] + two[1]) / 2 + random.uniform(-120, 120))
        lines.line(curve([one, middle, two]), random.uniform(3, 8))
    p.ink(lines.within(ball), "d98a5c", "8a4426", .4, cover=.8)
    # A piece is cut out, as from a cake
    part = lambda size: Mask().shape([(x, y), *[(x + size * math.cos(a), y + size * math.sin(a)) for a in np.linspace(math.radians(-62), math.radians(44), 60)]])
    far = np.hypot(X - x, Y - y)
    p.ink(part(r), "e6f6ee", "7fb8b2", np.clip((r - far) / 60, 0, 1))
    p.ink(part(r - 46), "2f7f9c", "0c2f4c", np.clip((r - 46 - far) / 120 + .1 * np.sin(far / 7), 0, 1))
    p.ink(part(r - 150), "b87a4c", "4a2414", np.clip(.25 + (r - 150 - far) / 260, 0, 1))
    p.ink(part(96), "e8b070", "a85a2c", np.clip(far / 96, 0, 1))
    warm = Mask()  # Warm water that may come out of the rock
    for a in (-44, -16, 12, 32):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        warm.line(curve([(x + (r - 152 + d) * c - s * 7 * math.sin(d * .16), y + (r - 152 + d) * s + c * 7 * math.sin(d * .16)) for d in range(0, 66, 11)]), 8)
    p.flat(warm, "f0835c")
    # Europa Clipper: a small body between two very long panels
    cx, cy, u, turn = 800, 128, 15, .24
    c, s = math.cos(turn), math.sin(turn)
    at = lambda points: [(cx + (a * c - b * s) * u, cy + (a * s + b * c) * u) for a, b in points]
    for side in (-1, 1):
        p.ink(Mask().shape(at([(side * 1.6, -1.35), (side * 9.4, -1.35), (side * 9.4, 1.35), (side * 1.6, 1.35)])), "3f8f94", "123f46", np.clip(.5 + (X - cx) / (30 * u), 0, 1))
        grid = Mask()
        for k in range(1, 5):
            grid.line(at([(side * (1.6 + 1.56 * k), -1.35), (side * (1.6 + 1.56 * k), 1.35)]), 1.6)
        p.flat(grid.line(at([(side * .9, 0), (side * 9.4, 0)]), 2.4), "e9d3ae")
    p.ink(Mask().shape(at([(-1, -1.9), (1, -1.9), (1, 2.1), (-1, 2.1)])), "f6c679", "8a5a2c", np.clip(.4 + (X - cx) / (3 * u), 0, 1))
    p.ink(Mask().circle(*at([(0, -2.5)])[0], 1.5 * u, .8 * u), "fbf3e0", "8a8a7a", .4)
    label(p, "Ice", 884, 372, 52)
    label(p, "Sea?", 890, 570, 56)
    label(p, "Rock", 780, 800, 52)
    p.flat(Mask().line([(842, 388), (800, 412)], 6).line([(828, 570), (756, 566)], 6).line([(720, 776), (604, 640)], 6), CREAM)
    p.save(os.path.join(OUT, "Jupiter_Sea.png"))


def moons():
    """How wide Io is in the sky of Jupiter. Both halves have the same scale: 1.9 and .6 degrees."""
    p = Print(91)
    halves = [(Mask().shape([(a, -20), (b, -20), (b, 1020), (a, 1020)]), x, r) for a, b, x, r in ((-20, 500, 250, 158), (500, 1020, 750, 158 * .6 / 1.9))]
    p.ink(None, *NIGHT, down(-200, 900))
    stars(p, 13, 90, lambda a, b: b < 640 and math.hypot(a - 250, b - 400) > 190 and math.hypot(a - 750, b - 400) > 80)
    for whole, x, r in halves:
        io(p, x, 400, r)
        random = np.random.default_rng(round(x))
        puffs = Mask()
        for k in range(16):
            puffs.circle(x - 270 + k * 36, 830 + 40 * math.sin(k * 1.3 + x) + random.uniform(-14, 14), random.uniform(54, 92), random.uniform(48, 74))
        p.ink(Mask().shape([(x - 262, 850), (x + 262, 850), (x + 262, 1020), (x - 262, 1020)]).within(whole), "e59a5c", "8a4a26", down(780, 1000))
        p.ink(puffs.within(whole), "fbe7c0", "c9803f", np.clip(.1 + (Y - 760) / 220, 0, 1))
    size = Mask()
    for _, x, r in halves:
        size.line([(x - r, 402 + r + 34), (x + r, 402 + r + 34)], 7).line([(x - r, 402 + r + 20), (x - r, 402 + r + 48)], 7).line([(x + r, 402 + r + 20), (x + r, 402 + r + 48)], 7)
    p.flat(size, YELLOW)
    p.flat(Mask().line([(500, 0), (500, 1000)], 14), "efdcb4")
    label(p, "In our game", 250, 110, 50)
    label(p, "In real life", 750, 110, 50)
    p.save(os.path.join(OUT, "Jupiter_Moons.png"))


def home():
    """On the left a paper clip that somebody bends. On the right Jupiter with its four large moons, as in binoculars."""
    p = Print(93)
    p.ink(None, "efdcb4", "d9b888", .3)
    p.ink(None, "8a5230", "4a2414", np.clip(.4 + .12 * np.sin(Y / 11 + np.sin(X / 110) * 1.6) + Y / 3000, 0, 1))
    # Two round windows that touch, as binoculars show them
    see = Mask().circle(650, 330, 262).circle(420, 330, 262)
    p.ink(Mask().circle(650, 330, 284).circle(420, 330, 284), "4a5a58", "142a2c", np.clip(.2 + Y / 800, 0, 1))
    p.ink(see, "12363a", "040f11", np.clip(np.hypot(X - 535, Y - 330) / 420, 0, 1))
    stars(p, 17, 90, lambda a, b: abs(b - 330 - (a - 535) * -.16) > 40, see)
    line = lambda d: (535 + d, 330 - .16 * d)
    p.ink(Mask().circle(*line(0), 62), "fff3d2", YELLOW, 0, cover=np.clip(1.2 - np.hypot(X - 535, Y - 330) / 62, 0, 1)[..., None] * .5)
    ball = Mask().circle(*line(0), 30, 28)
    p.ink(ball, "fff3d2", "e0a860", shade(535, 330, 30))
    p.ink(Mask().line([(505, 322), (565, 313)], 6).line([(505, 341), (565, 332)], 6).within(ball), "d98a50", "a8602c", .4)
    for d, size in ((-262, 9), (-96, 8), (118, 9), (214, 8)):
        p.flat(Mask().circle(*line(d), size), "fffbe8")
    # The paper clip: a wire that is bent open, with a hand on each side
    left = curve([(196, 860), (306, 850), (330, 822), (306, 792), (180, 800), (150, 832), (182, 872), (330, 884), (470, 832)])
    right = curve([(470, 832), (560, 742), (690, 700), (812, 690), (838, 722), (812, 752), (690, 766), (642, 744), (664, 716), (770, 716)])
    for ends, tone in ((left, .35), (right, .30)):
        p.ink(Mask().line([(a, b + 14) for a, b in ends], 15), "2c140c", "1c0a06", .5, cover=.45)
        p.ink(Mask().line(ends, 15), "eef0e2", "5a6a68", tone)
    p.ink(Mask().circle(480, 826, 74), "f0835c", "f0835c", 0, cover=np.clip(1 - np.hypot(X - 480, Y - 826) / 74, 0, 1)[..., None] * .85)
    p.ink(Mask().line([*left[-9:], *right[:9]], 15), "fff3d2", "f0835c", .3)
    p.flat(Mask().arrow([(560 + 150 * math.cos(a), 830 + 150 * math.sin(a)) for a in np.linspace(math.radians(-8), math.radians(44), 16)], 12).arrow([(560 + 150 * math.cos(a), 830 + 150 * math.sin(a)) for a in np.linspace(math.radians(-14), math.radians(-34), 10)], 12), YELLOW)
    p.save(os.path.join(OUT, "Jupiter_Home.png"))


pictures = {"juno": photo, "strips": strips, "inside": inside, "knead": knead, "sea": sea, "moons": moons, "home": home}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("juno", "home")]:
        pictures[name]()
