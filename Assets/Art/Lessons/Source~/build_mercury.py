"""Draws the pictures for the lesson about Mercury. Run it from this folder:
   python3 build_mercury.py [nl] [name of one picture]
It writes ../Mercury/*.png, or with "nl" the ones with Dutch words in ../Mercury/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Mercury", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Day": "Dag", "Night": "Nacht", "Morning": "Ochtend", "Noon": "Middag", "Evening": "Avond", "88 days of light": "88 dagen licht", "88 days of dark": "88 dagen donker",
    "Sunlight": "Zonlicht", "Always dark": "Altijd donker", "Ice": "IJs", "Earth": "Aarde", "Mercury": "Mercurius",
    "In our game": "In ons spel", "In 1974": "In 1974", "15 metres": "15 meter", "703 kilometres": "703 kilometer"}}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("1b4347", "071a1c")
ROCK, DARK = ("d8b083", "6b4631"), ("5a4438", "1c1613")


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def label(p, words, x, y, size=50):
    """A strip of paper, for words on a busy place. `x` and `y` are its middle."""
    wide, high = font(size).getlength(say(words)) / SCALE / 2 + 22, size * .72
    p.ink(Mask().shape([(x - wide, y - high), (x + wide - 3, y - high + 3), (x + wide, y + high - 2), (x - wide + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(say(words), x, y - 1, size, "mm"), INK)


def stars(p, seed, count, keep=lambda x, y: True, inside=None):
    random, mask = np.random.default_rng(seed), Mask()
    for _ in range(count):
        x, y = random.uniform(0, 1000, 2)
        if keep(x, y):
            mask.circle(x, y, random.choice([2, 2.6, 3.6]))
    p.flat(mask.within(inside) if inside else mask, CREAM)


def craters(p, x, y, r, seed, count, inside, light=(-1, -.3), largest=.17, inks=ROCK, cover=1.):
    """Round holes. The wall on the side of the light is dark, the other one is lit."""
    random, spots = np.random.default_rng(seed), []
    while len(spots) < count:
        a, d, size = random.uniform(0, 2 * math.pi), r * math.sqrt(random.uniform(0, .92)), r * largest * random.uniform(.22, 1) ** 1.6
        cx, cy = x + d * math.cos(a), y + d * math.sin(a)
        if all(math.hypot(cx - sx, cy - sy) > (size + s) * 1.12 for sx, sy, s in spots):
            spots.append((cx, cy, size))
    for cx, cy, size in spots:
        p.ink(Mask().circle(cx, cy, size * 1.16).within(inside), inks[0], inks[1], .15, cover=cover)
        tone = np.clip(.45 - ((X - cx) * light[0] * -1 + (Y - cy) * light[1] * -1) / (2 * size), 0, 1)
        p.ink(Mask().circle(cx, cy, size).within(inside), inks[0], inks[1], tone, cover=cover)


def mariner(p, x, y, u, turn=0.):
    """Mariner 10: a drum with two panels, a round parasol, and a dish. `u` is one tenth of its width."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda points: [(x + (a * c - b * s) * u, y + (a * s + b * c) * u) for a, b in points]
    for side in (-1, 1):
        p.ink(Mask().line(at([(side * .9, 0), (side * 1.7, 0)]), .22 * u), "e9d3ae", "8a7a66", .4)
        p.ink(Mask().shape(at([(side * 1.6, -.75), (side * 5, -.75), (side * 5, .75), (side * 1.6, .75)])), "3f8f94", "123f46", np.clip(.5 + (X - x) / (14 * u), 0, 1))
        grid = Mask()
        for k in range(1, 4):
            grid.line(at([(side * (1.6 + .85 * k), -.75), (side * (1.6 + .85 * k), .75)]), .1 * u)
        p.flat(grid.line(at([(side * 1.6, 0), (side * 5, 0)]), .1 * u), "e9d3ae")
    p.ink(Mask().line(at([(0, -.7), (0, -2.9)]), .2 * u), "e9d3ae", "8a7a66", .4)
    p.ink(Mask().line(at([(-.8, .6), (-1.5, 1.5)]), .2 * u), "e9d3ae", "8a7a66", .4)
    p.ink(Mask().shape(at([(-1, -.8), (1, -.8), (1, .9), (-1, .9)])), "f4ead0", "8a7a66", np.clip(.45 + (X - x) / (2.6 * u), 0, 1))
    p.ink(Mask().shape(curve(at([(-2.5, 1.5), (-1.7, .95), (-.95, 1.55), (-1.6, 2.3)]), True)), "f4ead0", "a8916a", .4)
    for side in (-.55, .55):  # Its two cameras look like eyes
        p.ink(Mask().line(at([(side * .7, -.7), (side, -1.3)]), .4 * u), "8a7a66", "4a4034", .5)
        p.ink(Mask().circle(*at([(side, -1.45)])[0], .5 * u), "f4ead0", "8a7a66", .4)
        p.ink(Mask().circle(*at([(side, -1.45)])[0], .34 * u), "14282a", "071a1c", .5)
        p.flat(Mask().circle(*at([(side, -1.45)])[0], .15 * u), "9fd4cc")
    p.ink(Mask().shape(curve(at([(-2.3, -2.35), (-1.3, -2.95), (0, -3.2), (1.3, -2.95), (2.3, -2.35)])) + at([(1.15, -2.55), (0, -2.35), (-1.15, -2.55)])), "f6c679", "b8712f", np.clip(.4 + (X - x) / (5 * u), 0, 1))


def photo():
    """A picture from the game itself: Mariner 10 above the crater."""
    p = Print(61)
    p.photo(os.path.join(HERE, "Mercury_Mariner.jpg"))
    p.save(os.path.join(OUT, "Mercury_Mariner.png"))


def thermometer(p, x, top, bottom, degrees, hot):
    """Both have the same scale: from 200 below zero to 450 degrees."""
    at = lambda t: bottom - (bottom - top) * (t + 200) / 650
    p.ink(Mask().line([(x, top), (x, bottom + 34)], 58).circle(x, bottom + 52, 48), "fbf3e0", "d8c096", .25)
    ink = (("f0835c", "a13c22") if hot else ("9fd4cc", "2b7a80"))
    p.ink(Mask().line([(x, at(degrees)), (x, bottom + 40)], 26).circle(x, bottom + 52, 34), *ink, .45)
    marks = Mask()
    for t in (-100, 0, 100, 200, 300, 400):
        marks.line([(x + 29, at(t)), (x + (62 if t == 0 else 48), at(t))], 6)
    p.flat(marks, CREAM)
    p.flat(Mask().text("0", x + 74, at(0), 46), CREAM)


def heat():
    """Half of the planet has day, the other half has night."""
    p, x, y, r = Print(63), 500, 470, 330
    p.ink(None, *NIGHT, np.clip(.25 + X / 900, 0, 1))
    glow = np.clip(1 - (X + 60) / 330, 0, 1)[..., None]
    p.ink(None, YELLOW, "ec9a45", .3, cover=glow * .8)
    p.ink(Mask().circle(-250, y, 330), "fff3d2", "f8c873", .3)
    stars(p, 4, 60, lambda a, b: a > 560 and math.hypot(a - x, b - y) > r + 24 and b < 830)
    globe = Mask().circle(x, y, r)
    p.ink(globe, "f2cf9d", "8a5a3e", np.clip((X - x + r) / (2.1 * r), 0, 1))
    craters(p, x, y, r, 8, 26, globe)
    dark = Mask().shape([(x, y + r + 4), *[(x + r * .10 * math.cos(a), y - (r + 4) * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 40)], (x, y - r - 4), (1000, 0), (1000, 1000), (x, 1000)])
    p.ink(dark.within(globe), "1d3f44", "051416", .6, cover=.88)
    warm = Mask()  # The warmth of the night side flies away
    for a in (-38, 0, 38):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        warm.arrow([(x + c * d - s * 11 * math.sin((d - r) * .11), y + s * d + c * 11 * math.sin((d - r) * .11)) for d in range(r - 40, r + 78, 4)] + [(x + c * (r + 96), y + s * (r + 96))], 13)
    p.flat(warm, "f0835c")
    thermometer(p, 330, 250, 600, 430, True)
    thermometer(p, 620, 250, 600, -180, False)
    label(p, "430 °C", 250, 890, 62)
    label(p, "−180 °C", 750, 890, 62)
    label(p, "Day", 330, 110, 54)
    label(p, "Night", 670, 110, 54)
    p.save(os.path.join(OUT, "Mercury_Heat.png"))


def kepler(e, t):
    """Where a planet is after `t` rounds: how far around, and how far from the Sun."""
    mean = 2 * math.pi * t
    ecc = mean
    for _ in range(30):
        ecc = mean + e * math.sin(ecc)
    return 2 * math.atan2(math.sqrt(1 + e) * math.sin(ecc / 2), math.sqrt(1 - e) * math.cos(ecc / 2)), 1 - e * math.cos(ecc)


def day():
    """One round. The planet turns one and a half times around itself, so a flag that starts in the morning ends in the evening."""
    p, x, y, a, e = Print(65), 485, 385, 266, .2056
    p.ink(None, *NIGHT, np.clip(np.hypot(X - x, Y - y) / 700, 0, 1))
    stars(p, 6, 70, lambda s, t: 330 < math.hypot(s - x + 60, t - y) and t < 770)
    p.ink(Mask().circle(x, y, 96), YELLOW, YELLOW, 0, cover=np.clip(1.25 - np.hypot(X - x, Y - y) / 96, 0, 1)[..., None] * .7)
    p.ink(Mask().circle(x, y, 60), "fff3d2", "f8b45a", shade(x, y, 60))
    spot = lambda t: (lambda f, d: (x + a * d * math.cos(f), y - a * d * math.sin(f)))(*kepler(e, t))
    p.flat(Mask().line([spot(t) for t in np.linspace(0, 1, 120)], 5), "4f8f8e")
    first = math.pi / 2  # In the morning the Sun has just come up at the flag: it stands a quarter of a turn before noon
    for t in (0, 1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6):
        px, py = spot(t)
        r, sun = 47, math.atan2(-(y - py), x - px)
        ball = Mask().circle(px, py, r)
        turn = math.pi - first + 2 * math.pi * 1.5 * t  # At t = 0 the planet is right of the Sun, so noon looks to the left
        c, s = math.cos(turn), -math.sin(turn)
        fx, fy = px + c * (r - 4), py + s * (r - 4)
        tip = (px + c * (r + 48), py + s * (r + 48))
        p.ink(Mask().line([(fx, fy), tip], 7), "fff6dc", "e9d3ae", .2)
        q = lambda d, k: (px + c * (r + d) - s * k, py + s * (r + d) + c * k)
        p.ink(Mask().shape([q(48, 0), q(34, 34), q(20, 0)]), "f0835c", "b8391f", .3)
        p.ink(ball, "f2cf9d", "b07a4e", .35)
        craters(p, px, py, r, 3, 5, ball, largest=.3)
        away = (-(x - px) / math.hypot(x - px, y - py), -(y - py) / math.hypot(x - px, y - py))
        half = [(px + (away[0] * math.cos(k) - away[1] * math.sin(k)) * (r + 3), py + (away[1] * math.cos(k) + away[0] * math.sin(k)) * (r + 3)) for k in np.linspace(-math.pi / 2, math.pi / 2, 30)]
        p.ink(Mask().shape(half).within(ball), "1d3f44", "051416", .6, cover=.88)
    # After the round it is the same place, but the flag has turned one and a half times
    px, py = spot(0)
    p.ink(Mask().line([(px, py + 43), (px, py + 95)], 7), "fff6dc", "e9d3ae", .2)
    p.ink(Mask().shape([(px, py + 95), (px - 34, py + 81), (px, py + 67)]), "9fd4cc", "2b7a80", .3)
    label(p, "Morning", px + 164, py - 80, 46)
    label(p, "Evening", px + 164, py + 80, 46)
    label(p, "Noon", 126, spot(.5)[1] + 84, 42)
    way = [spot(t) for t in np.linspace(.062, .115, 12)]
    p.flat(Mask().arrow(way, 11), YELLOW)
    left, right, top, low = 60, 940, 800, 905
    p.ink(Mask().shape([(left, top), (500, top), (500, low), (left, low)]), "fbe0a6", "ec9a45", (X - left) / 700)
    p.ink(Mask().shape([(500, top), (right, top), (right, low), (500, low)]), "2b6a6e", "0a2427", (X - 400) / 600)
    p.flat(Mask().text(say("88 days of light"), 280, 851, 46, "mm"), INK)
    p.flat(Mask().text(say("88 days of dark"), 720, 851, 46, "mm"), CREAM)
    p.save(os.path.join(OUT, "Mercury_Day.png"))


def ice():
    """A crater near the pole, cut through. The Sun stands just above the ground."""
    p = Print(67)
    p.ink(None, *NIGHT, np.clip(.2 + Y / 1300 + X / 2400, 0, 1))
    stars(p, 9, 70, lambda a, b: b < 330 and not (a < 330 and b > 130) and not (330 < a < 760 and 60 < b < 180))
    p.ink(Mask().circle(40, 352, 170), YELLOW, "ec9a45", .2, cover=np.clip(1.3 - np.hypot(X - 40, Y - 352) / 170, 0, 1)[..., None] * .8)
    p.ink(Mask().circle(40, 352, 82), "fff3d2", "f8c873", .2)
    edge = curve([(-40, 432), (150, 428), (235, 384), (300, 420), (365, 600), (450, 742), (560, 770), (680, 760), (775, 690), (850, 520), (905, 392), (960, 420), (1040, 430)])
    land = Mask().shape(edge + [(1040, 1040), (-40, 1040)])
    p.ink(land, *DARK, down(420, 1000))
    p.ink(land, "8a5a3e", "3a2019", .5, cover=np.clip((Y - 800) / 200, 0, 1)[..., None] * .4)
    # Only what the light can reach: the ground on the left, and the wall across from it above the line from edge to edge
    beam = lambda at: 384 + (at - 235) * .10
    lit = Mask().line([q for q in edge if q[0] < 242], 26)
    p.ink(lit.within(land), "ffe9b8", "e59a4c", .3)
    p.ink(Mask().line([q for q in edge if q[0] > 860 and q[1] < beam(q[0]) + 6], 26).within(land), "ffe9b8", "e59a4c", .3)
    p.ink(Mask().shape([(240, 384), (888, beam(888)), (905, 392), (240, 372)]), YELLOW, YELLOW, 0, cover=.18)
    rays = Mask().arrow([(135, 340), (848, 388)], 13).arrow([(135, 300), (920, 328)], 13)
    p.flat(rays, "fff6da")
    snow = curve([(420, 742), (470, 716), (560, 736), (650, 724), (712, 738), (700, 764), (560, 788), (450, 772)], True)
    p.ink(Mask().shape(snow), "e6f6ee", "7fb8b2", np.clip((Y - 716) / 70, 0, 1))
    p.flat(Mask().line([(498, 742), (530, 748)], 6).line([(610, 746), (650, 744)], 6), "ffffff")
    label(p, "Sunlight", 545, 225, 54)
    p.flat(Mask().text(say("Always dark"), 575, 560, 56, "mm"), CREAM)
    label(p, "Ice", 565, 862, 56)
    p.save(os.path.join(OUT, "Mercury_Ice.png"))


def way():
    """The orbits are to scale: 1, .72 and .39 times as far as Earth. The way itself is made of two ellipses."""
    p, x, y, au = Print(69), 500, 540, 415
    p.ink(None, *NIGHT, np.clip(np.hypot(X - x, Y - y) / 760, 0, 1))
    stars(p, 12, 60, lambda a, b: abs(math.hypot(a - x, b - y) - au) > 26 and math.hypot(a - x, b - y) > 200 and b < 960)
    polar = lambda d, f: (x + d * au * math.cos(f), y - d * au * math.sin(f))
    orbits = Mask()
    for size in (1, .723):
        orbits.line([polar(size, f) for f in np.linspace(0, 2 * math.pi, 160)], 5)
    # Mercury is closest to the Sun at the angle `near`
    near = math.radians(75)
    mercury = lambda f: .387 * (1 - .2056 ** 2) / (1 + .2056 * math.cos(f - near))
    orbits.line([polar(mercury(f), f) for f in np.linspace(0, 2 * math.pi, 160)], 5)
    p.flat(orbits, "4f8f8e")
    p.ink(Mask().circle(x, y, 74), YELLOW, YELLOW, 0, cover=np.clip(1.25 - np.hypot(X - x, Y - y) / 74, 0, 1)[..., None] * .7)
    p.ink(Mask().circle(x, y, 44), "fff3d2", "f8b45a", shade(x, y, 44))
    # From Earth: farthest from the Sun there, and .69 at the closest, so it crosses the orbit of Venus
    start, far, close = math.radians(-62), 1., .69
    size, e = (far + close) / 2, (far - close) / (far + close)
    one = lambda f: size * (1 - e * e) / (1 + e * math.cos(f - start - math.pi))
    meet = next(f for f in np.linspace(start, start + math.pi, 2000) if one(f) <= .723)
    # After Venus it takes 176 days for a round, twice as long as Mercury. That is .615 on average, and .46 at the closest
    size2, e2 = .6146, 1 - .46 / .6146
    lag = math.acos((size2 * (1 - e2 * e2) / .723 - 1) / e2)
    two = lambda f: size2 * (1 - e2 * e2) / (1 + e2 * math.cos(f - meet - lag))
    end = next(f for f in np.linspace(meet, meet + math.pi * 1.5, 3000) if two(f) <= mercury(f) + .012)
    path = [polar(one(f), f) for f in np.linspace(start, meet, 90)] + [polar(two(f), f) for f in np.linspace(meet, end, 90)]
    p.flat(Mask().arrow(path[:-10], 13), YELLOW)
    straight = [polar(one(f), f) for f in np.linspace(meet + .16, meet + 1.25, 40)]
    p.flat(Mask().line(straight[0:5], 8).line(straight[9:14], 8).line(straight[18:23], 8).line(straight[27:32], 8), "c65a35")
    for (px, py), r, inks in ((polar(1, start), 40, ("6fb8b0", "1f5a60")), (polar(.723, meet), 38, ("fbe0a6", "c8702f")), (polar(two(end), end), 25, ("e9d3ae", "7a5a42"))):
        p.ink(Mask().circle(px, py, r), *inks, np.clip(math.hypot(px - x, py - y) / 1e9 + .5 + ((X - px) * (px - x) + (Y - py) * (py - y)) / (2 * r * math.hypot(px - x, py - y)), 0, 1))
    ex, ey = polar(1, start)
    vx, vy = polar(.723, meet)
    mx, my = polar(two(end), end)
    print(LANGUAGE, "Earth", round(ex), round(ey), "Venus", round(vx), round(vy), "Mercury", round(mx), round(my), "turn", round(math.degrees(meet - start)), round(math.degrees(end - meet)))
    mx2, my2 = path[42]
    mariner(p, mx2 - 92, my2 + 6, 13, -.5)
    label(p, "Earth", ex + 120, ey + 30, 48)
    label(p, "Venus", vx + 96, vy - 72, 48)
    label(p, "Mercury", mx - 118, my + 74, 48)
    p.save(os.path.join(OUT, "Mercury_Way.png"))


def height():
    """Below, Mercury and its first visitor are to scale: 2,440 km from the middle to the ground, and then 703 km up."""
    p = Print(71)
    sky = Mask().shape([(-20, -20), (1020, -20), (1020, 500), (-20, 500)])
    p.ink(None, *NIGHT, down(-100, 700))
    stars(p, 14, 60, lambda a, b: b < 150 and a > 470 and not (520 < a < 820 and b > 40))
    edge = curve([(-40, 368), (150, 362), (232, 344), (290, 372), (350, 432), (500, 452), (650, 432), (712, 372), (770, 344), (850, 362), (1040, 368)])
    land = Mask().shape(edge + [(1040, 560), (-40, 560)])
    p.ink(land.within(sky), *ROCK, down(340, 520))
    p.ink(Mask().shape(curve([(240, 350), (290, 378), (350, 436), (500, 456), (640, 434), (560, 400), (400, 366)], True)).within(land), "3a2a24", "1c1613", .5, cover=.8)
    mariner(p, 500, 235, 30)
    p.flat(Mask().arrow([(560, 330), (738, 330)], 10).arrow([(440, 330), (262, 330)], 10).line([(430, 330), (570, 330)], 10), YELLOW)
    p.ink(Mask().shape([(-20, 500), (1020, 500), (1020, 1020), (-20, 1020)]), "1b4347", "071a1c", down(460, 1000))
    r = 620
    up = r * 703 / 2440
    cx, cy = 500, 1020 + r - 200
    stars(p, 15, 130, lambda a, b: b > 520 and math.hypot(a - cx, b - cy) > r + 20 and not (a < 420 and b < 610) and not (430 < a < 960 and 540 < b < 830))
    globe = Mask().circle(cx, cy, r).within(Mask().shape([(-20, 500), (1020, 500), (1020, 1020), (-20, 1020)]))
    p.ink(globe, *ROCK, np.clip((Y - cy + r) / 260, 0, 1))
    random = np.random.default_rng(5)
    for k in range(13):
        a, d, size = math.radians(random.uniform(-52, 52)), r - random.uniform(38, 170), random.uniform(10, 32)
        px, py = cx + d * math.sin(a), cy - d * math.cos(a)
        p.ink(Mask().circle(px, py, size, size * .62).within(globe), "f2cf9d", "4a2c1e", np.clip(.5 - (X - px) / (2 * size), 0, 1))
    fly = [(cx + (r + up) * math.sin(math.radians(a)), cy - (r + up) * math.cos(math.radians(a))) for a in np.linspace(-38, 33, 50)]
    p.flat(Mask().arrow(fly, 9), "c65a35")
    p.flat(Mask().arrow([(cx, cy - r - up * .45), (cx, cy - r - 4)], 10).arrow([(cx, cy - r - up * .55), (cx, cy - r - up + 34)], 10), YELLOW)
    mariner(p, cx, cy - r - up, 11)
    p.flat(Mask().text(say("In our game"), 60, 66, 50), CREAM)
    p.flat(Mask().text(say("15 metres"), 500, 294 + 116, 48, "mm"), YELLOW)
    p.flat(Mask().text(say("In 1974"), 60, 566, 50), CREAM)
    p.flat(Mask().text(say("703 kilometres"), 556, 580, 50), YELLOW)
    p.flat(Mask().line([(0, 500), (1000, 500)], 14), "efdcb4")
    p.save(os.path.join(OUT, "Mercury_Height.png"))


def bowl():
    """A torch that shines from low, on a bowl that is cut open."""
    p = Print(73)
    p.ink(None, "1b4347", "071a1c", np.clip(.3 + Y / 1500, 0, 1))
    p.ink(Mask().shape([(-20, 800), (1020, 800), (1020, 1020), (-20, 1020)]), "9c5a34", "3a1c10", np.clip((Y - 790) / 240 + .1 * np.sin(Y / 9 + np.sin(X / 90) * 1.5) + X / 3000, 0, 1))
    lamp, rim, far = (262, 512), (452, 545), (912, 545)
    slope = (rim[1] - lamp[1] + 22) / (rim[0] - lamp[0])
    hit = (892, 545 + (892 - rim[0]) * slope * .62)
    # The light passes over the edge that is nearest, and lands high on the other side
    p.ink(Mask().shape([(262, 478), (1040, 330), (1040, 470), (912, 545), hit, rim, (262, 546)]), "ffe9b0", "f0a850", np.clip((X - 262) / 900, 0, 1), cover=np.clip(.95 - (X - 262) / 1100, 0, 1)[..., None] * .8)
    outside = curve([(440, 540), (452, 660), (520, 770), (610, 806), (754, 806), (844, 770), (912, 660), (924, 540)])
    inside = curve([(464, 545), (478, 650), (540, 742), (620, 768), (744, 768), (824, 742), (886, 650), (900, 545)])
    p.ink(Mask().circle(682, 822, 260, 26), "2c140c", "1c0a06", .6, cover=.6)
    p.ink(Mask().shape(inside), "14282a", "050f11", np.clip((Y - 540) / 180, 0, 1), cover=.9)
    p.ink(Mask().shape([rim, (900, 545), hit]).within(Mask().shape(inside)), "ffe9b0", "f0a850", np.clip((X - 440) / 600, 0, 1))
    p.ink(Mask().shape(outside + inside[::-1]), "d9573a", "7a2418", np.clip(.25 + (X - 440) / 700, 0, 1))
    lit = [q for q in inside if q[0] > 800 and q[1] < hit[1] + 4]
    p.flat(Mask().line(lit, 16), "fff3d2")
    # The torch, and the hand that holds it
    p.ink(Mask().shape([(40, 470), (190, 470), (190, 556), (40, 556)]), "8fa9a4", "2b4a4c", np.clip((Y - 465) / 95, 0, 1))
    p.ink(Mask().shape([(190, 470), (252, 440), (252, 586), (190, 556)]), "f6c679", "a8602c", np.clip((Y - 440) / 150, 0, 1))
    p.ink(Mask().circle(254, 513, 18, 72), "ffffff", "ffe9b0", .3)
    p.ink(Mask().shape(curve([(-40, 560), (30, 520), (90, 486), (160, 486), (176, 512), (170, 566), (120, 596), (40, 630), (-40, 680)], True)), "e6b48a", "9c6242", np.clip((Y - 480) / 170, 0, 1))
    fingers = Mask()
    for k in range(3):
        fingers.line([(96 + k * 27, 494), (92 + k * 27, 552)], 4)
    p.flat(fingers, "8a5236")
    p.flat(Mask().text("?", 682, 672, 110, "mm"), CREAM)
    p.save(os.path.join(OUT, "Mercury_Bowl.png"))


pictures = {"mariner": photo, "heat": heat, "day": day, "ice": ice, "way": way, "height": height, "bowl": bowl}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("mariner", "bowl")]:
        pictures[name]()
