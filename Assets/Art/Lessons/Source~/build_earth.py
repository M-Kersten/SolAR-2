"""Draws the pictures for the lesson about Earth. Run it from this folder:
   python3 build_earth.py [nl] [name of one picture]
It writes ../Earth/*.png, or with "nl" the ones with Dutch words in ../Earth/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, curve, down, font, shade

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Earth", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "Soft": "Zacht", "Harder": "Harder", "Never\nlands": "Landt\nnooit", "Sputnik": "Spoetnik", "Beep!": "Piep!", "Silence": "Stilte",
    "Fuel and oxygen": "Brandstof, zuurstof", "Rocket": "Raket", "Atmosphere": "Dampkring", "Burned up": "Verbrand",
    "7 metres": "7 meter", "In our game": "In ons spel", "Space station": "Ruimtestation", "A few\nminutes": "Een paar\nminuten"}}
INK, CREAM, RED, YELLOW = "14282a", "f8ecd0", "9c2418", "f6c679"


def say(words):
    return WORDS.get(LANGUAGE, {}).get(words, words)


def label(p, words, x, y, size=50):
    """A strip of paper, for words on a busy place. `x` and `y` are its middle."""
    wide = font(size).getlength(say(words)) / SCALE / 2 + 22
    high = size * .72
    p.ink(Mask().shape([(x - wide, y - high), (x + wide - 3, y - high + 3), (x + wide, y + high - 2), (x - wide + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(say(words), x, y - 1, size, "mm"), INK)


def around(x, y, r, angle):
    """A place around a planet. 0 degrees is above it, and it goes on clockwise."""
    a = math.radians(angle)
    return x + math.sin(a) * r, y - math.cos(a) * r


def space(p, seed, count=80):
    p.ink(None, "12454a", "0a2427", np.clip(.3 + np.hypot(X - 500, Y - 500) / 1300, 0, 1))
    random, stars = np.random.default_rng(seed), Mask()
    for _ in range(count):
        stars.circle(random.uniform(0, 1000), random.uniform(0, 1000), random.uniform(1.5, 3.6))
    p.flat(stars, "c9b98f")


def earth(p, x, y, r):
    """Europe and Africa, more or less."""
    p.ink(Mask().circle(x, y, r + 16), "bfe0d8", "5fa39d", .35, cover=.75)
    ball = Mask().circle(x, y, r)
    p.ink(ball, "5fa8a2", "1f5a60", shade(x, y, r))
    at = lambda points: curve([(x + a * r, y + b * r) for a, b in points], True)
    land = Mask()
    land.shape(at([(-.42, -.18), (-.2, -.27), (.05, -.2), (.3, -.2), (.42, .02), (.56, .1), (.42, .32), (.36, .6), (.2, .82), (.08, .6), (.02, .3), (-.22, .24), (-.48, .1)]))
    land.shape(at([(-.42, -.42), (-.2, -.5), (-.16, -.68), (.08, -.86), (.4, -.84), (.72, -.62), (.94, -.3), (.8, -.1), (.55, -.16), (.42, -.34), (.18, -.38), (0, -.32), (-.2, -.34)]))
    land.shape(at([(-.46, -.6), (-.34, -.74), (-.28, -.6), (-.36, -.5)]))
    land.shape(at([(-1.05, .1), (-.86, .12), (-.74, .3), (-.8, .6), (-.95, .8), (-1.1, .5)]))
    p.ink(land.within(ball), "f0c078", "b8652f", shade(x, y, r))
    ice = Mask().circle(x, y - r * 1.02, r * .3, r * .1).circle(x, y + r * 1.02, r * .42, r * .12)
    p.ink(ice.within(ball), "fff6e0", "e9d3ae", .2)


def sputnik(p, x, y, r, turn=0):
    """The ball with its four antennas. They point back, to the left when `turn` is 0."""
    a = math.radians(turn)
    at = lambda u, v: (x + (u * math.cos(a) - v * math.sin(a)) * r, y + (u * math.sin(a) + v * math.cos(a)) * r)
    rods = Mask()
    for up, far in ((-1, 4.4), (-.5, 3.7), (.5, 3.7), (1, 4.4)):
        rods.line([at(-.35, up * .85), at(-far, up * 2.5)], max(3.5, r * .13))
    p.flat(rods, "e9d3ae")
    ball = Mask().circle(x, y, r)
    p.ink(ball, "fff8e6", "6f8f8e", shade(x, y, r) ** 1.3)
    p.ink(Mask().circle(x - r * .35, y - r * .38, r * .24), "ffffff", "ffffff", 0)


def child(p, x, foot, tall, hand, inks=("d9573a", "8f3020"), far=(17, 40)):
    """Seen from the side of the back. `hand` is where one hand is, in hundredths of how tall it is; `far` is the other one."""
    u = tall / 100
    at = lambda points: [(x + a * u, foot - b * u) for a, b in points]
    legs = Mask()
    for s in (-1, 1):
        legs.line(at([(s * 5, 46), (s * 6, 4)]), 9 * u)
    p.ink(legs, "2b6a6e", "12454a", .55)
    for s in (-1, 1):
        p.ink(Mask().shape(curve(at([(s * 6 - 6, 0), (s * 6 - 5, 7), (s * 6 + 4, 7), (s * 6 + 8, 1), (s * 6 + 7, 0)]), True)), "f8ecd0", "c79a68", .4)
    shirt = Mask().shape(curve(at([(-11, 78), (-12, 60), (-11, 44), (0, 42), (11, 44), (12, 60), (11, 78), (0, 81)]), True))
    side = 1 if hand[0] > 0 else -1
    bow = ((side * 10 + hand[0]) / 2 + side * 2, (74 + hand[1]) / 2 - 4)
    shirt.line(at([(side * 9, 74), bow, (hand[0] - (hand[0] - bow[0]) * .2, hand[1] - (hand[1] - bow[1]) * .2)]), 7.5 * u)
    shirt.line(at([(-side * 9, 74), (-side * 16, 58), (-side * far[0], far[1] + 3)]), 7.5 * u)
    skin = Mask().circle(*at([hand])[0], 4.4 * u).circle(*at([(-side * far[0], far[1])])[0], 4.4 * u).line(at([(0, 78), (0, 86)]), 7 * u).circle(*at([(0, 91)])[0], 9 * u, 9.6 * u)
    p.ink(skin, "e0a070", "9a5a36", .4)
    p.ink(shirt, *inks, np.clip(.3 + (X - x) / (40 * u), 0, 1))
    p.ink(Mask().shape(curve(at([(-10, 91), (-9, 99), (0, 103), (9, 99), (10, 91), (7, 84), (0, 82), (-7, 84)]), True)), "5a3524", "2c1812", .5)


def first():
    """A picture from the game itself: Sputnik above the Earth, when the Sun comes up."""
    p = Print(22)
    p.photo(os.path.join(HERE, "Earth_Sputnik.jpg"))
    p.save(os.path.join(OUT, "Earth_Sputnik.png"))


def falling():
    """What Newton thought of. The ways of the balls are calculated, with the pull of the Earth as it really is."""
    p = Print(23)
    space(p, 5)
    x, y, r, top = 500, 565, 262, 385
    p.flat(Mask().dashes([around(x, y, top, a) for a in np.linspace(3, 357, 700)], 11, 52, 26), YELLOW)
    earth(p, x, y, r)
    hill = curve([around(x, y, r - 14, -21), around(x, y, r + 26, -13), around(x, y, r + 62, -8), around(x, y, top - 16, -2.6), around(x, y, top - 16, 2.6), around(x, y, r + 58, 8), around(x, y, r + 22, 14), around(x, y, r - 14, 21)])
    p.ink(Mask().shape(hill), "c65a35", "6c2217", np.clip(.4 + (X - x) / 120, 0, 1))
    p.ink(Mask().shape([around(x, y, top - 16, -2.8), around(x, y, top - 16, 2.8), around(x, y, top - 46, 5.2), around(x, y, top - 36, 2), around(x, y, top - 52, 0), around(x, y, top - 38, -2.4), around(x, y, top - 48, -5.4)]), "fff6e0", "e9d3ae", .2)
    ends = []
    for speed in (.5, .74):
        place, way, line = np.array([0., top]), np.array([speed * math.sqrt(1 / top), 0]), []
        while math.hypot(*place) > r:
            line.append((x + place[0], y - place[1]))
            for _ in range(20):
                way = way - place / math.hypot(*place) ** 3 * .5
                place = place + way * .5
        p.flat(Mask().arrow([*line[:-4], line[-2]], 10, 2.6), CREAM)
        ends.append(line[-1])
    p.ink(Mask().circle(*around(x, y, top, 38), 21), "f08a5c", "a13c22", shade(*around(x, y, top, 38), 21))
    p.flat(Mask().arrow([around(x, y, top, 57), around(x, y, top, 60)], 13, 2.6), YELLOW)
    for (ex, ey), words, dx, dy in zip(ends, ("Soft", "Harder"), (-58, -84), (74, 68)):
        label(p, words, ex + dx, ey + dy)
    p.flat(Mask().text(say("Never\nlands"), 62, 112, 58), YELLOW)
    p.save(os.path.join(OUT, "Earth_Falling.png"))


def radio():
    """Where you can hear it, and where the Earth is in between."""
    p = Print(25)
    space(p, 8)
    x, y, r, sx, sy = 500, 655, 300, 500, 165
    edge = math.degrees(math.acos(r / (y - sy)))
    left, right = around(x, y, r, -edge), around(x, y, r, edge)
    out = lambda q, far: (sx + (q[0] - sx) * far, sy + (q[1] - sy) * far)
    behind = Mask().shape([left, out(left, 4), (-300, 2200), (1300, 2200), out(right, 4), right])
    waves = Mask()
    for far in range(78, 900, 62):
        waves.line([around(sx, sy, far, a) for a in np.linspace(0, 360, 180)], 8)
    p.flat(waves.cut(behind), YELLOW)
    p.ink(behind, "0d3236", "071a1c", .6, cover=.75)
    earth(p, x, y, r)
    sputnik(p, sx, sy, 36, -8)
    for angle in (-9, 112):  # A radio with an antenna on its roof
        turn = lambda u, v, a=angle: around(*around(x, y, r - 4 + v, a), u, a + 90)
        p.flat(Mask().line([turn(22, 50), turn(22, 104)], 7).line([turn(4, 104), turn(40, 104)], 7), CREAM)
        p.ink(Mask().shape([turn(-44, 0), turn(-44, 58), turn(44, 58), turn(44, 0)]), "c65a35", "6c2217", .35)
        p.ink(Mask().shape([turn(-34, 12), turn(-34, 46), turn(4, 46), turn(4, 12)]), "f8ecd0", "d8b888", .3)
        p.ink(Mask().circle(*turn(24, 30), 10), "f6c679", "c8702f", .3)
    label(p, "Beep!", x - 60, y - r + 78, 60)
    label(p, "Silence", 632, 748, 54)
    p.save(os.path.join(OUT, "Earth_Radio.png"))


def rocket(p, x, top, bottom):
    """The rocket of Sputnik from the side. It was 29 metres tall, and 10 metres wide at its feet."""
    m = (bottom - top) / 29.2
    at = lambda points: [(x + a * m, bottom - b * m) for a, b in points]
    body = ("f4ead0", "8b9a86")
    light = np.clip(.38 + (X - x) / (6 * m), 0, 1)
    p.ink(Mask().shape(at([(-1.05, 0), (-1.05, 15), (-1.47, 19.4), (-1.47, 21), (-1.3, 26), (-.9, 27.6), (-.35, 28.8), (0, 29.2), (.35, 28.8), (.9, 27.6), (1.3, 26), (1.47, 21), (1.47, 19.4), (1.05, 15), (1.05, 0)])), *body, light)
    p.ink(Mask().shape(at([(-1.3, 26), (-.9, 27.6), (-.35, 28.8), (0, 29.2), (.35, 28.8), (.9, 27.6), (1.3, 26)])), "e9713f", "a13c22", light)
    for s in (-1, 1):
        p.ink(Mask().shape(at([(s * 1.25, 19.2), (s * 1.0, 17), (s * 1.15, 1), (s * 4.0, 1), (s * 3.3, 7)])), *body, np.clip(light + .08 * s, 0, 1))
        p.ink(Mask().shape(at([(s * 3.7, 3.4), (s * 5.1, .6), (s * 4.0, .6)])), "e9713f", "a13c22", .4)
        for k in (1.6, 2.4, 3.2):
            p.ink(Mask().shape(at([(s * k - .22, 1), (s * k - .42, -.1), (s * k + .42, -.1), (s * k + .22, 1)])), "4a5a52", "14282a", .5)
    p.ink(Mask().shape(at([(0, 19.2), (-.4, 17), (-1.3, 6), (-1.42, 1), (1.42, 1), (1.3, 6), (.4, 17)])), *body, np.clip(.25 + (X - x + 1.4 * m) / (3.6 * m), 0, 1))
    for k in (-.8, 0, .8):
        p.ink(Mask().shape(at([(k - .22, 1), (k - .42, -.1), (k + .42, -.1), (k + .22, 1)])), "4a5a52", "14282a", .5)
    p.flat(Mask().line(at([(0, 19.2), (-.4, 17), (-1.3, 6), (-1.42, 1)]), 4).line(at([(0, 19.2), (.4, 17), (1.3, 6), (1.42, 1)]), 4), "5a6a5e")
    p.flat(Mask().line(at([(-1.02, 17), (-1.25, 19.2), (-3.3, 7)]), 3).line(at([(1.02, 17), (1.25, 19.2), (3.3, 7)]), 3), "8b9a86")
    p.flat(Mask().line(at([(-1.4, 21), (1.4, 21)]), 4).line(at([(-1.36, 1), (1.36, 1)]), 4), "5a6a5e")


def fuel():
    """The whole rocket, 267 tonnes, as ten blocks. Fuel and oxygen are 246 tonnes, so a bit more than nine of them.
    Sputnik weighed 84 kilos, and is drawn at the same scale."""
    p, block, gap = Print(27), 168, 12
    p.ink(None, "f7dca4", "eeb568", np.clip(.1 + Y / 1300, 0, 1))
    p.ink(Mask().shape([(-20, 905), (1020, 905), (1020, 1020), (-20, 1020)]), "c98a4a", "8a4a2c", down(860, 1010))
    rocket(p, 205, 90, 905)
    spot = lambda column, row: (404 + column * (block + gap), 150 + row * (block + gap))
    square = lambda x, y, r=14: [(x + r, y), (x + block - r, y), (x + block, y + r), (x + block, y + block - r), (x + block - r, y + block), (x + r, y + block), (x, y + block - r), (x, y + r)]
    for n in range(10):
        x, y = spot(n % 3, n // 3)
        p.ink(Mask().shape(square(x, y)), *(("4b9390", "1f5a60") if n == 9 else ("ee8a50", "a13c22")), np.clip(.1 + (X - x + Y - y) / (2.6 * block), 0, 1))
        if n < 9:  # A drop
            cx, cy = x + block / 2, y + block / 2 + 12
            p.ink(Mask().shape(curve([(cx, cy - 58), (cx + 20, cy - 18), (cx + 34, cy + 12), (cx + 22, cy + 38), (cx, cy + 45), (cx - 22, cy + 38), (cx - 34, cy + 12), (cx - 20, cy - 18)], True)), "fbe0a6", "f0b060", .3)
    x, y = spot(0, 3)
    p.flat(Mask().text(say("Rocket"), x + block + 34, y + 44, 52), "1f5a60")
    dot = math.sqrt(84 / 26700 * block ** 2 / math.pi)
    x, y = spot(1, 3)[0] + 24, y + 126
    p.flat(Mask().circle(x, y, dot), RED)
    p.flat(Mask().arrow([(x + 84, y), (x + 34, y)], 8, 2.6), RED)
    p.flat(Mask().text(say("Sputnik"), x + 98, y, 52), INK)
    p.flat(Mask().text(say("Fuel and oxygen"), 404 + 264, 96, 52 if LANGUAGE == "en" else 48, "mm"), INK)
    p.save(os.path.join(OUT, "Earth_Fuel.png"))


def lower():
    """Lower and lower, and then into the thick air."""
    p = Print(29)
    space(p, 12)
    x, y, r = 500, 505, 200
    air = Mask().circle(x, y, 315)
    far = np.hypot(X - x, Y - y)
    p.ink(air, "9fd0c8", "2b6a6e", np.clip((far - 190) / 125, 0, 1), cover=np.clip(1 - (far - 200) / 115, 0, 1)[..., None] * .85)
    earth(p, x, y, r)
    start, turns, begin, end = -50, 3.24, 398, 278
    way = [around(x, y, begin + (end - begin) * t ** 1.25, start + 360 * turns * t) for t in np.linspace(.018, 1, 1600)]
    p.flat(Mask().dashes(way, 7, 40, 22), YELLOW)
    last = start + 360 * turns
    dive = [around(x, y, end + (214 - end) * (t ** 1.7), last + 40 * t) for t in np.linspace(0, 1, 60)]
    for k, (light, dark, wide) in enumerate((("f08a5c", "b8431f", 34), ("f6c679", "ec9a45", 22), ("fff6da", "fbe0a6", 10))):
        tail = Mask()
        for i, (a, b) in enumerate(zip(dive, dive[1:])):
            tail.line([a, b], max(2, wide * (i / 59) ** .8))
        p.ink(tail.circle(*dive[-1], wide * .62), light, dark, .35)
    sx, sy = around(x, y, begin, start)
    sputnik(p, sx, sy, 26, start + 4)
    p.flat(Mask().text(say("Sputnik"), 62, 92, 56), YELLOW)
    p.flat(Mask().text(say("Atmosphere"), 500, 944, 52, "mm"), CREAM)
    p.flat(Mask().line([(500, 902), (500, 778)], 6), CREAM)
    bx, by = dive[42]
    p.flat(Mask().text(say("Burned up"), 948, 92, 52, "rm"), "f6a878")
    p.flat(Mask().line([(858, 134), (bx + 26, by - 22)], 6), "f6a878")
    p.save(os.path.join(OUT, "Earth_Down.png"))


def antenna():
    """Everything at the same scale: 118 units are 1 metre."""
    p, m, floor = Print(31), 118, 850
    p.ink(None, "f9dca0", "e98f52", np.clip(1.02 - Y / 760, 0, 1))
    p.ink(Mask().shape(curve([(-40, 700), (140, 610), (300, 660), (470, 560), (640, 640), (800, 570), (1040, 690)]) + [(1040, 900), (-40, 900)]), "d9905c", "a8593a", down(540, 860))
    p.ink(Mask().shape(curve([(-40, 800), (250, 770), (520, 800), (800, 772), (1040, 805)]) + [(1040, 1040), (-40, 1040)]), "5f8a62", "24483c", down(760, 1010))
    middle, half, high = 500, 7.1 / 2 * m, floor - 4 * m
    for s in (-1, 1):
        q = middle + s * (half + 14)
        p.ink(Mask().line([(q, floor + 8), (q, high - 22)], 15), "a8693f", "5a2c1c", .5)
        p.flat(Mask().line([(q, high - 8), (q - s * 14, high)], 6).line([(q, high - 8), (q + s * 30, floor - 40)], 3), INK)
    p.flat(Mask().line([(middle - half, high), (middle - 9, high)], 9).line([(middle + 9, high), (middle + half, high)], 9), RED)
    p.flat(Mask().circle(middle, high, 13), CREAM)
    box = (705, floor - 6)
    p.flat(Mask().line(curve([(middle, high + 10), (middle + 24, high + 150), (middle + 130, floor - 130), (box[0] - 10, floor - 52)]), 6), INK)
    p.ink(Mask().shape([(box[0] - 42, box[1] - 48), (box[0] + 42, box[1] - 48), (box[0] + 42, box[1]), (box[0] - 42, box[1])]), "c65a35", "6c2217", .35)
    p.ink(Mask().shape([(box[0] - 32, box[1] - 39), (box[0] + 4, box[1] - 39), (box[0] + 4, box[1] - 9), (box[0] - 32, box[1] - 9)]), "f8ecd0", "d8b888", .3)
    p.ink(Mask().circle(box[0] + 23, box[1] - 24, 8), "f6c679", "c8702f", .3)
    tall, x, foot = 1.5 * m, 285, floor + 14
    child(p, x, foot, tall, (32, 86))
    hx, hy = x + .32 * tall, foot - .86 * tall
    a = math.radians(-42)
    along = lambda t, v=0: (hx + math.cos(a) * t - math.sin(a) * v, hy + math.sin(a) * t + math.cos(a) * v)
    held = Mask().line([along(-.06 * m), along(.42 * m)], 5)
    for t, wide in ((.052, .175), (.185, .155), (.33, .135), (.408, .12)):  # As in Docs/Planets/source/build_listen.py
        held.line([along(t * m, -wide * m), along(t * m, wide * m)], 4)
    p.flat(held, INK)
    p.flat(Mask().line([(middle - half, high - 62), (middle + half, high - 62)], 7).line([(middle - half, high - 84), (middle - half, high - 40)], 7).line([(middle + half, high - 84), (middle + half, high - 40)], 7), INK)
    p.flat(Mask().text(say("7 metres"), middle, high - 118, 64, "mm"), INK)
    p.flat(Mask().text(say("In our game"), x + 10, foot - tall - 74, 48, "mm"), INK)
    p.save(os.path.join(OUT, "Earth_Antenna.png"))


def station():
    """Just after sunset. The space station is a bright dot that flies over."""
    p = Print(33)
    p.ink(None, "2b6a6e", "0d3236", np.clip(1 - Y / 620, 0, 1))
    p.ink(Mask().shape([(-20, 380), (1020, 380), (1020, 800), (-20, 800)]), "f3a45c", "2b6a6e", np.clip(1.15 - (Y - 380) / 330, 0, 1), cover=np.clip((Y - 380) / 170, 0, 1)[..., None])
    random, stars = np.random.default_rng(4), Mask()
    for _ in range(34):
        sx, sy = random.uniform(0, 1000), random.uniform(0, 420)
        if not 80 < sy < 215:  # The words are there
            stars.circle(sx, sy, random.uniform(1.8, 3.8))
    p.flat(stars, "e9d8a8")
    p.ink(Mask().shape(curve([(-40, 720), (150, 660), (330, 700), (540, 650), (760, 700), (1040, 640)]) + [(1040, 900), (-40, 900)]), "3f6f66", "1c4a48", down(630, 860))
    p.ink(Mask().shape(curve([(-40, 850), (260, 815), (560, 845), (1040, 805)]) + [(1040, 1040), (-40, 1040)]), "24483c", "0d2622", down(800, 1010))
    # A house with light in it
    p.ink(Mask().shape([(690, 690), (930, 690), (930, 830), (690, 830)]), "7a4a38", "3a2019", .55)
    p.ink(Mask().shape([(664, 696), (735, 590), (885, 590), (956, 696)]), "a13c22", "5a1c12", .5)
    p.ink(Mask().shape([(845, 560), (875, 560), (875, 620), (845, 620)]), "7a4a38", "3a2019", .6)
    windows = Mask()
    for x in (722, 852):
        windows.shape([(x, 726), (x + 46, 726), (x + 46, 776), (x, 776)])
    p.ink(windows, "ffe9a8", "f6c679", .2)
    p.ink(Mask().shape([(790, 736), (832, 736), (832, 830), (790, 830)]), "4b9390", "1f5a60", .5)
    way = curve([(-40, 560), (120, 400), (330, 268), (560, 212), (790, 240), (1040, 350)])
    n = int(len(way) * .7)
    p.flat(Mask().dashes(way[:n - 3], 8, 34, 24), YELLOW)
    sx, sy = way[n]
    glow = np.clip(1 - np.hypot(X - sx, Y - sy) / 74, 0, 1)[..., None]
    p.ink(Mask().circle(sx, sy, 74), "f6c679", "f6c679", 0, cover=glow * .7)
    p.flat(Mask().circle(sx, sy, 19), "fffaf0")
    child(p, 300, 905, 330, (33, 100), far=(16, 47))
    bx, by = 300 - .19 * 330, 905 - .5 * 330
    p.ink(Mask().circle(bx - 12, by + 4, 34), "f6c679", "c8702f", shade(bx - 12, by + 4, 34))
    p.flat(Mask().line(curve([(bx - 44, by - 4), (bx - 12, by + 10), (bx + 20, by - 4)]), 5), RED)
    p.flat(Mask().text(say("Space station"), 940, 128, 56, "rm"), CREAM)
    p.flat(Mask().text(say("A few\nminutes"), 60, 118, 50), YELLOW)
    p.save(os.path.join(OUT, "Earth_Station.png"))


pictures = {"first": first, "falling": falling, "radio": radio, "fuel": fuel, "lower": lower, "antenna": antenna, "station": station}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # The first one has no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name != "first"]:
        pictures[name]()
