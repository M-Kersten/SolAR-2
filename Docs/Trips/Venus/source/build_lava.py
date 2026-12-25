"""Draws the picture of the lava on Venus, for the shader SolAR/Lava. It has no seams, so it can lie next to itself.
   python3 build_lava.py OUT/Lava.png [size]
Red = how close a crack is, green = fine grain, blue = soft clouds. Not sRGB."""
import sys

import numpy as np
from PIL import Image

SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 1024
rng = np.random.default_rng(64)
at = (np.arange(SIZE) + .5) / SIZE
U, V = np.meshgrid(at, at)


def noise(u, v, cells, seed):
    """Smooth noise that fits on itself after 1."""
    angle = np.random.default_rng(seed).random((cells, cells)) * 2 * np.pi
    x, y = u * cells, v * cells
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    a, b = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)

    def corner(p, q):
        t = angle[(j + q) % cells, (i + p) % cells]
        return np.cos(t) * (fx - p) + np.sin(t) * (fy - q)
    top, bottom = corner(0, 0) * (1 - a) + corner(1, 0) * a, corner(0, 1) * (1 - a) + corner(1, 1) * a
    return (top * (1 - b) + bottom * b) * 1.5


def hills(u, v, cells, octaves, seed, gain=.5):
    return sum(gain ** i * noise(u, v, cells * 2 ** i, seed + i) for i in range(octaves)) / sum(gain ** i for i in range(octaves))


def cracks(u, v, cells, seed):
    """Distance to the nearest edge between two plates, compared to the size of a plate."""
    shift = np.random.default_rng(seed).random((cells, cells, 2)) * .82 + .09
    x, y = u * cells, v * cells
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    first, second = np.full(x.shape, 9.), np.full(x.shape, 9.)
    for p in (-2, -1, 0, 1, 2):
        for q in (-2, -1, 0, 1, 2):
            s = shift[(j + q) % cells, (i + p) % cells]
            d = np.hypot(x - i - p - s[..., 0], y - j - q - s[..., 1])
            second = np.where(d < first, first, np.minimum(second, d))
            first = np.minimum(first, d)
    return second - first


bend = .030
u, v = U + bend * hills(U, V, 7, 5, 11, .55), V + bend * hills(U, V, 7, 5, 31, .55)
large, small = cracks(u, v, 7, 3), cracks(u + .013 * hills(U, V, 23, 3, 51), v, 19, 5)
near = np.maximum(np.clip(1 - large / .34, 0, 1) ** 1.7, .55 * np.clip(1 - small / .20, 0, 1) ** 2.2 * np.clip(1.2 - large * 1.4, 0, 1))
near = np.clip(near * (.80 + .55 * hills(U, V, 5, 4, 71)) + .06 * hills(U, V, 40, 3, 81), 0, 1)
grain = np.clip(.5 + .75 * hills(U, V, 48, 4, 91, .62) + .30 * hills(U, V, 9, 4, 97), 0, 1)
clouds = np.clip(.5 + 1.05 * hills(U, V, 3, 5, 101, .5), 0, 1)
Image.fromarray((np.stack([near, grain, clouds], -1) * 255 + .5).astype(np.uint8)).save(sys.argv[1], optimize=True)
