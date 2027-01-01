"""Paints what streams through the flames of the rocket: ../models/Rocket_Fire.png. It fits together at all four sides, and up in the picture is
up along the flame. Red = tongues of fire, green = thin threads in them, blue = soft clouds, for the dust in the light of the floodlights.
   python3 fire_picture.py"""
import os

import numpy as np
from PIL import Image

SIZE = 512
random = np.random.default_rng(1957)


def noise(long, steep, coarse):
    """A picture made of waves always fits together. long = how much longer than wide everything in it is, steep = how smooth it is,
    coarse = the longest wave, in parts of the picture."""
    x, y = np.meshgrid(np.fft.fftfreq(SIZE) * SIZE, np.fft.fftfreq(SIZE) * SIZE)
    wave = np.hypot(x, y * long)
    power = np.where(wave < coarse, 0, np.maximum(wave, 1) ** -steep)
    made = np.fft.ifft2(np.fft.fft2(random.normal(size=(SIZE, SIZE))) * power).real
    return made / made.std()


def bend(picture, right, up):
    """Pulls a picture out of shape, in parts of its size."""
    y, x = np.mgrid[:SIZE, :SIZE].astype(float)
    x, y = (x + right * SIZE) % SIZE, (y + up * SIZE) % SIZE
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    at = lambda a, b: picture[(j + b) % SIZE, (i + a) % SIZE]
    return (at(0, 0) * (1 - fx) + at(1, 0) * fx) * (1 - fy) + (at(0, 1) * (1 - fx) + at(1, 1) * fx) * fy


def spread(picture, low=1, high=99):
    a, b = np.percentile(picture, (low, high))
    return np.clip((picture - a) / (b - a), 0, 1)


right, up = noise(1.4, 2.6, 2), noise(1.4, 2.6, 2)
billows = 1 - np.abs(bend(noise(2.2, 1.9, 2), .030 * right, .045 * up))  # Round tops with sharp folds between them, like real fire
tongues = spread(.65 * billows + .5 * bend(noise(2.4, 2.2, 1.5), .03 * right, .04 * up))
threads = spread(np.clip(1 - .8 * np.abs(bend(noise(5, 1.75, 3), .022 * right, .03 * up)), 0, 1) ** 1.6, 2, 99.5)
clouds = spread(noise(1, 2.4, 1))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "Rocket_Fire.png")
Image.fromarray((np.stack([tongues, threads, clouds], -1) * 255 + .5).astype(np.uint8)).save(out, optimize=True)
