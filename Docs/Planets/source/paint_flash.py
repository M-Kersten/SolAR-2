"""Paints the cloud that lights up from inside for the lightning on Jupiter: 256 x 256, white on black, dark at the edges.
   python3 paint_flash.py flash.png"""
import sys

import numpy as np
from PIL import Image

SIZE = 256
random = np.random.default_rng(7)
y, x = np.mgrid[0:SIZE, 0:SIZE] / SIZE * 2 - 1


def noise(cells):
    grid = Image.fromarray((random.random((cells, cells)) * 255).astype("uint8"))
    return np.asarray(grid.resize((SIZE, SIZE), Image.BICUBIC)).astype(float) / 255


clouds = sum(noise(cells) * weight for cells, weight in ((4, .42), (9, .28), (19, .18), (39, .12)))
edge = np.clip(1 - np.hypot(x, y), 0, 1) ** 1.6
bolt = np.exp(-((x + .12) ** 2 + (y - .08) ** 2) / .035)
light = np.clip(edge * (.15 + 1.25 * np.clip((clouds - .28) * 1.9, 0, 1)) + .45 * bolt * edge, 0, 1)
Image.fromarray((light / light.max() * 255).astype("uint8")).save(sys.argv[1])
