"""Pictures of the crater for the game on the headset: python3 pack_unity.py WORK LAND THINGS [NAME...]
WORK has what the Blender scripts wrote. LAND and THINGS are the two folders for the pictures in Assets. With names, like
"ground_iron", it only packs those."""
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, LAND, THINGS = sys.argv[1:4]
Image.MAX_IMAGE_PIXELS = None


def smooth(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def tile(size, cells, rng):
    """Noise that fits on itself on all sides, from 0 to 1."""
    grid = rng.random((cells, cells))
    at = (np.arange(size) + .5) / size * cells
    i, f = at.astype(int), smooth(at % 1)
    a, b = grid[i % cells], grid[(i + 1) % cells]
    rows = a + (b - a) * f[:, None]
    left, right = rows[:, i % cells], rows[:, (i + 1) % cells]
    return left + (right - left) * f


def noise():
    """Red: clouds of dust. Green: grains of sand. Blue: bubbles. All of them go on without a seam."""
    rng = np.random.default_rng(4)
    n = 512
    clouds = sum(w * tile(n, c, rng) for w, c in ((.52, 8), (.27, 17), (.14, 34), (.07, 70)))
    sand = .58 * tile(n, 128, rng) + .42 * tile(n, 37, rng)
    bubbles = .6 * tile(n, 46, rng) + .4 * tile(n, 118, rng)
    out = np.stack([clouds, sand, bubbles], -1)
    out = (out - out.min((0, 1))) / (out.max((0, 1)) - out.min((0, 1)))
    Image.fromarray((out * 255 + .5).astype(np.uint8)).save(f"{LAND}/Mars_Noise.png")
    return "noise"


def waves():
    """Bumps of water, as a normal map. Short crests of many sizes, made from waves that all fit in the picture."""
    rng, n = np.random.default_rng(9), 512
    y, x = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing="ij")
    z = np.zeros((n, n))
    for _ in range(90):
        size = rng.uniform(3, 34)
        turn = rng.normal(0, .75)
        kx, ky = round(size * np.cos(turn)), round(size * np.sin(turn))
        wave = np.sin(2 * np.pi * (kx * x + ky * y + rng.random()))
        z += (np.exp(wave) - 1.27) / max(3, np.hypot(kx, ky)) ** 1.05
    dx, dy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * n / 2, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * n / 2
    steep = 1 / np.percentile(np.hypot(dx, dy), 90) * .8
    normal = np.stack([-dx * steep, dy * steep, np.ones_like(z)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(((normal * .5 + .5) * 255 + .5).astype(np.uint8)).save(f"{LAND}/Mars_Waves.png")
    return "waves"


def surface():
    """The things are of enamel, and of paper and rubber: how much light gets there (red), how rough (green), and metal (blue)."""
    Image.new("RGB", (8, 8), (255, 128, 0)).save(f"{THINGS}/River_Enamel.png")
    Image.new("RGB", (8, 8), (255, 226, 0)).save(f"{THINGS}/River_Dull.png")
    return "surface"


def pack(job):
    if isinstance(job, str):
        return globals()[job]()
    name, out, size, quality = job
    picture = Image.open(f"{WORK}/{name}.ppm").convert("RGB")
    if size and picture.width > size:
        picture = picture.resize((size, size * picture.height // picture.width), Image.LANCZOS)
    settings = {"quality": quality, "subsampling": 0} if quality else {"optimize": True}
    picture.save(out, **settings)
    return f"{os.path.getsize(out) // 1024:6d} KB {os.path.basename(out)} {picture.size}"


jobs = [(a, f"{LAND}/Mars_{b}.jpg", s, 93) for a, b, s in (("sky", "Sky", 4096), ("evening", "Evening", 4096), ("buttes", "Buttes", 2048), ("ground_map", "Ground", 4096), ("ground_far", "Ground_Far", 2048), ("ground_base", "Ground_Base", 3072), ("ground_stream", "Ground_Stream", 3072), ("ground_downstream", "Ground_Downstream", 3072), ("ground_lake", "Ground_Lake", 3072), ("ground_parachute", "Ground_Parachute", 3072), ("ground_iron", "Ground_Iron", 3072), ("ground_devil", "Ground_Devil", 3072), ("ground_lookout", "Ground_Lookout", 3072), ("tower", "Lookout", 3072), ("sights_color", "Sights_Color", 2048), ("rocks_color", "Rocks_Color", 1536))]
jobs += [("rocks_normal", f"{LAND}/Mars_Rocks_Normal.png", 1024, None), ("sights_normal", f"{LAND}/Mars_Sights_Normal.png", 2048, None), ("stones_color", f"{THINGS}/River_Stones_Color.jpg", 3072, 93), ("stones_normal", f"{THINGS}/River_Stones_Normal.png", 2048, None), ("things_color", f"{THINGS}/River_Things_Color.jpg", 1536, 94), ("things_normal", f"{THINGS}/River_Things_Normal.png", 1536, None)]
jobs += ["noise", "waves", "surface"]
if __name__ == "__main__":
    for folder in (LAND, THINGS):
        os.makedirs(folder, exist_ok=True)
    if sys.argv[4:]:
        jobs = [job for job in jobs if job[0] in sys.argv[4:] or job in sys.argv[4:]]
    with Pool(5) as pool:
        for line in pool.imap(pack, jobs):
            print(line)
