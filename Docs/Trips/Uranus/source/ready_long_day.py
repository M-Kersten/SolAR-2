"""Makes the sea of clouds at the pole of Uranus ready for the game.   python3 ready_long_day.py PAINTED OUT STARS.jpg
PAINTED has what paint_long_day.cpp wrote. OUT gets
  Uranus_LongDay_A.png, _B.png   the painted lights, see LongDayClouds.shader
  Uranus_LongDay_far.txt         how far the clouds are, for the shape that they are painted on
  Uranus_LongDay_light.txt       for every 7.5 degrees that the Sun turns: the light that comes from all sides (see light_of_places.py), and the
                                 light and the dark colour of the clouds
The sums are the same as in LongDay.hlsl and LongDayView.cs."""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

painted, out, stars = sys.argv[1:4]
ONLY_LIGHT = "light" in sys.argv[4:]
D = np.pi / 180
SUN_YAW, TILT = 10, 7.8


def read(name):
    raw = np.fromfile(os.path.join(painted, name), np.uint8)
    wide = int(round(len(raw) ** .5))
    return raw.reshape(wide // 4, wide, 4)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


SHOTS = [4, 42, 86, 138, 176]  # How far the Sun had turned in each of the paintings


def shares(turn):
    share, turn = np.zeros(5), np.clip(turn, 4, 176)
    for i in range(4):
        if SHOTS[i] <= turn <= SHOTS[i + 1]:
            t = (turn - SHOTS[i]) / (SHOTS[i + 1] - SHOTS[i])
            share[i] = np.cos(t * np.pi / 2) ** 2
            share[i + 1] = 1 - share[i]
            break
    return share


def light_on(turn):
    height = np.degrees(np.arcsin(np.sin(turn * D) * np.cos(TILT * D)))
    day, high, dusk = step(-7, 16, height), step(2, 34, height), step(-13, 2, height)
    return dict(height=height, sun=np.array([np.sin(SUN_YAW * D) * np.cos(turn * D), np.sin(turn * D), np.cos(SUN_YAW * D) * np.cos(turn * D)]),
                color=mix([.20, .74, 1.0], [.80, .80, .75], high) * step(-2.2, 5, height) * mix(.50, 1.0, high),
                starlight=np.array([.007, .017, .027]) * (1 - step(-12, -2.2, height)),
                zenith=mix(mix([.0004, .0010, .0022], [.0035, .022, .060], dusk), [.020, .115, .165], high * day),
                horizon=mix(mix([.0010, .0034, .0058], [.030, .150, .235], dusk), [.27, .56, .60], high * day),
                glow=np.array([.10, .62, .86]) * step(-12, 1, height) * (1 - high) * .85 + np.array([.42, .60, .62]) * high * .20,
                ambient=mix(mix([.0016, .0040, .0068], [.014, .066, .105], dusk), [.050, .165, .190], high * day), stars=1 - step(-9, 3, height))


def sky(way, L, all_of_it=True):
    up = way[..., 1]
    near = np.exp(-np.clip(up, 0, 1) * 5.2)[..., None]
    color = L["zenith"] * (1 - near) + L["horizon"] * near
    flat = way[..., [0, 2]] / np.maximum(1e-4, np.linalg.norm(way[..., [0, 2]], axis=-1, keepdims=True))
    to_sun = L["sun"][[0, 2]] / max(1e-4, np.linalg.norm(L["sun"][[0, 2]]))
    toward = np.clip(flat @ to_sun * .5 + .5, 0, 1)
    away = np.degrees(np.arccos(np.clip(way @ L["sun"], -1, 1)))
    color = color + L["glow"] * (np.exp(-np.abs(up) * 7.5) * toward ** 3 * .75 + np.exp(-away / 26) * .55)[..., None]
    if all_of_it:
        seen = step(-1.6, .8, L["height"]) * (up > -.09)
        color = color + np.array([1, .99, .95]) * ((np.exp(-(away / .30) ** 2) * 26 + np.exp(-away / 1.5) * 1.5 + np.exp(-away / 7) * .20) * seen)[..., None]
    return color


def film(light):
    return np.where(light < .6, light, 1 - .4 * np.exp((.6 - light) * 2.5))


HIGH, WIDE = 128, 256
pitch, yaw = (.5 - (np.arange(HIGH) + .5) / HIGH) * np.pi, ((np.arange(WIDE) + .5) / WIDE - .5) * 2 * np.pi
ways = np.stack([np.cos(pitch)[:, None] * np.sin(yaw), np.repeat(np.sin(pitch)[:, None], WIDE, 1), np.cos(pitch)[:, None] * np.cos(yaw)], -1)
A, B = read("LongDay_A.rgba"), read("LongDay_B.rgba")
os.makedirs(out, exist_ok=True)
for name, picture in () if ONLY_LIGHT else (("A", A), ("B", B)):
    # The picture goes up in Unity, and the painter began at the top
    path = os.path.join(out, f"Uranus_LongDay_{name}.png")
    # The paint has some noise that nobody sees. Without it the file is a quarter smaller
    calm = np.stack([np.asarray(Image.fromarray(picture[..., i]).filter(ImageFilter.MedianFilter(3))) for i in range(4)], -1)
    calm = np.where(np.abs(calm.astype(int) - picture) <= 4, calm, picture).astype(np.uint8)
    Image.fromarray(calm, "RGBA").save(path, optimize=True)
    print(name, picture.shape, f"{os.path.getsize(path) / 1e6:.1f} MB")


def on_grid(picture):
    """The painter gave the clouds near the horizon more room, see pitchOf"""
    small = np.asarray(Image.fromarray(picture, "RGBA").resize((WIDE, 1024), Image.BOX)).astype(float) / 255
    down = np.clip(-pitch / (np.pi / 2), 0, 1)
    row = np.where(pitch > 0, .125 * (1 - pitch / (12 * D)), .125 + .875 * (-.42 + np.sqrt(.42 ** 2 + 4 * .58 * down)) / (2 * .58))
    return small[np.clip((row * 1024).astype(int), 0, 1023)] * (row >= 0)[:, None, None]


a, b = on_grid(A), on_grid(B)
night = np.asarray(Image.open(stars).convert("RGB").resize((WIDE, HIGH), Image.BOX)).astype(float) / 255
night = np.where(night <= .04045, night / 12.92, ((night + .055) / 1.055) ** 2.4)


def seen(turn):
    L = light_on(turn)
    share = shares(turn) if L["height"] > -2.2 else np.array([0, 0, 1, 0, 0])
    sun = a[..., 0] ** 2 * share[0] + a[..., 1] ** 2 * share[1] + a[..., 2] ** 2 * share[2] + b[..., 0] ** 2 * share[3] + b[..., 1] ** 2 * share[4]
    clouds = (sun[..., None] * (L["color"] * [.93, 1, .985] + L["starlight"]) * 1.02 + b[..., 2:3] ** 2 * L["ambient"] * 2.1) * 1.35
    level = np.stack([ways[..., 0], np.full(ways.shape[:2], .012), ways[..., 2]], -1)
    clouds = clouds * b[..., 3:] + sky(level / np.linalg.norm(level, axis=-1, keepdims=True), L, False) * (1 - b[..., 3:]) * a[..., 3:]
    return film((sky(ways, L) + night * L["stars"] * 1.25) * (1 - a[..., 3:]) + clouds), clouds


size = np.repeat(np.cos(pitch)[:, None], WIDE, 1)
size /= size.sum()
average = lambda what, part: (what * (part * size)[..., None]).sum((0, 1))
gamma = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
with open(os.path.join(out, "Uranus_LongDay_light.txt"), "w") as f:
    for turn in np.arange(-180, 180.1, 7.5):
        around, clouds = seen(turn)
        light = [average(around, 1.), *(2 * average(around, ways[..., i]) for i in range(3))]
        near = clouds[int(HIGH * .58):int(HIGH * .75)].reshape(-1, 3)
        bright = np.argsort(near @ [.2126, .7152, .0722])
        colors = [gamma(np.clip(film(near[bright[int(len(bright) * k)]]), 0, 1)) for k in (.93, .30)]
        f.write(f"{turn:.1f} " + " ".join(f"{v:.5f}" for part in (*light, *colors) for v in part) + "\n")
        if turn % 30 == 0:
            print(f"{turn:6.0f}  above {np.round(light[0] + light[2], 3)}  below {np.round(light[0] - light[2], 3)}  clouds {np.round(colors[0], 2)} {np.round(colors[1], 2)}")

# How far the clouds are: on the same rows as the picture, with the nearest of what is close together, so nothing sticks out in front
far = np.fromfile(os.path.join(painted, "LongDay_far.f32"), np.float32).reshape(-1, 512)
np.savetxt(os.path.join(out, "Uranus_LongDay_far.txt"), far, fmt="%.1f")
print("far", far.shape, [f"{np.median(row[row > 0]) if (row > 0).any() else 0:.0f}" for row in far[::12]])
