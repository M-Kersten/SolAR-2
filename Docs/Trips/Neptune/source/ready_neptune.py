"""Makes the paintings of the places at Neptune ready for the game.

    python3 ready_neptune.py PAINTED READY gale|giant|triton|dark|last_day

PAINTED has what the painters made: gale.ppm, storm.ppm and what belongs to them (paint_neptune.cpp), stars.ppm (paint_space.cpp), and a folder Triton
(stop_triton.py). READY gets the pictures for Unity, and light.txt: the light that comes from all sides, for everybody who is there. The dark and the last day
use what Triton made, so do that one first."""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
Image.MAX_IMAGE_PIXELS = None
PAINTED, READY, WHAT = sys.argv[1], sys.argv[2], sys.argv[3]
# The Sun is thirty times as far away as from us: a point that still blinds you
SUNLIGHT = np.array([1, .965, .90])


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def printed(c):
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def painted(name):
    return os.path.join(PAINTED, name)


def ready(name):
    return os.path.join(READY, name)


def small(picture):
    return linear(np.asarray(picture.convert("RGB").resize((1024, 512), Image.BOX)).astype(float) / 255)


def angles(high, wide):
    return (.5 - (np.arange(high) + .5) / high) * np.pi, ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi


def way(yaw, pitch):
    yaw, pitch = np.radians([yaw, pitch])
    return np.array([np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)])


def light_of(name, colour, *things):
    """Things are round and bright, and hang in the sky without being painted: yaw, pitch, radius in degrees, and their light"""
    up, around = angles(*colour.shape[:2])
    ways = np.stack([np.cos(up)[:, None] * np.sin(around), np.repeat(np.sin(up)[:, None], len(around), 1), np.cos(up)[:, None] * np.cos(around)], -1)
    for yaw, pitch, radius, *light in things:
        colour[(ways @ way(yaw, pitch)) > np.cos(np.radians(radius))] = light
    size = np.repeat(np.cos(up)[:, None], len(around), 1)
    size /= size.sum()
    numbers = [(colour * (part * size)[..., None]).sum((0, 1)) for part in (np.ones_like(size), *(2 * ways[..., i] for i in range(3)))]
    path = ready("light.txt")
    lines = [line for line in open(path).read().splitlines() if not line.startswith(name + " ")] if os.path.exists(path) else []
    with open(path, "w") as file:
        file.write("\n".join(lines + [name + " " + " ".join(f"{v:.5f}" for v in np.concatenate(numbers))]) + "\n")


def smooth_all_around(values, k):
    for axis in (0, 1):
        if axis:
            padded = np.concatenate([values[:, -k:], values, values[:, :k]], 1)
        else:
            padded = np.concatenate([values[:k][::-1], values, values[-k:][::-1]], 0)
        sums = np.cumsum(np.insert(padded, 0, 0, axis), axis)
        after, before = range(2 * k + 1, sums.shape[axis]), range(0, sums.shape[axis] - 2 * k - 1)
        values = (np.take(sums, after, axis) - np.take(sums, before, axis)) / (2 * k + 1)
    return values


def wind(away, name, speed=9., reach=.055, repeats=3.):
    """How the painting streams away along +Z: red is to the right, green is up, 128 is no wind. In the middle of the walls it goes fastest"""
    up, around = angles(*away.shape)
    around, up = np.meshgrid(around, up)
    # The wind changes slowly from one cloud to the next
    far = np.exp(smooth_all_around(np.log(np.where(away > 0, away, 260.)), 15))
    x, y, z = np.sin(around) * np.cos(up) * far, np.sin(up) * far, np.cos(around) * np.cos(up) * far
    seconds = .02
    z = z + speed * seconds
    right = ((np.arctan2(x, z) - around + np.pi) % (2 * np.pi) - np.pi) / (2 * np.pi) / seconds * repeats
    higher = (np.arctan2(y, np.hypot(x, z)) - up) / np.pi / seconds * repeats
    limit = np.minimum(1, reach / np.maximum(np.hypot(right, higher), 1e-6)) / reach
    out = np.stack([128 + right * limit * 127, 128 + higher * limit * 127, np.zeros_like(right)], -1)
    Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8)).save(ready(name))


def with_alpha(path):
    data = open(path, "rb").read()
    start = data.index(b"ENDHDR\n") + 7
    head = dict(line.split(" ", 1) for line in data[:start].decode().split("\n") if " " in line)
    return np.frombuffer(data, np.uint8, offset=start).reshape(int(head["HEIGHT"]), int(head["WIDTH"]), 4)


def sunlight(dx, dy, disc, soft, halo, thin):
    """In degrees from the middle of the Sun: its disc, the light around it, and four thin rays"""
    d = np.hypot(dx, dy)
    rays = np.exp(-np.abs(dx) / thin) * np.exp(-np.abs(dy) / .9) + np.exp(-np.abs(dy) / thin) * np.exp(-np.abs(dx) / .9)
    return np.clip((disc - d) / soft, 0, 1) * 3 + 1.1 * np.exp(-d / halo) + .20 * np.exp(-d / .75) + .035 * np.exp(-d / 3.4) + .30 * rays


def add_sun(picture, yaw, pitch, sky=None, disc=.16, soft=.06, halo=.18, thin=.05):
    """In linear light. With a sky, the Sun stays behind the land"""
    up, around = angles(*picture.shape[:2])
    rows = np.where(np.abs(np.degrees(up) - pitch) < 14)[0]
    columns = np.where(np.abs((np.degrees(around) - yaw + 180) % 360 - 180) < 14.9)[0]
    high, wide = np.meshgrid(np.degrees(up[rows]), np.degrees(around[columns]), indexing="ij")
    dx, dy = ((wide - yaw + 180) % 360 - 180) * np.cos(np.radians(pitch)), high - pitch
    light = sunlight(dx, dy, disc, soft, halo, thin) * np.clip((14 - np.hypot(dx, dy)) / 6, 0, 1)
    part = np.ix_(rows, columns)
    picture[part] += light[..., None] * SUNLIGHT * (1 if sky is None else sky[part][..., None])


def save(picture, name, quality=93):
    picture.save(ready(name), quality=quality, subsampling=0)
    print(name, picture.size)


def gale():
    picture = Image.open(painted("gale.ppm"))
    save(picture, "Neptune_Gale.jpg", 92)
    light_of("Neptune_Gale", small(picture))
    wind(np.fromfile(painted("gale_away.f32"), np.float32).reshape(512, 1024).astype(float), "Neptune_Gale_Wind.png")


def giant():
    picture = Image.open(painted("storm.ppm"))
    save(picture, "Neptune_Giant.jpg", 92)
    light_of("Neptune_Giant", small(picture))
    Image.fromarray(with_alpha(painted("storm_flash.pam")), "RGBA").save(ready("Neptune_Giant_Strikes.png"))
    away = np.fromfile(painted("storm_away.f32"), np.float32).reshape(512, 1024)
    # Close by it is more exact than far away: 1 = 160 metres
    Image.fromarray(np.clip(np.sqrt(away / 160) * 255 + .5, 0, 255).astype(np.uint8)).save(ready("Neptune_Giant_Away.png"))


def triton():
    """Its land and its rocks, with the tools of Saturn, and then the stars and the Sun in the sky above it"""
    sys.path.insert(0, os.path.join(HERE, "..", "..", "Saturn", "source"))
    sys.argv = ["", PAINTED, READY]
    import ready_saturn as r
    far, near = (r.with_sky(Image.open(painted(f"Triton/Triton_{layer}.ppm")), Image.open(painted("stars.ppm"))) for layer in ("far", "near"))
    r.save = lambda picture, name, quality: picture.save(ready("Neptune_" + name), quality=quality, subsampling=0 if quality > 90 else 2)
    r.light_of = lambda name, colour: light_of("Neptune_Triton", colour)
    r.layers("Triton", far, near)
    r.measured("Triton")
    os.replace(ready("Triton_places.json"), ready("Neptune_Triton_places.json"))
    os.replace(ready("Neptune_Triton_Far.jpg"), painted("Triton_no_sky.jpg"))

    before = np.asarray(Image.open(painted("Triton_no_sky.jpg")).convert("RGB"))
    high, wide = before.shape[:2]
    top = int(high * .5) + 40
    picture = linear(before[:top].astype(np.float32) / 255)
    # Sky is everything from above until the first pixel of the land: brighter than the haze, or redder than it
    values = before[:top].astype(int)
    land = (values.max(2) > 30) | (values[..., 0] > values[..., 2] + 3)
    land[:int(high * .40)] = False
    sky = ~np.logical_or.accumulate(land, 0)
    for rows in (1, 2):
        sky = sky & np.vstack([sky[rows:], np.zeros((rows, wide), bool)])
    stars = linear(np.asarray(Image.open(painted("stars.ppm")).convert("RGB").resize((wide, high), Image.LANCZOS))[:top].astype(np.float32) / 255)
    up, _ = angles(high, wide)
    picture += stars * .62 * np.clip((np.degrees(up[:top]) - 1) / 14, 0, 1)[:, None, None] ** .7 * sky[..., None]
    sun = np.array(json.load(open(ready("Neptune_Triton_places.json")))["sun"])
    sun /= np.linalg.norm(sun)
    whole = np.zeros((high, wide, 3), np.float32)
    whole[:top] = picture
    everywhere = np.zeros((high, wide), bool)
    everywhere[:top] = sky
    add_sun(whole, np.degrees(np.arctan2(sun[0], sun[2])), np.degrees(np.arcsin(sun[1])), everywhere, .13, .05, .16, .035)
    grain = np.random.default_rng(3).random((top, wide, 1), dtype=np.float32) - .5
    after = before.copy()
    after[:top] = np.where(sky[..., None], np.clip(printed(np.clip(whole[:top], 0, 1)) * 255 + .5 + grain * .9, 0, 255), before[:top]).astype(np.uint8)
    save(Image.fromarray(after), "Neptune_Triton_Far.jpg")


def dark():
    """The ring and the planet are drawn by the game. In the light of its stars the planet is a bit lighter than nothing"""
    picture = Image.open(painted("stars.ppm"))
    save(picture, "Neptune_Dark.jpg", 90)
    light_of("Neptune_Dark", small(picture), (0, 15, 40, .006, .010, .020))


def last_day():
    """The same stars with the Sun low on the left. The game makes the ground, and Neptune. The light is that of Triton, turned towards Neptune, and Neptune when it is close"""
    picture = linear(np.asarray(Image.open(painted("stars.ppm")).convert("RGB").resize((4096, 2048), Image.LANCZOS)).astype(float) / 255)
    add_sun(picture, -140, 11.5)
    save(Image.fromarray(np.clip(printed(np.clip(picture, 0, 1)) * 255 + .5, 0, 255).astype(np.uint8)), "Neptune_LastDay.jpg")
    land = np.asarray(Image.open(painted("Triton_no_sky.jpg")).convert("RGB").resize((2048, 1024), Image.BOX))
    light_of("Neptune_LastDay", small(Image.fromarray(np.roll(land, -int(76 / 360 * 2048), 1))), (0, 18, 16, .10, .22, .50))


os.makedirs(READY, exist_ok=True)
{"gale": gale, "giant": giant, "triton": triton, "dark": dark, "last_day": last_day}[WHAT]()
