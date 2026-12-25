"""Makes the pictures of the page small enough for the web: python3 pack.py WORK WEB
WORK has what the Blender scripts wrote, WEB is the folder of the page."""
import os
import shutil
import sys
from multiprocessing import Pool

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..", "..")
ART = os.path.join(ROOT, "Assets", "Art")
WORK, WEB = sys.argv[1:3]
Image.MAX_IMAGE_PIXELS = None


def pack(job):
    path, name, quality, size, band = job
    picture = Image.open(path)
    picture = picture.convert("RGB") if band is None else picture.getchannel(band)
    if size and picture.width > size:
        picture = picture.resize((size, size * picture.height // picture.width), Image.LANCZOS)
    out = f"{WEB}/{name}"
    picture.save(out, quality=quality, method=4)
    return f"{os.path.getsize(out) // 1024:6d} KB {name} {picture.size}"


jobs = [(f"{WORK}/{n}.ppm", f"land/{n}.webp", q, None, None) for n, q in (("sky", 96), ("evening", 96), ("buttes", 74), ("ground_map", 72), ("ground_far", 72), ("ground_base", 70), ("ground_stream", 74), ("ground_downstream", 74), ("ground_lake", 74))]
jobs += [(f"{WORK}/{a}_{k}.ppm", f"{'land/' if a != 'things' else ''}{a}_{k}.webp", 82 if k == "color" else 88, None, None) for a in ("rocks", "stones", "things") for k in ("color", "normal")]
jobs += [(f"{ART}/Planets/Curiosity/Textures/Curiosity_{a}.png", f"curiosity-{b}.webp", 84, 2048, None) for a, b in (("BaseColor", "color"), ("Normal", "normal"), ("Mask", "mask"))]
jobs += [(f"{ART}/Mascot/Textures/Mascot_{a}.png", f"mascot-{b}.webp", 88, 2048 if a != "Mask" else 1024, None) for a, b in (("BaseColor", "color"), ("Normal", "normal"), ("Mask", "mask"))]
jobs += [(f"{ART}/Props/Textures/Screen_{a}.png", f"screen-{b}.webp", 84, None, None) for a, b in (("Color", "color"), ("Surface", "surface"))]
jobs += [(f"{ROOT}/Docs/UI/mars-trip/images/Poster_Mars.png", "poster-mars.webp", 84, 1100, None), (f"{ART}/Textures/Space/marsTexture.jpg", "mars.webp", 80, None, None)]
if __name__ == "__main__":
    for name in ("rocks.glb", "stones.glb", "buttes.glb"):
        shutil.copy(f"{WORK}/{name}", f"{WEB}/land/{name}")
    shutil.copy(f"{WORK}/things.glb", f"{WEB}/things.glb")
    shutil.copy(os.path.join(HERE, "..", "images", "stamp-curiosity.png"), WEB)
    shutil.copy(f"{ART}/Planets/Curiosity/Curiosity.txt", WEB)
    with Pool(6) as pool:
        for line in pool.imap(pack, jobs):
            print(line)
