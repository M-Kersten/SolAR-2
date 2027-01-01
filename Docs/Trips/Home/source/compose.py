"""Leaves the night sky out where the painting of the meadow has land: python3 compose.py
Paint_night has to run first. It writes two pictures in out/, for Assets/Art/Places/Textures:
  Earth_Night_Sky.png      the sky at night, and in alpha where there is sky and not a tree or a mountain
  Earth_Night_OpenSky.png  the same mask for the faint stars, half as large and softer low in the sky, where the air is thick"""
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ASSETS = os.environ.get("SOLAR_ASSETS", os.path.join(HERE, "..", "..", "..", "..", "Assets"))
W, H = 4096, 2048


def evening(name, way):
    return Image.open(os.path.join(ASSETS, "Art", "Places", "Textures", name)).resize((W, H), way)


far = np.asarray(evening("Earth_Meadow_Far.jpg", Image.LANCZOS)).astype(np.float32) / 255
open_sky = np.asarray(evening("Earth_Meadow_OpenSky.png", Image.BILINEAR).convert("L")).astype(np.float32) / 255
light = np.where(far <= .04045, far / 12.92, ((far + .055) / 1.055) ** 2.4)

# Everything below the lowest piece of open sky is land, and so is what is dark in front of the sky: the trees
land = np.zeros((H, W), bool)
for x in range(W):
    sky_here = np.where(open_sky[::-1, x] > .03)[0]
    land[H - sky_here[0] if len(sky_here) else 0:, x] = True
land |= (open_sky < .05) & (light[..., 2] < .034)

# With a soft edge of one pixel
sky = (~land).astype(np.float32)
soft = sky.copy()
soft[1:-1, 1:-1] = (sky[1:-1, 1:-1] * 4 + sky[:-2, 1:-1] + sky[2:, 1:-1] + sky[1:-1, :-2] + sky[1:-1, 2:]) / 8
night = np.asarray(Image.open(os.path.join(OUT, "night.ppm"))).astype(np.float32) / 255
picture = Image.fromarray((np.dstack([night, soft]) * 255 + .5).astype(np.uint8), "RGBA")
picture.save(os.path.join(OUT, "Earth_Night_Sky.png"))

small = picture.split()[3].resize((W // 2, H // 2), Image.BOX).filter(ImageFilter.MinFilter(3))
pitch = 90 - (np.arange(H // 2)[:, None] + .5) * 360 / H
air = np.clip(.35 + pitch / 14, .35, 1)
Image.fromarray((np.asarray(small, np.float32) * air + .5).astype(np.uint8), "L").save(os.path.join(OUT, "Earth_Night_OpenSky.png"))
print("done")
