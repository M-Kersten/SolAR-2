"""Makes the painting of the launch site ready for the game.   python3 ready_launch.py IN OUT
It gets a bit darker, or there would be no room left for the light of the flame. The four layers of that light go into one picture."""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageFilter

Image.MAX_IMAGE_PIXELS = None
DARKER = .75  # Part of the light that stays
GRAIN = 1.1  # In steps of 255. Less than this is lost when the picture is saved
TOP = 6  # Rows. The highest point itself was painted wrong: a light dot
source, target = sys.argv[1:]
os.makedirs(target, exist_ok=True)
name = f"{target}/Earth_Launch_"

steps = np.arange(256) / 255
light = np.where(steps <= .04045, steps / 12.92, ((steps + .055) / 1.055) ** 2.4) * DARKER
table = np.where(light <= .0031308, light * 12.92, 1.055 * light ** (1 / 2.4) - .055)
table = (table * 255 + .5).astype(int).tolist() * 3



def calm_sky(picture):
    """A picture has 255 steps from black to white. In a night this dark you see every step as a ring around the highest point. So the
    empty sky is made smooth, darkened again without steps, and gets a little grain."""
    empty = 2  # Steps of difference, close together. Where there is more, something is painted
    shrink, reach = 16, 24
    sky = picture.crop((0, 0, picture.width, picture.height // 2))
    difference = np.asarray(ImageChops.subtract(sky.filter(ImageFilter.MaxFilter(5)), sky.filter(ImageFilter.MinFilter(5)))).max(-1)
    painted = Image.fromarray(((difference > empty) * 255).astype(np.uint8)).resize((sky.width // shrink, sky.height // shrink), Image.BOX)
    painted = painted.point(lambda part: 255 * (part > 0)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    painted = np.asarray(painted.resize(sky.size, Image.BICUBIC), np.float32)[..., None] / 255
    grain = np.random.default_rng(1957)
    result = np.asarray(sky.point(table), np.float32)
    old = np.asarray(sky, np.float32)
    weights = np.exp(-np.linspace(-2, 2, 2 * reach // 4 + 1) ** 2)
    weights /= weights.sum()
    for color in range(3):
        small = np.asarray(Image.fromarray(old[..., color]).resize((sky.width // shrink, sky.height // shrink), Image.BOX))
        edge = len(weights) // 2
        small = np.pad(np.pad(small, ((0, 0), (edge, edge)), mode="wrap"), ((edge, edge), (0, 0)), mode="edge")
        small = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, small, weights, "valid"), weights, "valid")
        smooth = np.asarray(Image.fromarray(small.astype(np.float32)).resize(sky.size, Image.BICUBIC)) / 255
        smooth = np.where(smooth <= .04045, smooth / 12.92, ((np.maximum(smooth, 0) + .055) / 1.055) ** 2.4) * DARKER
        smooth = 255 * np.where(smooth <= .0031308, smooth * 12.92, 1.055 * np.maximum(smooth, 1e-6) ** (1 / 2.4) - .055)
        smooth += grain.normal(0, GRAIN, smooth.shape)
        result[..., color] += (smooth - result[..., color]) * (1 - painted[..., 0])
    result[:TOP] = result[TOP:2 * TOP][::-1]
    calm = picture.point(table)
    calm.paste(Image.fromarray(np.clip(result + .5, 0, 255).astype(np.uint8)), (0, 0))
    print("empty sky in", f"{1 - painted.mean():.0%}", "of the upper half")
    return calm


far, near = (Image.open(f"{source}/Launch_{layer}.ppm") for layer in ("far", "near"))
far, near = calm_sky(far), near.point(table)
far.save(name + "Far.jpg", quality=95, subsampling=0)
# Only the near things are ever seen in the near picture. The rest is soft, and that saves half of the file
small = (near.width // 8, near.height // 8)
a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
things = Image.fromarray(((np.abs(a - b).max(-1) > 3) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
soft.save(name + "Near.jpg", quality=90)
print("near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")
flame = Image.open(f"{source}/Launch_glow.ppm")
flame.putalpha(Image.open(f"{source}/Launch_glow4.ppm").convert("L"))
flame.save(name + "Light.png", optimize=True)
Image.open(f"{source}/Launch_open.ppm").convert("L").save(name + "OpenSky.png", optimize=True)
