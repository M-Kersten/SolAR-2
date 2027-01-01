"""Paints the card that a photo of Voyager 2 is stuck on: python3 paint_card.py. It writes out/Photo_Card_Uranus.jpg.
The same card as that of Juno, but Voyager takes its photos in one go, so there is one place for one photo. The words are in
the fonts of the game. The sizes belong to those in ../../Jupiter/source/build_photo.py."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("SOLAR_FONTS", os.path.join(HERE, "..", "..", "..", "..", "Assets", "Art", "Fonts"))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "Photo_Card_Uranus.jpg")
WIDE, HIGH, MARGIN, PICTURE_WIDE, PICTURE_HIGH = .400, .345, .020, .360, .270
DOTS = 3200  # In a metre
W, H = round(WIDE * DOTS), round(HIGH * DOTS)
CORAL, TEAL, BROWN = (214, 88, 48), (24, 92, 98), (112, 84, 62)
rng = np.random.default_rng(24)


def cloud(size, steps):
    """Soft noise from 0 to 1."""
    total, weight = np.zeros((H, W)), 0
    for i in range(steps):
        n = max(2, int(size * 2 ** i))
        small = Image.fromarray((rng.random((n, max(2, n * W // H))) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
        total += np.asarray(small) / 255 * .5 ** i
        weight += .5 ** i
    return total / weight


def paper():
    colour = np.array([246, 236, 214], float)[None, None] * np.ones((H, W, 1))
    colour -= (cloud(3, 5)[..., None] - .5) * np.array([26, 34, 48])
    colour -= (cloud(160, 2)[..., None] - .5) * 16
    y, x = np.mgrid[0:H, 0:W]
    edge = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y)) / DOTS
    dirt = np.exp(-edge / .0045) * (.35 + .9 * cloud(7, 4))
    colour -= np.clip(dirt, 0, 1)[..., None] * np.array([70, 84, 100])
    return Image.fromarray(np.clip(colour, 0, 255).astype("uint8"))


def ink(sheet, colour, strength, draw):
    """Printed ink never covers everything."""
    mask = Image.new("L", (W * 2, H * 2), 0)
    draw(ImageDraw.Draw(mask))
    worn = np.clip((cloud(90, 3) - .30) / .12, 0, 1) * .35 + .65
    alpha = np.asarray(mask.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5))) / 255 * worn * strength
    base = np.asarray(sheet, float)
    return Image.fromarray((base + (np.array(colour, float) - base) * alpha[..., None]).astype("uint8"))


def font(name, millimetres):
    return ImageFont.truetype(os.path.join(FONTS, name), round(millimetres / 1000 * DOTS * 2))


left, top = round((WIDE - PICTURE_WIDE) / 2 * DOTS), round(MARGIN * DOTS)
right, below = left + round(PICTURE_WIDE * DOTS), top + round(PICTURE_HIGH * DOTS)
card = paper()

# The photo presses a little into the card
press = Image.new("L", (W, H), 0)
ImageDraw.Draw(press).rectangle((left - 5, top - 5, right + 5, below + 5), fill=120)
card = Image.composite(Image.new("RGB", (W, H), (150, 128, 98)), card, press.filter(ImageFilter.GaussianBlur(4)))


def voyager(d):
    """The large dish, seen from the side, with the camera on an arm and the long thin mast."""
    x, y, s = (right - 62) * 2, (below + 104) * 2, 2.0

    def at(a, b):
        return x + a * s, y + b * s

    def stick(ax, ay, bx, by, wide):
        d.line((*at(ax, ay), *at(bx, by)), fill=255, width=round(wide * s))

    # The dish: a bowl that is open to the upper left
    turn = math.radians(-38)
    bowl = []
    for i in range(25):
        t = (i / 24 - .5) * 2
        a, b = t * 40, 15 * t * t
        bowl.append(at(a * math.cos(turn) + b * math.sin(turn), a * math.sin(turn) - b * math.cos(turn)))
    d.polygon(bowl, fill=255)
    stick(0, 0, -17, -22, 3)
    d.ellipse((*at(-21, -26), *at(-13, -18)), fill=255)
    d.regular_polygon((*at(7, 9), 13 * s), 5, rotation=20, fill=255)
    stick(8, 10, 44, 28, 3.4)
    d.rectangle((*at(38, 20), *at(52, 34)), fill=255)
    stick(8, 10, -48, 30, 2.4)
    d.ellipse((*at(-52, 26), *at(-44, 34)), fill=255)


card = ink(card, CORAL, .95, lambda d: d.text((left * 2, (below + 100) * 2), "URANUS", font=font("Righteous/Righteous-Regular.ttf", 27), fill=255, anchor="lm"))
card = ink(card, TEAL, .9, lambda d: d.text(((right - 128) * 2, (below + 102) * 2), "Photo: Voyager 2 and you", font=font("Poppins/Poppins-Medium.ttf", 13), fill=255, anchor="rm"))
card = ink(card, TEAL, .9, voyager)
card.save(OUT, quality=93)
print("CARD", card.size)
