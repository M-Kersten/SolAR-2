"""Paints the face of the moon Io that is always turned to Jupiter, in the soft light that comes back from Jupiter.   python3 io_face.py OUT.png
Yellow sulphur, white frost, brown poles and dark lava lakes. Two of them glow: Loki on the right and Janus on the left, where they really are."""
import sys

import numpy as np
from PIL import Image, ImageFilter

SIZE = 512
random = np.random.default_rng(7)


def noise(scale, octaves, seed):
    """Smooth noise on a ball, between about -1 and 1."""
    total, strength = np.zeros((SIZE, SIZE)), 1.
    waves = np.random.default_rng(seed)
    for octave in range(octaves):
        for _ in range(10):
            direction = waves.normal(size=3)
            direction *= scale * 2 ** octave / np.linalg.norm(direction) * waves.uniform(.7, 1.3)
            total += strength * .3 * np.sin(x * direction[0] + y * direction[1] + z * direction[2] + waves.uniform(0, 6.3))
        strength *= .62
    return total


def spot(longitude, latitude, radius):
    """0 in the middle of a round spot, 1 on its edge. East is to the right."""
    a, b = np.radians(longitude), np.radians(latitude)
    near = np.clip(x * np.sin(a) * np.cos(b) + y * np.sin(b) + z * np.cos(a) * np.cos(b), -1, 1)
    return np.degrees(np.arccos(near)) / radius


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


x, y = np.meshgrid((np.arange(SIZE) + .5) / SIZE * 2 - 1, 1 - (np.arange(SIZE) + .5) / SIZE * 2)
away = np.sqrt(x * x + y * y)
x, y = x / np.maximum(1, away), y / np.maximum(1, away)  # Runs on past the edge
z = np.sqrt(np.maximum(0, 1 - x * x - y * y))

colour = np.array([.80, .66, .30]) * np.ones((SIZE, SIZE, 3))
colour = mix(colour, np.array([.92, .88, .70]), .5 + 1.3 * noise(3, 5, 1) - 1.1 * np.abs(y) ** 2)
colour = mix(colour, np.array([.72, .42, .17]), 1.2 * noise(4, 5, 2) - .15)
colour = mix(colour, np.array([.36, .22, .12]), 1.6 * (np.abs(y) - .62) + .5 * noise(6, 4, 3))
colour = mix(colour, np.array([.62, .64, .38]), 1.1 * noise(5, 4, 4) - .35)
for _ in range(46):  # Lava lakes, each with a stain around it
    at = spot(random.uniform(-80, 80), np.degrees(np.arcsin(random.uniform(-.9, .9))), random.uniform(1.6, 4.2)) + .35 * noise(14, 3, 5)
    colour = mix(colour, np.array([.45, .24, .10]), .5 * np.exp(-(at / 2.6) ** 2))
    colour = mix(colour, np.array([.07, .05, .04]), 1.4 - at)
light = np.array([1., .86, .68]) * (.13 * (.30 + .70 * z ** .55))[..., None]  # Jupiter is large in the sky there, so the edge is hardly darker
picture = colour * light
for longitude, latitude, radius, power in ((51, 13, 5.5, 1.), (-38, -4, 3., .62)):
    at = spot(longitude, latitude, radius) + .2 * noise(16, 2, 6)
    picture += np.array([1., .34, .07]) * (power * (.85 * np.exp(-at ** 4) + .10 * np.exp(-at / 1.6)))[..., None]
picture = np.where(picture <= .0031308, picture * 12.92, 1.055 * np.maximum(picture, 1e-9) ** (1 / 2.4) - .055)
Image.fromarray((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save(sys.argv[1])
