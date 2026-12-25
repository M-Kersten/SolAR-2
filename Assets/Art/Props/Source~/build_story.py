"""Draws the pictures on the story page of the passport: Textures/Story_*.png, white on transparent. The colours come from the
style sheets. A portrait is a photo of the 3D model (in Portraits/) as a print in one ink: the dark parts are ink, the light
parts are paper. Run it with: python3 build_story.py (needs Pillow)."""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Textures")
SHARP = 4  # Draws larger and then makes it smaller, for smooth edges
ROUND = 128  # Dots, for a portrait in a circle
LARGE = 192  # Beside the question

# Less than 1 makes the greys lighter, so a dark model doesn't become one black spot
GREYS = {"Sputnik1": .55, "Curiosity": .62, "Venera13": .55, "Mariner10": .55, "Juno": .86, "Cassini": 2.3, "Voyager2": .62, "Wubbo": .75}


def ink(who, size):
    photo = Image.open(os.path.join(HERE, "Portraits", f"{who}.png")).convert("RGBA").resize((size * 2, size * 2), Image.LANCZOS)
    shape = photo.split()[3]
    grey = ImageOps.autocontrast(photo.convert("L"), mask=shape.point(lambda a: 255 if a > 200 else 0), cutoff=(1, 4))
    grey = grey.filter(ImageFilter.UnsharpMask(max(2, size // 30), 130, 0))
    grey = grey.point(lambda v: int(255 * min(1, (v / 255) ** GREYS[who] * 1.04)))
    lines = ImageOps.invert(grey).point(lambda v: min(255, int(v * 1.12)))
    return ImageChops.multiply(lines, shape).resize((size, size), Image.LANCZOS)


def disc(size):
    picture = Image.new("L", (size * SHARP, size * SHARP), 0)
    ImageDraw.Draw(picture).ellipse([0, 0, size * SHARP - 1, size * SHARP - 1], fill=255)
    return picture.resize((size, size), Image.LANCZOS)


def pencil(width, height, dots_per_mm):
    """A circle by hand, one and a bit times around."""
    mm = dots_per_mm * SHARP
    picture = Image.new("L", (round(width * mm), round(height * mm)), 0)
    pen = ImageDraw.Draw(picture)
    random.seed(5)
    steps = 220
    points = []
    for step in range(steps):
        time = step / (steps - 1)
        angle = -2.2 + time * 2 * math.pi * 1.13
        reach = 1 + .04 * math.sin(angle * 2 + 1) + .055 * (time - .5)
        points.append(((width / 2 + math.cos(angle) * 8.7 * reach) * mm, (height / 2 + math.sin(angle) * 7.7 * reach) * mm))
    for step in range(steps - 1):
        radius = (.36 + .11 * math.sin(step * .07)) * mm
        (x, y) = points[step]
        pen.line([points[step], points[step + 1]], fill=240, width=round(2 * radius))
        pen.ellipse([x - radius, y - radius, x + radius, y + radius], fill=240)
    return picture.resize((round(width * dots_per_mm), round(height * dots_per_mm)), Image.LANCZOS)


def save(alpha, name):
    white = Image.new("L", alpha.size, 255)
    Image.merge("RGBA", (white, white, white, alpha)).save(os.path.join(OUT, f"Story_{name}.png"), optimize=True)


for robot in GREYS:
    if robot != "Wubbo":
        save(ImageChops.multiply(ink(robot, ROUND), disc(ROUND)), robot)
save(ink("Sputnik1", LARGE), "Asker")
save(ink("Wubbo", LARGE), "FirstAsker")
save(pencil(20, 18, 12), "Pencil")
