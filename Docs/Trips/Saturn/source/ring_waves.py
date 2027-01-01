"""The lines in the ring where you surf: its colour from the edge of the gap to far behind.

    python3 ring_waves.py OUT      writes Saturn_Waves_Lines.png

To the right: into the ring, away from the gap. Alpha is how much light the ring stops there.
The wave itself is not a picture: that is a formula, in RingWaves.hlsl and RingWake.cs."""
import sys
import numpy as np
from PIL import Image


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hash2(x, y, seed=0):
    h = (x.astype(np.int64) * 374761393 + y.astype(np.int64) * 668265263 + seed * 974711) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff) / 16777216.


def noise(x, y, seed=0):
    i, j = np.floor(x), np.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (hash2(i, j, seed) * (1 - u) + hash2(i + 1, j, seed) * u) * (1 - v) + (hash2(i, j + 1, seed) * (1 - u) + hash2(i + 1, j + 1, seed) * u) * v


# How the ring looks from the far edge of the gap to the planet. Real distances are squeezed more and more, or the horizon would hide everything
def lines(out):
    """To the right: the logarithm of the distance, from 0 to 420 metres"""
    N = 2048
    u = (np.arange(N) + .5) / N
    d = 2. * (np.exp(u * np.log(1 + 420 / 2.)) - 1)
    pixel = np.gradient(d)
    tone, amount = np.full(N, .62), .0
    for i, f in enumerate((.11, .37, 1.1, 2.9, 7.3, 17., 39.)):
        keep = 1 - smooth(.25, .6, pixel * f)
        tone += keep * (.34, .30, .26, .22, .20, .16, .12)[i] * (noise(d * f, d * 0, 40 + i) - .5)
    stop = np.full(N, .93)
    warm = np.zeros(N)
    gap = lambda a, b, soft=.05: smooth(a - soft, a + soft, d) * smooth(b + soft, b - soft, d)
    stop *= 1 - .97 * gap(36, 37.2, .15)                          # The Encke gap
    division = gap(72, 88, .8)
    stop = stop * (1 - division) + division * (.16 + .10 * noise(d * 1.1, d * 0, 60))
    inner = smooth(87, 90, d)                                      # Ring B: the brightest
    tone = tone + inner * .20
    warm = smooth(90, 250, d)
    stop = stop * (1 - smooth(250, 262, d) * .80) * smooth(420, 330, d)
    stop *= smooth(0, .10, d + .05)
    color = np.stack([.98 - .05 * warm, .905 - .10 * warm, .775 - .16 * warm], -1) * np.clip(tone, .15, 1)[:, None]
    srgb = np.where(color < .0031308, color * 12.92, 1.055 * np.maximum(color, 1e-6) ** (1 / 2.4) - .055)
    row = np.concatenate([srgb, stop[:, None]], -1)
    Image.fromarray((np.clip(np.repeat(row[None], 4, 0), 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(out + "/Saturn_Waves_Lines.png")


if __name__ == "__main__":
    lines(sys.argv[1])
