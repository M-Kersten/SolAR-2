"""The light on the real plants and things of close_by.py, without Blender: from the painted sky, from the ground and from the four lanterns.

   python3 light_close.py PLACE_close.npz FAR.jpg OUT.close GLOW GREY LANTERNS [YAW,HEIGHT,WIDTH,POWER,R,G,B]
GLOW, GREY and LANTERNS (watt) are the numbers that the place was painted with, and the last one its low sun or its moon.
A leaf lets light through, so both sides of it get the same. Other plants take light away: how much of a square of the air (CELL) is filled
says how much gets through. OUT.close goes into Unity as meshes: for every point its place, the light of the sky (sRGB), how much it
sways, the light of the lanterns (sRGB) and the number of its leaf.
Metres from the eyes. x = right, y = ahead, z = up."""
import struct
import sys

import numpy as np
from PIL import Image

CELL = .055
REACH = 6.5     # Metres around the eyes where things keep light from each other
DECK = .33      # How far the ground is below the floor
EYE = 1.45
RAYS = 40
SLICES = 6
MARCH = 22      # Steps of one cell
NEAR = .5       # So that what almost touches a lantern does not turn white
LAMP = np.array([1, .60, .25])
LAMPS = [(x, y, .905 - EYE) for x in (-1.0536, 1.0536) for y in (-1.0536, 1.0536)]

Image.MAX_IMAGE_PIXELS = None


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def code(light):
    """With the same soft shoulder for what is very bright as in the paintings"""
    c = np.maximum(light, 0)
    c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
    return np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055), 0, 1)


def even(count):
    """Directions, evenly over a ball"""
    i = np.arange(count) + .5
    z, a = 1 - 2 * i / count, i * 2.39996
    w = np.sqrt(1 - z * z)
    return np.stack([w * np.cos(a), w * np.sin(a), z], -1)


class Air:
    """How much of every little cube around the player is filled"""
    def __init__(self, things):
        self.size = int(2 * REACH / CELL)
        self.fill = np.zeros((self.size,) * 3, np.float32)
        for t in things:
            corners = t["points"][t["faces"]]
            area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1) / 2
            for a, b in ((1 / 3, 1 / 3), (.6, .2), (.2, .6), (.2, .2)):
                p = corners[:, 0] * (1 - a - b) + corners[:, 1] * a + corners[:, 2] * b
                i, inside = self.where(p)
                np.add.at(self.fill, tuple(i[inside].T), area[inside] / 4 / (2 * CELL * CELL))
        self.fill = np.minimum(self.fill, 3)

    def where(self, p):
        i = np.floor((p + REACH) / CELL).astype(np.int32)
        return np.clip(i, 0, self.size - 1), ((i >= 0) & (i < self.size)).all(-1)

    def through(self, p, way, far):
        """What is left of light that comes from this side. far = how many metres it goes"""
        deep = np.zeros(len(p), np.float32)
        steps = min(MARCH, max(1, int(np.max(far) / CELL)))
        for k in range(steps):
            go = CELL * (k + 1.3) * (1 + k * .06)
            i, inside = self.where(p + way * go)
            deep += self.fill[i[:, 0], i[:, 1], i[:, 2]] * inside * (go < far) * (1 + k * .06)
        return np.exp(-deep)


def light(t, air, sky, ground, lanterns, sun):
    p, faces = t["points"].astype(np.float32), t["faces"]
    corners = p[faces]
    n = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normal = np.zeros_like(p)
    for k in range(3):
        np.add.at(normal, faces[:, k], n)
    normal /= np.maximum(1e-12, np.linalg.norm(normal, axis=1, keepdims=True))
    leafy = t["leaf"] > .001
    face = lambda way: np.where(leafy, np.abs((normal * way).sum(-1)) * .5 + .12, np.clip((normal * way).sum(-1), 0, 1))  # Leaves shiver, so they catch a bit from every side
    # The outside of a pipe can be its inside in the order of the corners
    out = np.zeros_like(p)
    ways = even(RAYS)
    high, wide = sky.shape[:2]
    for way in ways:
        if way[2] > 0:
            row, column = int((.5 - np.arcsin(way[2]) / np.pi) * high), int((np.arctan2(way[0], way[1]) / 2 / np.pi + .5) * wide) % wide
            colour = sky[row, column]
        else:
            colour = ground
        out += (face(way) * air.through(p, way, 9.))[:, None] * colour * (4 / RAYS)
    if sun:
        yaw, up, _, power = np.radians(sun[0]), np.radians(sun[1]), sun[2], sun[3]
        way = np.array([np.sin(yaw) * np.cos(up), np.cos(yaw) * np.cos(up), np.sin(up)])
        out += (face(way) * air.through(p, way, 9.))[:, None] * np.array(sun[4:]) * power / np.pi
    day = out * t["colours"]
    warm = np.zeros_like(p)
    for lamp in LAMPS:
        way = np.array(lamp) - p
        far = np.linalg.norm(way, axis=1)
        way /= far[:, None]
        # The deck keeps the light from what is low and close to it
        edge = np.hypot(*(p[:, :2] + way[:, :2] * (((-EYE - p[:, 2]) / np.where(np.abs(way[:, 2]) < 1e-3, 1e-3, way[:, 2]))[:, None])).T)
        free = np.where((p[:, 2] < -EYE) & (edge < 1.5), .08, 1.)
        warm += (face(way) * air.through(p, way, far - .12) * free * lanterns / (4 * np.pi * (far ** 2 + NEAR)) / np.pi)[:, None] * LAMP
    # What a lantern throws on the ground comes back up a little
    warm = warm * 1.12 * t["colours"]
    return day, warm


def slices(name, t):
    """What is around the player, in SLICES pieces like a cake. The game does not draw the ones behind you."""
    middle = t["points"][t["faces"]].mean(1)
    which = np.floor((np.arctan2(middle[:, 0], middle[:, 1]) / 2 / np.pi + .5) * SLICES).astype(int) % SLICES
    out = {}
    for k in range(SLICES):
        faces = t["faces"][which == k]
        used, new = np.unique(faces, return_inverse=True)
        out[f"{name}{k}"] = {key: value[used] for key, value in t.items() if key != "faces"} | {"faces": new.reshape(-1, 3).astype(np.int32)}
    return out


def main():
    source, far, target, glow, grey, lanterns = sys.argv[1:7]
    sun = [float(v) for v in sys.argv[7].split(",")] if len(sys.argv) > 7 else None
    data = np.load(source)
    things = {}
    for key in data.files:
        name, part = key.split("/")
        things.setdefault(name, {})[part] = data[key]
    picture = Image.open(far)
    picture.draft("RGB", (1024, 512))
    picture = linear(np.asarray(picture.convert("RGB").resize((64, 32), Image.BOX), np.float32) / 255)
    level = (picture @ [.2126, .7152, .0722])[..., None]
    sky = (picture + (level - picture) * float(grey)) * float(glow)
    # Below the horizon and behind trees there is no sky, but what is painted there
    ground = picture[20:26].mean((0, 1))
    sky = np.where(np.arange(32)[:, None, None] < 16, sky, picture)
    plants = {name: t for name, t in things.items() if "sway" in t}
    air = Air([t for t in plants.values()])
    lit = {}
    for name, t in things.items():
        if name in plants:
            t["day"], t["warm"] = light(t, air, sky, ground, float(lanterns), sun)
            print(f"{name}: {len(t['faces']):,} triangles, {len(t['day']):,} points, light {t['day'].mean(0).round(4)}, "
                  f"lanterns {t['warm'].mean(0).round(4)}, one in ten brighter than {np.percentile(t['warm'][:, 0], 90):.2f}")
        lit.update(slices(name, t) if name == "Plants" else {name: t})
    things = lit
    with open(target, "wb") as f:
        f.write(struct.pack("<i", len(things)))
        for name, t in things.items():
            is_plant = "day" in t
            if is_plant:
                day, warm = t["day"], t["warm"]
                colour = np.c_[code(day), np.clip(t["sway"], 0, 1)]
                second = np.c_[code(warm), t["leaf"]]
            else:
                colour, second = t["colours"], np.c_[t["pairs"], t["more"]]
                print(f"{name}: {len(t['faces']):,} triangles")
            word = name.encode()
            f.write(struct.pack("<i", len(word)) + word + struct.pack("<iii", int(is_plant), len(t["points"]), len(t["faces"]) * 3))
            f.write(t["points"].astype("<f4")[:, [0, 2, 1]].tobytes())  # Unity: x right, y up, z ahead
            f.write((np.clip(colour, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
            f.write(((np.clip(second, 0, 1) * 255 + .5).astype(np.uint8) if is_plant else second.astype("<f4")).tobytes())
            f.write(t["faces"][:, [0, 2, 1]].astype("<i4").tobytes())


main()
