"""Draws what build_options.py puts on screens: the words in LEDs, the eyes, and Mars with its two layers in one picture.

    python3 draw_words.py <folder>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "temp")
os.makedirs(OUT, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
POPPINS = os.path.join(ROOT, "Assets/Art/Fonts/Poppins/Poppins-Bold.ttf")
LED = 14                                                                            # pixels per LED


def grid(columns, rows, half=.22, soft=.19):
    """How much of every pixel its LED covers, the same rounded square as MascotLed.hlsl."""
    y, x = np.mgrid[0:rows * LED, 0:columns * LED]
    corner = np.abs(np.stack([(x + .5) / LED % 1 - .5, (y + .5) / LED % 1 - .5])) - half
    edge = np.hypot(*np.maximum(corner, 0)) + np.minimum(corner.max(0), 0) - soft
    return np.clip(.5 - edge * LED, 0, 1)


def grow(values):
    return np.kron(values, np.ones((LED, LED)))


def save(name, rgb):
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, name))


def leds():
    columns, rows, strip = 168, 64, 5
    lines = ["Shall we visit", "the rover", "Curiosity?"]
    font = ImageFont.truetype(POPPINS, 20)
    page = Image.new("L", (columns, rows))
    pen = ImageDraw.Draw(page)
    for i, line in enumerate(lines):
        pen.text((10, 11 + i * 21), line, 255, font, anchor="lm")
    level = np.array(page) / 255.
    on = grow(np.clip(level * 1.15, 0, 1))[..., None] * grid(columns, rows)[..., None]
    sand, base = np.array([.98, .82, .56]), np.array([.020, .050, .055])
    glow = on * sand + (grid(columns, rows)[..., None] * .012)
    colour = np.ones_like(glow) * base
    # Solar cells along both edges: the back of the sheet makes its electricity
    cells = np.zeros((strip * LED, columns * LED, 3)) + np.array([.055, .085, .230])
    cy, cx = np.mgrid[0:strip * LED, 0:columns * LED]
    lines_ = (cx % (LED * 7) < 3) | (cy < 4) | (cy >= strip * LED - 4)
    cells[(cx % (LED * 7)) % 24 < 1] = (.16, .19, .36)
    cells[lines_] = (.62, .50, .30)
    save("leds_color.png", np.concatenate([cells, colour, cells]))
    save("leds_glow.png", np.concatenate([cells * 0, glow, cells * 0]))


def face():
    columns, rows = 64, 48
    y, x = np.mgrid[0:rows, 0:columns]
    x, y = x + .5 - columns / 2, rows / 2 - y - .5
    on = np.zeros((rows, columns))
    for middle in (-10.4, 10.4):
        a, b = (x - middle) / 5.8, y / 7.8
        inside = np.clip((1 - np.hypot(a, b)) * 5 + .5, 0, 1)
        on = np.maximum(on, inside)
    glow = (grow(on) * (grid(columns, rows) * .85 + .15))[..., None] * np.array([.42, .90, 1.])
    save("face.png", glow)


def mars():
    folder = os.path.join(ROOT, "Docs/Planets/pictures")
    far, near = (np.array(Image.open(f"{folder}/mars_{n}.jpg")).astype(float) for n in ("far", "near"))
    hole = Image.fromarray(((far.max(-1) < 12) * 255).astype(np.uint8)).reduce(2)
    hole = hole.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1)).resize((far.shape[1], far.shape[0]))
    share = np.array(hole)[..., None] / 255.
    Image.fromarray((far * (1 - share) + near * share).astype(np.uint8)).save(os.path.join(OUT, "mars.jpg"), quality=93)


leds()
face()
mars()
