"""Prints the Mars poster in grainy ink and makes the wear of the paper. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_paper.py -- <folder with the layer masks>
The masks come from build_layers.py. It writes Textures/Poster_Mars.png (the print, without words), Poster_Wear.png (red = lost
ink, green = shade, blue = stain), Poster_Normal.png (folds and creases) and Paper_Normal.png (fibres, not used yet)."""
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Textures")
LAYERS = sys.argv[sys.argv.index("--") + 1]
W, H = 1440, 1560
random = np.random.default_rng(7)


def read(name):
    picture = bpy.data.images.load(os.path.join(LAYERS, name + ".png"))
    picture.colorspace_settings.name = "Non-Color"
    data = np.empty(picture.size[0] * picture.size[1] * 4, np.float32)
    picture.pixels.foreach_get(data)
    return data.reshape(picture.size[1], picture.size[0], 4)[::-1, :, 0]


def write(name, data):
    h, w = data.shape[:2]
    picture = bpy.data.images.new(name, w, h, alpha=False)
    full = np.ones((h, w, 4), np.float32)
    full[..., :3] = np.clip(data, 0, 1)[::-1]
    picture.pixels.foreach_set(full.ravel())
    picture.filepath_raw, picture.file_format = os.path.join(OUT, name + ".png"), "PNG"
    picture.save()
    print("WROTE", name, w, h)


def cloud(h, w, size, seed):
    """Soft random spots of about `size` pixels that repeat at the edges, from 0 to 1."""
    noise = np.random.default_rng(seed).standard_normal((h, w))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    field = np.fft.ifft2(np.fft.fft2(noise) * np.exp(-2 * (np.pi * size) ** 2 * (fx ** 2 + fy ** 2) / 4)).real
    field = (field - field.mean()) / field.std()
    return np.clip(field * .22 + .5, 0, 1).astype(np.float32)


def smooth(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def colour(code):
    return np.array([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def normals(height, strength):
    dy, dx = np.gradient(height)
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(height)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / 3, y / 3  # The poster's own pixels: 480 x 520
grain = .62 * cloud(H, W, 1.5, 1) + .38 * cloud(H, W, 4, 2)
grain = (grain - grain.mean()) / grain.std() * .5
paper = colour("efdcb4") * (.965 + .07 * cloud(H, W, 2, 3)[..., None])
art = paper.copy()


def ink(name, light, dark, amount, shift=(0, 0), hard=.16, cover=1.):
    """One shape. `amount` says how dark it is at every place; the grain turns that into dots, like a litho stone."""
    global art
    mask = np.roll(read(name), shift, (0, 1))[..., None] * cover if name else np.ones((H, W, 1), np.float32) * cover
    dots = smooth(amount + grain * .42, .5 - hard, .5 + hard)[..., None]
    skip = 1 - .5 * smooth(cloud(H, W, 1.2, sum(map(ord, name)) + 11), .80, .95)[..., None]  # Paper that took no ink
    art = art * (1 - mask * skip) + (colour(light) * (1 - dots) + colour(dark) * dots) * mask * skip


down = lambda top, bottom: np.clip((v - top) / (bottom - top), 0, 1)
far = np.hypot(u - 318, v - 176)
ink("", "f7cf86", "ec9a45", np.clip(.95 - v / 250 + .12 * (u < 150), 0, 1))
ink("rays", "fbe0a6", "f2b05e", np.clip(far / 330, 0, 1), cover=.62)
ink("halo", "fde9bb", "f6c679", np.clip((far - 40) / 48, 0, 1))
ink("sun", "fff3d2", "fbdc9a", down(170, 235))
ink("phobos", "a8492c", "6a2116", np.clip((u - 62) / 60 + (v - 60) / 60, 0, 1), (2, -1))
ink("deimos", "a8492c", "6a2116", np.clip((u - 150) / 24, 0, 1), (1, 1))
ink("far", "eebd80", "dd8f55", down(205, 262), (0, 2))
ink("mons", "f0a064", "d0633a", down(150, 300) * .95, (-1, 1))
ink("monsdark", "c65a35", "8f3020", np.clip(.25 + down(150, 300), 0, 1), (1, 0))
ink("gullies", "cf6a40", "a8452b", down(150, 250), (0, 1), cover=.75)
ink("mesa", "dd7442", "ab4426", down(272, 335), (1, -2))
ink("mesadark", "a03d25", "6c2217", down(268, 330), (0, 1))
ink("strata", "8f3322", "6c2217", down(270, 312), cover=.6)
ink("dune", "d8683b", "9c3b23", np.clip(down(322, 392) + .25 * np.sin(u / 34 + v / 11), 0, 1), (-2, 1))
ink("dunedark", "9c3b23", "681f15", down(325, 390), (1, 1))
ink("rocketred", "e9713f", "a13c22", np.clip((u - 398) / 26, 0, 1))
ink("rocket", "f7e4b9", "d9b57c", np.clip((u - 396) / 26, 0, 1), (0, 1))
ink("rocketdark", "b98e5e", "7c4a31", down(250, 344), (0, 1))
ink("nose", "e9713f", "a13c22", np.clip((u - 402) / 14, 0, 1))
ink("window", "2b6a6e", "12454a", down(282, 294))
ink("walker", "f7e9c6", "c79a68", np.clip((u % 48 - 4) / 22, 0, 1))
ink("visor", "2b6a6e", "12454a", down(328, 342))
ink("front", "8c2e1c", "571a12", np.clip(down(346, 440) + .12 * np.sin(u / 50 + 1), 0, 1), (-1, 0))

rim = np.minimum(np.minimum(u, 480 - u), np.minimum(v, 520 - v))
frame = smooth(rim + (cloud(H, W, 5, 21) - .5) * 1.4, 11.5, 12.3)[..., None]
art = paper * (1 - frame) + art * frame
write("Poster_Mars", art)

# --- Wear: folded in eight, rolled up, carried around ---
h, w = 1040, 960
y, x = np.mgrid[0:h, 0:w].astype(np.float32)
fine, soft, wide = cloud(h, w, 2, 31), cloud(h, w, 9, 32), cloud(h, w, 60, 33)
height, lost, shade = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32), np.ones((h, w), np.float32)
folds = [(x, w / 2, 1)] + [(y, h * k / 4, -1 if k == 2 else 1) for k in (1, 2, 3)]
cross = np.zeros((h, w), np.float32)
for line, place, way in folds:
    d = line - place + (cloud(h, w, 40, int(place)) - .5) * 5
    height += way * np.exp(-np.abs(d) / 5) * 2.6 + way * np.exp(-np.abs(d) / 60) * 5
    lost = np.maximum(lost, np.exp(-(d / (1.1 + 2.6 * soft ** 2)) ** 2) * smooth(fine * .6 + soft * .6, .42, .72))
    shade *= 1 - .13 * np.exp(-np.abs(d - 5 * way) / 8) * (d * way > 0)
    cross += np.exp(-(d / 13) ** 2)
lost = np.maximum(lost, smooth(cross + (soft - .5) * .9, 1.45, 1.9))
turn = random.uniform(0, 2 * np.pi, 46)
for a in turn:  # Soft creases in all directions
    d = np.cos(a) * (x - random.uniform(0, w)) + np.sin(a) * (y - random.uniform(0, h))
    along = -np.sin(a) * x + np.cos(a) * y
    part = smooth(np.sin(along / random.uniform(90, 220) + random.uniform(0, 6)), .1, .8)
    height += part * np.exp(-np.abs(d) / 7) * random.uniform(-1.3, 1.3)
    lost = np.maximum(lost, part * np.exp(-(d / 1.1) ** 2) * smooth(fine, .52, .75) * .75)
rim = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
stain = np.exp(-rim / (20 + 60 * wide)) * .8 + .25 * smooth(wide, .55, .85)
corner = np.minimum(x, w - 1 - x) + np.minimum(y, h - 1 - y)
lost = np.maximum(lost, smooth(46 + 34 * (soft - .5) * 2 - corner, 0, 14))
lost = np.maximum(lost, smooth(soft * .55 + fine * .45, .775, .84) * .8)
shade *= .93 + .10 * wide
height += (wide - .5) * 26 + (fine - .5) * .55
write("Poster_Wear", np.dstack([lost, shade, stain]))
write("Poster_Normal", normals(height, .32))
fibre = sum(np.roll(cloud(512, 512, 1.6, 60 + i), 1, 0) for i in range(2)) / 2
write("Paper_Normal", normals((fibre - .5) * 1.8 + (cloud(512, 512, 14, 70) - .5) * 3, .55))
