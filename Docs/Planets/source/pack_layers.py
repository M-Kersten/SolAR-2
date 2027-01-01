"""Turns what paint_layers.cpp made into the pictures of the game, and the clouds beside the deck into points for build_clouds.py.
   python3 pack_layers.py IN/ TEXTURES/ [NAME...]      numpy and Pillow, no more than 1 GB of memory"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
source, target = sys.argv[1:3]
only = sys.argv[3:]

def wanted(name): return (not only or name in only) and any(os.path.exists(f"{source}{name}{end}") for end in (".ppm", "_Haze.ppm"))

def run_on(colour, cover):
    """The colour of the clouds runs on past their edge, or the edges get a line"""
    cover = cover[..., None].astype(np.float32) / 255
    levels = [(colour.astype(np.float32) * cover, cover)]
    while min(levels[-1][1].shape[:2]) > 2:
        levels.append(tuple((a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4 for a in levels[-1]))
    colour, cover = levels.pop()
    colour = colour / np.maximum(cover, 1e-4)
    for total, cover in reversed(levels):
        size = (cover.shape[1], cover.shape[0])
        colour = total + np.stack([np.asarray(Image.fromarray(colour[..., i]).resize(size, Image.BILINEAR)) for i in range(3)], -1) * (1 - cover)
    return np.clip(colour, 0, 255).astype(np.uint8)

def soft(picture):
    """Takes away the fine grain of the painter, which looks like a pattern of dots when it moves"""
    return picture.filter(ImageFilter.GaussianBlur(1.3))

def deeper(colour):
    """The blue of Neptune a bit deeper, so the white clouds stand out. The stars and the Sun stay as they are"""
    colour = colour.astype(np.float32)
    blue = np.clip((colour[..., 2] - colour[..., 0]) / np.maximum(colour[..., 2], 1) * 4, 0, 1)[..., None]
    return (colour * (1 - blue * (1 - np.array([.70, .85, 1.0], np.float32)))).astype(np.uint8)

def blur(a, degrees):
    """Round the picture it goes on, up and down it stops"""
    n = max(1, int(degrees * a.shape[1] / 360 * 3))
    kernel = np.exp(-.5 * (np.arange(-n, n + 1) / (degrees * a.shape[1] / 360)) ** 2); kernel /= kernel.sum()
    a = np.concatenate([a[:, -n:], a, a[:, :n]], 1)
    a = np.apply_along_axis(np.convolve, 1, a, kernel, "same")[:, n:-n]
    return np.apply_along_axis(np.convolve, 0, a, kernel, "same")

def grow(mask, degrees):
    n = int(round(degrees * mask.shape[1] / 360))
    wide = Image.fromarray(np.concatenate([mask[:, -n:], mask, mask[:, :n]], 1).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * n + 1))
    return np.asarray(wide)[:, n:-n] > 0

def shape(name, cover, out, step=2.0, low=-88, high=40):
    """A sheet as far away as the clouds are: solid where nothing shines through, with see-through edges"""
    h, w = cover.shape
    k = w // 1024
    far = np.fromfile(f"{source}{name}.f32", np.float32).reshape(h, w)[k // 2::k, k // 2::k]
    thick = cover[k // 2::k, k // 2::k] / 255.
    known = ((far > 0) & (thick > .3)).astype(float)
    total, weight = np.zeros_like(known), np.full_like(known, 1e-9)
    # Close to a cloud its own distance counts, further out the average of the area
    for degrees in (.45, 1.4, 4, 14):
        less = np.maximum(0, 1 - weight * 4)
        total += blur(np.log(np.maximum(far, 1)) * known, degrees) * less
        weight += blur(known, degrees) * less
    distance = np.exp(total / weight)
    some, solid = grow(thick > .012, 1.6), ~grow(thick < .992, 1.6)
    columns, rows = round(360 / step), round((high - low) / step)
    yaw, pitch = np.meshgrid(np.arange(columns) * step - 180, np.linspace(low, high, rows + 1))
    at = lambda a, y, p: a[np.clip(((.5 - p / 180) * 512).astype(int), 0, 511), ((y / 360 + .5) * 1024).astype(int) % 1024]
    y, p, r = np.radians(yaw), np.radians(pitch), at(distance, yaw, pitch)
    points = np.stack([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)], -1) * r[..., None]
    c, q = np.meshgrid(np.arange(columns), np.arange(rows))
    here, full = at(some, yaw[:-1] + step / 2, pitch[:-1] + step / 2), at(solid, yaw[:-1] + step / 2, pitch[:-1] + step / 2)
    face = np.stack([q * columns + c, q * columns + (c + 1) % columns, (q + 1) * columns + (c + 1) % columns, (q + 1) * columns + c], -1).astype(np.int32)
    np.savez_compressed(out, points=points.reshape(-1, 3).astype(np.float32), CloudsSolid=face[here & full], CloudsEdge=face[here & ~full])
    print(name, 2 * (here & full).sum(), "solid and", 2 * (here & ~full).sum(), "see-through triangles, from", r[:-1][here].min().round(1), "to", r[:-1][here].max().round(), "m")

for name in ("Neptune", "Neptune_Spot", "Uranus_Clouds"):
    if wanted(name):
        haze = np.asarray(Image.open(f"{source}{name}_Haze.ppm"))
        if name != "Uranus_Clouds":
            haze = np.concatenate([deeper(part) for part in np.array_split(haze, 8)])
        Image.fromarray(haze).save(f"{target}{name}.jpg", quality=92, subsampling=0)
        cover = np.asarray(soft(Image.open(f"{source}{name}_High.pgm")))
        Image.fromarray(np.dstack([run_on(np.asarray(soft(Image.open(f"{source}{name}_High.ppm"))), cover), cover])).save(f"{target}{name}_High.png")
for name in ("Neptune_Bank", "Neptune_Spot_Bank", "Uranus_Bank"):
    if wanted(name):
        cover = np.asarray(Image.open(f"{source}{name}.pgm"))
        Image.fromarray(run_on(np.asarray(Image.open(f"{source}{name}.ppm")), cover)).save(f"{target}{name}.jpg", quality=92, subsampling=0)
        Image.fromarray(cover).save(f"{target}{name}_Cover.png")
        shape(name, cover, f"{source}{name}_shape.npz")
for name in ("Uranus", "Uranus_Map", "Uranus_Miranda", "Uranus_Ariel", "Uranus_Umbriel"):
    if wanted(name):
        Image.open(f"{source}{name}.ppm").save(f"{target}{name}.jpg", quality=92, subsampling=0)
