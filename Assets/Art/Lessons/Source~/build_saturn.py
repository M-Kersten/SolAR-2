"""Draws the pictures for the lesson about Saturn. Run it from this folder:
   python3 build_saturn.py [nl] [name of one picture]
It writes ../Saturn/*.png, or with "nl" the ones with Dutch words in ../Saturn/Dutch. Those have the same names, and are listed in
Assets/Resources/Languages/Dutch.asset, because the game finds them by name. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys

import numpy as np

from ink_kit import HERE, SCALE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth

LANGUAGE = "nl" if "nl" in sys.argv else "en"
OUT = os.path.join(HERE, "..", "Saturn", *(["Dutch"] if LANGUAGE == "nl" else []))
WORDS = {"nl": {
    "10 metres": "10 meter", "Ice: 2 rounds": "IJs: 2 rondjes", "Mimas: 1 round": "Mimas: 1 rondje", "Ice": "IJs", "Salty sea": "Zoute zee", "Rock": "Steen",
    "Methane": "Methaan", "−179 °C": "−179 °C", "In our game": "In ons spel", "In real life": "In het echt", "10 seconds": "10 seconden", "2.5 minutes": "2,5 minuut"}}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("1b4347", "071a1c")
SNOW, GOLD, STEEL = ("fbf8ec", "8fb0b0"), ("f6c679", "8a5a2c"), ("f4ead0", "8a7a66")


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


# Of the rings: from and to in radii of the planet, the inks, how dark, and how much of them there is
RINGS = ((1.24, 1.52, "a8946c", "4a3a28", .62, .62), (1.53, 1.95, "fff0cc", "a87c46", .30, 1), (2.03, 2.21, "ecd4a4", "86623a", .42, .96), (2.225, 2.27, "ecd4a4", "86623a", .42, .96))


def saturn(p, x, y, r, opening=.34, tilt=-.36, sun=(.72, -.69), inside=None):
    """The planet with its rings. `opening` says how far we look down on them: 0 is from the side, 1 is from above. `sun` is where the shadow goes, in the plane of the rings"""
    c, s = math.cos(tilt), math.sin(tilt)
    u, v = ((X - x) * c + (Y - y) * s) / r, (-(X - x) * s + (Y - y) * c) / r
    far, soft = np.hypot(u, v / opening), 1.6 / r
    behind = u * sun[0] + v / opening * sun[1]
    shadow = smooth(behind, 0, .2) * (1 - smooth(np.abs(u * -sun[1] + v / opening * sun[0]), .93, .99))
    place = inside.pixels() if inside else 1.

    def rings(front):
        half = smooth(v if front else -v, -soft / 2, soft / 2)
        for inner, outer, light, dark, amount, cover in RINGS:
            band = smooth(far, inner - soft, inner + soft) * (1 - smooth(far, outer - soft, outer + soft)) * half * cover * place
            lines = .16 * np.sin(far * 71) * np.sin(far * 23 + 1) + .10 * np.sin(far * 143)
            p.ink(None, light, dark, np.clip(amount + lines, 0, 1), cover=band[..., None])
            if not front:
                p.ink(None, "0c2022", "081416", .5, cover=(band * shadow)[..., None])

    rings(False)
    turns = np.linspace(0, 2 * math.pi, 120, endpoint=False)
    globe = Mask().shape([(x + (math.cos(a) * c - math.sin(a) * .91 * s) * r, y + (math.cos(a) * s + math.sin(a) * .91 * c) * r) for a in turns])
    if inside:
        globe.within(inside)
    bend = np.sqrt(np.clip(1 - u ** 2, .02, 1))
    high = v + opening * .8 * (1 - bend) + .010 * np.sin(u * 13)
    dark = np.clip(.40 + ((X - x) * .66 + (Y - y) * .42) / (2.1 * r), 0, 1)
    p.ink(globe, "fdf0c8", "b8803c", dark)
    for middle, wide, inks, cover in ((-.70, .13, ("d8b070", "8a5a28"), .55), (-.34, .10, ("e6b468", "96602a"), .60), (-.04, .07, ("fff4d4", "d2a05c"), .7), (.30, .12, ("dca45c", "86501f"), .6), (.66, .12, ("cf9a58", "7a4a20"), .6)):
        p.ink(globe, *inks, dark, cover=(cover * smooth(wide - np.abs(high - middle), 0, .05))[..., None])
    # The rings throw a thin shadow on it
    line = smooth(.055 - np.abs(np.hypot(u, (v + .10) / opening) - 1.02) * opening, 0, .03) * smooth(v + .02, 0, .06)
    p.ink(globe, "7a4a20", "3a2010", .6, cover=(line * .75)[..., None])
    rings(True)
    return globe


def cassini(p, x, y, u, turn=0.):
    """A white dish, a golden body and a long pole. `u` is half a metre."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda points: [(x + (a * c - b * s) * u, y + (a * s + b * c) * u) for a, b in points]
    light = lambda size: np.clip(.4 + ((X - x) * .8 + (Y - y) * .5) / (size * u), 0, 1)
    p.ink(Mask().line(at([(1, 1), (17, 5.4)]), .36 * u), *STEEL, .3)
    p.ink(Mask().line(at([(-1, 3), (-8, 7.4)]), .28 * u).line(at([(-1, 3.4), (-7, -1.6)]), .28 * u), *STEEL, .35)
    p.ink(Mask().shape(at([(-2.2, -1.2), (2.2, -1.2), (1.9, 5.6), (1.2, 8.6), (-1.2, 8.6), (-1.9, 5.6)])), "ffd88a", "8a5420", light(9))
    folds = Mask()
    for b in (.6, 2.4, 4.2, 6.2):
        folds.line(at([(-1.9, b), (-.5, b + .5), (.8, b - .1), (1.9, b + .4)]), .16 * u)
    p.flat(folds, "7a4a1c")
    p.ink(Mask().shape(at([(1.9, 1.8), (3.9, 2.2), (4.2, 4.6), (2.0, 5.2)])), "f0ddb0", "8a6a3c", light(9))  # Huygens
    p.ink(Mask().shape(at([(-.9, 8.6), (.9, 8.6), (1.4, 10.2), (-1.4, 10.2)])), "c8bca0", "4a4236", light(8))
    dish = [(4.0 * math.cos(a), -2.2 + 1.35 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    p.ink(Mask().shape(at([(-4, -2.2), (4, -2.2), (2.2, -.7), (-2.2, -.7)])), "e8e0c8", "9a9080", light(10))
    p.ink(Mask().shape(at(dish)), "fffdf2", "c0b89e", light(12))
    p.ink(Mask().line(at([(0, -2), (0, -5)]), .34 * u), *STEEL, .4)
    p.ink(Mask().circle(*at([(0, -5)])[0], .8 * u, .5 * u), *STEEL, .35)


def lumps(p, places, first=40):
    """Pieces of ice with flat sides. They don't overlap, so all sides that are equally dark go in one print."""
    tones = [Mask() for _ in range(7)]
    for seed, (x, y, size) in enumerate(places, first):
        random = np.random.default_rng(seed)
        count = 9 if size > 13 else 6
        angles = (np.arange(count) + random.uniform(-.3, .3, count)) * 2 * math.pi / count
        points = [(x + math.cos(a) * r * size, y + math.sin(a) * r * size) for a, r in zip(angles, random.uniform(.82, 1.12, count))]
        if size <= 9:
            tones[int(random.integers(1, 5))].shape(points)
            continue
        top = (x - size * .18, y - size * .22)
        for a, b in zip(points, points[1:] + points[:1]):
            way = math.atan2((a[1] + b[1]) / 2 - y, (a[0] + b[0]) / 2 - x)
            tones[round(6 * (.5 + .5 * math.cos(way - .78)))].shape([a, b, top])
    for k, mask in enumerate(tones):
        p.ink(mask, "ffffff", "3f727c", .06 + .84 * k / 6)


def photo():
    """A picture from the game itself: Cassini in front of the rings."""
    p = Print(121)
    p.photo(os.path.join(HERE, "Saturn_Cassini.jpg"))
    p.save(os.path.join(OUT, "Saturn_Cassini.png"))


def thin():
    """The ring from the side, with a house of three floors in it. That is as high as the ring is thick, so everything here has the same scale."""
    p = Print(123)
    p.ink(None, *NIGHT, np.clip(.25 + Y / 1300, 0, 1))
    top, bottom, home = 520, 850, 330
    stars(p, 21, 90, lambda a, b: b < top - 40 and math.hypot(a - 380, (b - 210) * 1.5) > 300 or b > bottom + 40)
    saturn(p, 380, 214, 118, .26, -.20)
    # From one small spot of the ring to the large picture
    spot = (133, 268)
    p.flat(Mask().dashes([(spot[0] - 6 + (28 - spot[0] + 6) * t, spot[1] + (top - 26 - spot[1]) * t) for t in np.linspace(0, 1, 160)], 5, 20, 15)
           .dashes([(spot[0] + 8 + (972 - spot[0] - 8) * t, spot[1] + (top - 26 - spot[1]) * t) for t in np.linspace(0, 1, 300)], 5, 20, 15), YELLOW)
    ring = Mask()
    turn = np.linspace(0, 2 * math.pi, 40)
    p.flat(ring.line([(spot[0] + 17 * math.cos(a), spot[1] + 17 * math.sin(a)) for a in turn], 5), YELLOW)
    # Lumps of ice, the small ones first
    random, ice = np.random.default_rng(8), []
    house = (home - 128, home + 128)
    for size, count in ((96, 1), (66, 3), (44, 7), (29, 16), (18, 36), (11, 90), (6, 190)):
        for _ in range(count):
            for _ in range(400):
                x, y, r = random.uniform(-10, 1010), random.uniform(top + size * .9, bottom - size * .9), size * random.uniform(.8, 1.15)
                if size > 90:
                    x, y = 742, 668
                near = house[0] - r - 6 < x < house[1] + r + 6
                if not near and not (850 < x < 1010 and size > 20) and all(math.hypot(x - a, y - b) > (r + c) * (1.02 if min(r, c) > 12 else .8) for a, b, c in ice):
                    ice.append((x, y, r))
                    break
    lumps(p, ice)
    # The house
    left, right, wall = home - 104, home + 104, top + 92
    light = np.clip(.25 + (X - left) / 420, 0, 1)
    p.ink(Mask().shape([(right - 64, top + 18), (right - 34, top + 18), (right - 34, wall), (right - 64, wall)]), "c8683c", "6a2410", light)
    p.ink(Mask().shape([(left, wall - 4), (right, wall - 4), (right, bottom), (left, bottom)]), "f0b070", "a8552a", light)
    p.ink(Mask().shape([(left - 24, wall), (home - 58, top), (home + 58, top), (right + 24, wall)]), "a83a20", "4a140a", light)
    glass, frames = Mask(), Mask()
    for floor in (wall + 26, wall + 104, wall + 178):
        for k in (-62, 0, 62):
            if floor > wall + 150 and k == 0:
                continue
            frames.shape([(home + k - 24, floor - 5), (home + k + 24, floor - 5), (home + k + 24, floor + 49), (home + k - 24, floor + 49)])
            glass.shape([(home + k - 18, floor), (home + k + 18, floor), (home + k + 18, floor + 44), (home + k - 18, floor + 44)])
    p.flat(frames, CREAM)
    p.ink(glass, "ffe9a0", "f2a640", np.clip((Y - top) % 78 / 90, 0, 1))
    bars = Mask()
    for floor in (wall + 26, wall + 104, wall + 178):
        for k in (-62, 0, 62):
            if not (floor > wall + 150 and k == 0):
                bars.line([(home + k, floor), (home + k, floor + 44)], 4).line([(home + k - 18, floor + 20), (home + k + 18, floor + 20)], 4)
    p.flat(bars, CREAM)
    p.ink(Mask().shape([(home - 23, bottom), (home - 23, bottom - 62), (home + 23, bottom - 62), (home + 23, bottom)]), "2f6a6e", "123a3e", light)
    p.flat(Mask().circle(home + 13, bottom - 30, 4), YELLOW)
    p.flat(Mask().arrow([(908, 680), (908, top + 14)], 11).arrow([(908, 690), (908, bottom - 14)], 11), YELLOW)
    p.flat(Mask().dashes([(x, top - 6) for x in range(20, 984, 3)], 4, 18, 16).dashes([(x, bottom + 6) for x in range(20, 984, 3)], 4, 18, 16), YELLOW)
    label(p, "10 metres", 800, 926, 56)
    p.save(os.path.join(OUT, "Saturn_Thin.png"))


def rounds():
    """From above, to scale. Ice at the edge of the dark ring goes around twice while Mimas goes around once. So they always meet at the same side."""
    p, x, y, r = Print(125), 436, 520, 126
    p.ink(None, *NIGHT, np.clip(.2 + np.hypot(X - x, Y - y) / 900, 0, 1))
    stars(p, 25, 120, lambda a, b: math.hypot(a - x, b - y) > 2.45 * r and abs(math.hypot(a - x, b - y) - 3.08 * r) > 30)
    far = np.hypot(X - x, Y - y) / r
    for inner, outer, light, dark, amount, cover in RINGS:
        band = smooth(far, inner - .01, inner + .01) * (1 - smooth(far, outer - .01, outer + .01)) * cover
        lines = .16 * np.sin(far * 71) * np.sin(far * 23 + 1) + .10 * np.sin(far * 143)
        p.ink(None, light, dark, np.clip(amount + lines, 0, 1), cover=band[..., None])
    side = (X - x) * -.80 + (Y - y) * .60, (X - x) * .60 + (Y - y) * .80
    p.ink(None, "0c2022", "081416", .5, cover=(smooth(side[0] / r, .2, .5) * (1 - smooth(np.abs(side[1]) / r, .92, 1)) * smooth(far, 1.2, 1.26) * (1 - smooth(far, 2.26, 2.29)) * .92)[..., None])
    # The planet, with the six-sided storm at its pole
    globe = Mask().circle(x, y, r)
    dark = np.clip(.42 + ((X - x) * -.66 + (Y - y) * .5) / (2.2 * r), 0, 1)
    p.ink(globe, "fdf0c8", "a8702f", dark)
    for a, b, inks in ((.80, .92, ("d8a860", "8a5a28")), (.52, .66, ("e6b468", "96602a"))):
        p.ink(globe, *inks, dark, cover=(.6 * smooth(far, a - .02, a + .02) * (1 - smooth(far, b - .02, b + .02)))[..., None])
    six = lambda size: Mask().shape([(x + size * r * math.cos(math.radians(60 * k + 14)), y + size * r * math.sin(math.radians(60 * k + 14))) for k in range(6)])
    p.ink(six(.37), "d29a50", "7a4a20", dark)
    p.ink(six(.29), "f2cf8c", "a87436", dark)
    p.ink(Mask().circle(x, y, 9), "8a5426", "5a3014", .5)
    # Two rounds for the ice, one round for the moon. The first ends a bit outside where it began, so that both are to be seen
    ice, moon = 1.99 * r, 3.08 * r
    path = lambda far_, a, b, more=0., steps=220: [(x + (far_ + more * t) * math.cos(math.radians(a + (b - a) * t)), y + (far_ + more * t) * math.sin(math.radians(a + (b - a) * t))) for t in np.linspace(0, 1, steps)]
    p.flat(Mask().arrow(path(moon, -7, -346), 11), "f0835c")
    two = path(1.56 * r, -9, -9 - 694, .37 * r, 500)
    p.flat(Mask().line(two, 17), "123a3e")
    p.flat(Mask().arrow(two, 9), "bfeef0")
    mx, my = x + moon, y
    p.ink(Mask().circle(mx, my, 50), "f6efdc", "7a705e", shade(mx, my, 50))
    p.ink(Mask().circle(mx - 14, my - 10, 19), "8a7f6a", "c8bda4", shade(mx - 14, my - 10, 19))
    p.ink(Mask().circle(mx - 14, my - 10, 6), "f6efdc", "9a8f7a", .4)
    p.flat(Mask().circle(mx + 20, my + 18, 7).circle(mx + 14, my - 30, 5).circle(mx - 22, my + 26, 6), "8a7f6a")
    p.flat(Mask().circle(x + ice + 4, y, 34), "123a3e")
    lumps(p, [(x + ice + 4, y, 29)], 5)
    p.flat(Mask().arrow([(x + ice + 42, y), (x + ice + 64, y)], 12), YELLOW)
    label(p, "Mimas: 1 round", 700, 936, 50, "a83a1c")
    label(p, "Ice: 2 rounds", 250, 66, 50, "17687a")
    p.save(os.path.join(OUT, "Saturn_Rounds.png"))


def snow():
    """Below the south pole of Enceladus, cut open. Not to scale: the ice is thin here compared with the sea, and Cassini is very much too large."""
    p = Print(127)
    p.ink(None, *NIGHT, np.clip(.3 + (500 - Y) / 900, 0, 1))
    ground = curve([(-30, 470), (90, 452), (190, 470), (262, 446), (300, 478), (340, 448), (470, 462), (570, 444), (618, 480), (664, 446), (780, 462), (900, 440), (1030, 460)])
    under = curve([(-30, 640), (120, 654), (260, 632), (420, 650), (600, 630), (760, 652), (900, 634), (1030, 648)])
    floor = curve([(-30, 880), (90, 862), (200, 890), (310, 850), (420, 884), (560, 870), (680, 846), (800, 886), (920, 860), (1030, 880)])
    stars(p, 27, 90, lambda a, b: b < 420)
    # Fountains: they start narrow and fast
    for x, high, seed, lean in ((300, 420, 1, -.10), (618, 470, 2, .06)):
        t = np.clip((478 - Y) / high, 0, 1.3)
        side = np.abs(X - x - lean * (478 - Y)) / (10 + 112 * t ** .8)
        fog = np.clip(1.25 - t, 0, 1) * np.clip(1 - side, 0, 1) ** 1.1 * (Y < 482)
        p.ink(None, "f4fbf8", "7fb0b4", np.clip(.12 + side * .7 + .5 * (cloud(20, seed) - .5), 0, 1), cover=np.clip(fog * 1.5, 0, .96)[..., None])
        random, drops = np.random.default_rng(seed), Mask()
        for _ in range(110):
            k, w = random.uniform(.05, 1.05), random.uniform(-1, 1)
            drops.circle(x + lean * high * k + w * (16 + 150 * k ** .8), 478 - high * k, random.uniform(2, 5))
        p.flat(drops, "ffffff")
    falling, random = Mask(), np.random.default_rng(3)
    for _ in range(150):
        falling.circle(random.uniform(0, 1000), random.uniform(150, 440), random.uniform(1.6, 3.6))
    p.flat(falling, "dff0ee")
    # The sea, with warm water that comes out of the rock
    p.ink(Mask().shape([*under, (1030, 1030), (-30, 1030)]), "3f93a4", "0c3348", down(640, 900))
    random = np.random.default_rng(6)
    for x, y in ((310, 852), (684, 848)):
        for k in range(16):
            t = k / 15
            p.ink(Mask().circle(x + 34 * math.sin(t * 5 + x) * t + random.uniform(-8, 8), y - 150 * t, 9 + 26 * t), "f6b070", "c8602c", .3 + .5 * t, cover=.62 * (1 - t))
    p.ink(Mask().shape([*floor, (1030, 1030), (-30, 1030)]), "b87a4c", "3a1a0e", np.clip(down(850, 1040) + .25 * (cloud(16, 9) - .5), 0, 1))
    for x, y in ((310, 852), (684, 848)):
        p.ink(Mask().shape([(x - 44, y + 34), (x - 14, y - 26), (x + 12, y - 30), (x + 42, y + 34)]), "8a4a2c", "2c120a", .55)
        p.flat(Mask().circle(x - 1, y - 27, 13, 5), "ffd48a")
    # The ice, with cracks that go all the way down
    p.ink(Mask().shape([*ground, *under[::-1]]), "eef7f0", "7fb0b4", np.clip(down(440, 680) * .9 + .3 * (cloud(24, 5) - .5), 0, 1))
    lines, random = Mask(), np.random.default_rng(12)
    for _ in range(16):
        x, y = random.uniform(20, 980), random.uniform(500, 610)
        lines.line(curve([(x, y), (x + random.uniform(18, 50), y + random.uniform(-12, 12)), (x + random.uniform(60, 110), y + random.uniform(-20, 20))]), 4)
    p.flat(lines, "a8ccca")
    for x in (300, 618):
        p.ink(Mask().shape([*curve([(x - 9, 480), (x - 15, 540), (x - 4, 590), (x - 24, 650)]), *curve([(x + 28, 650), (x + 13, 590), (x + 4, 540), (x + 9, 480)])]), "8fd0d4", "3f93a4", down(480, 650))
    p.ink(Mask().shape([*ground, *[(a, b + 17 + 5 * math.sin(a / 23)) for a, b in ground[::-1]]]), "ffffff", "dfeee8", .2)
    cassini(p, 748, 150, 12.5, 1.02)
    label(p, "Ice", 108, 556, 52)
    label(p, "Salty sea", 480, 742, 56)
    label(p, "Rock", 868, 944, 50)
    p.save(os.path.join(OUT, "Saturn_Snow.png"))


def rain():
    """Titan: rain, a river and a lake. Huygens under its parachute, and Dragonfly, that comes later."""
    p = Print(129)
    p.ink(None, "f8b95c", "c8661c", np.clip(.15 + (Y - 60) / 760 * -.35 + .35 + .2 * (cloud(60, 2) - .5), 0, 1))
    for high, seed, inks, cover in ((452, 4, ("f0a850", "b8601c"), .55), (520, 7, ("d8843a", "8a4214"), .8)):
        random = np.random.default_rng(seed)
        hills = curve([(-40, high + 40), *[(x, high - random.uniform(0, 92) * (1 if k % 2 else .25)) for k, x in enumerate(range(70, 1000, 118))], (1040, high + 20)])
        p.ink(Mask().shape([*hills, (1040, 1040), (-40, 1040)]), *inks, np.clip(down(high - 90, high + 120) * .8 + .2 * (cloud(12, seed) - .5), 0, 1), cover=cover)
    p.ink(Mask().shape([*curve([(-40, 596), (200, 578), (460, 600), (720, 574), (1040, 592)]), (1040, 1040), (-40, 1040)]), "a85a28", "3a180a", np.clip(down(560, 1000) + .3 * (cloud(9, 3) - .5), 0, 1))
    # The river gets wider on its way to the lake
    way = curve([(612, 566), (560, 598), (640, 632), (590, 676), (470, 712), (430, 764)])
    wide = np.linspace(7, 62, len(way))
    left, right = [(a - w / 2, b) for (a, b), w in zip(way, wide)], [(a + w / 2, b) for (a, b), w in zip(way, wide)]
    lake = Mask().shape([*left, *right[::-1]]).shape(curve([(60, 830), (170, 766), (330, 742), (480, 748), (640, 780), (700, 838), (610, 906), (400, 934), (190, 912)], True))
    p.ink(lake, "ffc268", "8a4216", np.clip(.06 + down(700, 950) * .80 + .07 * np.sin(Y / 4.5), 0, 1))
    rings = Mask()
    for x, y, size in ((210, 836, 44), (352, 800, 30), (486, 860, 52), (300, 890, 34), (590, 822, 30)):
        for k in (1, .55):
            rings.line([(x + size * k * math.cos(a), y + size * k * .32 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)], 4)
    p.flat(rings, "fff0c0")
    # Clouds, and drops as large as marbles that come down slowly
    for x, y, size, seed in ((230, 128, 1.15, 1), (716, 96, .95, 5)):
        random, puffs = np.random.default_rng(seed), Mask()
        for k in range(11):
            t = k / 10 * 2 - 1
            puffs.circle(x + 190 * size * t, y - 26 * size * (1 - t * t) + random.uniform(-10, 10), size * random.uniform(40, 62) * (1.1 - .4 * abs(t)), size * random.uniform(32, 46) * (1.1 - .4 * abs(t)))
        p.ink(puffs, "fbe0b0", "a8602c", np.clip(.12 + (Y - y + 40) / (150 * size), 0, 1), cover=.95)
    random, drops, shine = np.random.default_rng(14), Mask(), Mask()
    for _ in range(54):
        x, y, size = random.uniform(40, 960), random.uniform(214, 720), random.uniform(8, 14)
        if 640 < x < 990 and 200 < y < 560 or 60 < x < 380 and 330 < y < 520:
            continue
        drops.circle(x, y, size * 1.05, size)
        shine.circle(x + size * .25, y + size * .35, size * .5, size * .34)
    p.ink(drops, "8a4a1c", "4a2208", .5)
    p.flat(shine, "ffdf9c")
    # Huygens under its parachute
    x, y = 806, 470
    top = curve([(x - 112, y - 176), (x - 88, y - 246), (x, y - 280), (x + 88, y - 246), (x + 112, y - 176)])
    ropes = Mask()
    for k in (-108, -54, 0, 54, 108):
        ropes.line([(x + k, y - 178), (x, y - 38)], 4)
    p.flat(ropes, "fff0cc")
    p.ink(Mask().shape(top + [(x + 56, y - 190), (x, y - 174), (x - 56, y - 190)]), "fff4d8", "b8743c", np.clip(.2 + (X - x + 110) / 300, 0, 1))
    p.ink(Mask().shape([(x - 74, y - 6), (x - 50, y - 34), (x + 50, y - 34), (x + 74, y - 6), (x + 44, y + 22), (x - 44, y + 22)]), "f0d8a4", "6a3a1c", np.clip(.2 + (X - x + 70) / 190, 0, 1))
    p.ink(Mask().shape([(x - 78, y - 10), (x + 78, y - 10), (x + 74, y + 2), (x - 74, y + 2)]), "c8803c", "5a2c10", .4)
    # Dragonfly: a body on two feet, and a pair of propellers at every corner
    x, y = 214, 432
    arms, blades = Mask(), Mask()
    for k in (-1, 1):
        for high, reach in ((-34, 104), (-10, 82)):
            arms.line([(x + k * 30, y - 6), (x + k * reach, y + high)], 9)
            for end in (-13, 13):
                blades.shape([(x + k * reach - 50, y + high + end - 1), (x + k * reach + 50, y + high + end - 4), (x + k * reach + 50, y + high + end + 1), (x + k * reach - 50, y + high + end + 4)])
    arms.line([(x - 40, y + 26), (x - 56, y + 60)], 7).line([(x + 40, y + 26), (x + 56, y + 60)], 7).line([(x - 84, y + 62), (x - 20, y + 62)], 8).line([(x + 20, y + 62), (x + 84, y + 62)], 8)
    p.ink(arms, "6a5a48", "2c1c10", .5)
    p.ink(Mask().shape([(x - 60, y - 16), (x - 40, y - 30), (x + 52, y - 30), (x + 64, y - 6), (x + 52, y + 28), (x - 50, y + 28)]), "fffaf0", "b8986c", np.clip(.05 + (Y - y + 30) / 90, 0, 1))
    p.ink(Mask().circle(x + 74, y - 2, 17), "fffdf2", "b0a48a", shade(x + 74, y - 2, 17))
    p.flat(Mask().circle(x - 34, y - 4, 9), "2c1c10")
    p.ink(blades, "3f3226", "1c120a", .5, cover=.9)
    label(p, "Methane", 356, 836, 54)
    label(p, "−179 °C", 846, 716, 56)
    p.save(os.path.join(OUT, "Saturn_Rain.png"))


def thrower(p, x, foot, tall):
    """Somebody who just threw something, in a warm suit."""
    u = tall / 10
    p.ink(Mask().line([(x - 1.2 * u, foot), (x - .3 * u, foot - 4 * u)], 1.5 * u).line([(x + 1.6 * u, foot), (x + .3 * u, foot - 4 * u)], 1.5 * u), "c8502c", "7a2410", .6)
    p.ink(Mask().line([(x, foot - 4.2 * u), (x + .2 * u, foot - 6.6 * u)], 2.9 * u), "f0835c", "9c3418", np.clip(.3 + (X - x) / (4 * u), 0, 1))
    p.ink(Mask().line([(x + .8 * u, foot - 6.8 * u), (x + 2.6 * u, foot - 9.4 * u)], 1.2 * u).line([(x - .7 * u, foot - 6.6 * u), (x - 2.6 * u, foot - 5 * u)], 1.2 * u), "e8683c", "9c3418", .4)
    p.ink(Mask().circle(x + .2 * u, foot - 8.9 * u, 1.75 * u), "fffdf2", "b8b09a", shade(x, foot - 8.9 * u, 1.75 * u))
    p.ink(Mask().circle(x + .7 * u, foot - 8.9 * u, 1.05 * u, 1.0 * u), "2f6a6e", "0c2a2e", .5)


def snowball():
    """A ball that somebody throws up on Enceladus: in the game and in real life. Both halves have the same scale, but whoever throws is much too large."""
    p, foot, metre = Print(131), 842, 640 / 330
    p.ink(None, *NIGHT, down(-300, 1000))
    stars(p, 31, 130, lambda a, b: b < 760 and not (590 < a < 990 and b > 120))
    land = curve([(-30, foot + 14), (160, foot - 4), (330, foot + 8), (500, foot), (680, foot + 6), (860, foot - 6), (1030, foot + 10)])
    p.ink(Mask().shape([*land, (1030, 1030), (-30, 1030)]), "ffffff", "8fb8ba", np.clip(down(820, 1020) + .2 * (cloud(14, 5) - .5), 0, 1))
    # The Eiffel Tower, 330 metres
    x, top = 846, foot - 330 * metre
    half = lambda h: 62.5 * metre * (.030 + .97 * max(0, 1 - h / 300) ** 2.7)  # Half as wide as it is at this height
    steps = np.linspace(0, 300, 60)
    tower = Mask().shape([*[(x - half(h), foot - h * metre) for h in steps], *[(x + half(h), foot - h * metre) for h in steps[::-1]]]).line([(x, foot - 298 * metre), (x, top)], 4)
    holes = Mask()
    arch = [(x + 37 * metre * math.cos(a), foot + 4 - 44 * metre * math.sin(a)) for a in np.linspace(0, math.pi, 30)]
    holes.shape([*arch, (x - 37 * metre, foot + 40), (x + 37 * metre, foot + 40)])
    for low, high, share in ((66, 108, .46), (122, 176, .42), (180, 226, .34)):
        holes.shape([(x - half(low) * share, foot - low * metre), (x + half(low) * share, foot - low * metre), (x + half(high) * share, foot - high * metre), (x - half(high) * share, foot - high * metre)])
    p.ink(tower.cut(holes), "d09a5c", "6a3a1c", np.clip(.3 + (X - x + 100) / 260, 0, 1))
    decks, cross = Mask(), Mask()
    for h, more in ((57, 7), (115, 6), (276, 5)):
        decks.shape([(x - half(h) - more, foot - h * metre - 7), (x + half(h) + more, foot - h * metre - 7), (x + half(h) + more, foot - h * metre + 5), (x - half(h) - more, foot - h * metre + 5)])
    p.ink(decks, "e8b878", "8a5228", .4)
    for low, high in ((66, 108), (122, 176), (180, 226)):
        a, b = half(low) * .46, half(high) * .46
        cross.line([(x - a, foot - low * metre), (x + b, foot - high * metre)], 4).line([(x + a, foot - low * metre), (x - b, foot - high * metre)], 4)
    p.flat(cross, "a86a38")
    # What the balls do. In the game ours is out of sight for a moment, and then it falls on the head of the robot
    for x0, high, wide, words in ((196, 34, 74, None), (600, 326, 124, None)):
        thrower(p, x0, foot + 8, 92)
        start = (x0 + 26, foot - 82)
        path = [(start[0] + wide * t, start[1] - 4 * (high * metre - 74 if high > 60 else high * metre) * t * (1 - t)) for t in np.linspace(0, 1, 400)]
        p.flat(Mask().dashes(path, 7, 22, 16), YELLOW)
        ball = path[200] if high > 60 else path[230]
        p.ink(Mask().circle(*ball, 17), "ffffff", "9ac0c2", shade(*ball, 17))
    p.flat(Mask().line([(486, 26), (486, 974)], 12), "efdcb4")
    label(p, "In our game", 246, 84, 48)
    label(p, "In real life", 736, 84, 48)
    label(p, "10 seconds", 246, 932, 48)
    label(p, "2.5 minutes", 736, 932, 48)
    p.save(os.path.join(OUT, "Saturn_Snowball.png"))


def home():
    """Black and white paper on ice in the sun, and Saturn as somebody sees it in a telescope."""
    p = Print(133)
    p.ink(None, "f8e4b4", "e8b868", np.clip(.1 + np.hypot(X - 60, Y - 40) / 1500, 0, 1))
    # The sun, with its light on the table
    p.ink(Mask().circle(96, 92, 250), "fff0c0", "fff0c0", 0, cover=np.clip(1 - np.hypot(X - 96, Y - 92) / 250, 0, 1)[..., None] * .9)
    beams = Mask()
    for a in np.arange(4, 92, 14.5):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        beams.shape([(96 + 122 * c - 7 * s, 92 + 122 * s + 7 * c), (96 + 122 * c + 7 * s, 92 + 122 * s - 7 * c), (96 + (196 + 22 * (round(a / 14.5) % 2)) * c, 92 + (196 + 22 * (round(a / 14.5) % 2)) * s)])
    p.flat(beams, "f0a03c")
    p.ink(Mask().circle(96, 92, 100), "fff0b0", "f2a640", shade(96, 92, 100))
    p.ink(Mask().shape([(-20, 610), (1020, 590), (1020, 1020), (-20, 1020)]), "b8743c", "5a2c14", np.clip(.35 + .14 * np.sin(Y / 13 + np.sin(X / 130) * 1.5) + (Y - 600) / 1500, 0, 1))
    # A plate with a slab of ice
    p.ink(Mask().circle(420, 846, 356, 112), "3a1a0c", "2a1208", .5, cover=.45)
    p.ink(Mask().circle(410, 826, 352, 108), "fbf6e4", "a8b0a4", np.clip(.1 + (X - 60) / 900, 0, 1))
    p.ink(Mask().circle(410, 820, 304, 86), "e4ece2", "8aa09c", np.clip(.55 - (X - 60) / 1200, 0, 1))
    p.ink(Mask().circle(420, 836, 268, 66), "cfeef0", "6fb0b8", np.clip(.2 + (Y - 780) / 150, 0, 1), cover=.9)
    top = [(166, 706), (262, 640), (660, 636), (606, 712)]
    p.ink(Mask().shape([(166, 706), (606, 712), (604, 812), (176, 806)]), "d8f2f2", "5fa4b0", np.clip(.15 + (Y - 700) / 130, 0, 1))
    p.ink(Mask().shape([(606, 712), (660, 636), (656, 738), (604, 812)]), "9ad0d6", "3f8490", np.clip(.3 + (Y - 640) / 220, 0, 1))
    p.ink(Mask().shape(top), "ffffff", "bfe4e6", np.clip(.05 + (X - 160) / 900, 0, 1))
    shine = Mask()
    for x, y in ((210, 744), (330, 768), (470, 746), (540, 782)):
        shine.line([(x, y), (x + 40, y + 2)], 6)
    p.flat(shine, "ffffff")
    # The papers. Which one goes down first, the player finds out
    p.ink(Mask().shape([(226, 696), (274, 654), (400, 652), (366, 698)]), "3a4244", "101a1c", np.clip(.3 + (X - 226) / 300, 0, 1))
    p.ink(Mask().shape([(420, 699), (452, 652), (580, 651), (558, 701)]), "ffffff", "f0e8d0", .3)
    p.flat(Mask().line([(420, 699), (452, 652), (580, 651), (558, 701), (420, 699)], 4), "c8bfa4")
    # Round, as in a telescope
    x, y, r = 716, 318, 236
    p.ink(Mask().circle(x, y, r + 26), "5a6a68", "142a2c", np.clip(.2 + (Y - 80) / 560, 0, 1))
    p.ink(Mask().circle(x, y, r + 8), "c8a060", "6a4424", np.clip(.7 - (Y - 80) / 700, 0, 1))
    see = Mask().circle(x, y, r)
    p.ink(see, "12363a", "030c0e", np.clip(np.hypot(X - x, Y - y) / 300, 0, 1))
    stars(p, 37, 90, lambda a, b: math.hypot(a - x, (b - y) * 1.7) > 170, see)
    saturn(p, x, y, 62, .36, -.42, inside=see)
    p.flat(Mask().circle(x + 150, y + 96, 6), "ffd8a0")  # Titan is there too
    p.save(os.path.join(OUT, "Saturn_Home.png"))


pictures = {"cassini": photo, "thin": thin, "rounds": rounds, "snow": snow, "rain": rain, "snowball": snowball, "home": home}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # These have no words
    for name in [name for name in sys.argv[1:] if name != "nl"] or [name for name in pictures if LANGUAGE == "en" or name not in ("cassini", "home")]:
        pictures[name]()
