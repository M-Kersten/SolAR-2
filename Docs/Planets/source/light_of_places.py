"""The light that comes from all sides in every painted place, for everybody who is there.   python3 light_of_places.py TEXTURES OUT.txt

A white surface that is turned to n gets this light:  average + right * n.x + up * n.y + ahead * n.z, for red, green and blue apart.
That is simple, but light from all sides has no sharp edges, so it is right within a few percent. 1 is as bright as white paint in the picture.
OUT.txt gets one line for every painting: its name, and these four colours. They go into the prefab of each place.
Two places change while the player is there, so they get a second line: with the sun up (NAME_Morning), and at night (Earth_Night)."""
import os
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None


def linear(colour):
    return np.where(colour <= .04045, colour / 12.92, ((colour + .055) / 1.055) ** 2.4)


def read(path, mode="RGB"):
    """From 0 to 1, as it is in the file. None for something that is no picture of 360 degrees."""
    picture = Image.open(path).convert(mode)
    wide, high = picture.size
    return np.asarray(picture.resize((1024, 512), Image.BOX)).astype(np.float64) / 255 if wide == 2 * high else None


def light_of(colour):
    """colour = how much light comes from every direction"""
    high, wide = colour.shape[:2]
    up = (.5 - (np.arange(high) + .5) / high) * np.pi
    around = ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi
    x, y, z = np.cos(up)[:, None] * np.sin(around), np.repeat(np.sin(up)[:, None], wide, 1), np.cos(up)[:, None] * np.cos(around)
    size = np.repeat(np.cos(up)[:, None], wide, 1)
    size /= size.sum()  # A pixel near the pole is small
    average = lambda part: (colour * (part * size)[..., None]).sum((0, 1))
    # The two first steps of spherical harmonics, already blurred by the way that a matt surface catches light
    return average(np.ones_like(x)), *(2 * average(side) for side in (x, y, z))


def morning(name):
    """The sunlight comes on top of the painting. The picture of it has the square root, see SampleSunlight in Painting.hlsl"""
    base = os.path.join(folder, name.removesuffix("_Sunlight.png"))
    painting = next(path for path in (base + "_Sky.png", base + ".jpg") if os.path.exists(path))
    return linear(read(painting)) + read(os.path.join(folder, name)) ** 2


def night():
    """The same as PaintNight in Painting.hlsl"""
    evening, sky = linear(read(os.path.join(folder, "Earth_Meadow_Far.jpg"))), read(os.path.join(folder, "Earth_Night_Sky.png"), "RGBA")
    land = (evening @ [.2126, .7152, .0722])[..., None] * [.186, .26, .384] + evening * .1
    return land + (linear(sky[..., :3]) - land) * sky[..., 3:]


folder, out = sys.argv[1:]
found = {}
for name in sorted(os.listdir(folder)):
    if name.endswith((".jpg", ".png")) and (colour := read(os.path.join(folder, name))) is not None:
        found[name] = linear(colour)
        if name.endswith("_Sunlight.png"):
            found[name.replace("_Sunlight.png", "_Morning")] = morning(name)
if os.path.exists(os.path.join(folder, "Earth_Night_Sky.png")):
    found["Earth_Night"] = night()
with open(out, "w") as f:
    for name, colour in found.items():
        light = light_of(colour)
        f.write(name + " " + " ".join(f"{v:.4f}" for part in light for v in part) + "\n")
        print(f"{name:34s} from above {np.round(light[0] + light[2], 3)}, from below {np.round(light[0] - light[2], 3)}")
