"""Draws the pictures for the lesson about Neptune. Run it from this folder:
   python3 build_neptune.py [nl] [name of one picture]
It writes ../Neptune/*.png, or with "nl" the ones with Dutch words in ../Neptune/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Neptune", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "The sum": "De som", "Neptune": "Neptunus", "Saturn": "Saturnus", "2,000": "2000", "1,800": "1800", "Earth": "Aarde", "In our game": "In ons spel", "In real life": "In het echt"}}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("1b4347", "071a1c")
BLUE, PALE, STEEL, WOOD = ("6fb4ee", "1c418e"), ("cfeaf0", "5d9bb2"), ("f4ead0", "8a7a66"), ("b8743c", "5a2c14")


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


def shining(p, x, y, r, far=2.6, light="ffe9b0"):
    away = np.hypot(X - x, Y - y) / r
    p.ink(None, light, light, 0, cover=(np.clip(1 - away / far, 0, 1) ** 2 * .75)[..., None])


def ring(x, y, r, start=0, end=360, high=1.):
    """In degrees, to the right and then down."""
    return [(x + r * math.cos(math.radians(a)), y + r * high * math.sin(math.radians(a))) for a in np.linspace(start, end, 160)]


def neptune(p, x, y, r, inks=BLUE, lean=-.42, clouds=(), spot=None, within=None, bands=.30):
    """A ball with belts. A cloud is (how far north, where it starts and ends, how thick), all in parts of the radius."""
    u, v = (X - x) / r, (y - Y) / r
    w = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    c, s = math.cos(lean), math.sin(lean)
    along, north = u * c - v * s, u * s + v * c
    dark = np.clip(.36 + (u * .5 - v * .72) / 1.7, 0, 1)
    globe = Mask().circle(x, y, r)
    if within:
        globe.within(within)
    p.ink(globe, *inks, dark)
    for middle, wide, cover in ((.62, .10, 1.), (.10, .13, .8), (-.52, .12, 1.)):
        p.ink(globe, "ffffff", inks[0], dark, cover=(bands * cover * smooth(wide - np.abs(north - middle - .05 * along * along), 0, .06))[..., None])
    if spot:
        (far, up, wide, high) = spot
        away = np.hypot((along - far) / wide, (north - up) / high)
        p.ink(globe, "2a5cae", "0c1f56", np.clip(.62 + .2 * (cloud(6, 7) - .5), 0, 1), cover=(1 - smooth(away, .82, 1.06))[..., None])
        p.ink(globe, "ffffff", "cfe4f4", .2, cover=(.95 * smooth(.16 - np.abs(np.hypot((along - far) / wide, (north - up) / high) - 1.24) + .1 * (cloud(3, 5) - .5), 0, .07) * smooth(up - north, high * .35, high * .8))[..., None])
    for up, start, end, thick in clouds:
        t = np.clip((along - start) / (end - start), 0, 1)
        p.ink(globe, "ffffff", "d4e6f4", .2, cover=(.95 * smooth(thick * np.sin(np.pi * t) ** .7 - np.abs(north - up - .03 * np.sin(along * 9)) + .05 * (cloud(4, 9) - .5), 0, .018))[..., None])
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


def earth(p, x, y, r, seed=3):
    p.ink(Mask().circle(x, y, r), "9fd8e8", "2f7fa8", shade(x, y, r))
    land = Mask()
    for a, b, wide, high in ((-.45, -.35, .34, .42), (-.18, .10, .20, .22), (-.05, .52, .22, .36), (.45, -.30, .36, .30), (.55, .22, .20, .34)):
        land.shape([(x + r * (a + wide * (1 + .22 * math.sin(3 * t + seed)) * math.cos(t)), y + r * (b + high * (1 + .2 * math.cos(2 * t + seed)) * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)])
    p.ink(land.within(Mask().circle(x, y, r)), "a8c878", "4f7a3c", shade(x, y, r))


# --- The pictures ---

def last():
    """A picture from the game itself: Voyager 2 above the dark storm."""
    p = Print(161)
    p.photo(os.path.join(HERE, "Neptune_Voyager.jpg"))
    p.save(os.path.join(OUT, "Neptune_Last.png"))


def sums():
    """The sum on paper, and the sky where it pointed. How far the planet was from that is to scale: the round picture is 2.6 degrees wide."""
    p, x, y, r = Print(163), 624, 352, 300
    p.ink(None, *WOOD, np.clip(.46 + .13 * np.sin(Y / 12 + np.sin(X / 130) * 1.5) + np.hypot(X - 400, Y - 300) / 2600, 0, 1))
    # What somebody sees in the telescope
    p.ink(Mask().circle(x + 14, y + 18, r + 26), "2a1208", "1c0c06", .5, cover=.45)
    p.ink(Mask().circle(x, y, r + 24), "f0c878", "7a4c1c", np.clip(.42 + ((X - x) + (Y - y)) / (3.2 * r), 0, 1))
    see = Mask().circle(x, y, r)
    p.ink(see, *NIGHT, np.clip(.25 + np.hypot(X - x, Y - y) / 620, 0, 1))
    degree = 2 * r / 2.6
    cross, planet = (x - 92, y - 74), (x - 92 + .92 * degree * math.cos(.44), y - 74 + .92 * degree * math.sin(.44))
    stars(p, 71, 230, lambda a, b: min(math.dist((a, b), cross), math.dist((a, b), planet)) > 48, see)
    p.flat(Mask().circle(x - 190, y + 90, 8).circle(x + 120, y - 190, 9).circle(x + 60, y + 200, 7).circle(x - 40, y - 214, 7).within(see), CREAM)
    shining(p, *planet, 34, 2.6, "a8d4ff")
    p.ink(Mask().circle(*planet, 19), "9fd0ff", "2c62c0", shade(*planet, 19))
    # The paper with the sum
    paper = [(46, 566), (640, 610), (612, 962), (30, 930)]
    p.ink(Mask().shape([(a + 12, b + 14) for a, b in paper]), "2a1208", "1c0c06", .5, cover=.45)
    p.ink(Mask().shape(paper), "fbf0d6", "ecd9b0", .22)
    sun = (118, 868)
    lines = Mask().circle(*sun, 26)
    for k in range(9):
        a = math.radians(-100 + k * 25)
        lines.line([(sun[0] + 36 * math.cos(a), sun[1] + 36 * math.sin(a)), (sun[0] + 50 * math.cos(a), sun[1] + 50 * math.sin(a))], 5)
    arc = lambda far, start, end, wave=0.: [(sun[0] + (far + wave * math.sin(math.radians(a) * 9)) * math.cos(math.radians(a)), sun[1] + (far + wave * math.sin(math.radians(a) * 9)) * .82 * math.sin(math.radians(a))) for a in np.linspace(start, end, 90)]
    lines.line(arc(250, -76, 10), 5)
    p.flat(lines, INK)
    p.flat(Mask().dashes(arc(250, -76, 10, 13), 6, 16, 11), "c23a22")
    p.flat(Mask().dashes(arc(400, -46, -12), 5, 20, 14), INK)
    uranus, far = arc(250, -34, -34)[0], arc(400, -30, -30)[0]
    p.ink(Mask().circle(*uranus, 24), "c4f0ea", "3f97a0", shade(*uranus, 24))
    p.flat(Mask().arrow([(uranus[0] + 34, uranus[1] - 12), (uranus[0] + 84, uranus[1] - 30)], 9), "c23a22")
    p.flat(Mask().text("?", far[0] + 6, far[1] - 2, 92, "mm"), "c23a22")
    scribble, random = Mask(), np.random.default_rng(8)
    for row in range(4):
        a, b, end = 408, 818 + row * 34, 588 - random.integers(0, 60)
        while a < end:
            wide = random.integers(12, 40)
            scribble.line(curve([(a + k * wide / 4, b + random.uniform(-8, 8) + .07 * (a - 400)) for k in range(5)], steps=6), 4)
            a += wide + 13
    p.flat(scribble, "3a4a58")
    # From the sum to the sky
    way = curve([(far[0] + 22, far[1] - 54), (cross[0] - 66, cross[1] + 190), cross])
    p.flat(Mask().dashes([q for q in way if math.dist(q, cross) > 58], 8, 22, 16), YELLOW)
    size = 34
    p.flat(Mask().line([(cross[0] - size, cross[1] - size), (cross[0] + size, cross[1] + size)], 13).line([(cross[0] + size, cross[1] - size), (cross[0] - size, cross[1] + size)], 13), "e8482c")
    # A pen made of a feather, that wrote it
    tip, end = (652, 868), (956, 560)
    spine = curve([tip, (742, 792), (858, 690), end])
    side = np.array([.72, .70])
    n = len(spine)
    wide = [0 if k < .26 else 46 * math.sin(min(1, (k - .26) / .74) * math.pi * .86 + .12) ** .7 for k in np.linspace(0, 1, n)]
    vane = [(a - side[0] * w * .8, b - side[1] * w * .8) for (a, b), w in zip(spine, wide)] + [(a + side[0] * w, b + side[1] * w) for (a, b), w in zip(spine, wide)][::-1]
    p.ink(Mask().shape([(a + 12, b + 16) for a, b in vane]), "2a1208", "1c0c06", .5, cover=.35)
    p.ink(Mask().shape(vane), "ffffff", "b8c4c0", np.clip(.30 + ((X - 800) * .7 + (Y - 740) * .7) / 150, 0, 1))
    cuts = Mask()
    for k in (.42, .58, .74, .86):
        a, b = spine[int(k * (n - 1))]
        cuts.line([(a + 6, b + 6), (a + side[0] * 40 + 14, b + side[1] * 40 - 16)], 4)
    p.flat(cuts, "8a9a96")
    p.flat(Mask().line(spine, 7), "e4d4a8")
    p.flat(Mask().shape([(tip[0] - 8, tip[1] + 9), (tip[0] + 30, tip[1] - 34), (tip[0] + 38, tip[1] - 24)]), INK)
    label(p, "The sum", cross[0] + 4, cross[1] - 92, 48, "a8301c")
    label(p, "Neptune", planet[0] - 4, planet[1] + 76, 48, "1c4a9c")
    p.save(os.path.join(OUT, "Neptune_Sums.png"))


def wind():
    """Four ribbons in the wind. How long they are is to scale."""
    p, start, scale = Print(165), 214, 690 / 2000
    p.ink(None, "2c5a74", "0a1e30", np.clip(.32 + Y / 1700, 0, 1))
    random = np.random.default_rng(6)
    for _ in range(26):  # The wind itself
        a, b, length = random.uniform(0, 1000), random.uniform(30, 970), random.uniform(60, 220)
        p.ink(Mask().line(curve([(a, b), (a + length / 2, b + random.uniform(-9, 9)), (a + length, b)]), 4), "9fc8dc", "9fc8dc", 0, cover=.32)
    rows = (("Tornado", 500, "500", ("fbe6b8", "c08a48")), ("Jupiter", 540, "540", ("f8c890", "b0603c")), ("Saturn", 1800, "1,800", ("ffe09a", "bf8838")), ("Neptune", 2000, "2,000", ("8cc4f4", "28529c")))
    for i, (name, speed, number, inks) in enumerate(rows):
        y, long = 146 + i * 236, speed * scale
        # What it is about
        if name == "Tornado":
            earth(p, 108, y, 60)
            funnel = [(76, y - 62), (150, y - 60), (132, y - 24), (124, y + 4), (112, y + 34), (104, y + 6), (92, y - 22)]
            p.ink(Mask().shape(curve(funnel, True)), "f4f0e4", "7a8a8c", np.clip(.4 + .5 * np.sin((Y - y) / 5 + X / 40), 0, 1))
        elif name == "Neptune":
            neptune(p, 108, y, 64, clouds=((.38, -.5, .3, .05), (-.36, -.1, .6, .05)))
        else:
            globe = Mask().circle(108, y, 64 if name == "Jupiter" else 48)
            if name == "Saturn":
                p.flat(Mask().line(ring(108, y, 88, 182, 358, .30), 9), "e8d0a0")
            p.ink(globe, "fbe2b4", "c08050", np.clip(shade(108, y, 60) + .22 * np.sin((Y - y) / 6.5), 0, 1))
            if name == "Jupiter":
                p.ink(Mask().circle(128, y + 24, 17, 10), "e87a50", "a83c20", .4)
            else:
                p.flat(Mask().line(ring(108, y, 88, -2, 182, .30), 9), "f4e0b4")
        # The ribbon: it gets thinner and waves more towards its end
        t = np.linspace(0, 1, 60)
        middle = y + 20 * np.sin(t * long / 62 + i) * (t * .8 + .2) * min(1, long / 300)
        half = 40 * (1 - .42 * t)
        cloth = [(start + long * a, m - h) for a, m, h in zip(t, middle, half)] + [(start + long * a - (18 if a == 1 else 0), m + h) for a, m, h in zip(t[::-1], middle[::-1], half[::-1])]
        fold = np.clip(.42 + .36 * np.sin((X - start) / 62 * 1. + i + 1.2) + .1 * (cloud(4, i) - .5), 0, 1)
        p.ink(Mask().shape(cloth), *inks, fold)
        p.ink(Mask().line([(start - 4, y - 74), (start - 4, y + 88)], 12), *WOOD, .35)
        p.flat(Mask().circle(start - 4, y - 80, 10), YELLOW)
        if long < 300:
            label(p, name, start + long + 150, y - 34, 48)
            label(p, number, start + long + 150, y + 46, 46, "a8301c")
        else:
            label(p, name, start + long * .33, middle[20], 50)
            label(p, number, start + long * .75, middle[45], 50, "a8301c")
    p.save(os.path.join(OUT, "Neptune_Wind.png"))


def storm():
    """The same planet in 1989 and in 1994. The storm, the Earth and the planet are all to the same scale."""
    p, r = Print(167), 214
    p.ink(None, *NIGHT, np.clip(.25 + Y / 1500, 0, 1))
    stars(p, 73, 130, lambda a, b: min(math.dist((a, b), (258, 424)), math.dist((a, b), (742, 424))) > r + 22)
    p.flat(Mask().line([(500, 20), (500, 980)], 7), CREAM)
    size = 6371 / 24622 * r
    neptune(p, 258, 424, r, lean=0, clouds=((.40, -.62, .08, .030), (-.66, -.3, .34, .032)), spot=(-.06, -.30, 6500 / 24622, 3300 / 24622))
    neptune(p, 742, 424, r, lean=0, clouds=((.52, -.36, .52, .036), (.18, .20, .74, .026), (-.58, -.52, .10, .030)))
    x = 258 - .06 * r
    helps = Mask()
    for side in (-1, 1):
        helps.dashes([(x + side * size, b) for b in np.linspace(424 + .34 * r, 806, 200)], 4, 12, 11)
    p.flat(helps, YELLOW)
    earth(p, x, 806, size)
    label(p, "Earth", x, 918, 48)
    label(p, "1989", 258, 96, 58)
    label(p, "1994", 742, 96, 58)
    # Who looked: Voyager from close by, and Hubble from its orbit around the Earth
    voyager(p, 398, 672, 7.0, 1.12)
    hx, hy, c, s = 736, 830, math.cos(-1.02), math.sin(-1.02)
    at = lambda points: [(hx + a * c - b * s, hy + a * s + b * c) for a, b in points]
    light = np.clip(.42 + ((X - hx) * .6 + (Y - hy) * .7) / 150, 0, 1)
    for side in (-1, 1):  # Its solar panels
        p.ink(Mask().shape(at([(-46, side * 48), (52, side * 48), (52, side * 112), (-46, side * 112)])), "7fb0d8", "2a5078", light)
        lines = Mask()
        for k in (-22, 3, 28):
            lines.line(at([(k, side * 48), (k, side * 112)]), 3)
        p.flat(lines.line(at([(-46, side * 80), (52, side * 80)]), 3).line(at([(3, side * 34), (3, side * 48)]), 7), "d8e8ee")
    p.ink(Mask().shape(at([(-96, -36), (28, -36), (28, 36), (-96, 36)])), "ffffff", "8a9a9c", np.clip(.45 + (-(X - hx) * s + (Y - hy) * c) / 74, 0, 1))
    p.ink(Mask().shape(at([(28, -28), (108, -28), (108, 28), (28, 28)])), "f4f0e0", "7a8a8c", np.clip(.45 + (-(X - hx) * s + (Y - hy) * c) / 58, 0, 1))
    p.ink(Mask().shape(at([(108, -28), (136, -66), (142, -60), (112, -20)])), "f4f0e0", "7a8a8c", .5)
    p.flat(Mask().dashes(at([(k, 0) for k in np.linspace(126, 214, 60)]), 5, 14, 12), YELLOW)
    p.save(os.path.join(OUT, "Neptune_Storm.png"))


def triton():
    """Neptune from above its north pole, so it turns to the left, and so do most of its moons. Below: the dark fountains on Triton."""
    p, x, y = Print(169), 500, 372
    p.ink(None, *NIGHT, np.clip(.22 + np.hypot(X - x, Y - y) / 1000, 0, 1))
    stars(p, 75, 120, lambda a, b: math.hypot(a - x, b - y) > 340 and b < 700)
    # Small moons that go along with it
    for far, at, size in ((158, 205, 9), (196, 330, 11), (196, 118, 0)):
        p.flat(Mask().line(ring(x, y, far), 3), "3f7f82")
        if size:
            p.ink(Mask().circle(*ring(x, y, far, at, at)[0], size), "f4ead0", "a89878", .3)
    p.flat(Mask().arrow(ring(x, y, 196, 152, 106), 9).arrow(ring(x, y, 158, 40, -6), 9), YELLOW)
    r = 108
    u, v = (X - x) / r, (Y - y) / r
    far = np.hypot(u, v)
    p.ink(Mask().circle(x, y, r), *BLUE, np.clip(.30 + (u * .5 + v * .7) / 1.9, 0, 1))
    for middle, wide in ((.36, .08), (.68, .09)):
        p.ink(Mask().circle(x, y, r), "ffffff", BLUE[0], .3, cover=(.42 * smooth(wide - np.abs(far - middle), 0, .06))[..., None])
    p.flat(Mask().circle(x, y, 7), CREAM)
    p.flat(Mask().arrow(ring(x, y, 62, 330, 214), 9), YELLOW)
    # Triton goes the other way
    p.flat(Mask().line(ring(x, y, 300), 8), "f0835c")
    p.flat(Mask().arrow(ring(x, y, 300, 196, 236), 12).arrow(ring(x, y, 300, 60, 74), 12), "f0835c")
    tx, ty = ring(x, y, 300, 318, 318)[0]
    p.ink(Mask().circle(tx, ty, 50), "f8dccc", "a8786c", np.clip(shade(tx, ty, 50) + .3 * (cloud(5, 3) - .5), 0, 1))
    streaks = Mask()
    for a, b in ((-20, 8), (4, 20), (-6, -14), (18, -2)):
        streaks.line([(tx + a, ty + b), (tx + a + 17, ty + b - 7)], 5)
    p.flat(streaks, "5a4040")
    label(p, "Triton", tx + 104, ty - 74, 52, "a8441f")
    # The ground of Triton: the fountain goes up, and then the thin wind takes it along
    ground = curve([(-20, 908), (150, 890), (330, 902), (520, 884), (720, 898), (880, 886), (1020, 896)])
    p.ink(Mask().shape([(-20, 716), (1020, 716), (1020, 1020), (-20, 1020)]), "8fb0b8", "3c6272", np.clip(.62 - (Y - 716) / 420, 0, 1))
    p.flat(Mask().line([(0, 716), (1000, 716)], 7), CREAM)
    p.ink(Mask().shape([*ground, (1020, 1020), (-20, 1020)]), "fbe8dc", "b08478", np.clip(.12 + (Y - 884) / 200 + .5 * (cloud(9, 5) - .5), 0, 1))
    for a, top in ((330, 776), (640, 790)):
        plume = curve([(a - 7, 900), (a - 9, 850), (a - 12, top + 14), (a + 6, top - 12), (a + 90, top - 14), (a + 250, top - 5), (a + 250, top + 9), (a + 96, top + 18), (a + 26, top + 24), (a + 12, 850), (a + 9, 900)])
        p.ink(Mask().shape(plume), "6a4a44", "1c1212", np.clip(.62 + .4 * (cloud(5, a) - .5) - (X - a) / 900, 0, 1), cover=(1 - .7 * smooth(X, a + 90, a + 250))[..., None])
        p.ink(Mask().shape([(a - 8, 906), (a + 10, 902), (a + 200, 916), (a + 190, 932), (a + 40, 920)]), "7a5e54", "3a2a26", .5, cover=(.75 * (1 - smooth(X, a + 60, a + 200)))[..., None])
    p.flat(Mask().arrow([(262, 840), (262, 786)], 7).arrow([(262, 838), (262, 890)], 7), YELLOW)
    label(p, "8 km", 158, 836, 48)
    p.save(os.path.join(OUT, "Neptune_Triton.png"))


def blue():
    """One half as we painted it, and one half as it is."""
    p, x, y, r = Print(171), 500, 452, 366
    p.ink(None, *NIGHT, np.clip(.2 + np.hypot(X - x, Y - y) / 1000, 0, 1))
    stars(p, 77, 120, lambda a, b: math.hypot(a - x, b - y) > r + 24)
    # Where the paint stops: the hairs of a brush
    random = np.random.default_rng(12)
    edge = [(x + 14 + 26 * math.sin(k * .55) + random.uniform(-15, 15), y - r - 10 + k * (2 * r + 20) / 60) for k in range(61)]
    left = Mask().shape([*edge, (x - r - 20, y + r + 20), (x - r - 20, y - r - 20)])
    neptune(p, x, y, r, PALE, lean=-.30, clouds=((.44, .12, .72, .020), (-.20, .30, .80, .016), (-.62, -.02, .40, .018)), bands=.42)
    neptune(p, x, y, r, ("58a8f4", "1838a0"), lean=-.30, clouds=((.44, -.76, .10, .032), (.12, -.60, -.10, .024), (-.62, -.44, .02, .030)), spot=(-.46, -.22, .25, .125), within=left)
    # The brush
    tip, end = (x + 26, y + 96), (x + 330, y - 262)
    way = np.array([end[0] - tip[0], end[1] - tip[1]], float)
    way /= np.hypot(*way)
    side = np.array([-way[1], way[0]])
    at = lambda points: [tuple(np.array(tip) + way * a + side * b) for a, b in points]
    light = np.clip(.45 + ((X - tip[0]) * side[0] + (Y - tip[1]) * side[1]) / 60, 0, 1)
    p.ink(Mask().shape(at([(150, -17), (470, -9), (470, 9), (150, 17)])), "e8a050", "7a3c14", light)
    p.ink(Mask().shape(at([(96, -25), (158, -20), (158, 20), (96, 25)])), "fbe6b0", "9a7430", light)
    hairs = curve(at([(100, -24), (60, -32), (24, -20), (-14, 4), (24, 24), (60, 32), (100, 24)]))
    p.ink(Mask().shape(hairs), "58a8f4", "1838a0", light)
    label(p, "In our game", 262, 900, 50)
    label(p, "In real life", 748, 900, 50)
    p.save(os.path.join(OUT, "Neptune_Blue.png"))


def child(mask, x, foot, high, raised=1.):
    """Somebody with their arms up. `foot` is the ground, `high` how tall they are."""
    h = high
    mask.circle(x, foot - .90 * h, .088 * h, .098 * h)
    mask.shape([(x - .105 * h, foot - .78 * h), (x + .105 * h, foot - .78 * h), (x + .095 * h, foot - .42 * h), (x - .095 * h, foot - .42 * h)])
    for side in (-1, 1):
        mask.line([(x + side * .050 * h, foot - .44 * h), (x + side * .085 * h, foot - .22 * h), (x + side * .10 * h, foot - .02 * h)], .085 * h)
        mask.line([(x + side * .10 * h, foot - .02 * h), (x + side * .15 * h, foot - .015 * h)], .05 * h)
        elbow, hand = (x + side * .26 * h, foot - (.72 + .06 * raised) * h), (x + side * .33 * h, foot - (.74 + .26 * raised) * h)
        mask.line([(x + side * .085 * h, foot - .745 * h), elbow, hand], .062 * h)
        for k in (-.6, -.1, .4):  # Fingers
            mask.line([hand, (hand[0] + math.sin(k + side * .25) * .062 * h, hand[1] - math.cos(k) * .062 * h)], .019 * h)
    return mask


def home():
    """A torch on the floor, somebody in front of it, and their shadow on the wall. A step back and it is a lot smaller."""
    p, floor = Print(173), 700
    p.ink(None, "4a6a6e", "12262a", np.clip(.42 + .1 * (cloud(40, 2) - .5), 0, 1))
    away = np.hypot((X - 470) / 1.15, Y - 300)
    p.ink(None, "ffe9b4", "f0b45c", np.clip(.08 + away / 900, 0, 1), cover=(.96 * (1 - smooth(away, 330, 520)) * (Y < floor))[..., None])
    p.ink(Mask().shape([(-20, floor), (1020, floor), (1020, 1020), (-20, 1020)]), *WOOD, np.clip(.62 + .12 * np.sin((X - 500) / np.maximum(Y - floor + 60, 1) * 26) - (Y - floor) / 1500, 0, 1))
    p.ink(Mask().shape([(130, 1000), (-40, floor), (980, floor), (330, 1000)]), "ffdf9c", "ffc060", .3, cover=(.55 * smooth(Y, floor, floor + 20) * (1 - .35 * (Y - floor) / 300))[..., None])
    p.ink(Mask().shape([(-20, floor - 22), (1020, floor - 22), (1020, floor + 2), (-20, floor + 2)]), "7a4a28", "3a1c0c", .5)
    # The giant
    p.ink(child(Mask(), 430, floor + 34, 690).cut(Mask().shape([(-20, floor - 22), (1020, floor - 22), (1020, 1020), (-20, 1020)])), "3a4a50", "101c20", .72, cover=.94)
    # Before that they stood close to the wall, and their shadow was hardly bigger than they are
    below = Mask().shape([(-20, floor - 22), (1020, floor - 22), (1020, 1020), (-20, 1020)])
    p.ink(child(Mask(), 838, floor + 16, 372).cut(below), "3a4a50", "101c20", .72, cover=.50)
    p.ink(child(Mask(), 796, floor + 62, 318), "e8603c", "8a2c18", .4, cover=.42)
    p.flat(Mask().arrow(curve([(742, 806), (660, 852), (540, 872)]), 13), CREAM)
    # Somebody from behind, with light on their edge
    foot, x = 884, 408
    p.ink(Mask().shape([(x - 60, foot - 6), (x + 66, foot - 6), (x + 118, floor + 2), (x - 72, floor + 2)]), "3a1c0c", "1c0c06", .5, cover=.62)
    p.ink(child(Mask(), x, foot, 330), "e8603c", "8a2c18", np.clip(.36 + (X - x) / 260 + .2 * (cloud(6, 4) - .5), 0, 1))
    p.ink(Mask().circle(x, foot - .915 * 330, .092 * 330, .092 * 330), "a8683c", "4a2410", np.clip(.4 + (X - x) / 90, 0, 1))
    legs = Mask()
    for side in (-1, 1):
        legs.line([(x + side * 16, foot - 146), (x + side * 28, foot - 72), (x + side * 32, foot - 10)], 30)
    p.ink(legs, "4f86a8", "1c3c58", np.clip(.4 + (X - x) / 160, 0, 1))
    # The torch
    tx, ty, c, s = 206, 948, math.cos(-.5), math.sin(-.5)
    at = lambda points: [(tx + a * c - b * s, ty + a * s + b * c) for a, b in points]
    light = np.clip(.45 + (-(X - tx) * s + (Y - ty) * c) / 70, 0, 1)
    p.ink(Mask().shape(at([(-150, -24), (18, -24), (18, 24), (-150, 24)])), "d8482c", "6a160c", light)
    p.ink(Mask().shape(at([(18, -24), (66, -44), (82, -44), (82, 44), (66, 44), (18, 24)])), "f4ead0", "8a7a66", light)
    front = at([(82, 0)])[0]
    shining(p, *front, 60, 2.6, "fff4c8")
    p.ink(Mask().shape(at([(82 + 12 * math.cos(t), 44 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)])), "fffbe4", "ffe9a8", .2)
    p.flat(Mask().shape(at([(-70, -30), (-40, -30), (-40, -22), (-70, -22)])), "14282a")
    p.save(os.path.join(OUT, "Neptune_Home.png"))


pictures = {"last": last, "sums": sums, "wind": wind, "storm": storm, "triton": triton, "blue": blue, "home": home}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("last", "home", "triton")]:
        pictures[name]()
