"""Draws the ink of the stamp that Venera 13 gives: ../images/stamp-venera13.png, white on transparent, 512 x 512 px for 57 x 57 mm.
Run it with: python3 build_stamp.py. It uses the tools of the other passport stamps, so they look like one family."""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "UI", "passport"))
sys.dont_write_bytecode = True
from build_stamps import BIG, MM, around, disc, line, oval
import math


def box(d, x0, y0, x1, y1, fill=255):
    d.rectangle([(28.5 + x0) * MM, (28.5 - y1) * MM, (28.5 + x1) * MM, (28.5 - y0) * MM], fill=fill)


def venera(d):
    """The lander on its ring: coil, hat, ball with one eye, and legs."""
    box(d, -4.2, 5.2, 4.2, 11.6)
    for y in (6.6, 8.4, 10.2):
        line(d, [(-5.2, y), (5.2, y + .5)], .75, 0)
    line(d, [(-11.6, 4.1), (11.6, 4.1)], 1.7)
    disc(d, 0, -2, 7)
    line(d, [(-7.6, -2.6), (-4.2, -2.6)], .7, 0)
    line(d, [(4.2, -2.6), (7.6, -2.6)], .7, 0)
    disc(d, 0, -1.4, 4, 0)
    disc(d, 0, -1.4, 3)
    disc(d, 1, -.5, 1.05, 0)
    for s in (-1, 1):
        line(d, [(s * 5.2, -6.6), (s * 7.6, -11.6)], .95)
        line(d, [(s * 2.4, -8.4), (s * 4, -11.6)], .95)
    line(d, oval(0, -12, 10, 1.3, 0), 1.2)


if __name__ == "__main__":
    picture = Image.new("L", (BIG, BIG), 0)
    d = ImageDraw.Draw(picture)
    disc(d, 0, 0, 27.6, 255, 1.3)
    disc(d, 0, 0, 25.6, 255, .5)
    disc(d, 0, 0, 16.6, 255, .5)
    venera(d)
    around(picture, "VENERA 13", 20.9, 90)
    around(picture, "1982", 21.2, 270, True)
    for side in (-1, 1):
        star = [(side * 21 + (2.1 if i % 2 == 0 else .85) * math.sin(math.pi * i / 5), (2.1 if i % 2 == 0 else .85) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon([((28.5 + x) * MM, (28.5 - y) * MM) for x, y in star], fill=255)
    ink = picture.resize((512, 512), Image.LANCZOS)
    Image.merge("RGBA", [Image.new("L", ink.size, 255)] * 3 + [ink]).save(os.path.join(HERE, "..", "images", "stamp-venera13.png"))
