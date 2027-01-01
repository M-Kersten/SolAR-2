"""The skins of the fish and the net of sunlight for the bottom of the sea.   python3 water_pictures.py OUT
Fish_Grouper.png, Fish_Salema.png, Fish_Chromis.png (256 x 128: the nose is left, the back is above, and the fins are the last eighth on the
right) and Water_Net.png (512, goes on at every side)."""
import sys

import numpy as np
from PIL import Image, ImageFilter

OUT = sys.argv[1]
rng = np.random.default_rng(4)
W, H = 256, 128


def cloud(size, seed, w=W, h=H):
    r = np.random.default_rng(seed)
    total, part = np.zeros((h, w)), 1.
    while size > 1:
        small = r.random((max(2, int(h / size) + 2), max(2, int(w / size) + 2))) * 255
        total += part * (np.asarray(Image.fromarray(small.astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - .5)
        size, part = size / 2, part * .6
    return total


def rgb(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


u, v = np.meshgrid((np.arange(W) + .5) / W, 1 - (np.arange(H) + .5) / H)  # v = 1 is the back
mix = lambda a, c, t: a + (c - a) * np.clip(t, 0, 1)[..., None]


def finish(c, eye, name, fins):
    x, y, size = eye
    away = np.hypot((u - x) * 2.1, v - y) / size
    c = mix(c, rgb("d8c27a"), step(1.05, .9, away))
    c = mix(c, rgb("0b0c10"), step(.62, .5, away))
    c = mix(c, rgb("ffffff"), step(.16, .08, np.hypot((u - x + size * .12) * 2.1, v - y - size * .22) / size))
    c = c * (1 - .35 * np.exp(-((u - .215 - .05 * np.cos((v - .5) * 5)) / .006) ** 2) * step(.12, .2, v) * step(.88, .8, v))[..., None]  # The gill
    c = c * (1 - .5 * np.exp(-((v - .40 + .05 * u) / .012) ** 2) * step(.085, .06, u))[..., None]  # The mouth
    rays = .82 + .18 * np.sin(v * 90 + u * 30)
    c = np.where((u > .875)[..., None], mix(c * 0 + rgb(fins), rgb("20242a"), .25 + .5 * (1 - rays)), c)
    Image.fromarray((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}.png", optimize=True)


# A dusky grouper: brown, with pale clouds, a pale belly and a large mouth. It gets as long as 1.2 m and as old as 50
c = mix(np.ones((H, W, 3)) * rgb("6b5038"), rgb("3f2f24"), step(.35, .95, v))
c = mix(c, rgb("c9a878"), step(.42, .05, v) * .8)
spots = cloud(34, 1) + .5 * cloud(12, 2)
c = mix(c, rgb("b89a6c"), step(.10, .30, spots) * .75 * step(.05, .2, u))
c = mix(c, rgb("2e231c"), step(.12, .34, cloud(40, 7)) * .5)
c *= (1 + .10 * np.sin(u * 300 + np.sin(v * 200) * 1.5) * step(.22, .3, u))[..., None]
finish(c, (.105, .66, .062), "Fish_Grouper", "8a5f34")
# A salema: silver, with ten golden lines. They graze the seagrass together
c = mix(np.ones((H, W, 3)) * rgb("b9c6cc"), rgb("5f7f8c"), step(.55, .98, v))
c = mix(c, rgb("eef2f0"), step(.35, .1, v))
lines = np.exp(-(((v + .02 * np.sin(u * 9)) * 13 % 1 - .5) / .16) ** 2) * step(.16, .22, u) * step(.13, .2, v) * step(.96, .9, v)
c = mix(c, rgb("d9a92c"), lines * .85)
c *= (1 + .05 * np.sin(u * 420) * np.sin(v * 210))[..., None]
finish(c, (.10, .60, .085), "Fish_Salema", "8fa0a0")
# A damselfish: small and dark brown, with a tail like a swallow. A cloud of them hangs above every rock
c = mix(np.ones((H, W, 3)) * rgb("4a3a30"), rgb("2a2226"), step(.3, .9, v))
c = mix(c, rgb("7a5f4a"), np.exp(-(((v * 11 + .25 * np.sin(u * 60)) % 1 - .5) / .2) ** 2) * .45)
finish(c, (.12, .60, .10), "Fish_Chromis", "33282a")

# The net of light: the lines where the light of many small waves comes together
N = 1024
spots = np.array([((i + .5 + .38 * a) / 6, (j + .5 + .38 * b_) / 6) for i in range(6) for j in range(6) for a, b_ in [rng.uniform(-1, 1, 2)]])  # Never two close together
yy, xx = np.mgrid[0:N, 0:N] / N
bend = lambda s, a, b_: .018 * np.sin(2 * np.pi * (a * xx + b_ * yy) + s)
px, py = xx + bend(1, 1, 2) + bend(3, 3, -1) * .7, yy + bend(2, 2, -1) + bend(5, 1, 3) * .7
near, second = np.full((N, N), 9.), np.full((N, N), 9.)
for x, y in spots:
    dx, dy = np.abs((px - x + .5) % 1 - .5), np.abs((py - y + .5) % 1 - .5)
    d = np.sqrt(dx * dx + dy * dy)
    second = np.where(d < near, near, np.minimum(second, d))
    near = np.minimum(near, d)
edge = second - near
net = np.exp(-edge * 46) + .26 * np.exp(-edge * 12)
net = np.clip(net / 1.3, 0, 1)
wide = np.asarray(Image.fromarray((np.tile(net, (3, 3)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2)))[N:2 * N, N:2 * N]
Image.fromarray(wide).resize((512, 512), Image.BOX).save(f"{OUT}/Water_Net.png", optimize=True)
