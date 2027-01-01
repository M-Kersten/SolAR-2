"""Makes the paintings of the two high places on Venus ready for the game, after build_places.py.
   python3 ready_high.py IN/ OUT/ SPOT...
More than ready_places.py does: air in front of what is far away, from the distances that were measured (SPOT_distance.npz), and the light of
the lava with four sources in one picture. It works in strips, so it needs little memory."""
import math
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
# Smoke hangs in the crater, and the lava lights it from below. Until the other side, not further: metres, and how much of it there is
SMOKE = {"Volcano": (30, 230, 420, .34, (.42, .165, .045))}


# Below the mountain lies a sea of haze: it starts so many metres under the eyes, it is closed so many metres under them, and how much of it there is
SEA = {"Summit": (70, 620, .52, (0.571, 0.217, 0.044))}

# Where a crack in the frost is filled up: yaw, pitch, and how wide and high, in degrees
MEND = {"Summit": [(-2.5, -25.6, 24, 6.5)]}


def linear(code):
    c = code.astype(np.float32) / 255
    return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def coded(light):
    return (np.where(light < .0031308, light * 12.92, 1.055 * np.maximum(light, 1e-6) ** (1 / 2.4) - .055) * 255 + .5).clip(0, 255).astype(np.uint8)


def with_air(picture, spot, folder):
    start, reach, end, most, colour = SMOKE[spot]
    near = np.load(f"{folder}{spot}_distance.npz")["near"].astype(np.float32)
    share = Image.fromarray(np.where(near > 1 / end, (1 - np.exp(-np.maximum(1 / np.maximum(near, 1e-5) - start, 0) / reach)) * most, 0).astype(np.float32))
    # Only inside the crater: ahead, and thinner towards the edge above it
    share = np.asarray(share.resize(picture.size, Image.BILINEAR))
    out, wide, high = np.empty((picture.height, picture.width, 3), np.uint8), *picture.size
    ahead = np.clip(1.5 - np.abs((np.arange(wide) + .5) / wide - .5) * 360 / 45, 0, 1)
    for top in range(0, high, 256):
        part = np.asarray(picture.crop((0, top, wide, min(high, top + 256))))
        fog = (share[top:top + 256] * ahead)[..., None]
        out[top:top + 256] = coded(linear(part) * (1 - fog) + np.array(colour, np.float32) * fog)
    return Image.fromarray(out)


def soften(a, wide, high):
    """A soft average, wide by high. Three times a flat one comes close to a real blur. The picture goes round, left to right."""
    for _ in range(3):
        for radius, axis, mode in ((wide, 1, "wrap"), (high, 0, "edge")):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (radius + 1, radius)
            total = np.cumsum(np.pad(a, pad, mode=mode), axis, dtype=np.float64)
            size = a.shape[axis]
            a = ((np.take(total, range(2 * radius + 1, 2 * radius + 1 + size), axis) - np.take(total, range(size), axis)) / (2 * radius + 1)).astype(np.float32)
    return a


def light_of_lava(far, things, folder):
    """The light map of the volcano. The wall on the other side is so far away that its light came out in teeth, so there it is made soft, and
    the picture of the wall itself says where the ledges are. things = where something close by stands in front, which keeps its own light."""
    light = np.load(folder + "Volcano_glow.npy").astype(np.float32)
    near = np.load(folder + "Volcano_distance.npz")["near"].astype(np.float32)
    away = np.where(near > 0, 1 / np.maximum(near, 1e-5), 1e6)
    pitch = 90 - (np.arange(near.shape[0]) + .5) / near.shape[0] * 180
    grey = np.asarray(far.resize((near.shape[1], near.shape[0]), Image.BOX).convert("L")).astype(np.float32)
    ledges = np.clip(grey / np.maximum(soften(grey, 40, 14), 1), .55, 1.7) ** 1.6
    free = 1 - np.asarray(things.resize((near.shape[1], near.shape[0]), Image.BILINEAR)).astype(np.float32) / 255
    wall = ((away > 60) & (away < 500) & (free > .99)).astype(np.float32)
    weight = np.maximum(soften(wall, 26, 5), 1e-3)
    # The highest part is drawn on the sky, which has no lava light. So the light is gone before that
    fade = np.clip((-.8 - pitch) / 4.5, 0, 1)[:, None]
    edge = soften(np.clip((away - 60) / 60, 0, 1), 2, 2) * free
    for i in range(3):
        smooth = soften(light[..., i] * wall, 26, 5) / weight * ledges * (fade * (2 - fade)) * (away < 500)
        light[..., i] = light[..., i] * (1 - edge) + smooth * edge
    # The rivers on the plain are painted already, with the air in front of them
    light[..., 3] *= away < 30
    return Image.fromarray(light.clip(0, 255).astype(np.uint8))


def with_sea(picture, spot, folder):
    """The land far below fades into haze, in banks. What stands higher sticks out of it."""
    start, closed, most, colour = SEA[spot]
    near = np.load(f"{folder}{spot}_distance.npz")["near"].astype(np.float32)
    high, wide = near.shape
    pitch = (.5 - (np.arange(high) + .5) / high) * np.pi
    yaw = ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi
    away = np.where(near > 0, 1 / np.maximum(near, 1e-5), 0)
    below = -away * np.sin(pitch)[:, None]
    flat = away * np.cos(pitch)[:, None]
    x, y = flat * np.sin(yaw), flat * np.cos(yaw)
    lumps = sum(np.sin(x / size + 1.7 * np.sin(y / size * 1.3 + i)) * np.sin(y / size * .8 + i * 2.1) * part for i, (size, part) in enumerate(((900, .5), (380, .3), (170, .2))))
    deep = np.clip((below * (1 + .45 * lumps) - start) / (closed - start), 0, 1)
    share = Image.fromarray((deep ** .7 * most).astype(np.float32)).resize(picture.size, Image.BILINEAR)
    out = np.empty((picture.height, picture.width, 3), np.uint8)
    for top in range(0, picture.height, 256):
        part = linear(np.asarray(picture.crop((0, top, picture.width, min(picture.height, top + 256)))))
        fog = np.asarray(share.crop((0, top, picture.width, min(picture.height, top + 256))))[..., None]
        out[top:top + 256] = coded(part * (1 - fog) + np.array(colour, np.float32) * fog)
    return Image.fromarray(out)


def mended(picture, spot):
    """Fills cracks in the frost whose shade came out in teeth, with the frost around them."""
    for yaw, pitch, wide, high in MEND[spot]:
        k = picture.width / 360
        left, top = int((yaw - wide / 2 + 180) * k), int((90 - pitch - high / 2) * k)
        part = np.asarray(picture.crop((left, top, left + int(wide * k), top + int(high * k)))).astype(np.float32)
        grey = part.mean(-1)
        dark = soften((grey < .93 * soften(np.minimum(grey, 255), 70, 40)).astype(np.float32), 5, 5) > .04
        rest = (~dark).astype(np.float32)
        filled = np.stack([soften(part[..., i] * rest, 18, 12) / np.maximum(soften(rest, 18, 12), 1e-3) for i in range(3)], -1)
        grain = np.stack([np.roll(part[..., i] - soften(part[..., i], 5, 5), part.shape[0] // 3, 0) for i in range(3)], -1) * np.roll(rest, part.shape[0] // 3, 0)[..., None]
        y, x = (np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * .08) for n in part.shape[:2])
        share = (soften(dark.astype(np.float32), 5, 5) * 1.6).clip(0, 1) * np.minimum(1, np.minimum(y[:, None], x[None]))
        picture.paste(Image.fromarray((part + (filled + grain - part) * share[..., None]).clip(0, 255).astype(np.uint8)), (left, top))
    return picture


def crystals(picture, folder, file, count=1500):
    """Where the frost can glitter: places on everything white within 14 metres, seen from the eyes. X, Y (up) and Z (ahead), as in the game."""
    near = np.load(folder + "Summit_all.npz")["near"].astype(np.float32)
    high, wide = near.shape
    chance = np.random.default_rng(12)
    small = np.asarray(picture.resize((wide, high), Image.BOX)).astype(np.float32)
    places = []
    while len(places) < count:
        way = chance.normal(0, 1, 3)
        way /= np.linalg.norm(way)
        row, column = int((.5 - math.asin(way[1]) / math.pi) * high), int((math.atan2(way[0], way[2]) / (2 * math.pi) + .5) * wide)
        row, column = min(row, high - 1), min(column, wide - 1)
        away = 1 / max(near[row, column], 1e-5)
        r, g, b = small[row, column]
        # Not under the feet. And evenly over the frost, so far away there are more of them in a degree
        if way[1] < .5 and 1.7 < away < 14 and r + g + b > 390 and chance.random() < (away / 14) ** .8:
            places.append(way * (away - .012))
    np.savetxt(file, np.array(places), fmt="%.3f")


def main():
    source, target, *spots = sys.argv[1:]
    for spot in spots:
        far, near = (Image.open(f"{source}{spot}_{layer}.ppm") for layer in ("far", "near"))
        small = (near.width // 8, near.height // 8)
        a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
        if spot in SMOKE:
            far = with_air(far, spot, source)
        if spot in SEA:
            crystals(near, source, f"{source}Summit_crystals.txt")
            far = mended(with_sea(far, spot, source), spot)
        far.save(f"{target}Venus_{spot}_Far.jpg", quality=92, subsampling=0)
        # Only the near things are ever seen in the near picture. The rest is soft, and that saves half of the file
        things = Image.fromarray(((np.abs(a - b).max(-1) > 3) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
        soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
        soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
        soft.save(f"{target}Venus_{spot}_Near.jpg", quality=90)
        if spot == "Volcano":
            light_of_lava(far, things, source).save(f"{target}Venus_Volcano_Glow.png", optimize=True)
        print(spot, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")


if __name__ == "__main__":
    main()
