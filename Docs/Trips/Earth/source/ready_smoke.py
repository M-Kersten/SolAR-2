"""Makes the smoke of build_smoke.py ready for the game: without the loose crumbs around it, and thinner to its edges. A cloud that
gets older loses its thinnest parts first, so alpha has to tell how thick it is everywhere.
   python3 ready_smoke.py IN OUT       (both are folders with Smoke_1.png and Smoke_2.png)"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

IN, OUT = sys.argv[1:3]
one, two = (np.asarray(Image.open(os.path.join(IN, f"Smoke_{k}.png"))).astype(np.float32) / 255 for k in (1, 2))
size = one.shape[0] // 2
CONTRAST = 1.5  # The higher parts of the smoke lighter, and the folds darker
one, two = one.copy(), two.copy()


def blur(x, radius):
    """A soft version of it. Not with 8 bits, because that draws lines in soft edges."""
    n = x.shape[0]
    wave = np.exp(-2 * (np.pi * radius * np.fft.fftfreq(n)) ** 2)
    return np.fft.irfft2(np.fft.rfft2(x) * wave[:, None] * wave[None, :n // 2 + 1], x.shape).astype(np.float32)


def wisps(n, seed):
    """Threads and holes from large to small, that go on at the other side. Around 0, and mostly between -1 and 1."""
    random = np.random.default_rng(seed)
    x = np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]
    far = np.maximum(np.hypot(*x) * n, 1)
    total = 0
    for k in range(2):  # Where two of them are almost the same there is a fold, and folds look like smoke
        wave = np.fft.rfft2(random.normal(size=(n, n))) * far ** -2.6 * (far > 2.5)
        field = np.fft.irfft2(wave, (n, n))
        total = field / field.std() - total
    fold = np.abs(total) / np.abs(total).mean()
    return np.clip(fold - 1, -1, 1.6).astype(np.float32)


def step(low, high, x):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


for j in range(2):
    for i in range(2):
        part = (slice(j * size, (j + 1) * size), slice(i * size, (i + 1) * size))
        thick = one[part][..., 3]
        solid = Image.fromarray(((thick > .3) * 255).astype(np.uint8))
        solid = solid.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(21))  # Without holes and crumbs
        ImageDraw.floodfill(solid, (size // 2, size // 2), 128)
        body = (np.asarray(solid) == 128).astype(np.float32)
        y, x = np.mgrid[:size, :size] / (size - 1) * 2 - 1
        away = np.hypot(x, y)
        keep = step(.50, 1.0, blur(body, size * .035)) * .5 + step(.42, 1.0, blur(body, size * .085)) * .5
        keep *= step(1.0, .74, away)
        inside = step(.45, .95, keep)
        for picture in (one, two):  # The light in it is a square root, and already as thin as the smoke
            light = picture[part][..., :3] ** 2 / np.maximum(thick, .25)[..., None]
            solid = step(.7, .97, blur(thick, 2.5))  # Not where there is a hole in it
            weight = body * solid * (.02 + inside)
            for k in range(3):  # An edge is so thin that it is lit all over. That would draw a line around every cloud
                calm = blur(np.minimum(light[..., k], 1.) * weight, 16) / np.maximum(blur(weight, 16), .004)
                light[..., k] = calm + (light[..., k] - calm) * inside * solid
            light = CONTRAST * np.clip(light, 0, 1) ** 1.55
            picture[part][..., :3] = np.sqrt(np.clip(light, 0, 1))  # From here on it is the light on the smoke, however thin it is
        # In the middle it is thick, and to the edge it gets thinner in lumps and threads
        middle = np.clip((blur(body, size * .14) - .34) / .64, 0, 1)
        lumps = one[part][..., 1] ** 2 + two[part][..., 2] ** 2
        lumps = np.clip((blur(lumps, 3) - blur(lumps, 20)) * 2.4, -.4, .4)
        torn = .30 * wisps(size, 10 + 2 * j + i) + .75 * lumps
        thickness = np.clip(middle * 1.06 + torn * (.30 + .45 * (1 - middle)), 0, 1) * step(.0, .55, keep)
        for picture in (one, two):
            picture[part][..., 3] = np.clip(blur(thickness, 3), 0, 1) * step(1.0, .80, away)
os.makedirs(OUT, exist_ok=True)
# Outside the smoke the colour of its edge goes on, so that smaller versions of the picture have no dark rim
for k, picture in ((1, one), (2, two)):
    weight = (picture[..., 3] > .02).astype(np.float32)
    colour = picture[..., :3] * weight[..., None]
    for radius in (4, 12, 40):
        near = blur(weight, radius)
        spread = np.stack([blur(picture[..., c] * weight, radius) for c in range(3)], -1) / np.maximum(near, .004)[..., None]
        empty = (weight < .5) & (near > .01)
        picture[..., :3][empty] = np.clip(spread[empty], 0, 1)
        weight = np.maximum(weight, empty)
    Image.fromarray((np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, f"Smoke_{k}.png"))
