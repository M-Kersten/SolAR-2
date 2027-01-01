"""Makes the paintings of the Moon, the sea floor and the northern lights ready for the game, like ready_stops.py. Those have more things close
by, and so a second picture with moving light, only for those things.   python3 ready_far.py IN OUT STOP...
The sea floor also has two pictures in the light of a lamp (build_stops.py ... lamp).   python3 ready_far.py lamp IN OUT
Then its normal pictures lose the red that water swallows. That is only done once, so do it right after they are made again."""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None


def swallow_red(path):
    """Water swallows red first. Without this the sponges are already orange before the player has the lamp."""
    c = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    most = np.minimum(c[..., 1], (c[..., 1] + c[..., 2]) / 2)
    c[..., 0] = np.where(c[..., 0] > most, most + .12 * (c[..., 0] - most), c[..., 0])
    Image.fromarray((c + .5).astype(np.uint8)).save(path, quality=92, subsampling=0)


def lamp(source, target):
    """The sea floor in the light of the diving lamp. The picture of the things close by is soft where there are none."""
    far, near = (Image.open(f"{source}/Sea_lamp{layer}.ppm") for layer in ("far", "near"))
    small = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 4) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    soft.save(f"{target}/Earth_Sea_Lamp_Near.jpg", quality=90)
    far.resize((2048, 1024), Image.BOX).save(f"{target}/Earth_Sea_Lamp.jpg", quality=90)
    for layer in ("Far", "Near"):
        swallow_red(f"{target}/Earth_Sea_{layer}.jpg")


if sys.argv[1] == "lamp":
    lamp(*sys.argv[2:])
    sys.exit()

source, target, *stops = sys.argv[1:]
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ready_stops.py"), source, target, *stops], check=True)
for stop in stops:
    path = f"{source}/{stop}_glownear.ppm"
    if os.path.exists(path):
        light = Image.open(path)
        light = light if stop == "Sea" else light.resize((2048, 1024), Image.BOX)
        light.save(f"{target}/Earth_{stop}_Light_Near.png", optimize=True)
    if stop == "Lights":
        # Where the northern lights and the stars may shine: at every pixel without something that is measured. Not behind the things close
        # by, because those hide the sky themselves
        near = np.load(f"{source}/{stop}_distance.npz")["near"]
        Image.fromarray(((near == 0) * 255).astype(np.uint8)).save(f"{target}/Earth_{stop}_OpenSky.png", optimize=True)
