"""Draws the pictures for the lesson about Mars. Run it from this folder:
   python3 build_mars.py [nl] [name of one picture]
It writes ../Mars/*.png, or with "nl" the ones with Dutch words in ../Mars/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, X, Y, Mask, Print, cloud, curve, down, shade, stone

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Mars", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Just\nbroken off": "Net\nafgebroken", "After a\nshort trip": "Na een\nkorte reis", "After a\nlong trip": "Na een\nlange reis",
    "Hip": "Heup", "Ankle": "Enkel", "Edge of the crater": "Rand van de krater", "River": "Rivier", "Lake": "Meer",
    "Round\nstones": "Ronde\nstenen", "Layers of mud": "Laagjes modder", "Sun": "Zon", "Solar wind": "Zonnewind", "Air": "Lucht",
    "In our game": "In ons spel", "On Mars": "Op Mars", "The largest round stones": "De grootste ronde stenen",
    "Shake for 5 minutes": "Schud 5 minuten"}}
INK, CREAM, RED = "14282a", "f8ecd0", "9c2418"


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def round_stones():
    """Rounder and rounder: just broken off, after a short trip, after a long one."""
    p = Print(3)
    p.ink(None, "f7cf86", "ec9a45", np.clip(.62 - Y / 1500 + .1 * np.sin(X / 90), 0, 1))
    p.ink(Mask().shape([(0, 0), (470, 0), (430, 70), (360, 95), (330, 190), (215, 235), (190, 330), (90, 350), (60, 440), (0, 450)]), "a8492c", "6a2116", down(-60, 420))
    p.ink(Mask().shape([(0, 0), (250, 0), (235, 80), (150, 120), (130, 215), (0, 250)]), "c65a35", "8f3020", down(-60, 260))
    river = curve([(520, -40), (430, 90), (300, 190), (230, 330), (330, 470), (395, 610), (290, 750), (250, 880), (330, 1040)])
    p.ink(Mask().band(river, 215), "4b9390", "2b6a6e", .35 + .3 * np.sin(X / 40 + Y / 55))
    for k in (-62, 8, 66):
        p.ink(Mask().dashes([(x + k, y) for x, y in river], 7, 90, 110 + k), "cfe5d6", "8fc3ba", .2)
    for y, size, roundness, seed, words in ((205, 128, 0, 12, "Just\nbroken off"), (505, 122, .45, 12, "After a\nshort trip"), (805, 118, 1, 12, "After a\nlong trip")):
        x = {205: 330, 505: 350, 805: 285}[y]
        p.ink(Mask().circle(x + 16, y + size * .72, size * .86, 24), "1f5358", "12454a", .7, cover=.8)
        stone(p, x, y, size, roundness, seed, ("efbf86", "8f4a2b"))
        p.flat(Mask().text(say(words), 560, y - 28, 58), INK)
    p.flat(Mask().arrow([(925, 190), (925, 770)], 11), RED)
    p.save(os.path.join(OUT, "Mars_Round.png"))


def found():
    """A picture from the game itself: the stone with the pebbles, and Curiosity behind it."""
    p = Print(2)
    p.photo(os.path.join(HERE, "Mars_Pebbles.jpg"))
    p.save(os.path.join(OUT, "Mars_Found.png"))


def walker(p, x, foot, tall):
    """Somebody in a space suit, like the two on the poster of Mars. Seen from the front."""
    u = tall / 100
    at = lambda points: [(x + a * u, foot - b * u) for a, b in points]
    suit = Mask()
    for s in (-1, 1):
        suit.shape(at([(s * 1, 48), (s * 13.5, 50), (s * 12.5, 26), (s * 13, 7), (s * 16, 0), (s * 3, 0), (s * 3.2, 26)]))
        suit.line(at([(s * 13.5, 74), (s * 19.5, 58), (s * 18, 42)]), 9.5 * u)
    suit.shape(curve(at([(-15, 77), (-15.5, 60), (-14, 45), (0, 43), (14, 45), (15.5, 60), (15, 77), (0, 81)]), True))
    suit.circle(x, foot - 88 * u, 13.2 * u, 12.6 * u)
    p.ink(suit, "f7e9c6", "c79a68", np.clip(.42 + (X - x) / (34 * u) * .5, 0, 1))
    p.ink(Mask().circle(x, foot - 88 * u, 9.6 * u, 7.6 * u), "2b6a6e", "12454a", down(foot - 96 * u, foot - 80 * u))
    p.ink(Mask().line(at([(-9, 47), (9, 47)]), 2.6 * u), "e9713f", "a13c22", .3)
    p.ink(Mask().shape(at([(-6, 58), (6, 58), (6, 67), (-6, 67)])), "e9713f", "a13c22", .4)
    for s in (-1, 1):
        p.ink(Mask().shape(at([(s * 3, 0), (s * 16, 0), (s * 13, 7.5), (s * 3, 7.5)])), "a8492c", "6a2116", .5)


def deep():
    """The water came between the ankle and the hip."""
    p = Print(5)
    foot, tall = 800, 640
    hip, ankle, surface = foot - tall * .50, foot - tall * .065, foot - tall * .29
    p.ink(None, "f9dca0", "ec9a45", np.clip(1.05 - Y / 640, 0, 1))
    p.ink(Mask().shape(curve([(-20, 420), (150, 330), (290, 350), (420, 440), (640, 400), (800, 300), (1020, 360), (1020, 700), (-20, 700)])[:-14] + [(1020, 900), (-20, 900)]), "eebd80", "dd8f55", down(300, 560))
    wave = [(x, surface + 7 * math.sin(x / 38)) for x in range(-20, 1021, 10)]
    p.ink(Mask().shape(wave + [(1020, 900), (-20, 900)]), "4b9390", "1f5a60", down(surface - 60, 860))
    walker(p, 330, foot, tall)
    # What is under water is seen through the water
    p.ink(Mask().shape(wave + [(1020, 900), (-20, 900)]), "4b9390", "1f5a60", down(surface - 60, 860), cover=.42)
    p.ink(Mask().line(wave, 8), "e9f3e2", "b9dcd2", .2)
    p.ink(Mask().shape([(-20, foot - 6), (240, foot - 14), (520, foot - 4), (760, foot - 12), (1020, foot - 4), (1020, 1020), (-20, 1020)]), "8c4a2c", "4a1a11", down(780, 1000))
    random = np.random.default_rng(8)
    for i in range(46):
        x, size = random.uniform(-10, 1010), random.uniform(17, 40)
        stone(p, x, random.uniform(foot + 8, 990), size, 1, 50 + i, (("efc08c", "9a5a36"), ("c9b9a0", "6f5a4a"), ("dd8f55", "8c3d24"))[i % 3])
    for y, words in ((hip, "Hip"), (ankle, "Ankle")):
        p.flat(Mask().dashes([(x, y) for x in range(120, 700, 4)], 7), CREAM if y == ankle else INK)
        p.flat(Mask().text(say(words), 722, y, 56), CREAM if y == ankle else INK)
    p.flat(Mask().arrow([(560, 668), (850, 668)], 13), CREAM)
    p.save(os.path.join(OUT, "Mars_Deep.png"))


def lake():
    """Cut through the edge of the crater: a river, a fan of stones, and a lake with mud at the bottom."""
    p = Print(7)
    p.ink(None, "fbe0a6", "ec9a45", np.clip(1 - Y / 620, 0, 1))
    p.ink(Mask().shape([(380, 470), (520, 330), (640, 300), (700, 350), (860, 390), (1020, 470), (1020, 600), (380, 600)]), "eebd80", "dd8f55", down(300, 560))
    level = 585
    ground = curve([(-20, 150), (120, 160), (175, 250), (235, 400), (330, 500), (470, 580), (600, 660), (740, 720), (1030, 745)])
    p.ink(Mask().shape([(480, level), (1020, level), (1020, 800), (480, 800)]), "4b9390", "1f5a60", down(level - 40, 790))
    p.ink(Mask().shape(ground + [(1030, 1020), (-20, 1020)]), "c65a35", "6c2217", down(120, 1000))
    p.ink(Mask().shape([(-20, 150), (120, 160), (160, 222), (-20, 300)]), "e08a55", "a8452b", down(120, 330))
    bed = [(x, y) for x, y in ground if x > 505]
    for k, inks in enumerate((("b98a63", "8a5a3e"), ("8f6248", "633d2c"), ("b98a63", "8a5a3e"))):
        thick = lambda x: 26 * min(1, (x - 505) / 170)
        p.ink(Mask().shape([(x, y - 2 + k * thick(x)) for x, y in bed] + [(x, y + (k + 1) * thick(x)) for x, y in reversed(bed)]), *inks, .45)
    p.ink(Mask().line([(x, y - 9) for x, y in ground if 95 < x < 520], 19), "6fb0a8", "2b6a6e", .35)
    p.ink(Mask().line([(505, level), (1020, level)], 7), "e9f3e2", "b9dcd2", .2)
    random = np.random.default_rng(4)
    for i in range(30):  # The big ones stay behind first
        t = (i / 29) ** .8
        x = 262 + 250 * t + random.uniform(-10, 10)
        y = np.interp(x, [q[0] for q in ground], [q[1] for q in ground]) + random.uniform(8, 48 - 26 * t)
        stone(p, x, y, 25 - 15 * t, 1, 90 + i, (("efc08c", "9a5a36"), ("d8c6a8", "7a6350"))[i % 2])
    p.flat(Mask().text(say("Edge of the crater"), 150, 92, 50), INK)
    p.flat(Mask().text(say("River"), 330, 372, 54), INK)
    p.flat(Mask().text(say("Lake"), 765, 645, 58, "mm"), CREAM)
    p.flat(Mask().text(say("Round\nstones"), 205, 690, 54, "mm"), CREAM)
    p.flat(Mask().line([(262, 640), (325, 556)], 6), CREAM)
    p.flat(Mask().text(say("Layers of mud"), 730, 905, 54, "mm"), CREAM)
    p.flat(Mask().line([(735, 866), (760, 780)], 6), CREAM)
    p.save(os.path.join(OUT, "Mars_Lake.png"))


def air():
    """The solar wind takes the air along."""
    p = Print(9)
    x, y, size = 590, 520, 185
    p.ink(None, "12454a", "0a2427", np.clip(.25 + X / 1300, 0, 1))
    random = np.random.default_rng(2)
    stars = Mask()
    for _ in range(70):
        stars.circle(random.uniform(0, 1000), random.uniform(0, 1000), random.uniform(1.5, 3.6))
    p.flat(stars, "c9b98f")
    far = np.hypot(X + 60, Y - 520)
    p.ink(Mask().circle(-60, 520, 330), "f6c679", "c8702f", np.clip((far - 215) / 110, 0, 1), cover=.9)
    p.ink(Mask().circle(-60, 520, 245), "fff3d2", "f8c873", np.clip((far - 120) / 130, 0, 1))
    wind = Mask()
    for k in range(-4, 4):
        bend = 0 if k == 0 else math.copysign(1, k)
        if abs(k) <= 1:
            line = curve([(290 + abs(k) * 10, 520 + k * 92), (350, 520 + k * 96), (x - size - 46 + abs(k) * 30, 520 + k * 112)])
        else:
            line = curve([(270 - abs(k) * 12, 520 + k * 88), (450, 520 + k * 92 + bend * 14), (620, 520 + k * 90 + bend * 42), (960, 520 + k * 88 + bend * 30)])
        wind.dashes(line, 9, 44, 34)
    p.flat(wind, "f6c679")
    away = Mask()  # The air is blown off at the back
    for k, (start, end) in enumerate(((-150, -205), (-95, -120), (-30, -40), (40, 55), (105, 130), (160, 215))):
        away.line(curve([(x + 60, y + start * .9), (x + 190, y + start * 1.02), (x + 300, y + (start + end) / 2), (x + 385 + 12 * (k % 2), y + end)]), 34 - 3 * (k % 3))
    p.ink(away, "bfe0d8", "4b9390", np.clip((X - x - 40) / 330, 0, 1), cover=.9)
    p.ink(Mask().circle(x + 14, y, size + 34), "bfe0d8", "5fa39d", .35, cover=.8)
    ball = Mask().circle(x, y, size)
    p.ink(ball, "ee9a5e", "8f3020", np.clip(.1 + (X - x + size) / (2.1 * size), 0, 1))
    spots = Mask()
    for a, b, w, h in ((-70, -60, 70, 26), (30, 40, 90, 30), (-60, 95, 60, 20), (70, -95, 50, 20)):
        spots.shape(curve([(x + a - w, y + b), (x + a - w * .3, y + b - h), (x + a + w * .6, y + b - h * .7), (x + a + w, y + b + h * .3), (x + a, y + b + h)], True))
    p.ink(spots.within(ball), "a8492c", "6a2116", .4, cover=.55)
    p.ink(Mask().circle(x - 15, y - size + 14, 52, 17).within(ball), "fff6e0", "e9d3ae", .2)
    p.flat(Mask().text(say("Sun"), 62, 520, 58), RED)
    p.flat(Mask().text(say("Solar wind"), 60, 88, 56), "f6c679")
    p.flat(Mask().text(say("Air"), *((893, 520, 58) if LANGUAGE == "en" else (882, 520, 50)), "mm"), CREAM)
    p.flat(Mask().text(say("Mars"), x, 905, 58, "mm"), CREAM)
    p.save(os.path.join(OUT, "Mars_Air.png"))


def size():
    """Everything at the same scale: 44 units are 1 cm."""
    p, cm = Print(11), 44
    p.ink(None, "f7dca4", "eeb568", np.clip(Y / 1500, 0, 1))
    floor = 700
    p.ink(Mask().shape([(-20, floor), (1020, floor - 12), (1020, 1020), (-20, 1020)]), "c65a35", "7a2a1a", down(660, 1040))
    p.ink(Mask().circle(345, floor + 4, 285, 34), "5a1c12", "4a1610", .6, cover=.7)
    outline = curve([(345 + a * cm, floor - b * cm) for a, b in ((-7, 4.6), (-5.6, 8.2), (-1.5, 10.2), (3.2, 9.8), (6.4, 7.2), (7, 4), (4.6, .9), (0, -.1), (-4.8, 1))], True)
    p.ink(Mask().shape(outline), "efc08c", "7f3c24", shade(345, floor - 220, 270))
    p.ink(Mask().shape(curve([(200, 430), (290, 372), (400, 350), (470, 372), (380, 402), (280, 440)], True)), "fbe3b8", "efc08c", .3, cover=.6)
    p.ink(Mask().circle(812, floor + 8, 92, 14), "5a1c12", "4a1610", .6, cover=.7)
    pebble = curve([(812 + a * cm, floor - b * cm) for a, b in ((-2, 1.4), (-1.3, 2.7), (.3, 3.1), (1.7, 2.3), (2, 1.1), (.9, .1), (-1, .1))], True)
    p.ink(Mask().shape(pebble), "d8c6a8", "6f5a4a", shade(812, floor - 70, 80))
    p.flat(Mask().text(say("In our game"), 345, 118, 58, "mm"), INK)
    p.flat(Mask().text(say("On Mars"), 812, 318, 58, "mm"), INK)
    p.flat(Mask().text(say("4 cm"), 812, 390, 58, "mm"), RED)
    p.flat(Mask().text(say("14 cm"), 345, 190, 58, "mm"), RED)
    for x, wide in ((345, 7 * cm), (812, 2 * cm)):
        y = 800
        p.flat(Mask().line([(x - wide, y), (x + wide, y)], 9).line([(x - wide, y - 22), (x - wide, y + 22)], 9).line([(x + wide, y - 22), (x + wide, y + 22)], 9), CREAM)
    p.flat(Mask().text(say("The largest round stones"), 500, 900, 48, "mm"), CREAM)
    p.save(os.path.join(OUT, "Mars_Size.png"))


def jar():
    """Six cubes of sugar and a handful of gravel in a jar with a lid."""
    p = Print(13)
    p.ink(None, "f7dca4", "eeb568", np.clip(.15 + np.hypot(X - 500, Y - 480) / 900, 0, 1))
    p.ink(Mask().circle(500, 880, 330, 38), "c98a4a", "9c5a30", .5, cover=.8)
    glass = curve([(345, 262), (318, 318), (298, 372), (296, 520), (296, 700), (300, 838), (345, 872), (500, 878), (655, 872), (700, 838), (704, 700), (704, 520), (702, 372), (682, 318), (655, 262)])
    inside = Mask().shape(glass)
    p.ink(inside, "d5e8dc", "9cc7bf", np.clip((X - 300) / 520, 0, 1), cover=.85)
    random = np.random.default_rng(21)
    heap = sorted(((random.uniform(332, 668), random.uniform(745, 842), random.uniform(30, 48)) for _ in range(34)), key=lambda s: s[1])
    cubes = ((420, 655, 12), (560, 640, -14), (486, 560, 28), (612, 712, 8), (385, 745, -20), (520, 730, 4))
    for i, (x, y, r) in enumerate(heap[:20]):
        stone(p, x, y, r, (i % 3) / 3, 200 + i, (("b98a63", "6b3d28"), ("c9b9a0", "6f5a4a"), ("dd8f55", "8c3d24"))[i % 3])
    for x, y, turn in cubes:
        a, r = math.radians(turn), 47
        spin = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
        face = [spin(-r, -r * .55), spin(r * .45, -r * .55), spin(r * .45, r * .9), spin(-r, r * .9)]
        top = [spin(-r, -r * .55), spin(-r * .45, -r), spin(r, -r), spin(r * .45, -r * .55)]
        side = [spin(r * .45, -r * .55), spin(r, -r), spin(r, r * .45), spin(r * .45, r * .9)]
        p.ink(Mask().shape(face), "fffaf0", "e6d6b8", .3)
        p.ink(Mask().shape(top), "ffffff", "f4e8d0", .1)
        p.ink(Mask().shape(side), "d8c4a0", "b39a74", .4)
    for i, (x, y, r) in enumerate(heap[20:]):
        stone(p, x, y, r, (i % 3) / 3, 300 + i, (("b98a63", "6b3d28"), ("c9b9a0", "6f5a4a"), ("dd8f55", "8c3d24"))[i % 3])
    p.ink(Mask().line(glass, 11), "2b6a6e", "12454a", .5)
    p.ink(Mask().line(curve([(340, 400), (334, 520), (336, 660)]), 13), "ffffff", "e9f3e2", .1, cover=.8)
    p.ink(Mask().shape([(330, 178), (670, 178), (678, 196), (678, 252), (668, 268), (332, 268), (322, 252), (322, 196)]), "e9713f", "a13c22", np.clip((X - 320) / 420, 0, 1))
    for x in range(352, 660, 28):
        p.ink(Mask().line([(x, 200), (x, 250)], 6), "a13c22", "7a2a1a", .4, cover=.7)
    shake = Mask()
    for s in (-1, 1):
        for k, (reach, tall) in enumerate(((262, 150), (322, 105))):
            shake.line(curve([(500 + s * (reach - 12), 520 - tall), (500 + s * (reach + 22), 520), (500 + s * (reach - 12), 520 + tall)]), 14)
    p.flat(shake, RED)
    p.flat(Mask().text(say("Shake for 5 minutes"), 500, 102, 60, "mm"), INK)
    p.save(os.path.join(OUT, "Mars_Jar.png"))


pictures = {"found": found, "round": round_stones, "deep": deep, "lake": lake, "air": air, "size": size, "jar": jar}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # The first one has no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name != "found"]:
        pictures[name]()
