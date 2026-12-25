"""Makes the painted clouds of Jupiter and Venus ready for the game.   python3 prep_clouds.py IN/ OUT/ jupiter|jupiter_night|jupiter_shadow|venus_clouds
Two pictures: the colour, which runs on past the edge of the clouds, and how thick the clouds are. By day also the loose wisps, and
by night the light of the four strikes of lightning, one in each channel. In the shadow of Io it is the sunlight that comes and goes. And the shape to lay the pictures over, for build_clouds.py: one sheet around the eyes, as far away as the clouds are."""
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None


def read(name):
    raw = open(sys.argv[1] + name, "rb").read()
    head, body = raw.split(b"ENDHDR\n", 1)
    size = {line.split()[0]: line.split()[-1] for line in head.split(b"\n") if b" " in line}
    return np.frombuffer(body, np.uint8).reshape(int(size[b"HEIGHT"]), int(size[b"WIDTH"]), 4)


def run_on(colour, cover):
    """Fills the empty parts with the colour of the nearest clouds, or the edges get a dark line."""
    cover = cover[..., None].astype(np.float32) / 255
    levels = [(colour.astype(np.float32) * cover, cover)]
    while min(levels[-1][1].shape[:2]) > 2:  # Smaller and smaller, until everything is filled
        levels.append(tuple((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4 for a in levels[-1]))
    colour, cover = levels.pop()
    colour = colour / np.maximum(cover, 1e-4)
    for sum_, cover in reversed(levels):  # And back: each size only fills what the finer one left open
        size = (cover.shape[1], cover.shape[0])
        colour = np.stack([np.asarray(Image.fromarray(colour[..., i]).resize(size, Image.BILINEAR)) for i in range(colour.shape[2])], -1)
        colour = sum_ + colour * (1 - cover)
    return Image.fromarray(np.clip(colour, 0, 255).astype(np.uint8))


def blur(a, radius):
    """A soft average. The picture goes round, so the left side continues on the right."""
    reach = np.arange(-3 * radius, 3 * radius + 1)
    weights = np.exp(-.5 * (reach / radius) ** 2)
    weights /= weights.sum()
    around = sum(w * np.roll(a, r, 1) for w, r in zip(weights, reach))
    tall = np.pad(around, ((3 * radius, 3 * radius), (0, 0)), mode="edge")
    return sum(w * tall[3 * radius + r:3 * radius + r + a.shape[0]] for w, r in zip(weights, reach))


def shape(cover):
    """Splits the sheet in two: where nothing shines through, the headset does not have to draw what is behind it."""
    step = 2
    distance = np.fromfile(sys.argv[1] + NAME + "_near_depth.f32", np.float32).reshape(512, 1024)
    known, log = (distance > 0).astype(np.float32), np.log(np.maximum(distance, 1))
    result, weight = np.zeros_like(log), np.zeros_like(log) + 1e-9
    for radius in (4, 12, 40):  # Close to a cloud its own distance counts, further out the average of the area
        less = np.maximum(0, 1 - weight * 4)
        result += blur(log * known, radius) * less
        weight += blur(known, radius) * less
    log = result / weight
    yaws, pitches = np.arange(-180, 180, step), np.arange(-84, 42, step)
    at = lambda a, yaw, pitch: a[np.clip(((.5 - pitch / 180) * 512).astype(int), 0, 511), ((yaw / 360 + .5) * 1024).astype(int) % 1024]
    yaw, pitch = np.meshgrid(yaws, pitches)
    away = np.exp(at(log, yaw, pitch))
    a, b = np.radians(yaw), np.radians(pitch)
    points = np.stack([np.sin(a) * np.cos(b), np.cos(a) * np.cos(b), np.sin(b)], -1) * away[..., None]  # x = right, y = ahead, z = up, like Blender
    cells = np.asarray(cover.resize((1024, 512), Image.BOX))
    around = np.concatenate([cells[:, -16:], cells, cells[:, :16]], 1)
    thin = np.asarray(Image.fromarray(around).filter(ImageFilter.MinFilter(9)))[:, 16:-16]
    any_ = np.asarray(Image.fromarray(around).filter(ImageFilter.MaxFilter(9)))[:, 16:-16]
    parts, columns = {"CloudsSolid": [], "CloudsEdge": []}, len(yaws)
    for row in range(len(pitches) - 1):
        for column in range(columns):
            middle = np.array([yaws[column] + step / 2]), np.array([pitches[row] + step / 2])
            if at(any_, *middle)[0] < 3:
                continue
            right = (column + 1) % columns
            face = (row * columns + column, row * columns + right, (row + 1) * columns + right, (row + 1) * columns + column)
            parts["CloudsSolid" if at(thin, *middle)[0] > 253 else "CloudsEdge"].append(face)
    used = np.unique(np.concatenate([np.array(f).ravel() for f in parts.values()]))
    print("nearest %.1f m, furthest %.1f m," % (away.ravel()[used].min(), away.ravel()[used].max()), {name: len(faces) * 2 for name, faces in parts.items()}, "triangles")
    np.savez(sys.argv[2] + NAME + "_shape.npz", points=points.reshape(-1, 3), **{name: np.array(faces) for name, faces in parts.items()})


NAME = sys.argv[3]
near = read(NAME + "_near.pam")
run_on(near[..., :3], near[..., 3]).save(sys.argv[2] + NAME + "_near.jpg", quality=88 if NAME == "jupiter" else 92)
cover = Image.fromarray(near[..., 3])
cover.resize((4096, 2048), Image.BOX).save(sys.argv[2] + NAME + "_cover.png", optimize=True)
shape(cover)
light = {"jupiter_night": ("flash", "strikes"), "jupiter_shadow": ("sunlight", "sunlight")}.get(NAME)
if light:
    painted, ready = light
    close = read(NAME + "_near_" + painted + ".pam")
    run_on(close, np.asarray(cover.resize((close.shape[1], close.shape[0]), Image.BOX))).save(sys.argv[2] + NAME + "_near_" + ready + ".png")
    Image.fromarray(read(NAME + "_" + painted + ".pam")).save(sys.argv[2] + NAME + "_" + ready + ".png")
    Image.open(sys.argv[1] + NAME + ".ppm").save(sys.argv[2] + NAME + ".jpg", quality=92)
elif NAME == "venus_clouds":
    Image.open(sys.argv[1] + NAME + ".ppm").save(sys.argv[2] + NAME + ".jpg", quality=92)
else:
    puffs = read("wisps.pam")
    Image.merge("RGBA", (*run_on(puffs[..., :3], puffs[..., 3]).split(), Image.fromarray(puffs[..., 3]))).save(sys.argv[2] + "wisps.png", optimize=True)
