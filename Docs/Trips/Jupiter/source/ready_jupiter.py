"""Makes the paintings of the places at Jupiter ready for the game.   python3 ready_jupiter.py IN OUT Io|Europa|Ocean|gas|night ...
Io, Europa and Ocean come from build_stops.py, gas (the deep and the north pole) from paint_space.cpp. IN has a folder for each of them.
night looks in the painting of the night side that is in the game already, for the lights in the sky there."""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageOps

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
source, target, *stops = sys.argv[1:]
os.makedirs(target, exist_ok=True)


def read(name):
    return Image.open(os.path.join(source, name))


def save(picture, name, **more):
    path = os.path.join(target, "Jupiter_" + name)
    picture.save(path, **(more or ({"optimize": True} if name.endswith("png") else {"quality": 92, "subsampling": 0})))
    print(name, picture.size, f"{os.path.getsize(path) / 1e6:.1f} MB")


def calm(picture, most=.62):
    """A plate that mirrors a lantern is much brighter than the rest of the sea. Then it looks like a piece of paper, so the brightest light gets less."""
    colour = np.asarray(picture).astype(np.float32) / 255
    light = colour.max(-1, keepdims=True)
    start = most * .7
    less = np.where(light > start, start + (most - start) * np.tanh((light - start) / (most - start)), light)
    return Image.fromarray((colour * less / np.maximum(light, 1e-4) * 255 + .5).astype(np.uint8))


def layers(stop, upside_down=False):
    """Everything that is far, and the things close by. Where there are none of those the second picture is soft, which saves half of the file."""
    far, near = (read(f"{stop}/{stop}_{layer}.ppm") for layer in ("far", "near"))
    if upside_down:
        far, near = calm(far), calm(near)
    small = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 4) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    turned = ImageOps.flip if upside_down else (lambda picture: picture)
    save(turned(far), f"{stop}_Far.jpg", quality=92, subsampling=0)
    save(turned(soft), f"{stop}_Near.jpg", quality=90)
    print(stop, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture")


def measured(stop, eyes, **more):
    """What the painter measured, for the build script in Unity. That can't read lists in lists."""
    flat = {"eyes": eyes, **more}
    for name, value in json.load(open(os.path.join(source, stop, f"{stop}_places.json"))).items():
        # Lines with a different number of points each get their own name
        lines = isinstance(value, list) and isinstance(value[0], list) and len({len(line) for line in value}) > 1
        for key, numbers in (value.items() if isinstance(value, dict) else [(f"{name}{i + 1}", line) for i, line in enumerate(value)] if lines else [(name, value)]):
            flat[key] = np.asarray(numbers, float).round(5).ravel().tolist() if isinstance(numbers, list) else numbers
    json.dump(flat, open(os.path.join(target, f"{stop}_places.json"), "w"))


def part_of(mask):
    """The part of the picture with something in it, from 0 to 1: left, right, below, above"""
    high, wide = mask.shape
    x, y = np.nonzero(mask.any(0))[0], np.nonzero(mask.any(1))[0]
    return max(0, x[0] - 4) / wide, min(wide, x[-1] + 5) / wide, 1 - min(high, y[-1] + 5) / high, 1 - max(0, y[0] - 4) / high


def io():
    layers("Io")
    # The light of the lake, the chimneys, the crack and the tongue, each in its own channel
    first, last = (np.asarray(read(f"Io_glow/Io_{name}.ppm")) for name in ("glow", "glow4"))
    save(Image.fromarray(np.dstack([first, last[..., 0]])), "Io_Glow.png")
    # Where the lake is not hidden by something close by. Only that part of the picture, which the material needs to know
    seen = np.asarray(read("Io_glow/Io_lake.ppm"))[..., 0]
    part = part_of(seen > 8)
    left, right, below, above = part
    high, wide = seen.shape
    piece = Image.fromarray(seen).crop([round(v) for v in (left * wide, (1 - above) * high, right * wide, (1 - below) * high)])
    save(piece.resize((2048, 512), Image.LANCZOS), "Io_Lake.png")
    measured("Io", 1.78, part=[left, below, right - left, above - below])


def europa():
    layers("Europa")
    if os.path.exists(os.path.join(source, "Europa_hits/Europa_hits.ppm")):
        torn = read("Europa_hits/Europa_hits.ppm")
        size = [min(4096, 2 ** int(np.ceil(np.log2(side)))) for side in torn.size]
        save(torn.resize(size, Image.LANCZOS), "Europa_Torn.jpg")
    measured("Europa", 1.78)


def ocean():
    # It was painted as a floor of ice, and hangs above the player
    layers("Ocean", True)


def gas():
    sys.argv = ["", os.path.join(source, "gas") + "/", target]
    kit = {}
    exec(open(os.path.join(HERE, "..", "..", "..", "Planets", "source", "prep_clouds.py")).read().split("\nNAME = ")[0], kit)
    save(read("gas/jupiter_deep.ppm"), "Deep.jpg")
    save(read("gas/jupiter_pole.ppm"), "Pole.jpg")
    save(read("gas/jupiter_pole_flow.ppm"), "Pole_Wind.png")
    front = kit["read"]("jupiter_deep_front.pam")
    save(kit["run_on"](front[..., :3], front[..., 3]), "Deep_Front.jpg")
    cover = Image.fromarray(front[..., 3]).resize((2048, 1024), Image.BOX)
    save(cover, "Deep_Front_Cover.png")
    save(kit["run_on"](kit["read"]("jupiter_deep_front_flash.pam"), np.asarray(cover)), "Deep_FrontStrikes.png")
    save(Image.fromarray(kit["read"]("jupiter_deep_flash.pam")), "Deep_Strikes.png")
    # Only two lights here: the circle around the pole, and the spot of Io
    save(Image.fromarray(kit["read"]("jupiter_pole_flash.pam")[..., :3]), "Pole_Glow.png")
    lights = json.load(open(os.path.join(source, "gas", "jupiter_pole_lights.json")))
    json.dump({name: [number for row in rows for number in row] for name, rows in lights.items()}, open(os.path.join(target, "Pole_lights.json"), "w"))


def night():
    """Where the sky is open between the clouds of the night side, and two bows of light in it: the lights of the north pole, seen from far."""
    painting = Image.open(os.path.join(HERE, "../../../../Assets/Art/Places/Textures/Jupiter_Night.jpg")).resize((4096, 2048), Image.BOX)
    red, _, blue = (channel.astype(float) for channel in np.moveaxis(np.asarray(painting), -1, 0))
    # The sky is bluer than the clouds
    sky = np.clip(((blue + 1) / (red + 1) - 1.24) / .18, 0, 1)
    sky = np.asarray(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).resize((2048, 1024), Image.BOX)).copy()
    degree = 1024 / 180
    sky[: round((90 - 40) * degree)] = 255
    sky[512 + 30 :] = 0
    save(Image.fromarray(sky), "Night_OpenSky.png")

    def way(yaw, pitch):
        yaw, pitch = np.radians((yaw, pitch))
        return [np.sin(yaw) * np.cos(pitch), np.sin(pitch), np.cos(yaw) * np.cos(pitch)]

    rows = []
    # Its middle and half its width, how high its ends are and how much higher its middle, how tall the light is and how bright. In degrees
    for middle, half, base, high, tall, light in ((55, 29, 6.6, 3.4, 8.5, 1), (50, 24, 9.6, 3.6, 7, .42)):
        for k in np.linspace(-1, 1, 151):
            low, ending = base + high * (1 - k * k), min(1, (1 - abs(k)) / .35)
            yaw = middle + half * k
            rows += [*way(yaw, low), *way(yaw + .4, low + tall), light * ending * ending * (3 - 2 * ending)]
    json.dump({"oval": rows}, open(os.path.join(target, "Night_lights.json"), "w"))


for stop in stops:
    {"Io": io, "Europa": europa, "Ocean": ocean, "gas": gas, "night": night}[stop]()
