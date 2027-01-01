import math
import numpy as np
from wide_kit import *

def puffs(p, y, seed, inks, size=70, x=(-40, 1820), cover=1.):
    """A row of cloud with a flat bottom."""
    random, row, at = np.random.default_rng(seed), Mask(), x[0]
    while at < x[1]:
        r = random.uniform(.7, 1.2) * size
        row.circle(at, y, r, r * .62)
        at += r * .95
    p.ink(row, *inks, np.clip((Y - y + size * .6) / (size * 1.5), 0, 1), cover=cover)



def ground(p, y, seed, inks=("b8562e", "4a1a11"), count=44):
    """Flat plates of rock, as on the photos of Venera."""
    p.ink(Mask().shape(curve([(-40, y + 6), (220, y - 8), (520, y + 5), (800, y - 6), (1300, y + 6), (1820, y - 2)]) + [(1820, 1040), (-40, 1040)]), *inks, down(y - 40, 1010))
    random = np.random.default_rng(seed)
    for i in range(count):
        t = (i + .5) / count
        x, py, wide = random.uniform(-20, 1800), y + 26 + (985 - y) * t, 34 + 62 * t
        plate = [(x + math.cos(a) * wide * random.uniform(.8, 1.15), py + math.sin(a) * wide * .26 * random.uniform(.8, 1.15)) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        p.ink(Mask().shape([(a, b + 8) for a, b in plate]), "4a1a11", "2c0f0a", .6, cover=.7)
        p.ink(Mask().shape(plate), "e08a52", "9c4526", np.clip((Y - py + 20) / 60, 0, 1))



def cube(p, x, foot, r, cover=1.):
    """An ice cube, seen a bit from above."""
    face = [(x - r, foot - r * 1.25), (x + r * .55, foot - r * 1.25), (x + r * .55, foot), (x - r, foot)]
    top = [(x - r, foot - r * 1.25), (x - r * .5, foot - r * 1.7), (x + r * 1.05, foot - r * 1.7), (x + r * .55, foot - r * 1.25)]
    side = [(x + r * .55, foot - r * 1.25), (x + r * 1.05, foot - r * 1.7), (x + r * 1.05, foot - r * .45), (x + r * .55, foot)]
    p.ink(Mask().shape(face), "e6f6ee", "8fc3ba", np.clip((X - x + r) / (2.2 * r), 0, 1), cover=cover)
    p.ink(Mask().shape(top), "ffffff", "d5ece2", .15, cover=cover)
    p.ink(Mask().shape(side), "8fc3ba", "4b9390", .45, cover=cover)
    p.flat(Mask().line([(x - r * .72, foot - r * .95), (x - r * .72, foot - r * .4)], r * .1).line([(x - r * .5, foot - r * .95), (x - r * .5, foot - r * .7)], r * .08), "ffffff")

