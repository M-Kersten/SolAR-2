"""The small moon that the player makes: a loose heap of ice, like Daphnis and Pan.   python3 ring_moon.py OUT
Saturn_Moon.png, 1024 x 512, around the moon: which way the ice faces, in the axes of the moon (RGB), and how light it is there (A).
Saturn_Moon.obj: the shape, a ball of about 1 m with the same bumps. The belt around its middle is added by the shader."""
import sys

import numpy as np
from PIL import Image

out = sys.argv[1]
random = np.random.default_rng(12)
table = random.random((64, 64, 64)).astype(np.float32)


def noise(p):
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    total = 0
    for corner in range(8):
        o = [(corner >> k) & 1 for k in range(3)]
        weight = np.prod([np.where(o[k], f[..., k], 1 - f[..., k]) for k in range(3)], axis=0)
        total = total + weight * table[tuple((i[..., k] + o[k]) % 64 for k in range(3))]
    return total * 2 - 1


spots = random.normal(size=(1500, 3))
spots /= np.linalg.norm(spots, axis=1, keepdims=True)
# A few hollows, many lumps: it is a heap of loose ice, and not old rock
hollows = [(spots[i], .10 + .26 * random.random() ** 2.5) for i in range(26)]
lumps = [(spots[100 + i], .022 + .085 * random.random() ** 3.5) for i in range(900)]


def radius(d, fine=True):
    r = .10 * noise(d * 1.5 + 5) + .050 * noise(d * 3.4 + 11) + .020 * noise(d * 8 + 3)
    for middle, size in hollows:
        away = np.sqrt(np.maximum(0, 2 - 2 * (d @ middle))) / size
        r = r - size * (.26 * np.exp(-(away * 1.35) ** 4) - .07 * np.exp(-((away - 1.0) / .2) ** 2))
    if fine:
        for middle, size in lumps:
            away2 = np.maximum(0, 2 - 2 * (d @ middle)) / size ** 2
            near = away2 < 1.6
            if near.any():
                r[near] += size * .34 * np.sqrt(np.maximum(0, 1 - away2[near] / 1.6))
        r = r + .010 * noise(d * 21) + .006 * noise(d * 47 + 9)
    return 1 + r


def around(high, wide):
    up = (.5 - (np.arange(high) + .5) / high) * np.pi
    turn = ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi
    return np.stack([np.cos(up)[:, None] * np.sin(turn), np.repeat(np.sin(up)[:, None], wide, 1), np.cos(up)[:, None] * np.cos(turn)], -1), up


d, up = around(512, 1024)
r = radius(d)
p = d * r[..., None]
east = np.roll(p, -1, 1) - np.roll(p, 1, 1)
north = np.gradient(p, axis=0) * -1
n = np.cross(east, north)
n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
n *= np.sign((n * d).sum(-1, keepdims=True))
# Deep places are darker, and every heap has its own tone
smooth = np.asarray(Image.fromarray(r.astype(np.float32)).resize((64, 32), Image.BOX).resize((1024, 512), Image.BICUBIC))
light = np.clip(.80 + 2.6 * (r - smooth) + .10 * noise(d * 6 + 20) + .06 * noise(d * 30), .35, 1)
Image.fromarray((np.dstack([n * .5 + .5, light]) * 255 + .5).astype(np.uint8), "RGBA").save(f"{out}/Saturn_Moon.png", optimize=True)

# The shape: rows closer together around the middle, where the belt comes
rows, turns = 44, 72
lat = np.linspace(-1, 1, rows + 1)
lat = (lat * .55 + .45 * lat ** 3) * np.pi / 2
at, uv, faces = [], [], []
for j, a in enumerate(lat):
    for i in range(turns + 1):
        t = (i / turns - .5) * 2 * np.pi
        at.append([np.cos(a) * np.sin(t), np.sin(a), np.cos(a) * np.cos(t)])
        uv.append([i / turns, a / np.pi + .5])
at = np.array(at)
at *= radius(at, False)[:, None]
for j in range(rows):
    for i in range(turns):
        a = j * (turns + 1) + i
        b, c, e = a + 1, a + turns + 1, a + turns + 2
        if j:
            faces.append((a, b, e))
        if j < rows - 1:
            faces.append((a, e, c))
with open(f"{out}/Saturn_Moon.txt", "w") as f:
    f.write(" ".join(f"{v:.5f}" for v in at.ravel()) + "\n" + " ".join(f"{v:.5f}" for v in np.array(uv).ravel()) + "\n" + " ".join(str(v) for v in np.array(faces).ravel()) + "\n")
print("moon", len(at), "corners", len(faces), "triangles, radius", at.shape and np.linalg.norm(at, axis=1).min().round(2), np.linalg.norm(at, axis=1).max().round(2))
