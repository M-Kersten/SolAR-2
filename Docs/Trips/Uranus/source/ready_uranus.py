"""Makes the paintings of the places around Uranus ready for Unity.   python3 ready_uranus.py PAINTED OUT PART ...
PAINTED has what the painters wrote. OUT gets the pictures for Assets/Art/Places/Textures and Assets/Art/Minigames/UranusSights.
PART is one or more of: bump diamonds miranda other ice whirl. The long day has a script of its own, ready_long_day.py.
It also writes the light that comes from all sides of a place in OUT/light.txt, see light_of_places.py in Docs/Planets/source."""
import os
import shutil
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
painted, out, parts = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)

linear = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
gamma = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
smooth = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
source = lambda name: os.path.join(painted, name)
result = lambda name: os.path.join(out, name)


def save(name, to, quality=92):
    picture = Image.open(source(name)).convert("RGB")
    picture.save(result(to), quality=quality, subsampling=0)
    return picture


def directions(high, wide):
    """For every point of a picture of 360 x 180 degrees: which way it is. +Z is ahead, like in Unity."""
    up = (.5 - (np.arange(high) + .5) / high) * np.pi
    around = ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi
    ways = [np.cos(up)[:, None] * np.sin(around), np.repeat(np.sin(up)[:, None], wide, 1), np.cos(up)[:, None] * np.cos(around)]
    return up, np.stack(ways, -1)


def light(name, picture, *balls):
    """The light from all sides. Every ball is something bright in the sky that isn't painted: yaw, pitch and radius in degrees, and its linear color."""
    c = linear(np.asarray(picture.convert("RGB").resize((1024, 512), Image.BOX)).astype(float) / 255)
    up, ways = directions(*c.shape[:2])
    for yaw, pitch, radius, *color in balls:
        y, p = np.radians([yaw, pitch])
        c[ways @ np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)]) > np.cos(np.radians(radius))] = color
    size = np.repeat(np.cos(up)[:, None], c.shape[1], 1)
    size /= size.sum()
    average = lambda part: (c * (part * size)[..., None]).sum((0, 1))
    all_sides = [average(np.ones(c.shape[:2])), *(2 * average(ways[..., i]) for i in range(3))]
    path = result("light.txt")
    lines = [line for line in open(path) if not line.startswith(name + " ")] if os.path.exists(path) else []
    lines.append(name + " " + " ".join(f"{v:.5f}" for part in all_sides for v in part) + "\n")
    open(path, "w").writelines(lines)
    print(name, "light", np.round(all_sides[0], 3))


def bump():
    sky = save("Bump_sky.ppm", "Uranus_Bump.jpg", 93)
    save("Bump_planet.ppm", "Uranus_Young.jpg", 93)
    save("Bump_world.ppm", "Uranus_World.jpg")
    light("Uranus_Bump", sky, (4, 10, 18.8, .25, .39, .41))


def diamonds():
    far = save("Diamonds_far.ppm", "Uranus_Diamonds.jpg")
    data = open(source("Diamonds_near.pam"), "rb").read()
    start = data.index(b"ENDHDR\n") + 7
    wide = int(data[:start].split(b"WIDTH ")[1].split()[0])
    near = np.frombuffer(data[start:], np.uint8).reshape(wide // 2, wide, 4)
    both = far.resize((1024, 512), Image.BOX)
    both.paste(Image.fromarray(near[..., :3]).resize((1024, 512), Image.BOX), (0, 0), Image.fromarray(near[..., 3]).resize((1024, 512), Image.BOX))

    # Only the band around the horizon. Around the icebergs their own colors go on, so that no edge gets the color of nothing
    band = near[wide // 8:wide // 8 * 3].astype(np.float32)
    known = (band[..., 3:] >= 250).astype(np.float32)
    levels = [(band[..., :3] * known, known)]
    while levels[-1][0].shape[0] > 4:
        half = lambda m: (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4
        levels.append(tuple(half(m) for m in levels[-1]))
    filled = levels[-1][0] / np.maximum(levels[-1][1], 1e-4)
    for color, share in reversed(levels[:-1]):
        big = np.repeat(np.repeat(filled, 2, 0), 2, 1)
        own = np.minimum(share * 4, 1) if share is not levels[0][1] else share
        filled = color / np.maximum(share, 1e-4) * own + big * (1 - own)
    Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8)).save(result("Uranus_Diamonds_Near.jpg"), quality=93, subsampling=0)

    # How far everything is, for the streaks of light. One byte each, and finer close by
    away = np.loadtxt(source("Diamonds_away.txt"))
    open(result("Uranus_Diamonds_Away.bytes"), "wb").write(np.clip(np.sqrt(away / 60) * 255 + .5, 0, 255).astype(np.uint8).tobytes())
    shutil.copyfile(source("Diamonds_near.txt"), result("Uranus_Diamonds_Bergs.txt"))
    light("Uranus_Diamonds", both)


def miranda():
    far = save("Miranda_far.ppm", "Uranus_Cliff_Far.jpg")
    wall = save("Miranda_wall.ppm", "Uranus_Cliff.jpg")
    shutil.copyfile(source("Miranda_wall.bin"), result("Uranus_Cliff_Shape.bin"))
    # The cliff is not in the far picture. It is 4.7 m to the left, and halfway the fall its edge is some 12 m above the player
    ice = linear(np.asarray(wall.resize((256, 256), Image.BOX)).astype(float) / 255)[60:170, 90:170].mean((0, 1))
    around = np.asarray(far.resize((1024, 512), Image.BOX)).astype(float) / 255
    _, ways = directions(512, 1024)
    around[(ways[..., 0] < -.02) & (ways[..., 1] / np.clip(-ways[..., 0], .02, None) * 4.7 < 12)] = gamma(ice)
    light("Uranus_Cliff", Image.fromarray((around * 255).astype(np.uint8)), (11, 27, 4, .25, .33, .35))


def other():
    light("Uranus_OtherHalf", save("Other_far.ppm", "Uranus_OtherHalf.jpg"))
    shutil.copyfile(source("Other_near.bin"), result("Uranus_OtherHalf_Near.bin"))


def ice():
    Image.open(source("Ice_rock.ppm")).save(result("Uranus_IceRock.png"))


def whirl():
    """The dark spot in the clouds, seen from above: feathery arms of cloud that turn into a deep hole. This one needs no painter."""
    wide = 1024
    y, x = np.mgrid[0:wide, 0:wide]
    x, y = (x + .5) / wide * 2 - 1, 1 - (y + .5) / wide * 2
    r, angle = np.hypot(x, y), np.arctan2(y, x)

    def noise(u, v, seed, around):
        """Smooth, and the same again after so many cells in u."""
        grid = np.random.default_rng(seed).random((around, 97))
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        s, t = u - i, v - j
        s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
        at = lambda p, q: grid[p % around, q % 97]
        return (at(i, j) * (1 - s) + at(i + 1, j) * s) * (1 - t) + (at(i, j + 1) * (1 - s) + at(i + 1, j + 1) * s) * t

    feathers = lambda turn, v, cells, seed: sum(noise(turn * cells * k, v * k, seed + k, cells * k) * w for k, w in ((1, .5), (2, .27), (4, .15), (8, .08)))
    depth = np.log(np.maximum(r, .015))
    turn = (angle + 3.1 * depth) / (2 * np.pi)
    middle = feathers(turn, depth * 3.2 + 20, 7, 3)
    fine = feathers((angle + 4.2 * depth) / (2 * np.pi), depth * 7 + 40, 17, 9)
    large = feathers((angle + 2.2 * depth) / (2 * np.pi), depth * 1.6 + 9, 5, 31)
    arms = .5 + .5 * np.cos(turn * 2 * np.pi * 3 + (middle - .5) * 4.5)
    cloud = smooth(.36, .80, arms * .42 + middle * .42 + fine * .30) * smooth(.17, .36, r + .05 * (middle - .5)) * (1 - smooth(.45, .92, r + .30 * (large - .5)))
    hole = 1 - smooth(.13, .40, r + .10 * (fine - .5) + .05 * (middle - .5))
    # The far wall catches a bit of light
    side = .5 + .5 * (y * .6 - x * .8) / np.maximum(r, .02)
    color = np.ones((wide, wide, 3)) * np.array([.15, .33, .37]) * (.75 + .5 * fine)[..., None]
    deep = np.array([.004, .024, .030]) + np.array([.03, .10, .115]) * (side * smooth(.05, .30, r))[..., None]
    color = color * (1 - hole[..., None]) + deep * hole[..., None]
    color = color + (np.array([.80, .93, .94]) - color) * (cloud * (.45 + .45 * fine))[..., None]
    edge = 1 - smooth(.46, .97, r + .34 * (large - .5) + .10 * (middle - .5))
    alpha = np.maximum(edge * np.maximum(hole, .30 + .45 * smooth(.35, .65, fine)), cloud * .80 * edge)
    alpha = np.clip(alpha, 0, 1) * (1 - smooth(.90, .995, r))
    Image.fromarray((np.clip(np.dstack([gamma(color), alpha]), 0, 1) * 255).astype(np.uint8), "RGBA").save(result("Uranus_Whirl.png"))


for part in parts:
    globals()[part]()
    print("ready:", part)
