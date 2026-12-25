"""Makes the paintings of the extra places on Earth ready for the game.   python3 ready_stops.py IN OUT STOP..."""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
source, target, *stops = sys.argv[1:]
for stop in stops:
    name = f"{target}/Earth_{stop}_"
    far, near = (Image.open(f"{source}/{stop}_{layer}.ppm") for layer in ("far", "near"))
    far.save(name + "Far.jpg", quality=92, subsampling=0)
    # Only the near things are ever seen in the near picture. The rest is soft, and that saves half of the file
    small = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 4) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    soft.save(name + "Near.jpg", quality=90)
    print(stop, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")
    if os.path.exists(f"{source}/{stop}_glow.ppm"):
        Image.open(f"{source}/{stop}_glow.ppm").save(name + "Light.png", optimize=True)
    if os.path.exists(f"{source}/{stop}_open.ppm"):
        Image.open(f"{source}/{stop}_open.ppm").convert("L").save(name + "OpenSky.png", optimize=True)
