"""Titan, Enceladus and Iapetus as they hang in the sky of the other places.   python3 moon_maps.py OUT     1024 x 512 each"""
import sys

import numpy as np
from PIL import Image

out = sys.argv[1]
random = np.random.default_rng(5)
table = random.random((64, 64, 64)).astype(np.float32)
W, H = 1024, 512


def noise(p):
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    total = 0
    for corner in range(8):
        o = [(corner >> k) & 1 for k in range(3)]
        weight = np.prod([np.where(o[k], f[..., k], 1 - f[..., k]) for k in range(3)], axis=0)
        total = total + weight * table[tuple((i[..., k] + o[k]) % 64 for k in range(3))]
    return total * 2 - 1


def fbm(p, steps, less=.5):
    return sum(less ** k * noise(p * 2 ** k + 7.3 * k) for k in range(steps))


up = (.5 - (np.arange(H) + .5) / H) * np.pi
turn = ((np.arange(W) + .5) / W - .5) * 2 * np.pi
d = np.stack([np.cos(up)[:, None] * np.sin(turn), np.repeat(np.sin(up)[:, None], W, 1), np.cos(up)[:, None] * np.cos(turn)], -1)
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def save(name, c):
    Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{out}/{name}.png", optimize=True)


def craters(count, least, most, seed):
    """Height of a face full of craters: a bowl with a rim."""
    r = np.random.default_rng(seed)
    high = np.zeros((H, W))
    for _ in range(count):
        middle = r.normal(size=3)
        middle /= np.linalg.norm(middle)
        size = least * (most / least) ** (r.random() ** 2.2)
        away = np.sqrt(np.maximum(0, 2 - 2 * (d @ middle))) / size
        high += size * np.where(away < 1.6, -.35 * np.exp(-(away * 1.25) ** 4) + .16 * np.exp(-((away - 1) / .17) ** 2), 0)
    return high


def relief(high, strength):
    """Light from the left, so that also a full moon has some shape."""
    return 1 + strength * (np.roll(high, 1, 1) - np.roll(high, -1, 1)) * W / 6 / np.maximum(.25, np.cos(up)[:, None])


# Titan: a thick orange haze, darker to the north. Nothing of its ground can be seen
haze = fbm(d * np.array([1, 4, 1]) * 1.4, 4)
save("Saturn_TitanMap", rgb("d9962f") * (.94 + .07 * haze[..., None] - .16 * smooth(.2, .95, d[..., 1])[..., None]) + np.array([.04, .02, 0]) * smooth(0, -1, d[..., 1])[..., None])

# Enceladus: the whitest thing there is, with four bluish cracks at the south pole and old craters in the north
high = craters(420, .015, .11, 3) * smooth(-.25, .3, d[..., 1] + .2 * noise(d * 2))
white = np.repeat((.93 + .035 * fbm(d * 5, 4))[..., None], 3, 2) * np.array([.985, .995, 1.0])
for k, off in enumerate((-.24, -.08, .08, .24)):
    line = np.abs(d[..., 0] - off - .03 * noise(d * 7 + k)) / .011
    white = white * (1 - (np.exp(-line ** 2) * smooth(-.80, -.93, d[..., 1]))[..., None] * np.array([.38, .24, .16]))
folds = np.abs(np.sin(26 * d[..., 0] + 5 * fbm(d * 2.4, 3))) ** .3
white *= (1 - .07 * (1 - folds) * smooth(.3, -.4, d[..., 1]))[..., None]
save("Saturn_EnceladusMap", white * relief(high, .2)[..., None])

# Iapetus: black in front, white behind, and a ridge along its middle. The border is ragged: white floors never, but black floors far into the white
high = craters(900, .02, .34, 8)
lead = d[..., 0] + .22 * fbm(d * 3.2, 5) - .55 * np.abs(d[..., 1]) ** 2.2 + .14
dark = smooth(-.05, .07, lead + .9 * -high)
two = rgb("e6e0d4") * (.95 + .06 * fbm(d * 7, 4))[..., None] * (1 - dark[..., None]) + rgb("33251a") * (1 + .16 * fbm(d * 6, 4))[..., None] * dark[..., None]
ridge = np.exp(-(d[..., 1] / .016) ** 2) * smooth(-.35, .1, d[..., 0])
save("Saturn_IapetusMap", two * relief(high + .05 * ridge, .13)[..., None])

# Mimas: grey ice full of craters, and one of them is a third as wide as the moon itself
high = craters(500, .03, .22, 21)
away = np.sqrt(np.maximum(0, 2 - 2 * (d @ np.array([-.30, .05, .953])))) / .33
herschel = np.where(away < 1.7, -.5 * np.exp(-(away * 1.15) ** 6) + .34 * np.exp(-((away - 1) / .13) ** 2) + .30 * np.exp(-(away / .17) ** 2), 0)
save("Saturn_MimasMap", rgb("cfc9be") * (.96 + .05 * fbm(d * 6, 4))[..., None] * (relief(high, .12) * relief(.33 * herschel, .16))[..., None])
print("maps done")
