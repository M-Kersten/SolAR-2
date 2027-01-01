"""Prints everything on paper in and around the travel kiosk: posters, the map of the trip, magazines, book spines, postcards and
labels. One sheet for every language. Run: python3 build_kiosk_prints.py (needs numpy, Pillow)

Textures/KioskPrints.png                 English
Textures/Dutch/KioskPrints.png           Dutch, with the same name, because the game finds it by that name

The posters are from a time when nobody had been there, so what they promise is wrong: Venus is a jungle, and the red spot of
Jupiter is small. Wubbo believes every word of it, until he sees it himself. Nobody made a poster of Uranus yet."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from kiosk_sheet import PLACES, SIZE

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Textures")
FONTS = os.path.join(HERE, "..", "..", "Fonts")
FINE = 2  # Drawn larger and made smaller, for smooth lines
CREAM, INK, CORAL, TEAL = "f1dcb0", "1d2a29", "e2683c", "1c5f63"
TITLE, TEXT, BODY = "Righteous/Righteous-Regular.ttf", "Poppins/Poppins-Bold.ttf", "Poppins/Poppins-Medium.ttf"


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def cloud(h, w, size, seed):
    """Soft random spots of about `size` pixels, from 0 to 1."""
    noise = np.random.default_rng(seed).standard_normal((h, w))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    field = np.fft.ifft2(np.fft.fft2(noise) * np.exp(-2 * (np.pi * size) ** 2 * (fx ** 2 + fy ** 2) / 4)).real
    return np.clip((field - field.mean()) / field.std() * .22 + .5, 0, 1).astype(np.float32)


def smooth(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


class Print:
    """One piece of paper. All places are in its own units: `wide` of them from left to right."""

    def __init__(self, name, wide, paper=CREAM, seed=1):
        _, _, w, h = PLACES[name]
        self.name, self.w, self.h = name, w * FINE, h * FINE
        self.k = self.w / wide
        self.wide, self.high = wide, self.h / self.k
        y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.u, self.v = x / self.k, y / self.k
        grain = .62 * cloud(self.h, self.w, 1.5, seed) + .38 * cloud(self.h, self.w, 3.4, seed + 1)
        self.grain = (grain - grain.mean()) / grain.std() * .5
        self.seed = seed
        self.art = np.ones((self.h, self.w, 3), np.float32) * rgb(paper)

    # --- where there is ink, from 0 to 1
    def all(self):
        return np.ones((self.h, self.w), np.float32)

    def disc(self, x, y, r):
        return 1 - smooth(np.hypot(self.u - x, self.v - y), r - .5 / self.k * 2, r + .5 / self.k * 2)

    def drawn(self, draw):
        """`draw(pen, scale)` draws in white, with places times the scale."""
        big = Image.new("L", (self.w * 2, self.h * 2), 0)
        draw(ImageDraw.Draw(big), self.k * 2)
        return np.asarray(big.resize((self.w, self.h), Image.BOX), np.float32) / 255

    def polygon(self, points):
        return self.drawn(lambda pen, k: pen.polygon([(x * k, y * k) for x, y in points], fill=255))

    def line(self, points, wide, round_ends=True):
        def draw(pen, k):
            pen.line([(x * k, y * k) for x, y in points], fill=255, width=max(1, round(wide * k)), joint="curve")
            if round_ends:
                for x, y in (points[0], points[-1]):
                    pen.ellipse([(x - wide / 2) * k, (y - wide / 2) * k, (x + wide / 2) * k, (y + wide / 2) * k], fill=255)
        return self.drawn(draw)

    def hill(self, height, *waves):
        """Everything below a line that goes up and down. A wave is (height, length, start)."""
        top = height + sum(a * np.sin(self.u / l + s) for a, l, s in waves)
        return smooth(self.v - top, -.4, .4), self.v - top

    # --- ink on the paper
    def flat(self, mask, colour):
        self.art = self.art * (1 - mask[..., None]) + rgb(colour) * mask[..., None]

    def lay(self, mask, dark, light, amount, hard=.18):
        """Two inks through each other, in dots like on a litho stone. `amount` is how much there is of the second one."""
        k = smooth(amount + self.grain * .42, .5 - hard, .5 + hard)[..., None]
        self.art = self.art * (1 - mask[..., None]) + (rgb(dark) * (1 - k) + rgb(light) * k) * mask[..., None]

    def planet(self, x, y, r, dark, light, pattern=.5, shade=.6, night=None):
        du, dv = self.u - x, self.v - y
        mask = self.disc(x, y, r)
        self.lay(mask, dark, light, np.clip(pattern - shade * smooth(du * .75 + dv * .65, -r * .2, r * 1.0), -.3, 1.3))
        if night:
            self.lay(mask * smooth(du * .75 + dv * .65, r * .35, r * .95), night, dark, np.full_like(du, .2))

    def words(self, text, x, y, size, colour=CREAM, font=TITLE, spacing=0., wide=None, turn=0, anchor="mm", dirty=.10):
        """The middle of the words is at x, y. Words that are wider than `wide` get smaller."""
        k = self.k * 2
        lines = text.split("\n")

        def measure(size):
            letters = ImageFont.truetype(os.path.join(FONTS, font), max(4, round(size * k)))
            return letters, max(sum(letters.getlength(c) + spacing * k for c in line) - spacing * k for line in lines)
        letters, length = measure(size)
        if wide and length > wide * k:
            size *= wide * k / length
            spacing *= wide * k / length
            letters, length = measure(size)
        sheet = Image.new("L", (self.w * 2, self.h * 2), 0) if not turn else Image.new("L", (self.h * 2, self.w * 2), 0)
        pen = ImageDraw.Draw(sheet)
        px, py = (x * k, y * k) if not turn else ((y if turn > 0 else self.high - y) * k, (self.wide - x if turn > 0 else x) * k)
        for i, line in enumerate(lines):
            long = sum(letters.getlength(c) + spacing * k for c in line) - spacing * k
            at = px - (long / 2 if anchor[0] == "m" else 0 if anchor[0] == "l" else long)
            row = py + (i - (len(lines) - 1) / 2) * size * 1.12 * k
            if spacing:
                for c in line:
                    pen.text((at, row), c, font=letters, fill=255, anchor="lm")
                    at += letters.getlength(c) + spacing * k
            else:
                pen.text((at, row), line, font=letters, fill=255, anchor="lm")
        if turn:
            sheet = sheet.rotate(-90 if turn > 0 else 90, expand=True)
        mask = np.asarray(sheet.resize((self.w, self.h), Image.BOX), np.float32) / 255
        self.flat(mask * (1 - dirty * smooth(self.grain, .4, 1.1)), colour)

    def stamp(self, picture, x, y, size, colour, turn=0):
        """One of the white pictures in Textures, in one ink."""
        mask = Image.open(os.path.join(OUT, picture + ".png")).convert("RGBA").getchannel("A")
        side = round(size * self.k)
        mask = mask.resize((side, side), Image.LANCZOS).rotate(turn, Image.BICUBIC)
        sheet = Image.new("L", (self.w, self.h), 0)
        sheet.paste(mask, (round(x * self.k - side / 2), round(y * self.k - side / 2)))
        self.flat(np.asarray(sheet, np.float32) / 255, colour)

    def border(self, inset, colour=CREAM, rough=1.):
        """The paper that stays white around the picture."""
        rim = np.minimum(np.minimum(self.u, self.wide - self.u), np.minimum(self.v, self.high - self.v))
        self.flat(1 - smooth(rim + (cloud(self.h, self.w, 5, self.seed + 7) - .5) * 2 * rough, inset - .5, inset + .5), colour)

    def age(self, folds=(), dirt=.35):
        """Years on a wall: a browner edge, lost ink and folds."""
        x, y = self.u * self.k, self.v * self.k
        edge = np.minimum(np.minimum(x, self.w - x), np.minimum(y, self.h - y)) / self.w
        old = np.exp(-edge * 26) * dirt + .13 * smooth(cloud(self.h, self.w, self.w * .11, self.seed + 3), .5, .8) + .05 * cloud(self.h, self.w, 2, self.seed + 4)
        for across, place in folds:
            far = np.abs((self.u / self.wide if across else self.v / self.high) - place) * (self.wide if across else self.high) * self.k
            lost = np.exp(-(far / 1.7) ** 2) * smooth(cloud(self.h, self.w, 9, self.seed + 5), .30, .62)
            self.art = self.art * (1 - .55 * lost[..., None]) + rgb("fbeed0") * .55 * lost[..., None]
            old += .10 * np.exp(-far / 7)
        self.art *= 1 - np.clip(old, 0, .8)[..., None] * np.array([.36, .52, .68], np.float32)

    def picture(self):
        art = Image.fromarray((np.clip(self.art, 0, 1) * 255 + .5).astype(np.uint8))
        return art.resize((self.w // FINE, self.h // FINE), Image.LANCZOS)


def curve(points, steps=24):
    """A smooth line through three or four guides."""
    result = []
    for i in range(steps + 1):
        t, line = i / steps, [np.array(p, float) for p in points]
        while len(line) > 1:
            line = [a * (1 - t) + b * t for a, b in zip(line, line[1:])]
        result.append(tuple(line[0]))
    return result


def leaf(start, end, bend, wide):
    """A long leaf that hangs over."""
    (ax, ay), (bx, by) = start, end
    middle = ((ax + bx) / 2, min(ay, by) - bend)
    spine = curve([start, middle, end], 16)
    left, right = [], []
    for i, (x, y) in enumerate(spine):
        px, py = spine[max(0, i - 1)]
        nx, ny = spine[min(16, i + 1)]
        size = math.hypot(nx - px, ny - py) or 1
        w = wide * math.sin(math.pi * min(1, .06 + i / 16 * .94)) ** .8
        left.append((x - (ny - py) / size * w, y + (nx - px) / size * w))
        right.append((x + (ny - py) / size * w, y - (nx - px) / size * w))
    return left + right[::-1]


# --- The posters, 300 x 400 ---------------------------------------------------------------------------------------
def poster(name, title, below, seed, colour="fbe6b6"):
    p = Print(name, 300, seed=seed)
    yield p
    p.border(10)
    p.words(title, 150, 345, 46, colour, wide=250)
    p.words(below, 150, 372, 11.5, colour, TEXT, 1.6, wide=252)
    p.age([(True, .5), (False, 1 / 3), (False, 2 / 3)])


def mercury(say):
    make = poster("mercury", say("MERCURY", "MERCURIUS"), say("SUN, SUN, AND MORE SUN", "ZON, ZON EN NOG MEER ZON"), 11)
    p = next(make)
    du, dv = p.u - 150, p.v - 150
    far = np.hypot(du, dv)
    p.lay(p.all(), "c8431f", "f3a63b", np.clip(1.15 - far / 230, 0, 1))
    p.lay(smooth(np.sin(np.arctan2(dv, du) * 18), -.06, .06) * .8, "d95a26", "f9c659", np.clip(1.2 - far / 210, 0, 1))
    p.lay(p.disc(150, 150, 104), "f7b53f", "fff3c4", np.clip(1.25 - far / 140, 0, 1))
    for height, dark, light, waves in ((236, "8d3a22", "d96f36", ((9, 38, 0), (4, 11, 1))), (272, "5f2a1f", "a9502f", ((8, 52, 2), (3, 14, 0)))):
        mask, deep = p.hill(height, *waves)
        p.lay(mask, dark, light, np.clip(.9 - deep / 44, 0, 1))
    mask, deep = p.hill(306, (5, 70, 1), (2, 18, 0))
    p.lay(mask, "331a1a", "6d3324", np.clip(.75 - deep / 60, 0, 1))
    for x, y, r in ((62, 262, 15), (232, 258, 19), (120, 291, 12), (262, 298, 13), (44, 304, 17)):  # Craters
        ring = np.hypot((p.u - x) / r, (p.v - y) / (r * .34))
        p.lay(1 - smooth(ring, .95, 1.05), "2a1414", "4a211b", smooth(p.v - y, -r * .3, r * .5))
        p.flat(smooth(ring, .95, 1.02) * (1 - smooth(ring, 1.12, 1.2)) * (p.v > y) * .8, "e98a49")
    # Somebody forgot how hot it is here: a deck chair under a parasol
    top = [(150 + 38 * math.cos(a), 254 - 24 * math.sin(a)) for a in (math.pi * i / 24 for i in range(25))]
    p.flat(p.line([(150, 232), (156, 306)], 2.2), "2a1414")
    p.flat(p.polygon(top), "fbeccb")
    for i in (0, 2, 4):
        a, b = math.pi * i / 5, math.pi * (i + 1) / 5
        slice_ = [(150, 230)] + [(150 + 38 * math.cos(a + (b - a) * j / 8), 254 - 24 * math.sin(a + (b - a) * j / 8)) for j in range(9)]
        p.flat(p.polygon(slice_), "1c5f63")
    for line in ([(166, 304), (199, 281)], [(178, 281), (199, 305)], [(199, 281), (206, 272)]):
        p.flat(p.line(line, 2.4), "fbeccb")
    p.flat(p.line(curve([(173, 300), (186, 299), (205, 274)]), 4), "e2683c")
    next(make, None)
    return p


def venus(say):
    make = poster("venus", "VENUS", say("A WARM, WET JUNGLE", "EEN WARME, NATTE JUNGLE"), 21)
    p = next(make)
    p.lay(p.all(), "d98a2b", "f7dc8b", np.clip(1.15 - p.v / 300, 0, 1))
    p.lay(p.disc(205, 92, 44), "fbe3a0", "fff6d8", np.full_like(p.u, .7))
    for y, a, l, s, light in ((58, 8, 30, 0, "f6cf74"), (104, 9, 41, 2, "f0b957"), (146, 8, 34, 4, "ecc67a")):  # Always clouds
        edge = p.v - y - a * np.sin(p.u / l + s) - 3 * np.sin(p.u / 9 + s)
        p.lay(smooth(edge, -.5, .5) * (1 - smooth(edge, 10, 34)) * .9, "dd9a3c", light, np.clip(1 - edge / 26, 0, 1))
    for height, dark, light, waves in ((196, "7f9440", "b8b552", ((10, 26, 1), (4, 8, 0))), (222, "47773f", "86a248", ((9, 33, 3), (5, 10, 1)))):
        mask, deep = p.hill(height, *waves)
        p.lay(mask, dark, light, np.clip(.9 - deep / 38, 0, 1))
    # A dinosaur, because in 1950 nobody could see through the clouds
    body = "2c5a44"
    neck = curve([(176, 226), (214, 226), (204, 158), (236, 166)], 30)
    for i in range(len(neck) - 1):
        p.flat(p.line(neck[i:i + 2], 14 - 9 * i / 30), body)
    p.flat(p.polygon([(228, 160), (242, 160), (250, 166), (248, 171), (232, 171)]), body)
    p.flat(1 - smooth(np.hypot((p.u - 154) / 38, (p.v - 232) / 21), .97, 1.03), body)
    tail = curve([(128, 226), (92, 214), (84, 246), (58, 238)], 30)
    for i in range(len(tail) - 1):
        p.flat(p.line(tail[i:i + 2], 15 - 13 * i / 30), body)
    for x in (134, 146, 166, 178):
        p.flat(p.line([(x, 240), (x, 272)], 9), body)
    p.flat(p.disc(238, 164.5, 1.3), "fbe6b6")
    mask, _ = p.hill(262, (2, 30, 0))
    p.lay(mask, "1f7a78", "7fc0a4", np.clip(.8 - (p.v - 262) / 50 + .3 * np.sin(p.v / 1.9 + 2 * np.sin(p.u / 25)), 0, 1))
    mask, deep = p.hill(302, (7, 44, 2), (3, 12, 1))
    p.lay(mask, "12332e", "25614a", np.clip(.8 - deep / 40, 0, 1))
    for x, y, tall, lean, size in ((52, 318, 150, 16, 62), (262, 322, 112, -14, 52)):  # Palm trees
        trunk = curve([(x, y), (x + lean * .1, y - tall * .5), (x + lean, y - tall)], 12)
        p.flat(p.line(trunk, 6.5), "4c2f1f")
        for i, (dx, dy) in enumerate(((-1, .10), (-.86, -.34), (-.42, -.56), (.42, -.56), (.86, -.34), (1, .10), (-.62, .46), (.62, .46))):
            one = p.polygon(leaf(trunk[-1], (trunk[-1][0] + dx * size, trunk[-1][1] + (dy + .34) * size), size * .22, size * .105))
            p.lay(one, "12332e", ("3f8a4e", "2d7048")[i % 2], np.full_like(p.u, .62))
    for x, y, size in ((8, 330, 60), (110, 336, 46), (196, 334, 50), (298, 336, 60)):  # Ferns in front
        for i in range(7):
            a = math.pi * (.10 + .80 * i / 6)
            one = p.polygon(leaf((x, y), (x + math.cos(a) * size, y - math.sin(a) * size * .72), size * .12, size * .085))
            p.lay(one, "0e2a28", ("1d5145", "163f39")[i % 2], np.full_like(p.u, .55))
    next(make, None)
    return p


def jupiter(say):
    make = poster("jupiter", "JUPITER", say("THE BIGGEST OF THEM ALL", "DE GROOTSTE VAN ALLEMAAL"), 31)
    p = next(make)
    p.lay(p.all(), "10222f", "27505a", np.clip(p.v / 420, 0, 1))
    stars(p, 90, 5)
    x, y, r = 158, 158, 128
    du, dv = p.u - x, p.v - y
    across = dv + du * .16
    bands = .52 + .36 * np.sin(across / 11 + 1.3 * np.sin(du / 48) + .5 * np.sin(across / 31)) + .10 * np.sin(across / 4.2 + np.sin(du / 19))
    p.planet(x, y, r, "b5512d", "f7dcaa", bands, .75, "4b2325")
    # The red spot, far too small. He thinks that it is this big
    spot = np.hypot((du + 24) / 10, (dv - 44) / 5.6)
    p.flat((1 - smooth(spot, .95, 1.08)) * .95, "fbe9c4")
    p.flat(1 - smooth(spot, .66, .78), "c63d22")
    mask, deep = p.hill(296, (8, 40, 0), (5, 15, 2), (2, 6, 1))
    p.lay(mask, "c56a35", "f9e3b4", np.clip(1.15 - deep / 34, 0, 1))
    mask, deep = p.hill(314, (6, 33, 3), (4, 12, 0))
    p.lay(mask, "4b2325", "a8492b", np.clip(.85 - deep / 34, 0, 1))
    trail = curve([(22, 288), (90, 262), (196, 262), (238, 212)], 40)
    for i in range(len(trail) - 1):
        p.flat(p.line(trail[i:i + 2], .8 + 4.4 * (1 - i / 40) ** .6) * .9, "fbeccb")
    rocket(p, 243, 205, 38, 42)
    next(make, None)
    return p


def saturn(say):
    make = poster("saturn", say("SATURN", "SATURNUS"), say("SKATE ON THE RINGS", "SCHAATSEN OP DE RINGEN"), 41)
    p = next(make)
    p.lay(p.all(), "0f2b38", "2e7478", np.clip(p.v / 330 + .1 - .5 * np.exp(-((p.u - 150) ** 2 + (p.v - 140) ** 2) / 9000), 0, 1))
    stars(p, 120, 8)
    x, y, r = 150, 132, 72
    du, dv = p.u - x, p.v - y
    turn = math.radians(-14)
    across, up = du * math.cos(turn) + dv * math.sin(turn), dv * math.cos(turn) - du * math.sin(turn)
    far = np.hypot(across, up * 3.7)
    ring = smooth(far, 92, 93) * (1 - smooth(far, 154, 155)) * (1 - .92 * smooth(-np.abs(far - 131), -2.6, -1.6))
    amount = np.clip(.62 + .32 * np.sin(far / 3.3) + .12 * np.sin(far / 1.4), 0, 1)
    p.lay(ring * (up <= 0), "a7703a", "f6dda4", amount)
    p.planet(x, y, r, "c8873e", "fae6b4", .60 + .24 * np.sin((up + .02 * across) / 6.5), .72, "5a3526")
    p.lay(p.disc(x, y, r) * smooth(up, -22, -20) * (1 - smooth(up, -15, -13)) * .7, "5a3526", "a7703a", np.full_like(p.u, .3))
    p.lay(ring * (up > 0), "a7703a", "f6dda4", amount)
    # The ring close by is ice
    mask, deep = p.hill(262, (4, 90, .6))
    p.lay(mask, "5fa3a3", "f2f4dc", np.clip(.78 + .2 * np.sin(deep / 4.2 + p.u / 90) - deep / 200, 0, 1))
    for s in (40, 78, 120):
        p.flat(p.line(curve([(20 + s * .4, 318 - s * .16), (120, 268 + s * .3), (285, 300 - s * .1)], 30), .9) * .8, "ffffff")
    skater(p, 112, 300, 1.25, 1, "e2683c")
    skater(p, 184, 290, 1.0, -1, "f2c14d")
    mask, _ = p.hill(318, (3, 60, 2))
    p.lay(mask, "0f2b38", "1f5a62", np.clip(.6 - (p.v - 318) / 60, 0, 1))
    next(make, None)
    return p


def neptune(say):
    make = poster("neptune", say("NEPTUNE", "NEPTUNUS"), say("BLUE AS FAR AS YOU CAN SEE", "BLAUW, ZO VER JE KIJKT"), 51)
    p = next(make)
    p.lay(p.all(), "12325c", "4fa3c4", np.clip(p.v / 260 - .1, 0, 1))
    stars(p, 70, 12, 130)
    x, y, r = 150, 128, 84
    du, dv = p.u - x, p.v - y
    p.planet(x, y, r, "1c5c9c", "a5dcdf", .64 + .22 * np.sin((dv - du * .3) / 10 + .8 * np.sin(du / 27)), .62, "10284c")
    # On this poster it is one great sea. There is no water there to sail on
    for height, dark, light, waves in ((214, "2c7ca6", "a9dcd8", ((5, 17, 0), (2, 6, 1))), (240, "1f5f90", "78bfca", ((6, 21, 2), (2, 7, 0)))):
        mask, deep = p.hill(height, *waves)
        p.lay(mask, dark, light, np.clip(1.05 - deep / 22, 0, 1))
    boat = [(108, 238), (196, 238), (184, 258), (122, 258)]
    p.flat(p.line([(150, 238), (150, 164)], 2.4), "3a2318")
    for sail, colour in (([(153, 168), (153, 230), (192, 230)], "fbeccb"), ([(147, 176), (147, 230), (118, 230)], "e2683c")):
        p.lay(p.polygon(sail), "c9a36a" if colour == "fbeccb" else "a83f20", colour, np.full_like(p.u, .8))
    p.flat(p.polygon([(150, 164), (150, 173), (164, 168)]), "e2683c")
    p.flat(p.polygon(boat), "6a3820")
    p.flat(p.line([(110, 240), (195, 240)], 2, False), "fbeccb")
    for height, dark, light, waves in ((262, "174a78", "5dabc0", ((7, 25, 4), (2, 8, 2))), (300, "0d2748", "2a6d9a", ((6, 30, 1), (3, 9, 0)))):
        mask, deep = p.hill(height, *waves)
        p.lay(mask, dark, light, np.clip(1.0 - deep / 30, 0, 1))
    next(make, None)
    return p


def uranus(say, name, below):
    """The poster that nobody made yet, and the one with the photo that the player takes there. Both are used in the game too."""
    make = poster(name, "URANUS", below, 61 if name == "uranus" else 71, "f1dcb0")
    p = next(make)
    old = Image.open(os.path.join(OUT, "Poster_Uranus_Empty.png" if name == "uranus" else "Poster_Uranus.png")).convert("RGB")
    left = 150 if name == "uranus" else 230
    p.art[:] = np.asarray(old.crop((left, 36, left + 1116, 1524)).resize((p.w, p.h), Image.LANCZOS), np.float32) / 255
    next(make, None)
    return p


def stars(p, count, seed, lowest=400):
    dice = np.random.default_rng(seed)
    places = [(dice.uniform(12, 288), dice.uniform(12, lowest * .7), dice.choice((.5, .7, 1.1), p=(.5, .35, .15))) for _ in range(count)]

    def draw(pen, k):
        for x, y, r in places:
            pen.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=255)
    p.flat(p.drawn(draw) * .85, "fbeccb")


def rocket(p, x, y, long, turn):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def at(a, b):  # a along the rocket, b aside
        return x + (a * s + b * c) * long, y - (a * c - b * s) * long
    body = [(-.42, -.12), (-.1, -.17), (.2, -.14), (.42, -.05), (.52, 0), (.42, .05), (.2, .14), (-.1, .17), (-.42, .12)]
    for fin in ([(-.2, -.13), (-.52, -.34), (-.46, -.10)], [(-.2, .13), (-.52, .34), (-.46, .10)]):
        p.flat(p.polygon([at(*q) for q in fin]), "e2683c")
    p.lay(p.polygon([at(*q) for q in body]), "c9a36a", "fff3d6", np.full_like(p.u, .85))
    p.flat(p.polygon([at(*q) for q in ((.28, -.115), (.42, -.05), (.52, 0), (.42, .05), (.28, .115))]), "e2683c")
    px, py = at(.06, 0)
    p.flat(p.disc(px, py, long * .075), "1c5f63")


def skater(p, x, y, size, side, scarf):
    def at(points):
        return [(x + a * size * side, y - b * size) for a, b in points]
    ink = "14222c"
    for line, wide in (([(-2, 14), (4, 8), (6, 0)], 2.6), ([(-2, 14), (-9, 10), (-15, 13)], 2.4), ([(-2, 14), (3, 26)], 5.4),
                       ([(2, 24), (10, 21)], 2), ([(2, 24), (-6, 19)], 2)):
        p.flat(p.line(at(line), wide * size), ink)
    p.flat(p.line(at([(2, -.6), (10, -.6)]), 1.1 * size), "6f8f92")
    p.flat(p.line(at([(2, 27), (-3, 28), (-9, 26)]), 2 * size), scarf)
    hx, hy = at([(4.5, 32)])[0]
    p.flat(p.disc(hx, hy, 4.3 * size), "f4e7c9")
    p.flat(p.disc(hx + side * 1.1 * size, hy, 2.6 * size), ink)


# --- The map of the trip, 620 x 410 -----------------------------------------------------------------------------------
STOPS = ("Earth", "Mars", "Venus", "Mercury", "Jupiter", "Saturn", "Uranus", "Neptune")
DUTCH_NAMES = {"Earth": "Aarde", "Mercury": "Mercurius", "Saturn": "Saturnus", "Neptune": "Neptunus"}


def travel_map(say):
    p = Print("map", 620, "ecd3a0", 81)
    p.lay(p.all(), "123f46", "1f6168", np.clip(.9 - np.hypot(p.u - 40, p.v - 235) / 520, 0, 1))
    stars_on_map = np.random.default_rng(3)
    for _ in range(80):
        p.flat(p.disc(stars_on_map.uniform(20, 600), stars_on_map.uniform(76, 390), stars_on_map.choice((.5, .8))) * .55, "f1dcb0")
    sun, middle = -56, 236
    places = {"Mercury": (106, 10), "Venus": (154, 17), "Earth": (212, 18), "Mars": (268, 13), "Jupiter": (346, 34), "Saturn": (430, 27), "Uranus": (508, 20), "Neptune": (566, 19)}
    colours = {"Mercury": ("8a6a4c", "d9b98a"), "Venus": ("c98a34", "f7dfa0"), "Earth": ("1f6f8c", "8fd0b8"), "Mars": ("a83f20", "ee8a52"),
               "Jupiter": ("b5613a", "f7dcaa"), "Saturn": ("b98238", "fae0a0"), "Uranus": ("3f9aa0", "c9eee0"), "Neptune": ("1c5c9c", "8fd0dc")}
    for x, _ in places.values():  # The road of every planet around the Sun
        p.flat(p.line(curve([(x - 40, 66), (x + 14, 160), (x + 14, 310), (x - 40, 402)], 40), .7, False) * .42, "f1dcb0")
    p.lay(p.disc(sun, middle, 122), "ee8a3c", "fff0b8", np.clip(1.2 - np.hypot(p.u - sun, p.v - middle) / 150, 0, 1))
    rays = smooth(np.sin(np.arctan2(p.v - middle, p.u - sun) * 34), -.1, .1) * smooth(np.hypot(p.u - sun, p.v - middle), 126, 127) * (1 - smooth(np.hypot(p.u - sun, p.v - middle), 134, 135))
    p.flat(rays * .9, "f7b53f")
    for name, (x, r) in places.items():
        dark, light = colours[name]
        dv, du = p.v - middle, p.u - x
        pattern = {"Jupiter": .6 + .35 * np.sin(dv / 3.2), "Saturn": .66 + .2 * np.sin(dv / 3), "Earth": .35 + .7 * smooth(cloud(p.h, p.w, 24, 5), .5, .54)}.get(name, .72)
        if name == "Saturn":
            far = np.hypot(du * .97 + dv * .24, (dv * .97 - du * .24) * 3.6)
            ring = smooth(far, 34, 35) * (1 - smooth(far, 50, 51))
            p.flat(ring * (dv < du * .24), "e9c987")
        p.planet(x, middle, r, dark, light, pattern, .6)
        if name == "Saturn":
            p.flat(ring * (dv >= du * .24), "f1dcb0")
    # The way we go: first the neighbours, and then further and further away
    order = [places[name][0] for name in STOPS]
    for i, (a, b) in enumerate(zip(order, order[1:])):
        over = i in (1, 3)  # Back past the Earth, and past Mars to Jupiter
        ya, yb = (middle - places[STOPS[i]][1] - 5, middle - places[STOPS[i + 1]][1] - 5)
        high = min(ya, yb) - (66 if i == 3 else 44 if i == 1 else 30)
        dashes(p, curve([(a, ya), (a + (b - a) * .2, high), (a + (b - a) * .8, high), (b, yb)], 80), "f08a5d", 2.6, 6, 5)
    home = curve([(566, middle + 25), (520, 372), (260, 372), (212, middle + 48)], 160)
    dashes(p, home, "f1dcb0", 1.5, 4, 5)
    p.flat(p.polygon([(212, middle + 40), (206, middle + 51), (218, middle + 51)]), "f1dcb0")
    for i, name in enumerate(STOPS):
        x, r = places[name]
        y = middle - r - 5
        p.flat(p.disc(x, y - 4, 9.4), "f1dcb0")
        p.flat(p.disc(x, y - 4, 7.8), "e2683c")
        p.words(str(i + 1), x, y - 4.2, 11, "fff3d6", TEXT)
        p.words(say(name, DUTCH_NAMES.get(name, name)), x, middle + r + (27 if name in ("Venus", "Uranus") else 12), 13, "f6e4bd", TEXT, wide=60 if name == "Mercury" else 72)
    p.words(say("HOME BEFORE DINNER", "VOOR HET ETEN WEER THUIS"), 388, 386, 13, "f1dcb0", TEXT, 1.4)
    p.words(say("HOT!", "HEET!"), 34, middle, 15, "a83f20")
    p.words(say("NOT TO SCALE: SPACE DOES NOT FIT ON PAPER", "NIET OP SCHAAL: DE RUIMTE PAST NIET OP PAPIER"), 602, 88, 10.5, "f1dcb0", BODY, .3, anchor="rm")
    p.flat((p.v < 64).astype(np.float32), "ecd3a0")
    p.words(say("OUR TRIP", "ONZE REIS"), 26, 37, 34, "a83f20", anchor="lm")
    p.words(say("8 PLANETS, 8 STOPS", "8 PLANETEN, 8 HALTES"), 596, 38, 15, TEAL, TEXT, 1.2, anchor="rm")
    p.border(7, "ecd3a0", .6)
    p.age([(True, .25), (True, .5), (True, .75), (False, .5)], .45)
    return p


def dashes(p, points, colour, wide, long, gap):
    away, last, mask = 0., points[0], np.zeros((p.h, p.w), np.float32)
    part = [last]
    for point in points[1:]:
        away += math.hypot(point[0] - last[0], point[1] - last[1])
        if away % (long + gap) < long:
            part.append(point)
        elif len(part) > 1:
            mask = np.maximum(mask, p.line(part, wide))
            part = [point]
        else:
            part = [point]
        last = point
    if len(part) > 1:
        mask = np.maximum(mask, p.line(part, wide))
    p.flat(mask, colour)


# --- Things to read, 210 x 278 ---------------------------------------------------------------------------------------
def portrait(p, x, y, size, turn=0, cut=0):
    """Wubbo. With `cut` he is cut out of another photo, with a white edge around him."""
    him = Image.open(os.path.join(HERE, "Portraits", "Wubbo.png")).convert("RGBA")
    side = round(size * p.k)
    him = him.resize((side, side), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True)
    sheet = Image.new("RGBA", (p.w, p.h), (0, 0, 0, 0))
    sheet.paste(him, (round(x * p.k - him.width / 2), round(y * p.k - him.height / 2)))
    alpha = sheet.getchannel("A")
    if cut:
        wide = alpha.filter(ImageFilter.GaussianBlur(cut * p.k * .7)).point(lambda a: 255 if a > 26 else 0).filter(ImageFilter.GaussianBlur(.8))
        shade = Image.new("L", wide.size, 0)
        shade.paste(wide, (round(.8 * p.k), round(1.1 * p.k)))
        p.flat(np.asarray(shade.filter(ImageFilter.GaussianBlur(p.k)), np.float32) / 255 * .4, "10181a")
        p.flat(np.asarray(wide, np.float32) / 255, "fbf4e2")
    colour, mask = np.asarray(sheet.convert("RGB"), np.float32) / 255, np.asarray(alpha, np.float32)[..., None] / 255
    p.art = p.art * (1 - mask) + colour * mask


def magazine(name, say, head, paper, ink, lines, seed, art):
    p = Print(name, 210, paper, seed)
    art(p)
    p.flat((p.v < 52).astype(np.float32), paper)
    p.words(head, 105, 29, 42, ink, wide=188)
    for (text, x, y, size, colour, anchor) in lines:
        p.words(text, x, y, size, colour, TEXT, anchor=anchor, wide=186)
    p.age((), .28)
    return p


def art_solar(p):
    p.lay(p.all(), "10222f", "2e7478", np.clip(p.v / 300, 0, 1))
    dice = np.random.default_rng(4)
    for _ in range(60):
        p.flat(p.disc(dice.uniform(0, 210), dice.uniform(52, 278), dice.choice((.5, .9))) * .8, CREAM)
    x, y, r = 105, 148, 46
    du, dv = p.u - x, p.v - y
    across, up = du * .94 + dv * .34, dv * .94 - du * .34
    far = np.hypot(across, up * 3.6)
    ring = smooth(far, 60, 61) * (1 - smooth(far, 92, 93))
    p.lay(ring * (up <= 0), "a83f20", "f6dda4", np.clip(.7 + .3 * np.sin(far / 3), 0, 1))
    p.planet(x, y, r, "c8602f", "fae0a0", .62 + .24 * np.sin(up / 5), .7)
    p.lay(ring * (up > 0), "a83f20", "f6dda4", np.clip(.7 + .3 * np.sin(far / 3), 0, 1))


def art_venus(p):
    p.lay(p.all(), "d98a2b", "f9e19a", np.clip(1.2 - p.v / 260, 0, 1))
    p.lay(p.disc(105, 126, 40), "f7c65a", "fff6d8", np.full_like(p.u, .75))
    mask, deep = p.hill(184, (6, 26, 0), (3, 9, 0))
    p.lay(mask, "2d7048", "9bb04e", np.clip(1 - deep / 60, 0, 1))
    for x, y, size in ((22, 214, 78), (186, 214, 78)):
        for i in range(7):
            a = math.pi * (.06 + .88 * i / 6)
            p.lay(p.polygon(leaf((x, y), (x + math.cos(a) * size, y - math.sin(a) * size * .9), size * .12, size * .09)), "12332e", "3f8a4e", np.full_like(p.u, .55))


def art_wubbo(p):
    far = np.hypot(p.u - 105, p.v - 170)
    p.lay(p.all(), "e2683c", "f7b53f", np.clip(1.1 - far / 170, 0, 1))
    p.lay(smooth(np.sin(np.arctan2(p.v - 170, p.u - 105) * 14), -.05, .05) * .7, "ee7f50", "fbd98a", np.clip(1.1 - far / 170, 0, 1))
    portrait(p, 105, 146, 186)
    p.flat(smooth(p.v, 213.5, 214.5), "1c5f63")


def guide_cover(say):
    p = Print("guide-cover", 210, "a83f20", 95)
    p.lay(p.all(), "8d2f1a", "c8512a", np.clip(.8 - p.v / 500, 0, 1))
    p.flat(p.disc(105, 118, 52), "f1dcb0")
    p.planet(105, 118, 47, "a83f20", "f2a468", .5 + .5 * smooth(cloud(p.h, p.w, 34, 9), .47, .56), .55)
    p.words("MARS", 105, 212, 46, "f6dda4", wide=180)
    p.words(say("TRAVEL GUIDE", "REISGIDS"), 105, 244, 15, "f6dda4", TEXT, 3, wide=170)
    for inset, wide in ((8, 1.6), (12, .7)):
        rim = np.minimum(np.minimum(p.u, p.wide - p.u), np.minimum(p.v, p.high - p.v))
        p.flat(smooth(rim, inset - .3, inset + .3) * (1 - smooth(rim, inset + wide - .3, inset + wide + .3)), "f0c777")
    p.age((), .5)
    return p


SPINES = (("Mercury", "8a5a34", 0), ("Venus", "c98a34", 0), ("Earth", "1f6f62", 0), ("Mars", "a83f20", 1), ("Jupiter", "9a4a2a", 0), ("Saturn", "d0a04a", 2),
          ("Neptune", "1f4f86", 0), ("Moon", "5d6468", 0), ("Stars", "14303c", 1))


def spine(i, say):
    """Read so often that the names are half gone. The one about Saturn is the most worn."""
    name, colour, worn = SPINES[i]
    p = Print(f"spine-{i}", 36, colour, 100 + i)
    ink = "1d2a29" if name == "Saturn" else "f6dda4"
    p.lay(p.all(), colour, "f1dcb0", np.clip(-.12 + .8 * np.exp(-np.minimum(p.u, 36 - p.u) / 1.6) + worn * .07, 0, 1))
    for y in (12, 16, 200, 204):
        p.flat((np.abs(p.v - y) < .8).astype(np.float32) * .85, ink)
    dutch = {**DUTCH_NAMES, "Moon": "Maan", "Stars": "Sterren"}.get(name, name)
    p.words(say(name, dutch).upper(), 18, 106, 25, ink, wide=166, turn=1, dirty=.12 + worn * .12)
    creases = smooth(cloud(p.h, p.w, 6, 200 + i), .80 - worn * .06, .95 - worn * .05)
    p.flat(creases * .45, "f1dcb0")
    p.age((), .3)
    return p


# --- Small things ---------------------------------------------------------------------------------------------------
def postcard(name, say, seed):
    """He put himself on them. Nobody has ever been there, so nobody could take a real photo."""
    p = Print(name, 148, seed=seed)
    if name == "card-saturn":
        p.lay(p.all(), "0f2b38", "2e7478", np.clip(p.v / 120, 0, 1))
        x, y, r = 100, 46, 24
        du, dv = p.u - x, p.v - y
        across, up = du * .95 + dv * .3, dv * .95 - du * .3
        far = np.hypot(across, up * 3.5)
        ring = smooth(far, 31, 32) * (1 - smooth(far, 47, 48))
        p.flat(ring * (up <= 0), "e9c987")
        p.planet(x, y, r, "b5713a", "fae0a0", .6 + .25 * np.sin(up / 3), .6)
        p.flat(ring * (up > 0), "f1dcb0")
        text = say("GREETINGS\nFROM SATURN", "GROETEN\nVAN SATURNUS")
    else:
        p.lay(p.all(), "10181f", "263a48", np.clip(p.v / 140, 0, 1))
        p.planet(112, 26, 11, "1f6f8c", "a9dcd8", .5 + .6 * smooth(cloud(p.h, p.w, 12, 6), .5, .55), .5)
        mask, deep = p.hill(66, (4, 20, 0), (2, 7, 1))
        p.lay(mask, "6d6a62", "e6dcc4", np.clip(.9 - deep / 50, 0, 1))
        for x, y, r in ((84, 78, 9), (126, 84, 12), (104, 95, 8)):
            p.lay(1 - smooth(np.hypot((p.u - x) / r, (p.v - y) / (r * .35)), .93, 1.05), "55524c", "8d877a", np.full_like(p.u, .4))
        text = say("GREETINGS\nFROM THE MOON", "GROETEN\nVAN DE MAAN")
    portrait(p, 38, 66, 74, 8 if name == "card-saturn" else -7, 1.6)
    tape = [(8, 50), (27, 41), (31, 49), (12, 58)]
    p.flat(p.polygon(tape) * .62, "f3e3b0")
    p.words(text, 102, 86 if name == "card-saturn" else 50, 11, "fbe6b6", wide=74)
    p.border(4, rough=.4)
    p.age((), .3)
    return p


def small(name, say):
    if name == "price":
        p = Print(name, 70, "f1dcb0", 131)
        p.flat(p.disc(35, 12, 4.2), "c94f2c")
        p.flat(p.disc(35, 12, 2), "2a1712")
        p.words(say("NEW", "NIEUW"), 35, 42, 21, "c94f2c", wide=60)
        p.words("12,50", 35, 68, 19, INK, TEXT, wide=58)
        p.words(say("LIGHT AS\nA FEATHER", "LICHT ALS\nEEN VEER"), 35, 91, 9, INK, BODY, wide=58)
    elif name == "moon-rock":
        p = Print(name, 150, "e7c98e", 132)
        p.words(say("MOON ROCK", "MAANSTEEN"), 75, 21, 23, INK, wide=136)
        p.words(say("100% REAL", "100% ECHT"), 75, 43, 11, "a83f20", TEXT, 2)
    elif name == "box":
        p = Print(name, 180, "e7c98e", 133)
        p.words("SOUVENIRS", 90, 28, 31, "a83f20", wide=164)
    elif name == "plant":
        p = Print(name, 100, "f1dcb0", 134)
        p.words(say("FERN", "VAREN"), 50, 24, 24, "2d6a48", wide=86)
    elif name == "mug-saturn":
        p = Print(name, 85, "efe0bd", 135)
        p.words(say("I", "IK"), 25, 24, 21, INK, anchor="rm")
        heart = [(43 + 1.05 * 16 * math.sin(t) ** 3 * .82, 24 - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * .82) for t in (2 * math.pi * i / 60 for i in range(60))]
        p.flat(p.polygon(heart), "d9512c")
        p.stamp("Map_Saturn", 43, 53, 40, TEAL)
    elif name == "mug-guide":
        p = Print(name, 85, "1c5f63", 136)
        p.words(say("BEST GUIDE", "BESTE GIDS"), 42.5, 21, 13, "f6dda4", wide=76)
        p.words(say("in space", "van de ruimte"), 42.5, 37, 10, "f6dda4", TEXT, wide=76)
        p.stamp("Map_Sun", 42.5, 55, 26, "f0a04a")
    else:  # The folded map in the holder on the counter
        p = Print(name, 100, "1c5f63", 137)
        p.lay(p.all(), "123f46", "2a7276", np.clip(.8 - p.v / 260, 0, 1))
        p.flat((p.v < 52).astype(np.float32), "f1dcb0")
        p.words(say("MAP", "KAART"), 50, 27, 33, "a83f20", wide=84)
        for i, picture in enumerate(("Map_Sun", "Map_Earth", "Map_Jupiter", "Map_Saturn")):
            p.stamp(picture, 50 + 20 * math.sin(i * 1.9), 76 + i * 30, 27 if i else 40, ("f7b53f", "8fd0b8", "f2a468", "f6dda4")[i])
    p.age((), .35)
    return p


def sheet(dutch):
    def say(english, nederlands):
        return nederlands if dutch else english
    prints = [mercury(say), venus(say), jupiter(say), saturn(say), neptune(say), uranus(say, "uranus", say("WHO KNOWS?", "WIE WEET HET?")),
              uranus(say, "uranus-photo", say("MADE BY YOU", "DOOR JOU GEMAAKT")), travel_map(say), guide_cover(say),
              magazine("magazine-solar", say, "SolAR", "f1dcb0", "d9512c", [
                  (say("8 PLANETS", "8 PLANETEN"), 105, 222, 23, "fbe6b6", "mm"), (say("1 passport. Yours!", "1 paspoort. Het jouwe!"), 105, 247, 14, "f2a468", "mm")], 91, art_solar),
              magazine("magazine-venus", say, say("FAR AWAY", "VER WEG"), "1c5f63", "f6dda4", [
                  (say("NICE AND WARM", "LEKKER WARM"), 105, 230, 22, "fff3d6", "mm"), (say("A holiday on Venus", "Op vakantie naar Venus"), 105, 253, 13.5, "fbe6b6", "mm")], 92, art_venus),
              magazine("magazine-wubbo", say, say("GUIDE", "DE GIDS"), "f6dda4", "1c5f63", [
                  (say("WUBBO KNOWS\nTHE WAY", "WUBBO WEET\nDE WEG"), 105, 246, 21, "fff3d6", "mm")], 93, art_wubbo),
              *(spine(i, say) for i in range(len(SPINES))), postcard("card-saturn", say, 121), postcard("card-moon", say, 122),
              *(small(name, say) for name in ("price", "moon-rock", "box", "plant", "mug-saturn", "mug-guide", "leaflet"))]
    assert {p.name for p in prints} == set(PLACES), set(PLACES) ^ {p.name for p in prints}
    whole = Image.new("RGB", (SIZE, SIZE), "#" + CREAM)
    for p in prints:
        whole.paste(p.picture(), PLACES[p.name][:2])
    folder = os.path.join(OUT, "Dutch") if dutch else OUT
    os.makedirs(folder, exist_ok=True)
    whole.save(os.path.join(folder, "KioskPrints.png"))
    print("WROTE", os.path.join(folder, "KioskPrints.png"))


if __name__ == "__main__":
    for language in sys.argv[1:] or ("english", "dutch"):
        sheet(language == "dutch")
