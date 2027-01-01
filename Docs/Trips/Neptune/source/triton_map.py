"""Triton as it hangs in the sky above Neptune.   python3 triton_map.py READY     1024 x 512"""
import sys

import numpy as np
from PIL import Image

random = np.random.default_rng(12)
table = random.random((64, 64, 64)).astype(np.float32)
W, H = 1024, 512
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def noise(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); total = 0
    for corner in range(8):
        o = [(corner >> k) & 1 for k in range(3)]
        weight = np.prod([np.where(o[k], f[..., k], 1 - f[..., k]) for k in range(3)], axis=0)
        total = total + weight * table[tuple((i[..., k] + o[k]) % 64 for k in range(3))]
    return total * 2 - 1


fbm = lambda p, steps, less=.5: sum(less ** k * noise(p * 2 ** k + 7.3 * k) for k in range(steps))
up = (.5 - (np.arange(H) + .5) / H) * np.pi
turn = ((np.arange(W) + .5) / W - .5) * 2 * np.pi
d = np.stack([np.cos(up)[:, None] * np.sin(turn), np.repeat(np.sin(up)[:, None], W, 1), np.cos(up)[:, None] * np.cos(turn)], -1)

# Half of it is a pink cap of frozen nitrogen with dark streaks, the other half is bluish, like the skin of a melon
cap = smooth(.10, -.10, d[..., 1] + .14 * fbm(d * 3.1, 4))[..., None]
melon = np.abs(noise(d * 11 + .8 * fbm(d * 5, 2)[..., None])) ** .6
north = rgb("a9b5b4") * (.80 + .28 * melon[..., None] + .10 * fbm(d * 4, 3)[..., None])
south = rgb("e6c9bb") * (.96 + .10 * fbm(d * 5, 5)[..., None])
colour = north * (1 - cap) + south * cap
for _ in range(46):
    lat, lon, long = -np.arccos(1 - random.random() * .72) - .0, random.random() * 2 * np.pi, random.uniform(.10, .34)
    lat = -np.pi / 2 + np.arccos(1 - random.random() * .62)
    start = np.array([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)])
    east = np.array([np.cos(lon + .5), 0, -np.sin(lon + .5)]); east -= start * (east @ start); east /= np.linalg.norm(east)
    along, beside = d @ east, d @ np.cross(start, east)
    wide = .006 + .055 * np.clip(along / long, 0, 1)
    dark = np.exp(-(beside / wide) ** 2) * smooth(-.004, .012, along) * smooth(long, long * .25, along) * (d @ start > 0)
    colour *= 1 - (.46 * dark * (.8 + .5 * noise(d * 22)))[..., None] * cap
for _ in range(9):  # long cracks, two by two
    axis = random.normal(size=3); axis /= np.linalg.norm(axis)
    line = np.abs(np.abs(d @ axis + .05 * fbm(d * 2, 2)) - .008) / .0045
    colour *= 1 - .20 * (np.exp(-line ** 2) * smooth(-.2, .3, noise(d * 1.7 + axis * 9)))[..., None]
Image.fromarray((np.clip(colour, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[1] + "/Neptune_TritonMap.png", optimize=True)
