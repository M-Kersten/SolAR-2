"""The light of a sky that is made of layers (Neptune, Uranus), as one line per sky.   python3 light_of_layers.py TEXTURES LIGHTS.txt

A line of light_of_places.py only knows the sky at the back. Here the high clouds and the bank of clouds under the deck come over it first,
the way PaintedLayers.shader and CloudBankView show them. The line of that sky in LIGHTS.txt gets the new light.
Uranus.jpg keeps its old line on purpose: the planet is a real ball now, so it is not in that painting any more, but it still gives light."""
import os
import sys

import numpy as np
from PIL import Image

here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, "light_of_places.py")).read().split("folder, out = sys.argv[1:]")[0])  # light_of() and linear()
folder, lights = sys.argv[1:]
SIZE = 1024, 512


def layer(name, mode):
    return np.asarray(Image.open(os.path.join(folder, name)).convert(mode).resize(SIZE, Image.BOX), float) / 255


rows = {line.split()[0]: line for line in open(lights) if line.strip()}
for sky, bank in (("Neptune", "Neptune"), ("Neptune_Spot", "Neptune_Spot"), ("Uranus_Clouds", "Uranus")):
    colour = linear(layer(sky + ".jpg", "RGB"))
    high = layer(sky + "_High.png", "RGBA")
    colour += (linear(high[..., :3]) - colour) * high[..., 3:]
    colour += (linear(layer(bank + "_Bank.jpg", "RGB")) - colour) * layer(bank + "_Bank_Cover.png", "L")[..., None]
    light = light_of(colour)
    rows[sky + ".jpg"] = sky + ".jpg " + " ".join(f"{v:.4f}" for part in light for v in part) + "\n"
    print(sky, "average", [f"{v:.3f}" for v in light[0]])
open(lights, "w").writelines(rows.values())
