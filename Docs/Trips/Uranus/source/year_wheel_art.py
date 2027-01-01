"""Draws the dial of the year wheel at Uranus, and the digits of its counter.   python3 year_wheel_art.py PROJECT OUT
One turn of the wheel is one year on Uranus: 84 of ours. Half of that is day at the pole and half of it is night. Everybody that the player meets
on the trip has a medal at the year in which they flew. PROJECT is the folder of the game: the pictures of them come from Docs/Shop/pictures.
OUT gets YearWheel_Color.png, _Normal.png and _Surface.png (red = occlusion, green = roughness, blue = metal).
The player sees the dial from the front with X to the right. Years go round against the clock, and sunrise (Dec 2007) is at the top."""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

project, out = sys.argv[1:]
SIZE, FINE = 1024, 3
N = SIZE * FINE
RADIUS = .184           # The edge of the picture, in metres
RIM = (.127, .1825)     # Of the dial
MEDALS, MEDAL = .1555, .0212
SUNRISE, YEAR = 2007.93, 84.02
FRIENDS = [("Sputnik1", 1957.76), ("Mariner10", 1974.24), ("Venera13", 1982.17), ("Voyager2", 1986.07), ("Cassini", 2004.50), ("Curiosity", 2012.60), ("Juno", 2016.51)]
SEATS = [100, 122, 162]  # For whoever comes next, in degrees after sunrise
INK, CREAM, CORAL, NIGHT, DAY = (22, 38, 44), (240, 224, 184), (233, 113, 63), (15, 34, 66), (127, 205, 209)

y, x = np.mgrid[0:N, 0:N]
x, y = (x + .5) / N * 2 - 1, 1 - (y + .5) / N * 2
r, around = np.hypot(x, y) * RADIUS, np.degrees(np.arctan2(-x, y)) % 360  # Against the clock from the top, so after sunrise


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def at(turn, radius):
    """The pixel at so many degrees after sunrise"""
    a = math.radians(turn)
    return (1 - math.sin(a) * radius / RADIUS) * N / 2, (1 - math.cos(a) * radius / RADIUS) * N / 2


px = N / 2 / RADIUS  # Pixels in a metre
rng = np.random.default_rng(3)
# --- The enamel: a sky that goes from sunrise over noon to sunset, and then the night
height = np.sin(np.radians(around))
low = np.array([244, 188, 120]) / 255
noon, dusk, night = np.array(DAY) / 255, np.array([70, 104, 150]) / 255, np.array(NIGHT) / 255
colour = np.where((height > 0)[..., None], low + (noon - low) * smooth(.0, .34, height)[..., None], dusk + (night - dusk) * smooth(0, .26, -height)[..., None])
relief = np.zeros((N, N), np.float32)
rough = np.full((N, N), .24, np.float32)
metal = np.zeros((N, N), np.float32)

art = Image.fromarray((np.clip(colour, 0, 1) * 255).astype(np.uint8), "RGB")
draw = ImageDraw.Draw(art)
for _ in range(210):  # Stars in the night half
    turn, radius, size = rng.uniform(186, 354), rng.uniform(RIM[0] + .003, RIM[1] - .003), rng.choice([.0004, .0006, .0010], p=[.6, .3, .1]) * px
    cx, cy = at(turn, radius)
    draw.ellipse((cx - size, cy - size, cx + size, cy + size), fill=(236, 232, 210))
for year in range(84):  # A line for every year of ours, and a longer one for every ten
    turn = (math.ceil(SUNRISE) + year - SUNRISE) / YEAR * 360
    number = math.ceil(SUNRISE) + year
    number -= 84 if number > 2050 else 0
    long, wide = (.0085, .0011) if number % 10 == 0 else (.0048, .0007)
    ink = INK if turn % 360 < 180 else CREAM
    for start, end in ((RIM[1] - long, RIM[1]),):
        draw.line([at(turn, start), at(turn, end)], fill=ink, width=int(wide * px))
for turn in (0, 180):  # Half a sun on the horizon, at sunrise and at sunset
    a = math.radians(turn)
    draw.line([at(turn, RIM[0]), at(turn, RIM[1])], fill=CREAM, width=int(.0016 * px))
    for k in range(7):
        b = (k + .5) / 7 * 180
        cx, cy = at(turn, MEDALS)
        way = math.radians(turn) + math.radians(b if turn == 0 else -b + 180)
        dx, dy = -math.sin(way), -math.cos(way)
        # Beams on the side of the day
        side = 1 if turn == 0 else -1
        along = np.array([-math.cos(a) * side, math.sin(a) * side])
        across = np.array([math.sin(a), math.cos(a)])
        t = math.radians(b)
        ray = along * math.sin(t) + across * math.cos(t)
        draw.line([(cx + ray[0] * .0088 * px, cy + ray[1] * .0088 * px), (cx + ray[0] * .0138 * px, cy + ray[1] * .0138 * px)], fill=CORAL, width=int(.0017 * px))
    disc = Image.new("L", (N, N))
    ImageDraw.Draw(disc).ellipse((cx - .0066 * px, cy - .0066 * px, cx + .0066 * px, cy + .0066 * px), fill=255)
    disc = np.asarray(disc) * ((around < 180) if turn == 0 else (around < 180))
    art.paste(CORAL, mask=Image.fromarray(disc.astype(np.uint8)))
colour = np.asarray(art).astype(np.float32) / 255


def disc_at(turn, radius, soft=1.2):
    cx, cy = at(turn, MEDALS)
    yy, xx = np.mgrid[0:N, 0:N]
    return np.clip((radius * px - np.hypot(xx + .5 - cx, yy + .5 - cy)) / soft + .5, 0, 1), np.hypot(xx + .5 - cx, yy + .5 - cy) / px


BRASS, DARK_BRASS = np.array([201, 152, 63]) / 255, np.array([116, 82, 34]) / 255


def ring(turn, outer, inner):
    """A brass edge with a round top"""
    global colour, relief, rough, metal
    whole, far = disc_at(turn, outer)
    hole, _ = disc_at(turn, inner)
    band = whole * (1 - hole)
    colour = colour * (1 - band[..., None]) + BRASS * band[..., None]
    metal, rough = metal * (1 - band) + band, rough * (1 - band) + .26 * band
    middle, half = (outer + inner) / 2, (outer - inner) / 2
    relief = np.maximum(relief, band * np.sqrt(np.clip(1 - ((far - middle) / half) ** 2, 0, 1)) * .0010)


for name, year in FRIENDS:
    turn = (year - SUNRISE) / YEAR * 360
    # A dark ground, and on it the friend in enamel, as large as it can be
    ground, far = disc_at(turn, MEDAL)
    is_night = turn % 360 > 180
    base = np.array([30, 66, 74]) / 255 if not is_night else np.array([38, 62, 96]) / 255
    light = base[None, None] * (1.25 - .55 * np.clip(far / MEDAL, 0, 1))[..., None]
    colour = colour * (1 - ground[..., None]) + light * ground[..., None]
    picture = Image.open(os.path.join(project, "Docs/Shop/pictures", f"cut-{name}.png")).convert("RGBA")
    picture = picture.crop(picture.getbbox())
    # The antennas may go under the edge, but not the body
    zoom = {"Sputnik1": 1.34, "Mariner10": 1.16, "Cassini": 1.34, "Voyager2": 1.34, "Juno": 1.10, "Curiosity": 1.02, "Venera13": .98}[name]
    shift = {"Sputnik1": (0, -.14), "Voyager2": (.10, .02), "Cassini": (0, .02), "Juno": (0, .06), "Mariner10": (0, .04)}.get(name, (0, 0))
    span = 2 * MEDAL * px * .90 * zoom
    scale = span / math.hypot(*picture.size) * 1.28
    picture = picture.resize((int(picture.width * scale), int(picture.height * scale)), Image.LANCZOS)
    layer = Image.new("RGBA", (int(3 * MEDAL * px),) * 2)
    layer.paste(picture, (int((layer.width - picture.width) / 2 + shift[0] * MEDAL * px), int((layer.height - picture.height) / 2 + shift[1] * MEDAL * px)), picture)
    layer = layer.rotate(turn, Image.BICUBIC)  # Upright when it is at the top
    sheet = Image.new("RGBA", (N, N))
    cx, cy = at(turn, MEDALS)
    sheet.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))
    sheet = np.asarray(sheet).astype(np.float32) / 255
    inside, _ = disc_at(turn, MEDAL * .92)
    cover = sheet[..., 3] * inside
    # Bright and with few steps, or it is only a grey spot from where the player stands
    paint = np.clip((sheet[..., :3] - .10) * 1.42 + .10, 0, 1) ** .82
    colour = colour * (1 - cover[..., None]) + paint * cover[..., None]
    lifted = np.asarray(Image.fromarray((cover * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(FINE * 1.6))).astype(np.float32) / 255
    relief = np.maximum(relief, lifted * .0007)
    ring(turn, MEDAL + .0012, MEDAL * .91)
for turn in SEATS:  # An empty ring with a hole for a pin
    ground, far = disc_at(turn, MEDAL)
    colour = colour * (1 - .32 * ground[..., None])
    relief = relief - ground * .0006
    ring(turn, MEDAL + .0012, MEDAL * .91)
    pin, _ = disc_at(turn, .0019)
    colour = colour * (1 - pin[..., None]) + np.array([.05, .05, .05]) * pin[..., None]
    relief = relief - pin * .001

# --- The counter: white on black, five by two
CELL = (.0315, .0385)
font = ImageFont.truetype(os.path.join(project, "Assets/Art/Fonts/Righteous/Righteous-Regular.ttf"), int(.0345 * px))
digits = Image.fromarray((np.clip(colour, 0, 1) * 255).astype(np.uint8))
draw = ImageDraw.Draw(digits)
for d in range(10):
    left, top = N / 2 + (d % 5 - 2.5) * CELL[0] * px, N / 2 + (d // 5 - 1) * CELL[1] * px
    draw.rectangle((left, top, left + CELL[0] * px, top + CELL[1] * px), fill=(24, 25, 26))
    draw.text((left + CELL[0] * px / 2, top + CELL[1] * px / 2), str(d), font=font, fill=(246, 236, 208), anchor="mm")
colour = np.asarray(digits).astype(np.float32) / 255
inner = (np.abs(x) * RADIUS < 2.5 * CELL[0]) & (np.abs(y) * RADIUS < CELL[1])
rough[inner], metal[inner] = .5, 0

# --- Used by many hands: scratches, dirt along the edges, a few chips
grain = np.asarray(Image.fromarray(rng.integers(0, 255, (N // 6, N // 6), np.uint8)).resize((N, N), Image.BICUBIC).filter(ImageFilter.GaussianBlur(4))).astype(np.float32) / 255
cloud = np.asarray(Image.fromarray(rng.integers(0, 255, (24, 24), np.uint8)).resize((N, N), Image.BICUBIC)).astype(np.float32) / 255
colour = colour * (1 - .12 * smooth(.45, .8, cloud))[..., None] * (1 - .05 * smooth(.35, .75, grain))[..., None]
dirt = np.clip(smooth(RIM[1] - .0022, RIM[1], r) + 1 - smooth(RIM[0], RIM[0] + .0022, r), 0, 1) * (r > RIM[0] - .002)
colour = colour * (1 - .55 * dirt)[..., None]
rough = np.clip(rough + .16 * smooth(.5, .8, cloud) + .3 * dirt, 0, 1)

small = lambda values: values.reshape(SIZE, FINE, SIZE, FINE, -1).mean((1, 3))
os.makedirs(out, exist_ok=True)
Image.fromarray((np.clip(small(colour), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, "YearWheel_Color.png"), optimize=True)
occlusion = 1 - .5 * dirt
Image.fromarray((np.clip(small(np.stack([occlusion, rough, metal], -1)), 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, "YearWheel_Surface.png"), optimize=True)
h = small(relief)[..., 0]
step = 2 * RADIUS / SIZE
gy, gx = np.gradient(h, step)
n = np.stack([-gx, gy, np.ones_like(h)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(os.path.join(out, "YearWheel_Normal.png"), optimize=True)
print("dial", [f"{os.path.getsize(os.path.join(out, 'YearWheel_' + k + '.png')) / 1e6:.2f} MB" for k in ("Color", "Normal", "Surface")])
