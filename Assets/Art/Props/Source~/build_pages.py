"""Draws the lines on the pages of the passport and the emblem on its cover: Textures/Page_*.png and Textures/Passport_Cover.png,
white on transparent. The colours come from the style sheets. Run it with: python3 build_pages.py (needs Pillow)."""
import math
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Textures")
SHARP = 4  # Draws larger and then makes it smaller, for smooth edges


class Sheet:
    """Measures in millimetres, from the top left corner."""

    def __init__(self, width, height, dots_per_mm):
        self.size = (round(width * dots_per_mm), round(height * dots_per_mm))
        self.mm = dots_per_mm * SHARP
        self.picture = Image.new("L", [s * SHARP for s in self.size], 0)
        self.pen = ImageDraw.Draw(self.picture)

    def dot(self, x, y, radius):
        self.pen.ellipse([(x - radius) * self.mm, (y - radius) * self.mm, (x + radius) * self.mm, (y + radius) * self.mm], fill=255)

    def line(self, points, width):
        """With round ends."""
        self.pen.line([(x * self.mm, y * self.mm) for x, y in points], fill=255, width=max(1, round(width * self.mm)), joint="curve")
        for x, y in (points[0], points[-1]):
            self.dot(x, y, width / 2)

    def save(self, name):
        ink = self.picture.resize(self.size, Image.LANCZOS)
        Image.merge("RGBA", [Image.new("L", ink.size, 255)] * 3 + [ink]).save(os.path.join(OUT, name + ".png"))
        print("WROTE", name, ink.size)


def oval(x, y, wide, high, tilt, start, end, steps=60):
    points = []
    for i in range(steps + 1):
        a = start + (end - start) * i / steps
        px, py = wide * math.cos(a), high * math.sin(a)
        points.append((x + px * math.cos(tilt) - py * math.sin(tilt), y + px * math.sin(tilt) + py * math.cos(tilt)))
    return points


# The size of a page on the sheet with all pages is 4.4 dots per mm
waves = Sheet(116, 154, 4.4)
for k in range(13):
    waves.line([(x / 2, 82 + math.sin(x / 2 / 15 + k * .55) * 54 * math.cos(k / 13 * math.pi)) for x in range(12, 221)], .35)
waves.save("Page_Waves")

circle = Sheet(56, 56, 4.4)
DOTS = 53
for i in range(DOTS):
    circle.dot(28 + 26 * math.cos(2 * math.pi * i / DOTS), 28 + 26 * math.sin(2 * math.pi * i / DOTS), .5)
circle.save("Page_Circle")

dots = Sheet(46, 9.35, 4.4)
for i in range(17):
    dots.dot(2 + i * 2.6, 6.3, .55)
dots.save("Page_Dots")

arrow = Sheet(16, 13, 4.4)
arrow.line([(2, 6.5), (14, 6.5)], 1.7)
arrow.line([(9.5, 2), (14, 6.5), (9.5, 11)], 1.7)
arrow.save("Page_Arrow")

cover = Sheet(112, 158, 4)
for inside, width in ((5, 1.3), (8, .6)):
    left, right, top, bottom = inside, 112 - inside, inside, 158 - inside
    cover.line([(left, top), (right, top), (right, bottom), (left, bottom), (left, top)], width)
cover.line(oval(56, 64, 21, 21, 0, 0, 2 * math.pi), 2)
for start, end in ((.28, math.pi - .28), (math.pi + .62, 2 * math.pi - .62)):  # In front of the planet and behind it
    cover.line(oval(56, 64, 38, 10, -.35, start, end), 2.4)
for x, y, radius in ((24, 34, 1.4), (88, 90, 1.2), (84, 32, 1.8), (28, 96, 1)):
    cover.dot(x, y, radius)
cover.save("Passport_Cover")
