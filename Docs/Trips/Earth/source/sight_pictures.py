"""The small pictures and the sounds of the extra places on Earth. python3 sight_pictures.py OUT
Colours for everything that moves, one fish, and the Moon as you see it from orbit; and all sounds, made from numbers.
The game has other sounds now, from ElevenLabs: see Docs/Sound. Don't copy the sounds of this script over them."""
import math
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1].rstrip("/") + "/"
r = np.random.default_rng(5)


def smooth_noise(h, w, cells, seed):
    g = np.random.default_rng(seed).random((cells, cells * max(1, w // h)))
    return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255


# --- Colours: 16 fields next to each other, in the order of COLOURS in build_moving.py
COLOURS = {"white": (232, 230, 224), "shade": (196, 196, 194), "steel": (150, 154, 158), "dark": (52, 54, 58), "red": (188, 60, 44), "wood": (150, 108, 66), "metal": (186, 190, 196), "feather": (206, 184, 150),
           "feather2": (134, 104, 74), "quill": (236, 226, 204), "lamp": (255, 70, 50), "concrete": (176, 170, 158), "back": (70, 96, 104), "belly": (214, 222, 220), "fin": (150, 160, 140), "eye": (20, 20, 24)}
field = np.zeros((64, 1024, 3))
for i, colour in enumerate(COLOURS.values()):
    field[:, i * 64:(i + 1) * 64] = colour
field *= (.94 + .12 * smooth_noise(64, 1024, 24, 1))[..., None]
Image.fromarray(field.clip(0, 255).astype(np.uint8)).save(OUT + "EarthSights_Color.png")

# --- A fish: nose left, tail right. Below .78 of the width is the body, the rest is fins. Silver with thin golden lines
H, W = 256, 512
v, u = np.mgrid[0:H, 0:W] / np.array([H, W]).reshape(2, 1, 1)
v = 1 - v  # Up is up
back, side, belly = np.array([74, 104, 116.]), np.array([186, 204, 208.]), np.array([236, 240, 238.])
up = np.clip((v - .55) / .35, 0, 1)[..., None]
down = np.clip((.45 - v) / .35, 0, 1)[..., None]
fish = side * (1 - up) * (1 - down) + back * up + belly * down
lines = np.exp(-(((v * 13) % 1 - .5) / .16) ** 2) * np.clip((u - .20) / .06, 0, 1) * np.clip((.74 - u) / .05, 0, 1) * np.clip((v - .12) / .1, 0, 1) * np.clip((.95 - v) / .1, 0, 1)
fish = fish * (1 - .62 * lines[..., None]) + np.array([214, 168, 62.]) * .62 * lines[..., None]
gill = np.exp(-((u - .215 - .03 * np.sin(v * math.pi)) / .006) ** 2)[..., None]
fish *= 1 - .35 * gill
fin = u > .78
fish[fin] = (np.array([146, 158, 140.]) * (.82 + .28 * np.sin(v * 90)[..., None]))[fin]
eye = np.hypot((u - .095) * 2, v - .60)
fish[eye < .058] = (232, 206, 92)
fish[eye < .034] = (14, 16, 20)
Image.fromarray(fish.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save(OUT + "EarthSights_Fish.png")

# --- The Moon as you see it from the Earth: dark seas of old lava, bright rays around young craters. Longitude and latitude
N = 512
y, x = np.mgrid[0:N, 0:N]
x, y = (x + .5) / N * 2 - 1, 1 - (y + .5) / N * 2
x, y = x / .99, y / .99
far = np.hypot(x, y)
z = np.sqrt(np.clip(1 - far ** 2, 0, 1))


def spot(lon, lat, wide, tall=None):
    """How far every point is from the middle of a sea or a crater; 1 is its edge."""
    lon, lat = math.radians(lon), math.radians(lat)
    p = np.array([math.sin(lon) * math.cos(lat), math.sin(lat), math.cos(lon) * math.cos(lat)])
    east = np.array([math.cos(lon), 0, -math.sin(lon)])
    north = np.cross(p, east)
    a, b = x * east[0] + y * east[1] + z * east[2], x * north[0] + y * north[1] + z * north[2]
    return np.hypot(a / math.sin(math.radians(wide)), b / math.sin(math.radians(tall or wide))) + (x * p[0] + y * p[1] + z * p[2] < 0) * 9


ragged = (smooth_noise(N, N, 14, 2) - .5) * .5 + (smooth_noise(N, N, 34, 3) - .5) * .35
moon = 206 + 26 * (smooth_noise(N, N, 60, 4) - .5) + 20 * (smooth_noise(N, N, 130, 6) - .5)
dark = np.zeros((N, N))
for sea in ((-16, 33, 18), (18, 28, 11), (30, 8, 13), (59, 17, 7.5), (51, -6, 10, 12), (34, -15, 6), (-54, 20, 17, 24), (-38, 2, 17, 15), (-17, -20, 12), (-39, -24, 6.5), (-5, 56, 26, 4), (4, 13, 6, 5), (-22, -9, 11, 8)):
    dark = np.maximum(dark, np.clip((1.12 - spot(*sea) - ragged) / .30, 0, 1))
moon *= 1 - .43 * dark
for lon, lat, wide, rays in ((-11, -43, 2.7, 26), (-20, 10, 2.6, 11), (-38, 8, 1.6, 8), (-47, 24, 1.5, 6), (39, 27, 1.6, 0), (61, -9, 3, 0), (26, -11, 2.6, 0), (-2, -9, 4, 0), (-9, 51, 2.8, 0), (39, 47, 2.4, 0), (-14, -58, 6, 0), (61, -25, 4, 0), (27, -45, 4, 0), (5, -30, 4, 0)):
    d = spot(lon, lat, wide)
    if rays:
        lon_, lat_ = math.radians(lon), math.radians(lat)
        around = np.arctan2(y - math.sin(lat_), x - math.sin(lon_) * math.cos(lat_))
        beam = .45 + .55 * np.clip(np.sin(around * 9 + lon) * 1.6 + np.sin(around * 4 + 1), 0, 1)
        moon += 58 * np.exp(-spot(lon, lat, rays) * 2.1) * beam
    moon += 26 * np.exp(-((d - 1) / .22) ** 2) - 22 * np.exp(-(d / .7) ** 2)
sun = np.array([-.62, .30, .72])
sun /= np.linalg.norm(sun)
light = np.clip(x * sun[0] + y * sun[1] + z * sun[2], 0, 1) ** .62
moon = moon * light * 1.04
moon = np.stack([moon * 1.0, moon * .985, moon * .955], -1)
Image.fromarray(moon.clip(0, 255).astype(np.uint8)).save(OUT + "EarthSights_Moon.png")

# --- Sounds
RATE = 44100


def noise(n, low, high, slope=0.):
    """Noise between two pitches. A higher slope is duller. It fits to itself, so it can be a loop."""
    f = np.fft.rfftfreq(n, 1 / RATE)
    s = (r.normal(size=len(f)) + 1j * r.normal(size=len(f))) * (1 / (1 + (low / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / high) ** 4)) * np.maximum(f, 20) ** -slope
    s[0] = 0
    a = np.fft.irfft(s, n)
    return a / np.abs(a).max()


def slow(n, rounds, seed):
    """A slow wave that also fits to itself, from 0 to 1."""
    q = np.random.default_rng(seed)
    t = np.arange(n) / n * 2 * math.pi
    a = sum(math.sin(q.random() * 6) * np.sin(t * k + q.random() * 6.28) / math.sqrt(k) for k in rounds)
    return (a - a.min()) / (a.max() - a.min())


def write(name, sound, loud=.7):
    sound = sound / np.abs(sound).max() * loud
    with wave.open(OUT + name + ".wav", "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((sound * 32767).astype("<i2").tobytes())
    print(f"{name}: {len(sound) / RATE:.1f} s, average {np.sqrt((sound ** 2).mean()):.3f}")


def fade(a, start, end):
    n, s, e = len(a), int(start * RATE), int(end * RATE)
    a = a.copy()
    a[:s] *= np.linspace(0, 1, s) ** 2
    a[n - e:] *= np.linspace(1, 0, e) ** 2
    return a


n = 14 * RATE
write("Lapland_Wind", noise(n, 140, 520, .5) * (.35 + .65 * slow(n, (1, 2, 3, 5), 1)) + .16 * noise(n, 900, 2400) * slow(n, (2, 3, 4, 7), 2) ** 2, .5)
t = np.arange(n) / RATE
bubbles = np.zeros(n)
for _ in range(46):  # A bubble is a short tone that goes up
    at, pitch, long = r.integers(0, n - RATE // 2), r.uniform(320, 900), r.uniform(.05, .12)
    k = np.arange(int(long * RATE)) / RATE
    bubbles[at:at + len(k)] += np.sin(2 * math.pi * (pitch * k + pitch * 2.2 * k * k)) * np.exp(-k / long * 4) * r.uniform(.2, 1)
write("Sea_Under", noise(n, 40, 210, .6) * (.6 + .4 * slow(n, (1, 2, 3), 3)) + .22 * bubbles, .5)
n = 7 * RATE
write("Sea_Swim", noise(n, 260, 1100, .3) * (.45 + .55 * slow(n, (5, 7, 9, 12), 4)), .6)
n = 6 * RATE
t = np.arange(n) / RATE
write("Lights_Hum", sum(np.sin(2 * math.pi * round(p * 6) / 6 * t + k) * (.35 + .65 * slow(n, (1, 2, 3), 20 + k)) / (1 + k * .35) for k, p in enumerate((110, 165, 220, 277.2, 329.6, 440, 554.4))) + .3 * noise(n, 2500, 6000) * slow(n, (2, 3, 5), 9), .5)
n = 4 * RATE
t = np.arange(n) / RATE
write("Dish_Motor", sum(np.sin(2 * math.pi * p * t) / k for k, p in ((1, 58), (2, 116), (2.4, 174), (3.4, 290), (5, 522))) * (.8 + .2 * np.sin(2 * math.pi * 6 * t)) + .5 * noise(n, 90, 700, .3), .5)


def tones(n, pitches, step, seed):
    """Data as sound: short steps between a few pitches, without clicks."""
    q = np.random.default_rng(seed)
    many = n // int(step * RATE) + 1
    pitch = np.repeat(q.choice(pitches, many), int(step * RATE))[:n]
    soft = np.convolve(pitch, np.ones(120) / 120, "same")
    return np.sin(2 * math.pi * np.cumsum(soft) / RATE)


n = int(5.2 * RATE)
t = np.arange(n) / RATE
come = np.clip((t - .5) / .7, 0, 1)
write("Dish_Mars", fade(noise(n, 500, 3800) * (.5 - .38 * come) + tones(n, (660, 880, 990, 1320), .085, 3) * .42 * come * (np.sin(2 * math.pi * t / 1.3) > -.75), .15, .6), .6)
n = int(6.8 * RATE)
t = np.arange(n) / RATE
come = np.clip((t - .8) / 2.6, 0, 1)
write("Dish_Voyager", fade(noise(n, 300, 3000) * (.62 - .22 * come) + (tones(n, (392, 440), .62, 8) + .3 * np.sin(2 * math.pi * 784 * t)) * .20 * come * (.75 + .25 * np.sin(2 * math.pi * .7 * t)), .2, 1.4), .6)
