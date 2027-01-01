#!/usr/bin/env python3
"""under_stones.py FAR.jpg NEAR.jpg [OUT.jpg [LOW HIGH]]   The ground right under a loose stone gets no light at all, so it is black in the painting without
the stones. In the game that shows as a hole beside a stone, and more when the player leans. This turns it into a soft shade in the colour of the
ground around it: darkest in the middle, lighter at the edge. Only where the two paintings differ, so the deep cracks between the plates stay dark. Without OUT it only counts.
LOW and HIGH: how bright the ground is that gives its colour, from 0 to 255. At the volcano 18 70, or the lava would colour the rocks."""
import sys
from PIL import Image, ImageChops, ImageFilter
Image.MAX_IMAGE_PIXELS = None
BLACK, MIDDLE, EDGE, SMALL = 15, .36, .52, 8
LOW, HIGH = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 5 else (34, 255)


def black_under(far, near):
    """White where the painting is black and a stone stands there or next to it."""
    w, h = far.size
    dark = far.convert("L").point(lambda v: 255 if v < BLACK else 0)
    stone = ImageChops.difference(far, near).convert("L").point(lambda v: 255 if v > 14 else 0).resize((w // 4, h // 4), Image.BOX)
    stone = stone.point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(5))
    return ImageChops.multiply(dark, stone.resize((w, h), Image.NEAREST))


def around(far):
    """The colour of the ground around each spot, without the black itself: at an eighth of the size that is quick."""
    size = (far.width // SMALL, far.height // SMALL)
    little = far.resize(size, Image.BOX)
    seen = little.convert("L").point(lambda v: 255 if LOW < v <= HIGH else 0)
    blurred = Image.composite(little, Image.new("RGB", size), seen).filter(ImageFilter.GaussianBlur(9))
    weight = seen.filter(ImageFilter.GaussianBlur(9))
    import numpy as np
    colour = np.asarray(blurred, np.float32) / np.maximum(np.asarray(weight, np.float32)[..., None] / 255, .04)
    return Image.fromarray((colour).clip(0, 255).astype(np.uint8))


def main():
    far, near = (Image.open(p).convert("RGB") for p in sys.argv[1:3])
    mask = black_under(far, near)
    share = mask.resize((512, 256), Image.BOX).resize((1, 1), Image.BOX).getpixel((0, 0)) / 255
    print(f"{sys.argv[1].split('/')[-1]}: black under and beside things in {share * 100:.2f}% of the picture")
    if len(sys.argv) > 3:
        soft = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5))
        ground = around(far).resize(far.size, Image.BILINEAR)
        depth = mask.resize((mask.width // 4, mask.height // 4), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize(far.size, Image.BILINEAR)
        depth = depth.point(lambda v: int(255 * (EDGE - (EDGE - MIDDLE) * min(1, max(0, v / 255 - .35) / .5))))
        shade = ImageChops.multiply(ground, Image.merge("RGB", (depth,) * 3))
        ImageChops.lighter(far, Image.composite(shade, far, soft)).save(sys.argv[3], quality=94, subsampling=0)


main()
