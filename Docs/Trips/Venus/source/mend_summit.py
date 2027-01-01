"""Repairs in the two finished paintings of the silver top, without painting them again (half a minute).
   python3 mend_summit.py IN/ OUT/ Summit_distance.npz        IN and OUT hold Venus_Summit_Near.jpg and Venus_Summit_Far.jpg
1. The bare ground around the foot of the tall rock on the right gets frost, and a bank of frost lies against that foot, so the rock stands in it.
2. Air in front of the walls: more of it further away, so sharp rocks stand out against them.
Start from the pictures of ready_high.py, not from pictures that were mended before."""
import sys

import numpy as np
from PIL import Image, ImageDraw

from ready_high import coded, linear, soften

Image.MAX_IMAGE_PIXELS = None
# The part with the tall rock: left, top, right, bottom in the painting, and the outline of the bare ground around its foot
PART = (5800, 1500, 6900, 2300)
BARE = [(6010, 1800), (6130, 1790), (6400, 1760), (6480, 1800), (6640, 1880), (6660, 2060), (6440, 2130), (6200, 2075), (6020, 2060), (5960, 1960)]
ROCK = (6095, 1500, 6500, 2010)
# Where the foot of the rock is, from left to right
FOOT = [(6095, 1885), (6135, 1908), (6182, 1951), (6326, 1964), (6437, 1938), (6500, 1850)]
# The outline of its lower half. There it is as dark as the ground behind it, so the two pictures don't tell where it is
LOWER = [(6140, 1700), (6470, 1740), (6484, 1810), (6478, 1874), (6437, 1940), (6326, 1964), (6182, 1953), (6132, 1908)]
BANK = 34  # pixels that the frost lies up against the rock
# Air: starts at so many metres, half way to the most of it after so many, the most of it, and its light
AIR = (9, 25, .40, (.571, .235, .060))


def soft(a, r):
    return soften(a, r, r)


def hills(shape, seed):
    """Uneven, between about -1 and 1"""
    chance = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    for size, part in ((90, .5), (38, .3), (15, .2)):
        small = chance.random((shape[0] // size + 3, shape[1] // size + 3)).astype(np.float32) * 2 - 1
        out += part * np.asarray(Image.fromarray(small).resize((shape[1], shape[0]), Image.BICUBIC))
    return out


def main():
    source, target, distances = sys.argv[1:4]
    far, near = (Image.open(f"{source}Venus_Summit_{layer}.jpg").convert("RGB") for layer in ("Far", "Near"))
    left, top, right, bottom = PART
    a, b = (np.asarray(picture.crop(PART)).astype(np.float32) for picture in (far, near))
    y, x = np.mgrid[top:bottom, left:right]

    def area(corners):
        shape = Image.new("L", (right - left, bottom - top))
        ImageDraw.Draw(shape).polygon([(px - left, py - top) for px, py in corners], fill=255)
        return np.asarray(shape).astype(np.float32) / 255

    # The dark ground in that area, filled with the frost around it and the grain of frost from below it
    grey = a.mean(-1)
    dark = soft(((grey < 128) & (area(BARE) > 0)).astype(np.float32), 5)
    dark = soft((dark > .12).astype(np.float32), 5).clip(0, 1)
    frost = ((grey > 138) & (soft(dark, 9) < .02)).astype(np.float32)
    around = np.stack([(soft(a[..., i] * frost, 45) + .02 * soft(a[..., i] * frost, 160)) / (soft(frost, 45) + .02 * soft(frost, 160) + 1e-5) for i in range(3)], -1)
    sample = np.asarray(far.crop((left, 2330, right, 2330 + bottom - top))).astype(np.float32)
    grain = sample - np.stack([soft(sample[..., i], 3) for i in range(3)], -1)
    snow = around * (.96 + .13 * hills(grey.shape, 3)[..., None]) + grain.clip(-9, 9)
    ground = a + (snow - a) * dark[..., None]
    # Less light comes under the rock
    foot = np.interp(x, *zip(*FOOT))
    inside = ((x > ROCK[0]) & (x < ROCK[2])).astype(np.float32)
    under = np.exp(-(((y - foot - 6) / 15) ** 2)) * soft(((x > ROCK[0] + 45) & (x < ROCK[2] - 70)).astype(np.float32), 18)
    ground *= 1 - .30 * under[..., None]
    far.paste(Image.fromarray(ground.clip(0, 255).astype(np.uint8)), (left, top))

    # The rock is where the two pictures differ. A bank of frost lies against its foot, higher in some places
    rock = (soft((np.abs(b - a).max(-1) > 14).astype(np.float32), 3) > .5) | (area(LOWER) > 0)
    lift = BANK * (1 + .75 * hills(grey.shape, 8)) * soft(inside, 8)
    # Only at this rock: others stand to the left of it and below it
    bank = ((y - (foot - lift)) / 7).clip(0, 1) * soft(inside * (y < foot + 150), 6)
    shade = .74 + .26 * ((y - (foot - lift)) / 30).clip(0, 1)
    out = b + (snow * shade[..., None] - b) * (bank * (y > 1700))[..., None]
    outside = soft((~rock).astype(np.float32), 2)[..., None] * soft(area([(6100, 1700), (6520, 1700), (6520, 2000), (6100, 2000)]), 8)[..., None]
    out = out + (ground - out) * outside * (1 - bank[..., None] * soft(inside, 3)[..., None])
    near.paste(Image.fromarray(out.clip(0, 255).astype(np.uint8)), (left, top))
    near.save(f"{target}Venus_Summit_Near.jpg", quality=90)

    metres = np.load(distances)["near"].astype(np.float32)
    start, reach, most, light = AIR
    away = np.where(metres > 1 / 2000, 1 / np.maximum(metres, 1e-5), 0)
    share = Image.fromarray(((1 - np.exp(-np.maximum(away - start, 0) / reach)) * most).astype(np.float32)).resize(far.size, Image.BILINEAR)
    for row in range(0, far.height, 256):
        box = (0, row, far.width, min(far.height, row + 256))
        air = np.asarray(share.crop(box))[..., None]
        far.paste(Image.fromarray(coded(linear(np.asarray(far.crop(box))) * (1 - air) + np.array(light, np.float32) * air)), box[:2])
    far.save(f"{target}Venus_Summit_Far.jpg", quality=92, subsampling=0)


if __name__ == "__main__":
    main()
