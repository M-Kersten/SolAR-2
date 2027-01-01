"""Makes the paintings of Mercury ready for the game: jpg, and blurred where the near picture shows nothing.
   python3 ready_mercury.py IN/ OUT/ mercury mercury_crater"""
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
source, target, *places = sys.argv[1:]
for place in places:
    name = {"mercury": "Mercury", "mercury_crater": "Mercury_Crater"}[place]
    far, near = (Image.open(f"{source}{place}_{layer}.ppm") for layer in ("far", "near"))
    far.save(f"{target}{name}_Far.jpg", quality=92, subsampling=0)
    # Only the near things are ever seen in the near picture. The rest is soft, and that saves half of the file
    small = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 3) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    soft.save(f"{target}{name}_Near.jpg", quality=92)
    print(name, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")
