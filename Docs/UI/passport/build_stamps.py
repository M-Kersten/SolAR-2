"""Draws the ink of the ten stamps: images/stamp-*.png, white on transparent, 512 x 512 px for 57 x 57 mm.
Run it with: python3 build_stamps.py. The colour and the wear come from the material. The words are names of spacecraft and years,
so they stay the same in every language."""
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "..", "Assets", "Art", "Fonts")
BIG = 2048
MM = BIG / 57
TITLE = ImageFont.truetype(os.path.join(FONTS, "Righteous", "Righteous-Regular.ttf"), round(6.6 * MM))


def disc(d, x, y, r, fill=255, width=0):
    box = [(28.5 + x - r) * MM, (28.5 - y - r) * MM, (28.5 + x + r) * MM, (28.5 - y + r) * MM]
    d.ellipse(box, outline=fill, width=round(width * MM)) if width else d.ellipse(box, fill=fill)


def line(d, points, width, fill=255):
    points = [((28.5 + x) * MM, (28.5 - y) * MM) for x, y in points]
    d.line(points, fill=fill, width=round(width * MM), joint="curve")
    r = width * MM / 2
    for x, y in (points[0], points[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def around(picture, text, radius, middle, below=False):
    """Letters along the rim. `middle` is the angle of the middle of the word, 90 is the top."""
    widths = [TITLE.getlength(c) + .5 * MM for c in text]
    turn = [w / MM / radius for w in widths]
    a = math.radians(middle) + (-1 if below else 1) * sum(turn) / 2
    for c, t in zip(text, turn):
        a += (1 if below else -1) * t / 2
        letter = Image.new("L", (round(12 * MM),) * 2, 0)
        ImageDraw.Draw(letter).text((6 * MM, 6 * MM), c, 255, TITLE, "mm")
        letter = letter.rotate(math.degrees(a) + (90 if below else -90), Image.BICUBIC)
        x, y = 28.5 + radius * math.cos(a), 28.5 - radius * math.sin(a)
        picture.paste(255, (round((x - 6) * MM), round((y - 6) * MM)), letter)
        a += (1 if below else -1) * t / 2


def oval(cx, cy, a, b, tilt, start=0, end=360):
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    turn = [math.radians(start + (end - start) * i / 90) for i in range(91)]
    return [(cx + a * math.cos(t) * c - b * math.sin(t) * s, cy + a * math.cos(t) * s + b * math.sin(t) * c) for t in turn]


def egg(d, points, fill=255):
    d.polygon([((28.5 + x) * MM, (28.5 - y) * MM) for x, y in points], fill=fill)


def inside(picture, x, y, r, draw):
    """Draws only within a disc."""
    layer, mask = picture.copy(), Image.new("L", picture.size, 0)
    draw(ImageDraw.Draw(layer))
    disc(ImageDraw.Draw(mask), x, y, r)
    picture.paste(layer, (0, 0), mask)


def earth(p, d):
    disc(d, 0, -1.5, 8.5)
    land = ((-5.4, 2.6, 2.6), (-3.2, 4.4, 1.8), (-6, -.4, 1.5), (-3.6, -5, 1.7), (-3, -7, 1.2), (3.6, 3.4, 2), (5.6, 1.4, 2.2), (3.4, .4, 1.4), (4.4, -2.6, 1.7), (4, -5, 1.1))
    inside(p, 0, -1.5, 8.5, lambda i: [disc(i, x, y, r, 0) for x, y, r in land])
    line(d, oval(0, -1.5, 13.2, 4.6, 24, 160, 385), .7)
    disc(d, 8.6, 8.4, 2)
    for x, y in ((-1.5, 13), (3.5, 13.2), (1, 10.4), (0, 8)):
        line(d, [(8, 8.6), (x, y - .6)], .55)


def moon(p, d):
    disc(d, 0, 0, 11)
    disc(d, 5, 2.6, 9.4, 0)
    for x, y, r in ((-7, 1, 1.5), (-5.5, -5, 1.1), (-7.6, -2.6, .7)):
        disc(d, x, y, r, 0)
    for i in range(5):  # A boot print
        line(d, [(2.2, 4.4 - i * 2.3), (6.4, 4.4 - i * 2.3)], 1.15)
    line(d, [(3, 6.6), (5.6, 6.6)], 1.15)


def mars(p, d):
    disc(d, -.5, -1, 9.6)
    canyon = [(-4.6, -2.4), (-2, -1.6), (.6, -2.2), (3.4, -1.5), (6, -2.6)]
    inside(p, -.5, -1, 9.6, lambda i: [line(i, [(-6, 7.6), (-2, 6.6), (1, 7.2), (5, 6.4)], 1, 0), line(i, canyon, 1.3, 0),
                                       disc(i, -7.4, 2.6, 1.3, 0), *[disc(i, -5 + k * 1.5, .6 + k * 1.5, .7, 0) for k in range(3)]])
    disc(d, 10.4, 6.4, 1.5)
    disc(d, -11.4, -7.4, 1)


def venus(p, d):
    disc(d, 0, 0, 10.6)
    waves = [[(x, y + 1.1 * math.sin(x * .55 + y)) for x in range(-12, 13)] for y in (6.4, 3, -.6, -4, -7.4)]
    inside(p, 0, 0, 10.6, lambda i: [line(i, w, n, 0) for w, n in zip(waves, (.8, 1.2, .8, 1.3, .8))])


def mercury(p, d):
    disc(d, 2.4, -2.2, 7.6)
    for x, y, r in ((0, .4, 1.8), (5.4, -.8, 1.2), (1.6, -5.6, 1.5), (5.8, -5.6, .8), (4, 2.4, .8)):
        disc(d, x, y, r, 0)
    inside(p, 0, 0, 16.6, lambda i: disc(i, -12.6, 11.4, 6.4))
    for a in (-85, -64, -21, 0):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        line(d, [(-12.6 + 7.9 * c, 11.4 + 7.9 * s), (-12.6 + 10 * c, 11.4 + 10 * s)], .8)


def jupiter(p, d):
    disc(d, 0, 0, 12)
    inside(p, 0, 0, 12, lambda i: [line(i, [(-13, y), (13, y + .3)], w, 0) for y, w in ((8.4, .7), (5.6, 1.6), (1.6, .7), (-1.4, 1.8), (-8.6, .9))])
    line(d, oval(4.2, -4.6, 3, 1.7, 0), 2.6, 0)
    line(d, oval(4.2, -4.6, 1.8, .7, 0), 1.1)


def saturn(p, d):
    disc(d, 0, 0, 7.6)
    inside(p, 0, 0, 7.6, lambda i: [line(i, [(-9, y - 1.4), (9, y + 1.8)], .8, 0) for y in (4, -4.2)])
    line(d, oval(0, 0, 14, 4, 16, 162, 378), 3.6, 0)
    line(d, oval(0, 0, 14.4, 4.3, 16, 156, 384), 1.1)
    line(d, oval(0, 0, 11.6, 3, 16, 150, 390), 1.1)


def uranus(p, d):
    """It lies on its side, and so do its rings."""
    disc(d, 0, 0, 9)
    for a, b, wide in ((3.6, 14.4, 1), (2.7, 12.3, .5)):
        line(d, oval(0, 0, a, b, 14, 90, 270), wide)
    egg(d, oval(0, 0, 5.1, 15.3, 14, -90, 90) + oval(0, 0, 1.2, 11.4, 14, 90, -90), 0)
    for a, b, wide in ((3.6, 14.4, 1), (2.7, 12.3, .5)):
        line(d, oval(0, 0, a, b, 14, -90, 90), wide)


def neptune(p, d):
    """With its dark storm, and the moon that goes the wrong way."""
    disc(d, -1.4, -.8, 11)
    band = lambda y, start, end: [(x / 4, y + .022 * (x / 4 + 1.4) ** 2 + .28 * math.sin(x * .3)) for x in range(start * 4, end * 4 + 1)]
    inside(p, -1.4, -.8, 11, lambda i: [line(i, band(6.2, -13, 11), .9, 0), line(i, band(3.2, -4, 11), .7, 0), line(i, band(-8.8, -13, 11), 1.3, 0),
                                        egg(i, oval(-3.4, -2.6, 3.65, 2.05, -4), 0), line(i, oval(-3.4, -2.8, 5.2, 3, -4, 205, 335)[::9], .8, 0), line(i, band(-2.4, 4, 11), .9, 0)])
    disc(d, 11.6, 8.6, 2)
    line(d, oval(-1.4, -.8, 16.1, 15.4, 0, 47, 57)[::9], .7)
    line(d, oval(-1.4, -.8, 16.1, 15.4, 0, 0, 25)[::9], .7)


def far(p, d):
    disc(d, -5.2, 3, 6.4)
    line(d, oval(-5.2, 3, 2.5, 9.6, 12, 100, 260), .8)
    line(d, oval(-5.2, 3, 2.5, 9.6, 12, -90, 90), 1.7, 0)
    line(d, oval(-5.2, 3, 2.5, 9.6, 12, -90, 90), .8)
    disc(d, 7, -4.4, 5.6)
    inside(p, 7, -4.4, 5.6, lambda i: [line(i, [(1, y), (13, y + 1.6)], w, 0) for y, w in ((-3.2, .8), (-5.6, 1.4), (-8, .7))])


STAMPS = {"earth": (earth, "SPUTNIK 1", "1957"), "moon": (moon, "APOLLO 11", "1969"), "mars": (mars, "MARINER 4", "1965"), "venus": (venus, "MARINER 2", "1962"),
          "mercury": (mercury, "MARINER 10", "1974"), "jupiter": (jupiter, "PIONEER 10", "1973"), "saturn": (saturn, "PIONEER 11", "1979"),
          "uranus": (uranus, "VOYAGER 2", "1986"), "neptune": (neptune, "VOYAGER 2", "1989"),
          # For one page about both, as the passport had it first
          "far": (far, "VOYAGER 2", "1986 & 1989")}
if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "images"), exist_ok=True)
    for name, (draw, craft, year) in STAMPS.items():
        picture = Image.new("L", (BIG, BIG), 0)
        d = ImageDraw.Draw(picture)
        disc(d, 0, 0, 27.6, 255, 1.3)
        disc(d, 0, 0, 25.6, 255, .5)
        disc(d, 0, 0, 16.6, 255, .5)
        draw(picture, d)
        around(picture, craft, 20.9, 90)
        around(picture, year, 21.2, 270, True)
        for side in (-1, 1):
            star = [(side * 21 + (2.1 if i % 2 == 0 else .85) * math.sin(math.pi * i / 5), (2.1 if i % 2 == 0 else .85) * math.cos(math.pi * i / 5)) for i in range(10)]
            d.polygon([((28.5 + x) * MM, (28.5 - y) * MM) for x, y in star], fill=255)
        ink = picture.resize((512, 512), Image.LANCZOS)
        Image.merge("RGBA", [Image.new("L", ink.size, 255)] * 3 + [ink]).save(os.path.join(HERE, "images", f"stamp-{name}.png"))
