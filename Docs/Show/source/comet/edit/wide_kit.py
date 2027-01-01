"""Draws pictures for a lesson in the grainy ink of the travel posters (see Docs/UI/mars-trip/build_paper.py). A picture is a
square of 1000 x 1000 units, and is saved with 1024 pixels. Needs Pillow and numpy."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/Users/merijn.kersten/SolAR-2/Assets/Art/Fonts"
W, H, SHARP = 1920, 1080, 2
SCALE = H * SHARP / 1000
X, Y = np.meshgrid((np.arange(W) + .5) * 1000 / H, (np.arange(H) + .5) * 1000 / H)


def cloud(size, seed):
    """Soft random spots of about `size` pixels, from 0 to 1."""
    noise = np.random.default_rng(seed).standard_normal((H, W))
    f, g = np.fft.fftfreq(H), np.fft.fftfreq(W)
    field = np.fft.ifft2(np.fft.fft2(noise) * np.exp(-2 * (np.pi * size) ** 2 * (g[None] ** 2 + f[:, None] ** 2) / 4)).real
    return np.clip((field - field.mean()) / field.std() * .22 + .5, 0, 1)


def smooth(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def colour(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def curve(points, closed=False, steps=14):
    """A flowing line through all points."""
    n = len(points)
    get = (lambda i: points[i % n]) if closed else (lambda i: points[min(max(i, 0), n - 1)])
    line = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (np.array(get(i + k), float) for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, steps, endpoint=False):
            line.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return line if closed else line + [tuple(points[-1])]


def font(size, name="Poppins/Poppins-Bold"):
    return ImageFont.truetype(os.path.join(FONTS, name + ".ttf"), round(size * SCALE))


class Mask:
    """The place of one ink. Everything that is drawn on it adds up."""

    def __init__(self):
        self.picture = Image.new("L", (W * SHARP, H * SHARP))
        self.draw = ImageDraw.Draw(self.picture)

    def shape(self, points, fill=255):
        self.draw.polygon([(x * SCALE, y * SCALE) for x, y in points], fill=fill)
        return self

    def band(self, points, width):
        """A wide line without corners, such as a river."""
        points = np.array(points, float)
        along = np.gradient(points, axis=0)
        across = np.stack([-along[:, 1], along[:, 0]], 1) / np.hypot(along[:, 0], along[:, 1])[:, None] * width / 2
        return self.shape([*map(tuple, points + across), *map(tuple, (points - across)[::-1])])

    def circle(self, x, y, wide, high=None, fill=255):
        high = high or wide
        self.draw.ellipse([(x - wide) * SCALE, (y - high) * SCALE, (x + wide) * SCALE, (y + high) * SCALE], fill=fill)
        return self

    def line(self, points, width, fill=255):
        points = [(x * SCALE, y * SCALE) for x, y in points]
        self.draw.line(points, fill=fill, width=round(width * SCALE), joint="curve")
        r = width * SCALE / 2
        for x, y in (points[0], points[-1]):
            self.draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)
        return self

    def dashes(self, points, width, dash=26, gap=20):
        """Along a line of short steps, such as one from curve()."""
        length, part = 0, []
        for a, b in zip(points, points[1:]):
            step = math.dist(a, b)
            for k in range(max(1, round(step / 2))):
                t = k / max(1, round(step / 2))
                spot = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                if (length + step * t) % (dash + gap) < dash:
                    part.append(spot)
                elif part:
                    self.line(part, width)
                    part = []
            length += step
        if part:
            self.line(part, width)
        return self

    def arrow(self, points, width, head=2.4):
        self.line(points, width)
        (ax, ay), (bx, by) = points[-2], points[-1]
        size = math.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / size, (by - ay) / size
        w = width * head
        return self.shape([(bx + ux * w * 1.3, by + uy * w * 1.3), (bx - uy * w - ux * w * .4, by + ux * w - uy * w * .4), (bx + uy * w - ux * w * .4, by - ux * w - uy * w * .4)])

    def text(self, words, x, y, size=46, anchor="lm"):
        for i, line in enumerate(words.split("\n")):
            self.draw.text((x * SCALE, (y + i * size * 1.12) * SCALE), line, font=font(size), fill=255, anchor=anchor)
        return self

    def cut(self, other):
        """Leaves out what is on the other one."""
        self.picture = Image.fromarray(np.minimum(np.asarray(self.picture), 255 - np.asarray(other.picture)))
        self.draw = ImageDraw.Draw(self.picture)
        return self

    def within(self, other):
        self.picture = Image.fromarray(np.minimum(np.asarray(self.picture), np.asarray(other.picture)))
        self.draw = ImageDraw.Draw(self.picture)
        return self

    def pixels(self):
        return np.asarray(self.picture.resize((W, H), Image.LANCZOS)) / 255.


class Print:
    MARGIN = 20

    def __init__(self, seed=1, clear=False):
        grain = .62 * cloud(1.3, seed) + .38 * cloud(3.4, seed + 100)
        self.grain = (grain - grain.mean()) / grain.std() * .5
        self.seed = seed
        self.count = 0
        self.bare = [1 - .4 * smooth(cloud(1.2, seed + 300 + i), .82, .96)[..., None] for i in range(4)]
        self.paper = colour("efdcb4") * (.965 + .07 * cloud(2, seed + 200)[..., None])
        self.art = np.zeros((H, W, 3)) if clear else self.paper.copy()
        self.alpha = np.zeros((H, W, 1)) if clear else None

    def ink(self, mask, light, dark, amount=.5, cover=1., hard=.16):
        """`amount` says how dark it is at every place, from 0 to 1. The grain turns that into dots, like a litho stone."""
        self.count += 1
        place = (np.ones((H, W)) if mask is None else mask.pixels())[..., None] * cover
        dots = smooth(amount + self.grain * .42, .5 - hard, .5 + hard)[..., None]
        skip = self.bare[self.count % len(self.bare)]  # Paper that took no ink
        if self.alpha is not None:
            skip = 1.
            self.alpha = self.alpha * (1 - place) + place
        self.art = self.art * (1 - place * skip) + (colour(light) * (1 - dots) + colour(dark) * dots) * place * skip

    def flat(self, mask, code):
        """Words and thin lines: no grain, or they get hard to read."""
        place = mask.pixels()[..., None]
        if self.alpha is not None:
            self.alpha = self.alpha * (1 - place) + place
        self.art = self.art * (1 - place) + colour(code) * place

    def photo(self, path, box=None):
        """A photo keeps its own colours. `box` is the square to use: left, top, right, bottom in pixels."""
        picture = Image.open(path).convert("RGB")
        self.art = np.asarray((picture.crop(box) if box else picture).resize((W, H), Image.LANCZOS)) / 255.

    def save(self, path, box=None):
        a = np.clip(self.art, 0, 1)
        if self.alpha is not None:
            a = np.concatenate([a / np.maximum(self.alpha, 1e-4), self.alpha], 2)
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
        if self.alpha is not None:
            im = im.crop(box or im.getchannel("A").getbbox())
        im.save(path)
        print("WROTE", os.path.basename(path), im.size)


def down(top, bottom):
    return np.clip((Y - top) / (bottom - top), 0, 1)


def shade(x, y, size):
    """Light from the upper left."""
    return np.clip(.42 + ((X - x) * .55 + (Y - y) * .8) / (2.2 * size), 0, 1)


def stone(page, x, y, size, roundness, seed, inks=("d9a06a", "8a4a2c"), flat=.78):
    """`roundness` 0 has just broken off, 1 has rolled for a long time."""
    random = np.random.default_rng(seed)
    count = 7
    angles = (np.arange(count) + random.uniform(-.28, .28, count)) * 2 * math.pi / count
    far = 1 + random.uniform(-.22, .22, count) * (1 - roundness * .6)
    points = [(x + math.cos(a) * r * size, y + math.sin(a) * r * size * flat) for a, r in zip(angles, far)]
    if roundness > .9:
        turn, first = np.linspace(0, 2 * math.pi, 72, endpoint=False), random.uniform(0, 6)
        r = size * (1 + .035 * np.sin(2 * turn + first) + .018 * np.sin(3 * turn + 2 * first))
        outline = [*zip(x + np.cos(turn) * r, y + np.sin(turn) * r * flat)]
    else:
        outline = points
        for _ in range(4 if roundness > 0 else 0):  # Takes off the corners, a bit more every time
            cut = .12 + .14 * roundness
            outline = [tuple(p[k] + (q[k] - p[k]) * t for k in (0, 1)) for p, q in zip(outline, outline[1:] + outline[:1]) for t in (cut, 1 - cut)]
    whole = Mask().shape(outline)
    page.ink(whole, *inks, shade(x, y, size))
    if roundness < .9:  # The flat sides where it broke
        top = (x - size * .12, y - size * flat * .22)
        for i, (p, q) in enumerate(zip(points, points[1:] + points[:1])):
            tone = .5 + .5 * math.sin(math.atan2((p[1] + q[1]) / 2 - y, (p[0] + q[0]) / 2 - x) - .75)
            page.ink(Mask().shape([p, q, top]).within(whole), *inks, .1 + .85 * tone, cover=.85 * (1 - roundness * .75))
    return outline
