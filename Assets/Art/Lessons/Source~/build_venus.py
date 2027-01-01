"""Draws the pictures for the lesson about Venus. Run it from this folder:
   python3 build_venus.py [nl] [name of one picture]
It writes ../Venus/*.png, or with "nl" the ones with Dutch words in ../Venus/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth, stone

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Venus", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Sunlight": "Zonlicht", "Warmth": "Warmte", "Thick air": "Dikke lucht", "Deepest diver": "Diepste duiker", "Eiffel Tower": "Eiffeltoren",
    "Strong ball": "Sterke bal", "Insulation": "Isolatie", "February": "Februari", "October": "Oktober",
    "In our game": "In ons spel", "On Venus": "Op Venus", "24 metres": "24 meter", "950 kilometres": "950 kilometer"}}
INK, CREAM, RED, YELLOW = "14282a", "f8ecd0", "9c2418", "f6c679"


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def label(p, words, x, y, size=50):
    """A strip of paper, for words on a busy place. `x` and `y` are its middle."""
    wide, high = font(size).getlength(say(words)) / SCALE / 2 + 22, size * .72
    p.ink(Mask().shape([(x - wide, y - high), (x + wide - 3, y - high + 3), (x + wide, y + high - 2), (x - wide + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(say(words), x, y - 1, size, "mm"), INK)


def puffs(p, y, seed, inks, size=70, x=(-40, 1040), cover=1.):
    """A row of cloud with a flat bottom."""
    random, row, at = np.random.default_rng(seed), Mask(), x[0]
    while at < x[1]:
        r = random.uniform(.7, 1.2) * size
        row.circle(at, y, r, r * .62)
        at += r * .95
    p.ink(row, *inks, np.clip((Y - y + size * .6) / (size * 1.5), 0, 1), cover=cover)


def lander(p, x, foot, tall, asleep=False):
    """Venera 13: a ball on a ring, with a wide disc on its shoulders and a coil on top."""
    u = tall / 100
    at = lambda points: [(x + a * u, foot - b * u) for a, b in points]
    metal, dark = ("f4ead0", "8a7a66"), ("8a5a3e", "3a2019")
    light = np.clip(.3 + (X - x) / (70 * u) + .1, 0, 1)
    p.ink(Mask().circle(x, foot + 1 * u, 40 * u, 6 * u), "5a2c1c", "3a1610", .6, cover=.6)
    legs = Mask()
    for s in (-1, -.45, .45, 1):
        legs.line(at([(s * 26, 6), (s * 15, 24)]), 2.6 * u)
    p.ink(legs, *dark, .4)
    p.ink(Mask().shape(curve(at([(-33, 8), (-34, 4), (-30, 0), (0, -2.5), (30, 0), (34, 4), (33, 8), (0, 5.5)]), True)), *metal, np.clip(light + .15, 0, 1))
    p.ink(Mask().circle(x, foot - 34 * u, 20 * u), *metal, shade(x, foot - 34 * u, 20 * u))
    p.ink(Mask().circle(x - 7 * u, foot - 38 * u, 5 * u), *dark, .5)
    p.ink(Mask().circle(x - 7 * u, foot - 38 * u, 2.8 * u), "14282a", "071a1c", .5) if not asleep else None
    p.ink(Mask().shape(at([(-12, 52), (12, 52), (12, 74), (-12, 74)])), *metal, np.clip(light + .05, 0, 1))
    p.ink(Mask().shape(curve(at([(-37, 58), (-36, 55), (0, 52), (36, 55), (37, 58), (0, 61)]), True)), *metal, np.clip(light + .2, 0, 1))
    coil = Mask()
    for k in range(5):
        coil.line(at([(-6, 76 + k * 4.4), (6, 78 + k * 4.4)]), 2.2 * u)
    p.ink(coil.line(at([(0, 74), (0, 99)]), 1.8 * u), "d98a4a", "8f4020", .4)


def ground(p, y, seed, inks=("b8562e", "4a1a11"), count=26):
    """Flat plates of rock, as on the photos of Venera."""
    p.ink(Mask().shape(curve([(-40, y + 6), (220, y - 8), (520, y + 5), (800, y - 6), (1040, y + 4)]) + [(1040, 1040), (-40, 1040)]), *inks, down(y - 40, 1010))
    random = np.random.default_rng(seed)
    for i in range(count):
        t = (i + .5) / count
        x, py, wide = random.uniform(-20, 1020), y + 26 + (985 - y) * t, 34 + 62 * t
        plate = [(x + math.cos(a) * wide * random.uniform(.8, 1.15), py + math.sin(a) * wide * .26 * random.uniform(.8, 1.15)) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        p.ink(Mask().shape([(a, b + 8) for a, b in plate]), "4a1a11", "2c0f0a", .6, cover=.7)
        p.ink(Mask().shape(plate), "e08a52", "9c4526", np.clip((Y - py + 20) / 60, 0, 1))


def venera():
    """A picture from the game itself: Venera 13 at work."""
    p = Print(42)
    p.photo(os.path.join(HERE, "Venus_Venera.jpg"))
    p.save(os.path.join(OUT, "Venus_Venera.png"))


def blanket():
    """Sunlight gets in. The warmth of the ground hardly gets out."""
    p, top, floor = Print(43), 250, 800
    p.ink(None, "2b6a6e", "0f3338", down(0, 330))
    p.ink(Mask().circle(150, 40, 175), "f6c679", "ec9a45", .3, cover=.75)
    p.ink(Mask().circle(150, 40, 128), "fff3d2", "f8c873", .2)
    p.ink(Mask().shape([(-20, top), (1020, top), (1020, 900), (-20, 900)]), "f8cf7c", "d2602c", np.clip((Y - top) / 640 + .06 * np.sin(Y / 24), 0, 1))
    puffs(p, top + 8, 5, ("fff0cc", "eab66a"), 74)
    puffs(p, top + 62, 9, ("fbdc9c", "e59f52"), 62, cover=.85)
    ground(p, floor, 6, count=16)
    light = Mask()
    for x, y in ((120, 190), (205, 150), (285, 90)):
        light.arrow([(x, y), (x + (floor - 26 - y) * .32, floor - 26)], 15)
    p.flat(light, "fff6da")
    warm = Mask()
    for x, high, turn in ((570, 420, 40), (706, 372, 40), (842, 410, 40)):
        way = [(x + 15 * math.sin(t * 24) * min(1, t * 6), floor - 30 - (floor - 30 - high) * t) for t in np.linspace(0, 1, 70)]
        over = [(x + turn - turn * math.cos(a), high - turn * .75 * math.sin(a)) for a in np.linspace(.35, math.pi * .98, 24)]
        warm.arrow(way + over + [(x + 2 * turn + 2, high + k * 14) for k in range(1, 9)], 15)
    p.flat(warm, RED)
    label(p, "Sunlight", 190, 515, 52)
    label(p, "Warmth", 746, 650, 52)
    label(p, "Thick air", 746, 222, 50)
    p.save(os.path.join(OUT, "Venus_Blanket.png"))


def pressure():
    """The sea at one scale: .86 units are 1 metre. The deepest divers in the sea went to 534 metres."""
    p, top, m = Print(45), 118, .86
    at = lambda metres: top + metres * m
    p.ink(None, "f9dca0", "ec9a45", down(-60, 200))
    wave = [(x, top + 6 * math.sin(x / 34)) for x in range(-20, 1021, 10)]
    p.ink(Mask().shape(wave + [(1020, 1020), (-20, 1020)]), "6fb8b0", "0a2427", np.clip((Y - top) / 640, 0, 1) ** .8)
    p.ink(Mask().line(wave, 8), "f4fbe9", "b9dcd2", .2)
    p.ink(Mask().shape(curve([(-40, 902), (200, 888), (480, 896), (760, 888), (1040, 900)]) + [(1040, 1040), (-40, 1040)]), "8f7a58", "2c2a24", down(870, 1000))
    p.ink(Mask().shape([(600, top - 34), (800, top - 34), (770, top + 8), (632, top + 8)]), "c65a35", "7a2a1a", .4)  # A boat
    p.ink(Mask().shape([(660, top - 72), (735, top - 72), (735, top - 34), (660, top - 34)]), "f8ecd0", "d8b888", .3)
    # The tower: its middle narrows quickly, and it stands on the sea floor
    x, foot, tall = 330, at(900), 330 * m
    w = lambda t: tall * (.19 * (1 - t) ** 2.6 + .012)
    t = np.linspace(0, .93, 40)
    tower = Mask().shape([(x - w(k), foot - tall * k) for k in t] + [(x, foot - tall)] + [(x + w(k), foot - tall * k) for k in t[::-1]])
    tower.cut(Mask().shape(curve([(x - w(0) * .56, foot + 4), (x - w(0) * .42, foot - tall * .07), (x, foot - tall * .115), (x + w(0) * .42, foot - tall * .07), (x + w(0) * .56, foot + 4)])))
    tower.cut(Mask().shape([(x - w(.22) * .5, foot - tall * .19), (x + w(.22) * .5, foot - tall * .19), (x + w(.4) * .4, foot - tall * .33), (x - w(.4) * .4, foot - tall * .33)]))
    p.ink(tower, "e59a5c", "8f4a2b", np.clip(.3 + (X - x) / 90, 0, 1))
    for k in (.17, .36):
        p.ink(Mask().shape([(x - w(k) - 6, foot - tall * k - 5), (x + w(k) + 6, foot - tall * k - 5), (x + w(k) + 6, foot - tall * k + 5), (x - w(k) - 6, foot - tall * k + 5)]), "f0b87c", "a8603a", .3)
    lander(p, 735, at(900) + 6, 150)
    # A diver
    dx, dy = 700, at(534)
    p.ink(Mask().line([(dx + 4, top + 10), (dx + 4, dy - 30)], 3), "e9d3ae", "e9d3ae", 0)
    p.ink(Mask().line([(dx - 16, dy + 2), (dx - 28, dy + 34), (dx - 26, dy + 58)], 13).line([(dx + 12, dy + 2), (dx + 26, dy + 32), (dx + 36, dy + 54)], 13).line([(dx - 12, dy - 26), (dx - 36, dy - 8)], 11).line([(dx + 12, dy - 26), (dx + 36, dy - 12)], 11).shape(curve([(dx - 18, dy - 30), (dx, dy - 36), (dx + 18, dy - 30), (dx + 14, dy + 6), (dx - 14, dy + 6)], True)), "e9713f", "a13c22", .4)
    p.ink(Mask().circle(dx, dy - 50, 20), "f8ecd0", "c79a68", .3)
    p.ink(Mask().circle(dx, dy - 50, 12, 10), "2b6a6e", "12454a", .5)
    rule = Mask().line([(74, top), (74, at(900))], 7)
    for deep in (0, 300, 600, 900):
        rule.line([(60, at(deep)), (100, at(deep))], 7)
    p.flat(rule, CREAM)
    for deep in (300, 600):
        p.flat(Mask().text(f"{deep} m", 116, at(deep), 50), CREAM)
    p.flat(Mask().text("900 m", 40, 950, 54), YELLOW)
    p.flat(Mask().text(say("Deepest diver"), dx, dy - 116, 48, "mm"), CREAM)
    p.flat(Mask().text(say("Eiffel Tower"), 470, 950, 50, "mm"), CREAM)
    p.flat(Mask().text("Venera", 790, 950, 50, "mm"), CREAM)
    p.save(os.path.join(OUT, "Venus_Pressure.png"))


def ball():
    """A lander cut open. Ball and insulation have the sizes of Venera 9, of the same family: 80 cm wide, with 12 cm around it."""
    p = Print(47)
    x, y, m = 400, 560, 4.15  # 1 cm is 4.15 units
    p.ink(None, "f8cf7c", "d2602c", np.clip(.2 + np.hypot(X - x, Y - y) / 900, 0, 1))
    ground(p, 850, 8, count=9)
    metal = ("f4ead0", "8a7a66")
    light = np.clip(.42 + (X - x) / 520, 0, 1)
    p.ink(Mask().circle(x, 895, 320, 34), "4a1a11", "2c0f0a", .6, cover=.7)
    legs = Mask()
    for s in (-1, -.5, .5, 1):
        legs.line([(x + s * 225, 862), (x + s * 130, 735)], 20)
    p.ink(legs, "8a5a3e", "3a2019", .45)
    p.ink(Mask().shape(curve([(x - 285, 836), (x - 296, 866), (x - 262, 894), (x, 910), (x + 262, 894), (x + 296, 866), (x + 285, 836), (x, 850)], True)), *metal, light)
    p.ink(Mask().shape([(x - 105, 190), (x + 105, 190), (x + 105, 380), (x - 105, 380)]), *metal, light)
    p.ink(Mask().shape(curve([(x - 305, 292), (x - 300, 268), (x, 246), (x + 300, 268), (x + 305, 292), (x, 316)], True)), *metal, np.clip(light + .12, 0, 1))
    coil = Mask().line([(x, 190), (x, 60)], 12)
    for k in range(5):
        coil.line([(x - 42, 172 - k * 24), (x + 42, 160 - k * 24)], 13)
    p.ink(coil, "7a3a20", "3a1610", .5)
    outer, inner = 52 * m, 40 * m
    p.ink(Mask().circle(x, y, outer + 9), "8a7a66", "4a4034", .5)
    fluff = Mask().circle(x, y, outer)
    p.ink(fluff, "f6c679", "c8803a", np.clip(.35 + .25 * np.sin(np.hypot(X - x, Y - y) / 3.1) + (X - x) / 900, 0, 1))
    p.ink(Mask().circle(x, y, inner + 7), "f8ecd0", "7f8f8c", shade(x, y, inner))
    p.ink(Mask().circle(x, y, inner - 13), "9fd4cc", "1f5a60", np.clip(np.hypot(X - x + 30, Y - y + 40) / 215, 0, 1))
    for a, b, w, h in ((-100, 52, 82, 52), (-10, 52, 104, 52), (-68, 110, 122, 30)):
        p.ink(Mask().shape([(x + a, y + b), (x + a + w, y + b), (x + a + w, y + b + h), (x + a, y + b + h)]), "e9713f", "8f3020", np.clip((X - x - a) / w, 0, 1))
    p.flat(Mask().text("−10 °C", x, y - 40, 60, "mm"), INK)
    label(p, "464 °C", 850, 150, 56)
    hot = Mask()
    for angle in (108, 72, 252, 288):
        a = math.radians(angle)
        c, s = math.sin(a), -math.cos(a)
        hot.arrow([(x + c * 345, y + s * 345), (x + c * 258, y + s * 258)], 15)
    p.flat(hot, RED)
    for words, wy, r, angle in (("Insulation", 395, 46 * m, 46), ("Strong ball", 735, inner, 128)):
        a = math.radians(angle)
        half = font(48).getlength(say(words)) / SCALE / 2 + 22
        p.flat(Mask().line([(960 - half * 2 + 8, wy), (x + math.sin(a) * r, y - math.cos(a) * r)], 7).circle(x + math.sin(a) * r, y - math.cos(a) * r, 11), INK)
        label(p, words, 962 - half, wy, 48)
    p.save(os.path.join(OUT, "Venus_Ball.png"))


def volcano():
    """The opening on Maat Mons from above: 2.2 square km in February 1991, and 4 in October. 112 units are 1 km."""
    p, km = Print(49), 112
    p.ink(None, "d9743c", "7a2a1a", np.clip(.45 + (cloud(26, 7) - .5) * 1.1 + (X % 500 - 250) / 1500, 0, 1))
    for left, name, square, seed in ((0, "February", 2.2, 3), (500, "October", 4., 4)):
        x, y, r = left + 250, 545, math.sqrt(square / math.pi) * km
        half = Mask().shape([(left, 0), (left + 500, 0), (left + 500, 1000), (left, 1000)])
        random = np.random.default_rng(3)
        for i in range(11):  # Old streams of lava, the same ones in both pictures
            a = i / 11 * 2 * math.pi + random.uniform(-.2, .2)
            line, bend = [], random.uniform(-.5, .5)
            for t in np.linspace(0, 1, 12):
                line.append((x + math.cos(a + bend * t) * (70 + 420 * t), y + math.sin(a + bend * t) * (70 + 420 * t)))
            p.ink(Mask().line(curve(line), random.uniform(14, 34)).within(half), "b04a28", "5a1c12", .5, cover=.7)
        if left:  # Maybe a new stream
            p.ink(Mask().band(curve([(x + 30, y + 60), (x + 24, y + 170), (x - 50, y + 250), (x - 66, y + 330)]), 62).within(half), "f6a04c", "c8481f", np.clip((Y - y - 60) / 330, 0, 1))
            shape = [(math.cos(a) * (1.32 if math.cos(a - .5) > 0 else 1.05) * (1 - .3 * math.exp(-((a - 4.1) / .5) ** 2)), math.sin(a) * .92 * (1 - .3 * math.exp(-((a - 4.1) / .5) ** 2))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        else:
            shape = [(math.cos(a) * (1 + .04 * math.sin(3 * a)), math.sin(a) * (1 + .03 * math.sin(2 * a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1]))) / 2
        k = r * math.sqrt(math.pi / area)
        edge = lambda more: [(x + a * k * more, y + b * k * more) for a, b in shape]
        p.ink(Mask().shape(curve(edge(1.2), True)), "f0a868", "a8492c", shade(x, y, r * 1.3))
        p.ink(Mask().shape(curve(edge(1), True)), "5a1c12", "1c0806", np.clip(.55 - ((X - x) * .5 + (Y - y) * .8) / (2.4 * r), 0, 1))
        if left:
            p.ink(Mask().shape(curve(edge(.84), True)), "ffd98a", "e2591f", np.clip(np.hypot(X - x, Y - y) / (r * .8), 0, 1))
        label(p, name, x, 100, 58)
    p.flat(Mask().line([(500, 0), (500, 1000)], 14), "efdcb4")
    p.flat(Mask().line([(82, 912), (82 + km, 912)], 9).line([(82, 894), (82, 930)], 9).line([(82 + km, 894), (82 + km, 930)], 9), CREAM)
    p.flat(Mask().text("1 km", 82 + km + 24, 912, 52), CREAM)
    p.save(os.path.join(OUT, "Venus_Volcano.png"))


def twins():
    """Next to each other in the game, and far apart in reality."""
    p = Print(51)
    p.ink(None, "f8cf7c", "e08a45", np.clip(Y / 520, 0, 1))
    puffs(p, 40, 11, ("fff0cc", "eab66a"), 60, cover=.8)
    p.ink(Mask().shape(curve([(-40, 392), (260, 380), (560, 392), (1040, 380)]) + [(1040, 505), (-40, 505)]), "c65a35", "7a2a1a", down(370, 520))
    lander(p, 380, 440, 210)
    lander(p, 640, 440, 210, asleep=True)
    p.ink(Mask().shape([(-20, 500), (1020, 500), (1020, 1020), (-20, 1020)]), "2b6a6e", "0a2427", down(420, 900))
    r = 1100
    curveat = lambda x: 806 + r - math.sqrt(r * r - (x - 500) ** 2)
    p.ink(Mask().circle(500, 806 + r, r + 34), "f8cf7c", "e08a45", .4, cover=.75)
    p.ink(Mask().circle(500, 806 + r, r), "d2703c", "5a1c12", np.clip((Y - 806) / 210 + (cloud(20, 5) - .5) * .6, 0, 1))
    lander(p, 118, curveat(118) + 10, 128)
    lander(p, 882, curveat(882) + 10, 128, asleep=True)
    p.flat(Mask().arrow([(330, 758), (222, 772)], 11).arrow([(670, 758), (778, 772)], 11).line([(330, 758), (400, 752), (500, 750), (600, 752), (670, 758)], 11), YELLOW)
    p.flat(Mask().arrow([(494, 250), (470, 250)], 9).arrow([(526, 250), (550, 250)], 9).line([(480, 250), (540, 250)], 9), INK)
    p.flat(Mask().text(say("In our game"), 60, 96, 50), INK)
    p.flat(Mask().text(say("24 metres"), 510, 192, 46, "mm"), RED)
    p.flat(Mask().text(say("On Venus"), 60, 572, 50), CREAM)
    p.flat(Mask().text(say("950 kilometres"), 500, 690, 58, "mm"), YELLOW)
    p.flat(Mask().line([(0, 500), (1000, 500)], 14), "efdcb4")
    p.save(os.path.join(OUT, "Venus_Twins.png"))


def cube(p, x, foot, r, cover=1.):
    """An ice cube, seen a bit from above."""
    face = [(x - r, foot - r * 1.25), (x + r * .55, foot - r * 1.25), (x + r * .55, foot), (x - r, foot)]
    top = [(x - r, foot - r * 1.25), (x - r * .5, foot - r * 1.7), (x + r * 1.05, foot - r * 1.7), (x + r * .55, foot - r * 1.25)]
    side = [(x + r * .55, foot - r * 1.25), (x + r * 1.05, foot - r * 1.7), (x + r * 1.05, foot - r * .45), (x + r * .55, foot)]
    p.ink(Mask().shape(face), "e6f6ee", "8fc3ba", np.clip((X - x + r) / (2.2 * r), 0, 1), cover=cover)
    p.ink(Mask().shape(top), "ffffff", "d5ece2", .15, cover=cover)
    p.ink(Mask().shape(side), "8fc3ba", "4b9390", .45, cover=cover)
    p.flat(Mask().line([(x - r * .72, foot - r * .95), (x - r * .72, foot - r * .4)], r * .1).line([(x - r * .5, foot - r * .95), (x - r * .5, foot - r * .7)], r * .08), "ffffff")


def sock():
    """Two ice cubes, one in a sock. Behind the window is Venus in the evening."""
    p = Print(53)
    p.ink(None, "e9a660", "c9743c", np.clip(.1 + Y / 1500, 0, 1))
    window = [(235, 60), (765, 60), (765, 480), (235, 480)]
    p.ink(Mask().shape([(205, 30), (795, 30), (795, 510), (205, 510)]), "f8ecd0", "c79a68", .35)
    glass = Mask().shape(window)
    p.ink(glass, "f3a45c", "12454a", np.clip(1.05 - (Y - 60) / 400, 0, 1))
    p.ink(Mask().shape(curve([(200, 440), (340, 400), (480, 430), (640, 385), (800, 425)]) + [(800, 520), (200, 520)]).within(glass), "2b5a50", "0d2622", .6)
    vx, vy = 620, 215
    p.ink(Mask().circle(vx, vy, 60).within(glass), YELLOW, YELLOW, 0, cover=np.clip(1 - np.hypot(X - vx, Y - vy) / 60, 0, 1)[..., None] * .7)
    p.flat(Mask().circle(vx, vy, 13).line([(vx - 34, vy), (vx + 34, vy)], 4).line([(vx, vy - 34), (vx, vy + 34)], 4), "fffaf0")
    p.ink(Mask().line([(500, 60), (500, 480)], 14).line([(235, 290), (765, 290)], 14), "f8ecd0", "c79a68", .35)
    p.ink(Mask().shape([(-20, 640), (1020, 640), (1020, 1020), (-20, 1020)]), "9c5a34", "4a2416", down(600, 1000) + .1 * np.sin(Y / 9 + np.sin(X / 90) * 1.5))
    p.ink(Mask().circle(275, 838, 235, 74), "4a2416", "2c140c", .6, cover=.6)
    p.ink(Mask().circle(275, 815, 230, 74), "fbf3e0", "c9b48e", np.clip(.2 + (X - 60) / 700, 0, 1))
    p.ink(Mask().circle(275, 812, 165, 48), "efe2c4", "c9b48e", .4)
    p.ink(Mask().shape(curve([(150, 820), (200, 792), (330, 796), (410, 816), (370, 846), (240, 850)], True)), "bfe6e0", "6fb0a8", .35, cover=.85)
    cube(p, 270, 832, 78)
    # The sock lies on its side, with a cube in its open end
    p.ink(Mask().circle(740, 880, 240, 40), "2c140c", "2c140c", .6, cover=.5)
    body = Mask().shape(curve([(560, 716), (700, 700), (800, 706), (868, 660), (920, 640), (968, 672), (972, 760), (930, 850), (850, 888), (700, 884), (560, 872)]) + [(560, 872)])
    p.ink(body, "d9573a", "7a2418", np.clip((Y - 660) / 260 + .13 * np.sin(X / 5.5), 0, 1))
    for a, b in ((628, 662), (690, 724)):
        p.ink(Mask().shape([(a, 600), (b, 600), (b, 900), (a, 900)]).within(body), "fbe0a6", "d8a860", .4)
    p.ink(Mask().circle(958, 670, 60).within(body), "f6c679", "c8702f", .4)
    p.ink(Mask().circle(560, 794, 34, 86), "4a1610", "2c0f0a", .6)
    cube(p, 534, 852, 64)
    p.ink(Mask().shape(curve([(560, 706), (600, 702), (612, 794), (600, 884), (560, 880), (588, 794)], True)), "f0835c", "a13c22", .5 + .4 * np.sin(Y / 5))
    p.save(os.path.join(OUT, "Venus_Sock.png"))


pictures = {"venera": venera, "blanket": blanket, "pressure": pressure, "ball": ball, "volcano": volcano, "twins": twins, "sock": sock}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("venera", "sock")]:
        pictures[name]()
