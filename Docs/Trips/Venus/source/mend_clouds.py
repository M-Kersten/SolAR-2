"""Takes loose scraps of cloud out of the finished sky of the balloon trip: they looked like torn paper above Wubbo's balloon.
   python3 mend_clouds.py Venus_Clouds_Sky.jpg OUT.jpg        can run again: where there is no scrap, the clear air stays as it is"""
import sys

import numpy as np
from PIL import Image


Image.MAX_IMAGE_PIXELS = None
# Yaw and pitch of the middle, and how wide and high (degrees)
SCRAPS = [(-14.8, 20.0, 6.0, 7.4), (-28.1, 26.1, 2.4, 2.4), (-33.5, 21.9, 4.6, 2.0)]


def main():
    picture = Image.open(sys.argv[1]).convert("RGB")
    k = picture.width / 360
    for yaw, pitch, wide, high in SCRAPS:
        # Twice as wide as the scrap, so there is clear air around it
        left, top, w, h = int((yaw - wide + 180) * k), int((90 - pitch - high) * k), int(2 * wide * k), int(2 * high * k)
        part = np.asarray(picture.crop((left, top, left + w, top + h))).astype(np.float32)
        y, x = np.mgrid[0:h, 0:w]
        inside = np.maximum(np.abs(x - w / 2) / (wide * k / 2), np.abs(y - h / 2) / (high * k / 2))
        clear = (inside > 1).astype(np.float32)
        # Clouds at the edge of this part must not run into the air
        grey = part.mean(-1)
        clear *= np.abs(grey - np.median(grey[clear > 0])) < 9
        air = [part[clear > 0]]
        # The air is even: a slope in both directions is enough
        a = np.stack([np.ones_like(x), x / w, y / h, (x / w) * (y / h), (x / w) ** 2, (y / h) ** 2], -1).astype(np.float64)
        fit, *_ = np.linalg.lstsq(a[clear > 0], air[0], rcond=None)
        chance = np.random.default_rng(4)
        filled = a @ fit + chance.normal(0, .7, (h, w, 1))
        share = np.clip((1.12 - inside) / .12, 0, 1)[..., None]
        picture.paste(Image.fromarray((part + (filled - part) * share).clip(0, 255).astype(np.uint8)), (left, top))
    picture.save(sys.argv[2], quality=93, subsampling=0)


if __name__ == "__main__":
    main()
