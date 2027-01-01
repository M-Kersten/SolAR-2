"""Paints the skin of the rocket: ../models/Rocket_Color.png. The left half is the middle rocket from its tail to its nose, all the way around.
The right half is one of the four rockets at its side, and above that small patches for everything of steel. Run: python3 paint_rocket.py [height]
What is cold is white: the tanks with liquid oxygen are covered in frost."""
import os
import sys

import numpy as np
from PIL import Image

from launch_site import PATCHES, SIDE, SPLIT, TALL

H = int(sys.argv[1]) if len(sys.argv) > 1 else 2048
W = H // 2

rng = np.random.default_rng(4)


def rgb(code):
    c = np.array([int(code[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(h, w, across, up, octaves=5, gain=.55, seed=0):
    """Smooth noise from 0 to 1 that fits together at its left and right side."""
    r = np.random.default_rng(seed)
    out, power, total = np.zeros((h, w)), 1., 0.
    for _ in range(octaves):
        nx, ny = max(1, int(round(across))), max(1, int(np.ceil(up))) + 1
        grid = r.random((ny + 1, nx))
        y, x = np.arange(h) / h * (ny - 1), (np.arange(w) + .5) / w * nx
        j, i = np.floor(y).astype(int), np.floor(x).astype(int)
        fy, fx = (y - j)[:, None], (x - i)[None]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a, b = grid[j][:, i % nx], grid[j][:, (i + 1) % nx]
        c, d = grid[j + 1][:, i % nx], grid[j + 1][:, (i + 1) % nx]
        out += power * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        total, power, across, up = total + power, power * gain, across * 2, up * 2
        if across > w / 2 or up > h / 2:
            break
    return out / total


def mix(a, b, t):
    return a + (np.asarray(b) - a) * np.asarray(t)[..., None]


def body(h, w, tall, around, frost, rings, ribs, engine, seed):
    """frost = pairs of heights with a cold tank between them, rings = heights of the seams, ribs = pairs with a wall that has ribs."""
    z = (1 - (np.arange(h) + .5) / h)[:, None] * tall * np.ones((1, w))
    a = np.ones((h, 1)) * ((np.arange(w) + .5) / w)[None]
    clouds, fine = noise(h, w, 5, tall / around * 5, seed=seed), noise(h, w, 60, tall / around * 60, 4, seed=seed + 1)
    c = mix(rgb("96a398")[None, None] * np.ones((h, w, 3)), rgb("b7c1b4"), smooth(.35, .65, clouds))
    edges = np.array([0, *rings, tall])
    field = np.searchsorted(edges, z[:, 0])
    c *= (1 + .13 * (np.random.default_rng(seed).random(len(edges) + 1)[field] - .5))[:, None, None]
    c *= (1 - .06 * fine)[..., None]
    for low, high in ribs:
        inside = smooth(low - .02, low + .02, z) * smooth(high + .02, high - .02, z)
        c = mix(c, rgb("7f8c82"), .65 * inside)
        c *= (1 - .32 * inside * (np.cos(a * 2 * np.pi * around / .13) > .55))[..., None]
    streaks = noise(h, w, 46, 3, 4, .6, seed + 2)  # Water and oil that ran down
    c = mix(c, rgb("5e675f"), .42 * smooth(.56, .78, streaks))
    for low, high in frost:
        lumps, drops = noise(h, w, 9, tall / around * 9, 6, .6, seed + 3), noise(h, w, 34, tall / around * 6, 5, .6, seed + 4)
        edge = .5 * (lumps - .5) + .35 * (drops - .5)
        cold = smooth(low - .15, low + .32, z + edge) * smooth(high + .12, high - .22, z + .6 * edge)
        ice = mix(rgb("dbe7ec")[None, None] * np.ones((h, w, 3)), rgb("fbfdfd"), smooth(.3, .7, lumps))
        ice *= (1 - .10 * smooth(.45, .8, fine) - .10 * smooth(.55, .8, drops))[..., None]
        bare = smooth(.715, .78, noise(h, w, 13, tall / around * 5, 5, .62, seed + 5))  # Here a flake fell off
        c = mix(c, ice, cold * (1 - .85 * bare))
    for height in rings:
        c *= (1 - .55 * np.exp(-((z - height) / .035) ** 2))[..., None]
        c = mix(c, rgb("dfe4da"), .25 * np.exp(-((z - height - .07) / .03) ** 2))
        c *= (1 - .35 * (np.exp(-((z - height + .11) / .022) ** 2) * (np.cos(a * 2 * np.pi * around / .17) > .3)))[..., None]  # Bolts
    warm = smooth(engine + .4, engine - .3, z)  # Bare metal around the engines, blue and brown from the tests
    c = mix(c, mix(rgb("6f6a60")[None, None] * np.ones((h, w, 3)), rgb("4c433b"), smooth(.35, .65, fine)), .75 * warm)
    return c


picture = np.zeros((H, W, 3))
half = W // 2
picture[:, :half] = body(H, half, TALL, 7.5, [(20.5, 26.6)], [2.6, 5.8, 9.0, 12.2, 15.6, 19.3, 20.25, 26.9, 27.6], [(17.7, 19.2), (26.95, 27.55)], 1.7, 10)
top = int(H * (1 - SPLIT))
picture[top:, half:] = body(H - top, half, SIDE, 7., [(8.2, 17.4)], [2.5, 4.5, 6.6, 7.9, 12.6, 17.7], [(6.65, 7.85)], 1.7, 30)
# Bolder than it was: from the deck a picture dot is five centimetres, so finer things than that are lost
colours = {"steel": ("6e7468", "8a9184"), "dark": ("34373a", "4a4e50"), "copper": ("5a4436", "86664c"), "arm": ("55604f", "74806c"), "plate": ("7a7a72", "98978d"), "soot": ("1c1a19", "2d2a28"), "hose": ("1f2224", "33383a"), "weight": ("8d8578", "aaa294"), "lamp": ("fffaf0", "ffffff"), "red": ("8a2a1c", "a8402c")}
for name, k in PATCHES.items():
    left, right = half + half * k // len(PATCHES), half + half * (k + 1) // len(PATCHES)
    h, w = top, right - left
    rust = noise(h, w, 4, 40, 6, .62, 50 + k)
    patch = mix(rgb(colours[name][0])[None, None] * np.ones((h, w, 3)), rgb(colours[name][1]), smooth(.3, .7, noise(h, w, 3, 24, 5, .6, 70 + k)))
    picture[:top, left:right] = mix(patch, rgb("5d3b26"), (0 if name == "lamp" else .5 if name in ("arm", "steel", "red") else .15) * smooth(.60, .72, rust))
code = np.where(picture <= .0031308, picture * 12.92, 1.055 * np.clip(picture, 1e-7, 1) ** (1 / 2.4) - .055)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")
os.makedirs(out, exist_ok=True)
Image.fromarray((np.clip(code, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, "Rocket_Color.png"))
