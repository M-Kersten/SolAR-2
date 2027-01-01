"""Makes the paintings of the places at Saturn ready for the game.   python3 ready_saturn.py PAINTED READY waves|... """
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
source, target, *stops = sys.argv[1:]


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def light_of(name, colour):
    """The light that comes from all sides, for everybody who is there: see light_of_places.py"""
    high, wide = colour.shape[:2]
    up = (.5 - (np.arange(high) + .5) / high) * np.pi
    around = ((np.arange(wide) + .5) / wide - .5) * 2 * np.pi
    x, y, z = np.cos(up)[:, None] * np.sin(around), np.repeat(np.sin(up)[:, None], wide, 1), np.cos(up)[:, None] * np.cos(around)
    size = np.repeat(np.cos(up)[:, None], wide, 1)
    size /= size.sum()
    average = lambda part: (colour * (part * size)[..., None]).sum((0, 1))
    numbers = np.concatenate([average(np.ones_like(x)), *(2 * average(side) for side in (x, y, z))])
    path, lines = os.path.join(target, "light.txt"), []
    if os.path.exists(path):
        lines = [line for line in open(path).read().splitlines() if not line.startswith(name + " ")]
    open(path, "w").write("\n".join(lines + [name + " " + " ".join(f"{v:.4f}" for v in numbers)]) + "\n")
    print("light", name, numbers[:3].round(3), "up", numbers[6:9].round(3))


def small(name):
    return linear(np.asarray(Image.open(os.path.join(source, name)).convert("RGB").resize((1024, 512), Image.BOX)).astype(float) / 255)


def read(name):
    return Image.open(os.path.join(source, name)).convert("RGB")


def save(picture, name, quality):
    path = os.path.join(target, "Saturn_" + name)
    picture.save(path, quality=quality, subsampling=0 if quality > 90 else 2)
    print(name, picture.size, f"{os.path.getsize(path) / 1e6:.1f} MB")


def with_sky(picture, sky):
    """The painter of the land left the sky black. The other painter made it, with the planet and the stars. The sky goes on until the first light from above."""
    land, far = np.asarray(picture), np.asarray(sky)
    lit = land.max(-1) > 3
    first = np.where(lit.any(0), lit.argmax(0), land.shape[0])
    # Half a point of the first light still shows the sky behind it
    rows = np.arange(land.shape[0])[:, None]
    clear = np.clip(first[None] - rows + .5, 0, 1)[..., None]
    return Image.fromarray(np.clip(land + far * clear, 0, 255).astype(np.uint8))


def as_ice(picture, below=-11, colour=(.89, .955, 1.)):
    """Crumbs of ice with the sun behind them came out as dark as stones. But ice lets the light through: they get most of the light of the snow around them.
    Only what is small and lies on its own: a shadow stays a shadow."""
    high = picture.height
    top = round((90 - below) / 180 * high)
    part = picture.crop((0, top, picture.width, high))
    less = part.resize((part.width // 4, part.height // 4), Image.BOX)
    grown = lambda size, soft: less.filter(ImageFilter.MaxFilter(size)).filter(ImageFilter.MinFilter(size)).filter(ImageFilter.GaussianBlur(soft))
    numbers = lambda image: np.asarray(image).astype(np.float32) / 255
    around = grown(11, 1.2)
    dark = Image.fromarray(((numbers(grown(25, 2)) - numbers(less)).mean(-1) > .07).astype(np.uint8) * 255)
    large = numbers(dark.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(2)).resize(part.size, Image.BICUBIC))[..., None]
    a, b = numbers(part), numbers(around.resize(part.size, Image.BICUBIC))
    fade = np.clip(np.arange(part.height) / (.03 * high), 0, 1)[:, None, None]
    share = np.clip(((b - a).mean(-1, keepdims=True) - .05) / .12, 0, 1) * (1 - large) * fade * .74
    out = picture.copy()
    out.paste(Image.fromarray(((a + (b * np.array(colour, np.float32) - a) * share).clip(0, 1) * 255 + .5).astype(np.uint8)), (0, top))
    return out


def layers(stop, far, near):
    """Everything that is far, and the things close by. Where there are none of those the second picture is soft, which saves half of the file."""
    size = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(size, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 4) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    save(far, f"{stop}_Far.jpg", 92)
    save(soft, f"{stop}_Near.jpg", 90)
    print(stop, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")
    light_of(f"Saturn_{stop}_Far.jpg", linear(np.asarray(far.resize((1024, 512), Image.BOX)).astype(float) / 255))


def measured(stop, eyes=1.78):
    """What the painter measured, for the build script in Unity. That can't read lists in lists."""
    flat = {"eyes": eyes}
    for name, value in json.load(open(os.path.join(source, stop, f"{stop}_places.json"))).items():
        flat[name] = np.asarray(value, float).round(5).ravel().tolist() if isinstance(value, list) else value
    json.dump(flat, open(os.path.join(target, f"{stop}_places.json"), "w"))


def enceladus():
    sky = read("Saturn_Enceladus_Sky.ppm")
    layers("Enceladus", *(as_ice(with_sky(read(f"Enceladus/Enceladus_{layer}.ppm"), sky)) for layer in ("far", "near")))
    measured("Enceladus")


def titan():
    layers("Titan", *(read(f"Titan/Titan_{layer}.ppm") for layer in ("far", "near")))
    measured("Titan")


def iapetus():
    sky = read("Saturn_Iapetus_Sky.ppm")
    layers("Iapetus", *(with_sky(read(f"Iapetus/Iapetus_{layer}.ppm"), sky) for layer in ("far", "near")))
    measured("Iapetus")
    planet = open(os.path.join(source, "Saturn_Iapetus_Planet.pam"), "rb").read()
    pixels = np.frombuffer(planet[planet.index(b"ENDHDR\n") + 7:], np.uint8)
    size = round((len(pixels) / 4) ** .5)
    Image.fromarray(pixels.reshape(size, size, 4), "RGBA").save(os.path.join(target, "Saturn_Iapetus_Planet.png"))


def waves():
    Image.open(os.path.join(source, "Saturn_Waves_Sky.ppm")).save(os.path.join(target, "Saturn_Waves_Sky.jpg"), quality=93, subsampling=0)
    # The rings themselves are not in the picture, but they give the most light: from below, and not out of the gap
    sky = small("Saturn_Waves_Sky.ppm")
    up = (.5 - (np.arange(512) + .5) / 512) * np.pi
    around = ((np.arange(1024) + .5) / 1024 - .5) * 2 * np.pi + np.radians(44)
    across = 2.4 / np.tan(np.maximum(-up, 1e-3))[:, None] * np.cos(around)
    ring = (up[:, None] < -.002) & ((across < 6.5) | (across > 42.5))
    light_of("Saturn_Waves_Sky.jpg", np.where(ring[..., None], np.array([.30, .27, .215]) + .1 * sky, sky))


def harp():
    sky = Image.open(os.path.join(source, "Saturn_Harp_Sky.ppm"))
    sky.save(os.path.join(target, "Saturn_Harp_Sky.jpg"), quality=93, subsampling=0)
    light_of("Saturn_Harp_Sky.jpg", small("Saturn_Harp_Sky.ppm"))
    json.dump(json.load(open(os.path.join(source, "Harp_places.json"))), open(os.path.join(target, "Harp_places.json"), "w"))


for stop in stops:
    globals()[stop]()
