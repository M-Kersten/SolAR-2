"""Makes the pictures of the meadow ready for Unity.   python3 meadow_pictures.py RENDERS OUT
RENDERS has earth_far.ppm, earth_near.ppm and earth_open.ppm from build_land.py. OUT gets
Earth_Meadow_Far.jpg, Earth_Meadow_Near.jpg (blurred where nothing is near) and Earth_Meadow_OpenSky.png."""
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
renders, out = sys.argv[1:3]
far, near, sky = (Image.open(f"{renders}/earth_{name}.ppm").convert("RGB") for name in ("far", "near", "open"))
far.save(out + "/Earth_Meadow_Far.jpg", quality=94, subsampling=0)

# What is near is different in the two pictures. A wide edge around it, because the simple shapes are a bit larger
small = (2048, 1024)
other = np.abs(np.asarray(far.resize(small, Image.BOX), np.int16) - np.asarray(near.resize(small, Image.BOX), np.int16)).max(-1)
mask = Image.fromarray(((other > 5) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2)).resize(near.size, Image.BILINEAR)
blurred = near.resize((512, 256), Image.BOX).resize(near.size, Image.BICUBIC)
Image.composite(near, blurred, mask).save(out + "/Earth_Meadow_Near.jpg", quality=92, subsampling=0)
print("near", round(np.asarray(mask).mean() / 2.55, 1), "% of the picture")

# A star shows less where the sky is brighter: in the last light of the sun and in the cloud
light = np.asarray(far.resize(small, Image.BOX), float) @ [.3, .59, .11] / 255
faint = np.clip((light - .24) / .30, 0, 1)
seen = np.asarray(sky.convert("L").resize(small, Image.BOX), float) * (1 - .85 * faint * faint * (3 - 2 * faint))
Image.fromarray(seen.round().astype(np.uint8)).save(out + "/Earth_Meadow_OpenSky.png")
print("darkest sky", light[:100].mean().round(3), "brightest", light[:400].max().round(3))
