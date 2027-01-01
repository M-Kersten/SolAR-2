"""The shadow of the rock in balance on the high rock, painted into the ground around it.

   python3 shade_balanced.py WORK OUT Mars_Ground_Lookout.jpg NEW.jpg
WORK has near_lookout.npz (the ground, from build_ground.py) and OUT has balanced.npz (the rock, from build_unity.py). Run it once on a new
picture of build_gale.py, never twice on the same one. The rock is 10 m away, where the shadow map of the headset ends, and build_gale.py
does not have it, so without this it stands on the ground without a shadow and seems to float."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from gale import SUN

CORNER, WIDE = (-3, 102), 22        # The part of the land that the picture shows, in metres (_Corner of Mars_Gale_Near_Lookout)
IN_SHADOW = np.array([.36, .33, .35])  # The same as InShadow in GaleLand.shader: what is left without the sun
AT_THE_FOOT = .55                   # How much of the light from the sky the rock takes away right beside it
REACH = .22                         # Metres: how far that goes
DARKEST = .02                       # GaleLand.shader takes what is darker than this for ground that was never painted
STEP = .1                           # Metres between the heights for which the shadow is drawn


def blurred(values, reach):
    """PIL does not blur numbers behind the comma"""
    steps = np.arange(-int(reach * 3), int(reach * 3) + 1)
    weights = np.exp(-.5 * (steps / reach) ** 2)
    weights /= weights.sum()
    edge = len(steps) // 2
    for axis in (0, 1):
        wide = np.pad(values, [(edge, edge) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        values = np.apply_along_axis(np.convolve, axis, wide, weights, "valid")
    return values


def main(work, out, source, target):
    picture = Image.open(source).convert("RGB")
    size = picture.width
    scale = size / WIDE

    def pixels(x, y):
        return (x - CORNER[0]) * scale, size - (y - CORNER[1]) * scale

    def soft(image, metres):
        return image.filter(ImageFilter.GaussianBlur(metres * scale))

    rock = np.load(f"{out}/balanced.npz")
    points, faces = rock["p"], rock["f"]
    ground = np.load(f"{work}/near_lookout.npz")["p"]
    # How high the ground is, for every pixel: the points of its net, spread out
    px, py = pixels(ground[:, 0], ground[:, 1])
    cells = 220
    where = np.clip((np.stack([py, px]) * cells / size).astype(int), 0, cells - 1)
    total, count = np.zeros((cells, cells), np.float32), np.zeros((cells, cells), np.float32)
    np.add.at(total, tuple(where), ground[:, 2] - 19)
    np.add.at(count, tuple(where), 1)
    total, count = (blurred(a, 2) for a in (total, count))
    high = np.where(count > 1e-3, total / np.maximum(count, 1e-3), 0) + 19
    high = np.asarray(Image.fromarray(high.astype(np.float32)).resize((size, size), Image.BICUBIC))

    way, up = math.radians(SUN[0]), math.radians(SUN[1])
    run = np.array([-math.sin(way), -math.cos(way)]) / math.tan(up)  # So far a shadow goes for every metre of height

    def cast(level, along):
        """What the rock covers of ground at this height. along: with its shadow, or only where it stands"""
        above = points[:, 2] - level
        x, y = pixels(points[:, 0] + run[0] * above * along, points[:, 1] + run[1] * above * along)
        sheet = Image.new("L", (size, size))
        pen = ImageDraw.Draw(sheet)
        for face in faces:
            if above[face].max() > 0 and (along or above[face].min() < .12):
                pen.polygon([(x[i], y[i]) for i in face], fill=255)
        return sheet

    levels = np.arange(18.8, 19.61, STEP)
    shadow = np.zeros((size, size), np.float32)
    for level in levels:
        share = np.clip(1 - np.abs(np.clip(high, levels[0], levels[-1]) - level) / STEP, 0, 1)
        if share.any():
            shadow += share * np.asarray(soft(cast(level, 1), .02), np.float32) / 255
    # The sun is a disk: the further from the rock, the softer the edge
    x, y = np.meshgrid((np.arange(size) + .5) / scale + CORNER[0], CORNER[1] + (size - np.arange(size) - .5) / scale)
    middle = points.mean(0)
    away = np.clip(((x - middle[0]) * run[0] + (y - middle[1]) * run[1]) / np.linalg.norm(run) / 12, 0, 1)
    softer = np.asarray(soft(Image.fromarray((shadow.clip(0, 1) * 255).astype(np.uint8)), .06), np.float32) / 255
    shadow = shadow.clip(0, 1) * (1 - away) + softer * away
    at_foot = np.asarray(soft(cast(float(np.median(high[np.hypot(x - middle[0], y - middle[1]) < 1.5])), 0), REACH), np.float32) / 255

    old = np.asarray(picture, np.float32) / 255
    light = np.where(old <= .04045, old / 12.92, ((old + .055) / 1.055) ** 2.4)
    new = light * (1 - shadow[..., None] * (1 - IN_SHADOW)) * (1 - AT_THE_FOOT * np.clip(at_foot * 1.8, 0, 1))[..., None]
    lift = np.maximum(1, np.minimum(light[..., 0], DARKEST) / np.maximum(new[..., 0], 1e-5))
    new = new * lift[..., None]
    new = np.where(new <= .0031308, new * 12.92, 1.055 * np.maximum(new, 1e-6) ** (1 / 2.4) - .055)
    changed = (shadow > .004) | (at_foot > .004)
    done = np.where(changed[..., None], new, old)
    Image.fromarray((done.clip(0, 1) * 255 + .5).astype(np.uint8)).save(target, quality=95, subsampling=0)


if __name__ == "__main__":
    main(*sys.argv[1:5])
