"""Paints the maps of the moons Io and Europa, for the balls in the sky and for the little Io in its cup.   python3 moon_maps.py OUT
A map is 360 x 180 degrees, with north above. The map of Io says in its alpha how easily a spot starts to glow: the lava lakes first, then the cracks."""
import os
import sys

import numpy as np
from PIL import Image

WIDE, HIGH = 1024, 512
around = ((np.arange(WIDE) + .5) / WIDE - .5) * 2 * np.pi
up = (.5 - (np.arange(HIGH) + .5) / HIGH) * np.pi
around, up = np.meshgrid(around, up)
place = np.stack([np.cos(up) * np.sin(around), np.sin(up), np.cos(up) * np.cos(around)], -1)


def noise(scale, octaves, seed, softer=.62):
    """Smooth noise on a ball, between about -1 and 1."""
    total, strength, waves = np.zeros((HIGH, WIDE)), 1., np.random.default_rng(seed)
    for octave in range(octaves):
        for _ in range(9):
            way = waves.normal(size=3)
            way *= scale * 2 ** octave / np.linalg.norm(way) * waves.uniform(.7, 1.3)
            total += strength * .32 * np.sin(place @ way + waves.uniform(0, 6.3))
        strength *= softer
    return total


def cracks(scale, seed, octaves=3):
    """1 on thin lines that wander over the ball."""
    return np.exp(-np.abs(noise(scale, octaves, seed)) * 9)


def spots(count, small, big, seed, most=.95):
    """0 in the middle of the nearest round spot, 1 on its edge."""
    dice, best = np.random.default_rng(seed), np.full((HIGH, WIDE), 99.)
    rough = .34 * noise(15, 3, seed + 1)
    for _ in range(count):
        way = dice.normal(size=3)
        way /= np.linalg.norm(way)
        if abs(way[1]) > most:
            continue
        size = np.radians(np.exp(dice.uniform(np.log(small), np.log(big))))
        best = np.minimum(best, np.arccos(np.clip(place @ way, -1, 1)) / size + rough)
    return best


def mix(a, b, t):
    return a + (np.asarray(b, float) - a) * np.clip(t, 0, 1)[..., None]


def save(name, colour, alpha=None):
    colour = np.where(colour <= .0031308, colour * 12.92, 1.055 * np.maximum(colour, 1e-9) ** (1 / 2.4) - .055)
    parts = [colour] if alpha is None else [colour, alpha[..., None]]
    picture = Image.fromarray((np.clip(np.concatenate(parts, -1), 0, 1) * 255 + .5).astype(np.uint8))
    picture.save(os.path.join(sys.argv[1], name), optimize=True)
    print(name, picture.size, picture.mode)


def io():
    pole = np.abs(np.sin(up))
    colour = np.ones((HIGH, WIDE, 3)) * [.76, .60, .23]
    colour = mix(colour, [.90, .86, .66], .42 + 1.25 * noise(3, 5, 1) - 1. * pole ** 2)
    colour = mix(colour, [.68, .36, .12], 1.2 * noise(4, 5, 2) - .18)
    colour = mix(colour, [.33, .19, .10], 1.7 * (pole - .66) + .45 * noise(6, 4, 3))
    colour = mix(colour, [.55, .58, .31], 1.0 * noise(5, 4, 4) - .42)
    # Around every lava lake the ground is stained, and one of them has a wide red ring, like the volcano Pele
    lakes = spots(95, 1.6, 4.6, 5)
    colour = mix(colour, [.42, .21, .08], .62 * np.exp(-(np.maximum(lakes - .8, 0) / 1.5) ** 2))
    pele = np.degrees(np.arccos(np.clip(place @ np.array([np.sin(.5) * np.cos(-.32), np.sin(-.32), np.cos(.5) * np.cos(-.32)]), -1, 1))) + 1.6 * noise(12, 3, 9)
    colour = mix(colour, [.62, .16, .06], .72 * np.exp(-((pele - 15) / 3.6) ** 2))
    colour = mix(colour, [.055, .04, .034], 2.2 * (1 - lakes) + .3)
    colour *= (1 + .10 * noise(26, 3, 12))[..., None]
    lines = np.maximum(cracks(3.2, 21), .8 * cracks(6.5, 22))
    save("Jupiter_IoMap.png", colour, np.maximum(np.clip(lines * .78 + .10 * noise(9, 3, 23), 0, .80), np.clip(1.5 - lakes, 0, 1)))


def europa():
    colour = np.ones((HIGH, WIDE, 3)) * [.80, .79, .74]
    colour = mix(colour, [.66, .74, .82], .5 * noise(2.5, 4, 31) + .15)
    colour = mix(colour, [.44, .27, .16], .85 * noise(3.4, 6, 32, .70) - .20)
    dice = np.random.default_rng(33)
    lines = np.zeros((HIGH, WIDE))
    for i in range(120):  # Every crack is a part of a big circle around the moon, and wanders a little
        way = dice.normal(size=3)
        way /= np.linalg.norm(way)
        aside = place @ way + .022 * noise(4, 3, 100 + i) - dice.uniform(-.7, .7) * (i % 3 == 0)
        middle = np.cross(way, dice.normal(size=3))
        middle /= np.linalg.norm(middle)
        there = 1 / (1 + np.exp(-(place @ middle - dice.uniform(-.3, .7)) * 9))
        wide = np.exp(dice.uniform(np.log(.0035), np.log(.013)))
        line = np.exp(-(aside / wide) ** 2) * (1 - .55 * np.exp(-(aside / (wide * .3)) ** 2))
        lines = np.maximum(lines, line * there * dice.uniform(.35, 1))
    colour = mix(colour, [.40, .19, .10], .92 * lines)
    colour = mix(colour, [.93, .94, .93], 1.6 * (.9 - spots(16, .5, 1.6, 35)))
    save("Jupiter_EuropaMap.png", colour * (1 + .05 * noise(22, 3, 36))[..., None])


io()
europa()
