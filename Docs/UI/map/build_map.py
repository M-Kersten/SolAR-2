"""Draws the ink of the map: images/map-*.png, white on transparent. The colours come from passport.uss.
Every planet has two pictures: a thin outline for a place to go to, and full ink for a place where the player has been. They
are cut so that they still read at 8 mm. Run it with: python3 build_map.py"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BIG = 1024
SMALL = 128


def canvas():
    picture = Image.new("L", (BIG, BIG), 0)
    return picture, ImageDraw.Draw(picture)


def at(x, y):
    """From -10 to 10, Y up."""
    return (10 + x) * BIG / 20, (10 - y) * BIG / 20


def disc(d, x, y, r, fill=255, width=0.0):
    (left, top), (right, bottom) = at(x - r, y + r), at(x + r, y - r)
    if width:
        d.ellipse([left, top, right, bottom], outline=fill, width=round(width * BIG / 20))
    else:
        d.ellipse([left, top, right, bottom], fill=fill)


def line(d, points, width, fill=255):
    points = [at(x, y) for x, y in points]
    r = width * BIG / 40
    d.line(points, fill=fill, width=round(r * 2), joint="curve")
    for x, y in (points[0], points[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def oval(a, b, tilt, start=0, end=360):
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    turn = [math.radians(start + (end - start) * i / 90) for i in range(91)]
    return [(a * math.cos(t) * c - b * math.sin(t) * s, a * math.cos(t) * s + b * math.sin(t) * c) for t in turn]


def inside(picture, r, draw):
    layer, mask = picture.copy(), Image.new("L", picture.size, 0)
    draw(ImageDraw.Draw(layer))
    disc(ImageDraw.Draw(mask), 0, 0, r)
    picture.paste(layer, (0, 0), mask)


def bands(rows):
    return lambda i: [line(i, [(-11, y - .5), (11, y + .5)], w, 0) for y, w in rows]


def waves(rows):
    return lambda i: [line(i, [(x, y + .9 * math.sin(x * .6 + y)) for x in range(-11, 12)], w, 0) for y, w in rows]


def blots(places):
    return lambda i: [disc(i, x, y, r, 0) for x, y, r in places]


# How large the planet is on its picture, and what is left open in the ink
PLANETS = {
    "mercury": (9.2, blots([(-3.4, 3.2, 2.2), (3.6, 1.2, 1.6), (-.6, -4.6, 2), (4.4, -4.6, 1.1), (1.6, 5.8, 1.1)])),
    "venus": (9.2, waves([(5.6, 1.1), (1.8, 1.7), (-2.2, 1.1), (-6, 1.6)])),
    "earth": (9.2, blots([(-5.2, 3.8, 3), (-2.6, 5.6, 2), (-4.6, -1, 1.6), (-2.6, -5.2, 2), (4.2, 4.2, 2.5), (6, 1.6, 2.4), (4.6, -2.6, 2.1), (4.2, -5, 1.4)])),
    "mars": (9.2, lambda i: [line(i, [(-6, 7.4), (-2, 6.2), (2, 6.8), (6, 5.8)], 1.5, 0), line(i, [(-5.4, -2), (-2, -1), (1.6, -1.8), (6, -.8)], 1.8, 0), disc(i, -5, 2.6, 1.5, 0), disc(i, 3, -5.6, 1.2, 0)]),
    "jupiter": (9.4, lambda i: [bands([(6.6, .8), (3.8, 1.7), (.6, .8), (-2.2, 1.9), (-7, 1)])(i), line(i, [(2.6, -3.4), (5.2, -3.4)], 3.4, 0), line(i, [(3, -3.4), (4.8, -3.4)], 1.5)]),
    "saturn": (5.6, bands([(2.6, .8), (-2.6, .8)])),
    "uranus": (6.8, waves([(-2.8, .9)])),
    "neptune": (9.2, lambda i: [waves([(5, 1), (-6, 1)])(i), line(i, [(-3.6, 0), (1.6, .6)], 2.2, 0)]),
}


def planet(name, full):
    size, open_ink = PLANETS[name]
    tilt, wide, narrow = {"saturn": (14, 9.2, 2.7), "uranus": (78, 9.2, 1.9)}.get(name, (0, 0, 0))
    picture, d = canvas()
    disc(d, 0, 0, size)
    inside(picture, size, open_ink)
    disc(ImageDraw.Draw(picture), 0, 0, size, 255, .7)
    if not full:
        # Only the edges of the ink, like a drawing that still has to be filled in
        picture = ImageChops.subtract(picture, picture.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 236 else 0))
        disc(ImageDraw.Draw(picture), 0, 0, size, 255, .75)
    if wide:
        # The ring goes behind the planet at the top, and in front of it at the bottom
        behind, d = canvas()
        line(d, oval(wide, narrow, tilt), .75)
        disc(d, 0, 0, size + .7, 0)
        front = oval(wide, narrow, tilt, 180, 360)
        inside(picture, size + .4, lambda i: line(i, front, 2, 0))
        line(ImageDraw.Draw(picture), front, .75)
        picture = ImageChops.lighter(picture, behind)
    return picture


def sun():
    """Only its right half is on the paper, so it has no face."""
    picture, d = canvas()
    disc(d, 0, 0, 5.4)
    for i in range(32):
        a = math.radians(i * 360 / 32)
        end = 9.7 if i % 2 == 0 else 7.9
        line(d, [(6.4 * math.cos(a), 6.4 * math.sin(a)), (end * math.cos(a), end * math.sin(a))], .42)
    return picture


def pin():
    """You are here."""
    picture, d = canvas()
    d.polygon([at(-5.1, .6), at(5.1, .6), at(0, -9.6)], fill=255)
    disc(d, 0, 3.4, 5.9)
    disc(d, 0, 3.4, 2.4, 0)
    return picture


def arrow():
    """Where to look. It points up, and the page turns it."""
    picture, d = canvas()
    d.polygon([at(0, 9), at(6.4, -7.4), at(0, -3.8), at(-6.4, -7.4)], fill=255)
    return picture


def cloud():
    """While the lookout deck sails."""
    picture, d = canvas()
    for x, y, r in ((-4.9, -1.4, 3.7), (-.8, 1.6, 5.2), (5, -1, 4.1)):
        disc(d, x, y, r)
    line(d, [(-5, -3.3), (5.2, -3.3)], 3.6)
    return picture


def check():
    picture, d = canvas()
    line(d, [(-6.4, -.4), (-2, -5.4), (6.8, 6)], 3.4)
    return picture


def hills(width=212, height=160, scale=5):
    """Lines of equal height, as on a walking map. 106 x 80 mm."""
    dice = random.Random(12)
    bumps = [(dice.uniform(-10, width + 10), dice.uniform(-10, height + 10), dice.uniform(16, 44), dice.uniform(-1, 1)) for _ in range(34)]
    def level(x, y):
        return 3.1 * sum(h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (2 * r * r)) for a, b, r, h in bumps)
    grid = [[level(x, y) for x in range(width + 1)] for y in range(height + 1)]
    picture = Image.new("L", (width * scale, height * scale), 0)
    d = ImageDraw.Draw(picture)
    low, high = math.floor(min(map(min, grid)) * 2), math.ceil(max(map(max, grid)) * 2)
    for step in range(low, high + 1):
        limit = step / 2 + .01
        for y in range(height):
            for x in range(width):
                corners = [(x, y, grid[y][x]), (x + 1, y, grid[y][x + 1]), (x + 1, y + 1, grid[y + 1][x + 1]), (x, y + 1, grid[y + 1][x])]
                cuts = []
                for (ax, ay, a), (bx, by, b) in zip(corners, corners[1:] + corners[:1]):
                    if (a < limit) != (b < limit):
                        t = (limit - a) / (b - a)
                        cuts.append(((ax + (bx - ax) * t) * scale, (ay + (by - ay) * t) * scale))
                for i in range(0, len(cuts) - 1, 2):
                    d.line([cuts[i], cuts[i + 1]], fill=255, width=6 if step % 4 == 0 else 3)
    return picture.resize((530, 400), Image.LANCZOS)


def save(name, picture, size=(SMALL, SMALL)):
    ink = picture.resize(size, Image.LANCZOS) if picture.size != size else picture
    Image.merge("RGBA", [Image.new("L", ink.size, 255)] * 3 + [ink]).save(os.path.join(HERE, "images", f"map-{name}.png"))


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "images"), exist_ok=True)
    for name in PLANETS:
        save(name, planet(name, True))
        save(f"{name}-outline", planet(name, False))
    save("sun", sun(), (256, 256))
    save("pin", pin())
    save("arrow", arrow())
    save("check", check())
    save("cloud", cloud())
    save("hills", hills(), (530, 400))
