"""Rags of cloud that the wind tears off: R = how thick, G = how light. Tiles on all sides.   python3 rags_picture.py READY"""
import sys

import numpy as np
from PIL import Image

HIGH, WIDE = 512, 1024
chance = np.random.default_rng(8)
ky, kx = np.meshgrid(np.fft.fftfreq(HIGH) * HIGH, np.fft.fftfreq(WIDE) * WIDE, indexing="ij")


def noise(stretch, slope, first, last=400):
    """Soft spots of all sizes. With a stretch they are so much longer than high"""
    size = np.hypot(kx * stretch / 2, ky)
    part = np.where((size > first) & (size < last), np.maximum(size, 1) ** -slope, 0)
    field = np.fft.ifft2(np.fft.fft2(chance.normal(size=(HIGH, WIDE))) * part).real
    return (field - field.mean()) / field.std()


def pushed(field, aside, up):
    """The same picture, with every point fetched from a bit further on: that makes curls"""
    y, x = np.meshgrid(np.arange(HIGH), np.arange(WIDE), indexing="ij")
    return field[(y + up).astype(int) % HIGH, (x + aside).astype(int) % WIDE]


curl, lift = noise(2.2, 2.4, 2), noise(2.2, 2.4, 2)
cloud = pushed(noise(4.5, 1.9, 3), 34 * curl, 13 * lift) + .30 * pushed(noise(7, 1.2, 14), 12 * curl, 5 * lift)
cloud = (cloud - cloud.mean()) / cloud.std()
cover = np.clip((cloud + .35) / 2.1, 0, 1)
cover = cover * cover * (3 - 2 * cover)
# Lit from above: where it gets thicker towards the bottom
light = np.clip(.55 + 2.6 * (np.roll(cover, -7, 0) - np.roll(cover, 7, 0)) + .22 * cloud * .4, 0, 1)
out = np.stack([cover, light, np.zeros_like(cover)], -1)
Image.fromarray((out * 255 + .5).astype(np.uint8)).save(sys.argv[1] + "/Neptune_Rags.png")
print("cover", cover.mean().round(2), "light", light.mean().round(2))
