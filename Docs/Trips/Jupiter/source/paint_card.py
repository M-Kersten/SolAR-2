"""Paints the card that the strips of a photo are stuck on: python3 paint_card.py. It writes ../models/Photo_Card.jpg.
The words are in the fonts of the game. The sizes belong to those in build_photo.py."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("SOLAR_FONTS", os.path.join(HERE, "..", "..", "..", "..", "Assets", "Art", "Fonts"))
WIDE, HIGH, MARGIN, PICTURE_WIDE, PICTURE_HIGH, STRIPS = .400, .345, .020, .360, .270, 12
DOTS = 3200  # In a metre
W, H = round(WIDE * DOTS), round(HIGH * DOTS)
CORAL, TEAL, BROWN = (214, 88, 48), (24, 92, 98), (112, 84, 62)
random.seed(7)
rng = np.random.default_rng(7)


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
    mask = Image.new("L", (W, H), 0)
    draw(ImageDraw.Draw(mask))
    worn = np.clip((cloud(90, 3) - .30) / .12, 0, 1) * .35 + .65
    alpha = np.asarray(mask.filter(ImageFilter.GaussianBlur(.7))) / 255 * worn * strength
    base = np.asarray(sheet, float)
    return Image.fromarray((base + (np.array(colour, float) - base) * alpha[..., None]).astype("uint8"))


def font(name, millimetres):
    return ImageFont.truetype(os.path.join(FONTS, name), round(millimetres / 1000 * DOTS))


left, top = round((WIDE - PICTURE_WIDE) / 2 * DOTS), round(MARGIN * DOTS)
right, below = left + round(PICTURE_WIDE * DOTS), top + round(PICTURE_HIGH * DOTS)
card = paper()

# Where the strips go: old glue, and a thin pencil line for each of them
glue = Image.new("L", (W, H), 0)
ImageDraw.Draw(glue).rectangle((left, top, right, below), fill=70)
card = Image.composite(Image.new("RGB", (W, H), (196, 176, 140)), card, glue.filter(ImageFilter.GaussianBlur(3)))


def pencil(d):
    for i in range(STRIPS + 1):
        x = left + i * (right - left) / STRIPS + random.uniform(-2, 2)
        d.line((x, top - 9, x + random.uniform(-2, 2), below + 9), fill=170, width=2)


def numbers(d):
    for i in range(STRIPS):
        x = left + (i + .5) * (right - left) / STRIPS + random.uniform(-4, 4)
        d.text((x, below + 19 + random.uniform(-2, 2)), str(i + 1), font=font("Poppins/Poppins-Medium.ttf", 8), fill=255, anchor="mm")


def juno(d):
    """Three long wings with solar panels, around a small body."""
    x, y, r = right - 46, below + 106, 44
    for turn in (90, 210, 330):
        a = math.radians(turn)
        ax, ay = math.cos(a), -math.sin(a)
        for part in range(3):
            f, t = r * (.34 + part * .29), r * (.58 + part * .29)
            wide = 9
            d.polygon([(x + ax * f - ay * wide, y + ay * f + ax * wide), (x + ax * t - ay * wide, y + ay * t + ax * wide),
                       (x + ax * t + ay * wide, y + ay * t - ax * wide), (x + ax * f + ay * wide, y + ay * f - ax * wide)], fill=255)
    d.regular_polygon((x, y, 13), 6, fill=255)


card = ink(card, BROWN, .55, pencil)
card = ink(card, BROWN, .85, numbers)
card = ink(card, CORAL, .95, lambda d: d.text((left, below + 106), "JUPITER", font=font("Righteous/Righteous-Regular.ttf", 27), fill=255, anchor="lm"))
card = ink(card, TEAL, .9, lambda d: d.text((right - 104, below + 108), "Photo: Juno", font=font("Poppins/Poppins-Medium.ttf", 13), fill=255, anchor="rm"))
card = ink(card, TEAL, .9, juno)
card.save(os.path.join(HERE, "..", "models", "Photo_Card.jpg"), quality=93)
print("CARD", card.size)
