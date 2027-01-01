"""Paints the golden record of Voyager for the game "Can you hear me?": on the left half its cover, with the drawings that tell
whoever finds it how to play it, and on the right half the back, which is empty.
   python3 paint_record.py
It writes ../models/Record_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
What is right: which drawings are where, the directions of the fourteen pulsars and of the middle of the galaxy, and the binary
number for the time that hydrogen needs, which the record uses as its clock. The numbers along the pulsars are only marks here."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "models")
SIZE = 1024
FINE = 4  # Drawn this much larger, for smooth lines
SCALE = SIZE * FINE / 2.04  # From the middle to the edge is 1
RADIUS_MM = 150
# Directions seen from the sun, in degrees from the middle of the galaxy
PULSARS = (342.6, 313.9, 302.1, 263.6, 228.9, 197.0, 184.6, 183.9, 145.0, 98.4, 68.1, 52.4, 47.4, 14.1)
rng = np.random.default_rng(1977)


# --- The drawings, as lines that are cut in the gold -------------------------------------------------------------------------
sheet = Image.new("L", (SIZE * FINE, SIZE * FINE), 0)
pen = ImageDraw.Draw(sheet)


def at(x, y):
    """From the middle of the record, up is y."""
    return SIZE * FINE / 2 + x * SCALE, SIZE * FINE / 2 - y * SCALE


def line(points, wide=.0072):
    pen.line([at(*p) for p in points], fill=255, width=max(1, round(wide * SCALE)), joint="curve")


def circle(x, y, radius, wide=.0072):
    line([(x + radius * math.cos(a), y + radius * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 181)], wide)


def dot(x, y, radius):
    (a, b), r = at(x, y), radius * SCALE
    pen.ellipse((a - r, b - r, a + r, b + r), fill=255)


def number(x, y, digits, step=.022, along=(1, 0), tall=.026):
    """Binary: a small line across is a one, a small line along is a zero."""
    across = (-along[1], along[0])
    for i, digit in enumerate(digits):
        mx, my = x + along[0] * step * i, y + along[1] * step * i
        way, half = (across, tall / 2) if digit == "1" else (along, step * .33)
        line([(mx - way[0] * half, my - way[1] * half), (mx + way[0] * half, my + way[1] * half)], .0056)


# At the top on the left: the record seen from above, with the needle, and from the side
circle(-.36, .44, .235)
circle(-.36, .44, .075, .0056)
dot(-.36, .44, .011)
number(-.36 - .286 * math.cos(.5), .44 + .286 * math.sin(.5), "1", along=(math.cos(2), math.sin(2)))
for i, digit in enumerate("100110000110010000000000000000000"):
    a = math.radians(148 - i * 7.6)
    number(-.36 + .272 * math.cos(a), .44 + .272 * math.sin(a), digit, .024, (math.sin(a), -math.cos(a)), .024)
line([(-.645, .40), (-.596, .40), (-.596, .47), (-.560, .47), (-.560, .40), (-.596, .40)])
line([(-.645, .47), (-.596, .47)])
line([(-.600, .105), (-.120, .105), (-.120, .080), (-.600, .080), (-.600, .105)], .0060)
line([(-.375, .105), (-.375, .150), (-.345, .150), (-.345, .105)], .0060)
line([(-.360, .150), (-.360, .178)], .0060)
number(-.590, .045, "101101001100000000000000000000", .0165, tall=.022)

# At the top on the right: how the needle makes a picture. The first picture is a circle, so the finder knows it went well
wave = np.linspace(0, 1, 240)
line([(.155 + .43 * t, .690 + .034 * math.sin(t * 36) * (.35 + .65 * abs(math.sin(t * 7.1))) + (.05 if .47 < t < .52 else 0)) for t in wave], .0060)
for x, digits in ((.17, "1"), (.36, "10"), (.52, "11")):
    number(x, .622, digits)
line([(.155, .650), (.585, .650)], .0045)
line([(.17, .575), (.62, .575), (.62, .375), (.17, .375), (.17, .575)])
for i in range(11):
    x = .195 + .040 * i
    line([(x, .560), (x, .390)] if i % 2 == 0 else [(x, .545), (x, .405)], .0042)
number(.660, .565, "1001000000", .020, (0, -1), .024)
line([(.27, .325), (.52, .325), (.52, .055), (.27, .055), (.27, .325)])
circle(.395, .190, .088)

# At the bottom on the left: where the sun is, between fourteen pulsars
middle = (-.235, -.345)
line([middle, (.525, middle[1])], .0056)
for i, degrees in enumerate(PULSARS):
    a = math.radians(degrees)
    far = .19 + .20 * rng.random()
    reach = math.sqrt(max(0, .86 ** 2 - (middle[0] * math.sin(a) - middle[1] * math.cos(a)) ** 2)) - (middle[0] * math.cos(a) + middle[1] * math.sin(a))
    far = min(far * (1.25 if 100 < degrees < 260 else 1), reach * .94)
    way = (math.cos(a), math.sin(a))
    line([(middle[0] + way[0] * .012, middle[1] + way[1] * .012), (middle[0] + way[0] * far, middle[1] + way[1] * far)], .0052)
    count = int(far / .017) - 5
    number(middle[0] + way[0] * .075, middle[1] + way[1] * .075, "".join(rng.choice(["0", "1"], max(count, 2))), .017, way, .017)

# At the bottom on the right: hydrogen, and the time that its change takes is the clock of the record
for x in (.300, .520):
    circle(x, -.585, .073)
    dot(x, -.585, .009)
    dot(x, -.658, .009)
line([(.300, -.585), (.300, -.545)], .0052)
line([(.520, -.585), (.520, -.625)], .0052)
line([(.373, -.585), (.447, -.585)], .0060)
number(.410, -.625, "1")

cut = np.asarray(sheet.resize((SIZE, SIZE), Image.LANCZOS), np.float32) / 255


# --- Gold --------------------------------------------------------------------------------------------------------------------
def soft(field, radius):
    """Blurs a picture, whatever its numbers are."""
    reach = int(radius * 3) + 1
    weights = np.exp(-.5 * (np.arange(-reach, reach + 1) / radius) ** 2)
    weights /= weights.sum()
    for axis in (0, 1):
        field = sum(w * np.roll(field, i - reach, axis) for i, w in enumerate(weights)).astype(np.float32)
    return field


def clouds(scale, seed, steps=5):
    """Soft spots of all sizes, from 0 to 1."""
    random, total, weight = np.random.default_rng(seed), np.zeros((SIZE, SIZE), np.float32), 0
    for i in range(steps):
        count = max(2, int(scale * 2 ** i))
        grid = Image.fromarray(random.random((count + 1, count + 1)).astype(np.float32), "F").resize((SIZE, SIZE), Image.BICUBIC)
        total += np.asarray(grid, np.float32) * .55 ** i
        weight += .55 ** i
    total /= weight
    return np.clip((total - .5) * 1.9 + .5, 0, 1)


def scratches(count, seed, longest):
    """Thin lines, from everything that touched it before it left."""
    random = np.random.default_rng(seed)
    picture = Image.new("L", (SIZE * 2, SIZE * 2), 0)
    draw = ImageDraw.Draw(picture)
    for _ in range(count):
        x, y, a, long = random.random() * SIZE * 2, random.random() * SIZE * 2, random.random() * 6.28, random.random() ** 2 * longest * SIZE * 2
        bend = random.normal(0, .12)
        points = [(x + math.cos(a + bend * t) * long * t, y + math.sin(a + bend * t) * long * t) for t in np.linspace(0, 1, 9)]
        draw.line(points, fill=int(40 + 150 * random.random()), width=1 if random.random() < .8 else 2)
    return np.asarray(picture.resize((SIZE, SIZE), Image.LANCZOS), np.float32) / 255


def side(seed, drawing):
    y, x = np.mgrid[0:SIZE, 0:SIZE].astype(np.float32)
    far = np.hypot((x + .5) / SIZE * 2.04 - 1.02, (y + .5) / SIZE * 2.04 - 1.02)
    spots, patches, lines = clouds(9, seed), clouds(3, seed + 1, 3), scratches(150, seed + 2, .22)
    rim = np.clip(1 - np.abs(far - .955) / .0050, 0, 1)  # A line all around, near the edge
    groove = np.clip(drawing * (far < .94) + rim, 0, 1)
    dirt = np.clip(soft(groove, 2.2) * 1.5 + np.clip((far - .955) / .03, 0, 1) * .5 + np.clip(spots - .70, 0, 1) * .35, 0, 1)
    worn = np.clip((far - .962) / .012, 0, 1) * .5
    gold, deep, light = np.array([.945, .770, .400]), np.array([.430, .300, .135]), np.array([1., .92, .70])
    rings = np.sin(far * 900 + 5 * spots) * .5 + .5  # From the lathe that it was turned on
    tone = (.90 + .13 * patches - .09 * spots + .035 * rings)[..., None]
    colour = gold * tone
    colour = colour * (1 - .62 * dirt[..., None]) + deep * (.62 * dirt[..., None])
    colour = colour * (1 - .86 * groove[..., None]) + np.array([.150, .092, .040]) * (.86 * groove[..., None])
    colour = colour + (light - colour) * (.30 * lines + worn)[..., None] * (1 - groove[..., None])
    rough = np.clip(.20 + .10 * spots + .05 * rings + .22 * dirt + .30 * groove + .12 * lines, .12, .9)
    metal = np.clip(1 - .55 * groove - .22 * dirt, 0, 1)
    height = -soft(groove, .9) * 1.0 - lines * .05 + soft(rng.normal(0, 1, (SIZE, SIZE)).astype(np.float32), 1.3) * .035 + patches * .7 + rings * .035
    ny, nx = np.gradient(height)
    normal = np.dstack([-nx * 1.7, ny * 1.7, np.ones_like(nx)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    return np.clip(colour, 0, 1), np.dstack([1 - .55 * groove, rough, metal]), normal * .5 + .5


os.makedirs(OUT, exist_ok=True)
sides = [side(3, cut), side(23, np.zeros_like(cut))]
for name, both in zip(("Color", "Surface", "Normal"), zip(*sides)):
    Image.fromarray((np.hstack(both) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, f"Record_{name}.png"))
print("PAINTED")
