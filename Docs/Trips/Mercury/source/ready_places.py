"""Makes the paintings of the places in the distance on Mercury ready for the game, and what it has to know about their shapes.
   python3 ready_places.py IN/ OUT/ SPOT...
OUT gets Mercury_SPOT_Far.jpg and _Near.jpg, for the Sunrise also _Morning.png of both (see Sunrise.hlsl), and Shapes_SPOT.bin with the meshes
that move or that somebody points at. How that file is written: see save() of Shapes."""
import math
import os
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import mercury_places as world  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
UNDER_STONES = os.path.join(os.environ.get("SOLAR_DOCS", os.path.join(HERE, "..", "..", "..")), "Trips", "Venus", "source", "under_stones.py")
EYE = world.EYE


# --- Pictures -------------------------------------------------------------------------------------------------------------
def painting(source, target, spot):
    far, near = (Image.open(f"{source}{spot}_{layer}.ppm") for layer in ("far", "near"))
    name = f"{target}Mercury_{spot}"
    # Only the near things are ever seen in the near picture. The rest is soft, and that saves half of the file
    small = (near.width // 8, near.height // 8)
    a, b = (np.asarray(picture.resize(small, Image.BOX)).astype(int) for picture in (far, near))
    things = Image.fromarray(((np.abs(a - b).max(-1) > 5) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(2))
    soft = near.resize((near.width // 16, near.height // 16), Image.BOX).filter(ImageFilter.GaussianBlur(3)).resize(near.size, Image.BICUBIC)
    soft.paste(near, mask=things.resize(near.size, Image.BILINEAR))
    soft.save(name + "_Near.jpg", quality=90)
    if spot != "Sunrise":
        filled = f"{target}_{spot}_filled.ppm"
        subprocess.run([sys.executable, UNDER_STONES, f"{source}{spot}_far.ppm", f"{source}{spot}_near.ppm", filled], check=True)
        # The sky is black too, but that is how it has to be: also right beside a stone on top of a wall
        data = np.load(f"{source}{spot}_distance.npz")
        sky = Image.fromarray(((data[data.files[0]] < 1e-6) * 255).astype(np.uint8))
        far = Image.composite(far, Image.open(filled), sky.resize(far.size, Image.BILINEAR))
        os.remove(filled)
    far.save(name + "_Far.jpg", quality=94, subsampling=0)
    print(name, "near things in", f"{np.asarray(things).mean() / 255:.0%}", "of the picture", flush=True)


def linear(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def morning(source, target, layer):
    """Red: how high the Sun is when it starts to shine there, or 1 where there is sky. Green: how much of its light is there at once. Blue: the
    square root of how light it is at night. The same numbers are in Sunrise.hlsl."""
    data = np.load(f"{source}Sunrise_{layer}_morning.npz")
    when, share, solid = (data[key].astype(np.float32) for key in ("when", "share", "solid"))
    night = linear(np.asarray(Image.open(f"{source}Sunrise_{layer}_night.ppm")).astype(np.float32) / 255).mean(-1) / .8
    if night.shape != when.shape:
        times = night.shape[0] // when.shape[0]
        night = night.reshape(when.shape[0], times, when.shape[1], times).mean((1, 3))
    # Grain in the time would show as sand that lights up before the rest. The edge of a shadow stays sharp
    red = np.clip((when + 2) / 12, 0, .95)
    calm = np.asarray(Image.fromarray((red * 255 + .5).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))).astype(np.float32) / 255
    red = np.where(np.abs(calm - red) > .02, calm, red)
    red = np.where(solid > .5, red, 1)
    packed = np.stack([red, np.clip(share, 0, 1), np.sqrt(np.clip(night, 0, 1)) * (solid > .5)], -1)
    path = f"{target}Mercury_Sunrise_{'Far' if layer == 'far' else 'Near'}_Morning.png"
    Image.fromarray((packed * 255 + .5).astype(np.uint8)).save(path, optimize=True)
    col = int((world.SUNRISE_YAW / 360 + .5) * when.shape[1])
    top = np.argmax(solid[:, col - 3:col + 4].mean(1) > .5)
    print(path, f"night up to {np.percentile(night[solid > .5], 99):.3f}, the land is {90 - (top + .5) / when.shape[0] * 180:.2f} degrees high where the Sun comes up", flush=True)


# --- Shapes ---------------------------------------------------------------------------------------------------------------
class Shapes:
    """A few meshes in one file, already as the game wants them: x = right, y = up, z = ahead, measured from the eyes of the painter."""

    def __init__(self):
        self.parts = []

    def add(self, name, points, faces, uv=None):
        """points: x = right, y = ahead, z = up. faces: triangles that are seen from the side where they turn to the left, as in the painter"""
        points = np.asarray(points, np.float32).reshape(-1, 3)
        place = np.stack([points[:, 0], points[:, 2], points[:, 1]], -1)
        faces = np.asarray(faces, np.int32).reshape(-1, 3)[:, ::-1]
        uv = np.zeros((len(points), 2), np.float32) if uv is None else np.asarray(uv, np.float32).reshape(-1, 2)
        self.parts.append((name, place, uv, faces))
        print(f"  {name}: {len(points)} points, {len(faces)} triangles, from {place.min(0).round(2)} to {place.max(0).round(2)}")

    def save(self, path):
        with open(path, "wb") as out:
            out.write(struct.pack("<i", len(self.parts)))
            for name, place, uv, faces in self.parts:
                label = name.encode()
                out.write(struct.pack("<iii", len(label), len(place), faces.size) + label)
                out.write(place.astype("<f4").tobytes() + uv.astype("<f4").tobytes() + faces.astype("<i4").tobytes())


def net(rows, columns, faces_up=True):
    """The triangles of a grid. With rows that go away from the player and columns that go to the right it looks up."""
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(columns - 1), indexing="ij")
    a, b, c, d = (i * columns + j).ravel(), (i * columns + j + 1).ravel(), ((i + 1) * columns + j + 1).ravel(), ((i + 1) * columns + j).ravel()
    return np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)])


class Land:
    """The true ground of one place, from how far away it is in every direction."""

    def __init__(self, source, spot):
        data = np.load(f"{source}{spot}_distance.npz")
        self.near = data[data.files[0]].astype(np.float32)  # 1 / distance

    def away(self, x, y, z):
        """How far the ground is in the direction of a point. z is measured from the eyes"""
        high, wide = self.near.shape
        u = (np.arctan2(x, y) / (2 * np.pi) + .5) * wide - .5
        v = (.5 - np.arctan2(z, np.hypot(x, y)) / np.pi) * high - .5
        i, j = np.floor(v).astype(int), np.floor(u).astype(int)
        fv, fu = v - i, u - j
        i = np.clip(i, 0, high - 2)
        value = (self.near[i, j % wide] * (1 - fu) + self.near[i, (j + 1) % wide] * fu) * (1 - fv) + (self.near[i + 1, j % wide] * (1 - fu) + self.near[i + 1, (j + 1) % wide] * fu) * fv
        return 1 / np.maximum(value, 1e-6)

    def height(self, x, y):
        """Of the ground at a place, from the eyes. It looks where the ground is in the direction of a guess, and makes a better one."""
        z = np.full(np.shape(x), -EYE, np.float64)
        for _ in range(40):
            size = np.sqrt(x * x + y * y + z * z)
            found = z * self.away(x, y, z) / size
            z = z + (found - z) * .5
        return z


def hollow(source, shapes, target):
    """The ground that sinks around the shadow of the player: a fine net, with its place in the picture of the shadow. And that picture before there is a
    shadow: how far inside the net a point is (red), when it starts to sink (green), and the lumps on the ground that comes out (alpha)."""
    land = Land(source, "Hollows")
    yaw, pitch = math.radians(world.SUN_YAW - world.SPOTS["Hollows"][1]), math.radians(world.SUN_PITCH)
    to_sun = np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)])
    ahead = -to_sun[:2] / np.linalg.norm(to_sun[:2])          # Where shadows point, over the ground
    aside = np.array([to_sun[1], -to_sun[0]]) / np.linalg.norm(to_sun[:2])  # To the right for somebody who looks at the Sun
    wide, long_ = 3.2, 2.4 / math.sin(pitch)                    # The picture on flat ground, in metres. The same as Sheet in ShadowHollowView
    first, last, half = 1.30, 7.9, 1.42                      # The part that can sink: not under the feet of the player
    steps, across = 190, 84
    along, side = np.meshgrid(np.linspace(first - .12, last + .12, steps), np.linspace(-half - .12, half + .12, across), indexing="ij")
    x, y = ahead[0] * along + aside[0] * side, ahead[1] * along + aside[1] * side
    z = land.height(x, y)
    print("  the ground of the hollow is", (z + EYE).min().round(3), "to", (z + EYE).max().round(3), "metres high")
    # The place in the picture says what the sun sees there: a hill gets its shadow closer
    flat = np.stack([x, y, z + EYE], -1)
    up = np.cross(to_sun, np.append(aside, 0))
    up = up if up[2] > 0 else -up
    uv = np.stack([(flat @ np.append(aside, 0)) / wide + .5, (flat @ up) / 2.4], -1)
    turn = -1 if np.cross(np.append(aside, 0), np.append(ahead, 0))[2] < 0 else 1
    faces = net(steps, across)
    shapes.add("Hollow", np.stack([x, y, z], -1), faces if turn > 0 else faces[:, ::-1], uv)

    # A shadow is three times as long as it is wide, so the picture has more rows than columns
    columns, rows = 256, 512
    v, u = np.meshgrid((np.arange(rows) + .5) / rows * long_, ((np.arange(columns) + .5) / columns - .5) * wide, indexing="ij")
    world._away = np.zeros(u.shape) + 3
    # Not a rectangle: hollows are round spots that melted together. Only large bays, because in this low light every small one throws a long shadow over
    # the next, and then the edge looks like a comb
    ragged = .38 * world.fbm(u + 7, v, 1.1, 2, .42, seed=111) + .06 * world.fbm(u, v + 3, .42, 2, .4, seed=102)
    middle = np.clip(v, first + half * .8 + .30, last - half * .8 - .45)
    inside = half - .16 - np.hypot(u, (v - middle) * np.where(v < middle, 1.0, .9)) - ragged * .8 - .08
    # The painted ground has a hole for this net, that is a bit smaller. It should never cut off a piece
    assert v[inside > 0].min() > first + .05 and v[inside > 0].max() < last - .05 and np.abs(u[inside > 0]).max() < half, "the hollow is larger than its hole"
    starts = .55 * world.smooth(-.8, .8, world.fbm(u + 3, v, .8, 4, .55, seed=103)) + .45 * np.clip(1 - inside / 1.1, 0, 1)
    starts = (starts - starts.min()) / np.ptp(starts)
    world._away = np.zeros(u.shape) + 1.4
    rubble = world.smooth(.12, .42, world.fbm(u, v, .15, 3, .6, seed=105)) * (.55 + .45 * world.smooth(-.3, .4, world.fbm(u, v, .8, 2, .6, seed=106)))
    lumps = np.clip(.40 + .75 * world.fbm(u, v, .36, 5, .64, seed=104) + .42 * rubble, 0, 1)
    # An eighth of a metre inside is enough to know, so every step of these 256 is half a millimetre
    picture = (np.stack([np.clip(inside / .125, 0, 1), starts, np.zeros(u.shape), lumps], -1) * 255 + .5).astype(np.uint8)
    # The game doesn't work out the shadow where red is 0. But the graphics chip mixes every point with the next one, so those just outside need it too
    red = picture[..., 0]
    near = np.max([np.roll(red, (a, b), (0, 1)) for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    picture[..., 0] = np.where((red == 0) & (near > 0), 1, red)
    Image.fromarray(picture[::-1]).save(f"{target}Hollow_Patch.png")
    print("  it can sink on", f"{(inside > 0).mean() * wide * long_:.1f} square metres")


def plain(source, shapes, target):
    """The floor of the crater where MESSENGER came down, only to find out where the player points. Only what they see of it: a stone that comes down
    behind the edge would be lost. And a small picture of where the Sun shines on it, because the shadows are only in the painting."""
    land, rows, columns = Land(source, "Messenger"), 70, 110
    yaw, pitch = np.meshgrid(np.radians(np.linspace(-62, 62, columns)), np.radians(np.linspace(-26, -4, rows)), indexing="xy")
    x, y, z = np.cos(pitch) * np.sin(yaw), np.cos(pitch) * np.cos(yaw), np.sin(pitch)
    away = land.away(x, y, z)
    points, faces = np.stack([x * away, y * away, z * away], -1).reshape(-1, 3), net(rows, columns)
    corners = away.ravel()[faces]
    seen = (corners.min(1) > 20) & (corners.max(1) < corners.min(1) * 1.25)
    faces = faces[seen]
    used = np.unique(faces)
    number = np.zeros(len(points), int)
    number[used] = np.arange(len(used))
    print("  a player sees it from", np.degrees(pitch.ravel()[used]).min().round(1), "to", np.degrees(pitch.ravel()[used]).max().round(1), "degrees, and", np.degrees(yaw.ravel()[used]).min().round(1), "to", np.degrees(yaw.ravel()[used]).max().round(1), "around")
    shapes.add("Plain", points[used], number[faces])
    # The same angles are in WhiteCrater.shader
    size, painted = (512, 256), Image.open(f"{source}Messenger_far.ppm")
    wide, high = painted.size
    part = painted.crop((round((.5 - 62 / 360) * wide), round((.5 + 4 / 180) * high), round((.5 + 62 / 360) * wide), round((.5 + 26 / 180) * high)))
    light = linear(np.asarray(part.resize(size, Image.BOX)).astype(np.float32) / 255).mean(-1)
    Image.fromarray((world.smooth(.02, .07, light) * 255 + .5).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)).save(f"{target}Messenger_Sunny.png")
    print("  the Sun shines on", f"{(light > .045).mean():.0%}", "of it")


def slab(shapes):
    """Just in front of the pale stone, to draw on. x and y go over the stone, from its middle, and -z looks at the player."""
    s = world.SLAB
    across, up = 25, 25
    high, wide = np.meshgrid(np.linspace(-.5, .5, up) * s["high"], np.linspace(-.5, .5, across) * s["wide"], indexing="ij")
    world._away = np.zeros(wide.shape) + .8
    # The same sums as in slab() of the painter
    front = .0045 * world.fbm(wide, high, .34, 4, .5, seed=113) + .0012 * world.fbm(wide, high, .05, 3, .5, seed=114)
    y = -(s["thick"] / 2 + front) - .0022
    shapes.add("Slab", np.stack([wide, y, high], -1), net(up, across), np.stack([wide / s["wide"] + .5, high / s["high"] + .5], -1))


if __name__ == "__main__":
    source, target, *spots = sys.argv[1:]
    for spot in spots:
        if "shapes" not in os.environ.get("ONLY", "shapes pictures"):
            pass
        elif spot in ("Hollows", "Messenger", "Pencil"):
            shapes = Shapes()
            hollow(source, shapes, target) if spot == "Hollows" else plain(source, shapes, target) if spot == "Messenger" else slab(shapes)
            shapes.save(f"{target}Shapes_{spot}.bin")
        if "pictures" in os.environ.get("ONLY", "shapes pictures"):
            painting(source, target, spot)
            if spot == "Sunrise":
                for layer in ("far", "near"):
                    morning(source, target, layer)
