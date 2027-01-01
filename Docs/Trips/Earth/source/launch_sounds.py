"""Makes the sounds of the rocket launch. The fire is a recording of a rocket, Rocket_Start and Rocket_Fire in Docs/Sound/source/raw.
Everything around it comes from recordings that were already in the game: thunder, wind, a creaking deck. They are cut, slowed down and
laid over each other. Nothing in here is calculated from scratch.
   python3 launch_sounds.py ASSETS OUT       (ASSETS = the folder Assets of the project)
Loops fit together at their ends. Rockets crackle, because their sound is so loud that the air can't follow. The recording does that
too, but softly: here thunder and boiling water make it stronger."""
import os
import subprocess
import sys

import numpy as np

ASSETS, OUT = sys.argv[1:3]
RATE = 44100
ART = os.path.join(ASSETS, "Art")
RAW = os.path.join(ASSETS, "..", "Docs", "Sound", "source", "raw")
FILES = {"rush": "Minigames/River/Sounds/River_Rush", "boil": "Minigames/River/Sounds/River_Boil", "puff": "Minigames/River/Sounds/River_Puff", "drill": "Minigames/River/Sounds/River_Drill",
         "far": "Places/Sounds/Thunder_Far", "near": "Places/Sounds/Thunder_Near", "creaks": "Places/Sounds/Deck_Creaks", "down": "Places/Sounds/Deck_Down", "motor": "Minigames/EarthSights/Sounds/Dish_Motor",
         "noise": "Minigames/Listen/Sounds/Listen_Noise", "jet": "RetroBot/Sound/rocket_sound", "wind": "Mars Landscape/Landscape/Sounds/Wind", "gale": "Places/Sounds/Jupiter_Wind",
         "box": "Props/Sounds/Box_Down", "up": "Props/Sounds/Box_Up", "key": "Props/Sounds/Key", "rocker": "Props/Sounds/Rocker", "wood": "Props/Sounds/Wood", "unroll": "Props/Sounds/Unroll", "lamp": "Props/Sounds/Lamp",
         "open": "Sound/Effects/Space_Open"}


def load(name):
    path = os.path.join(ART, FILES[name] + ".wav") if name in FILES else os.path.join(RAW, name + ".mp3")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(float)
    return x / np.abs(x).max()


def slow(x, speed):
    """Slower and lower, like a tape."""
    return np.interp(np.arange(0, len(x) - 1, speed), np.arange(len(x)), x)


def band(x, low=0., high=20000., soft=.35):
    """Only what lies between two pitches, with soft edges."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    keep = np.ones_like(f)
    if low:
        keep *= 1 / (1 + (low / np.maximum(f, 1)) ** (2 / soft))
    if high < 20000:
        keep *= 1 / (1 + (f / high) ** (2 / soft))
    return np.fft.irfft(np.fft.rfft(x) * keep, len(x))


def brighter(x, start=260., most=15.):
    """The recording is dull, as if a door is in between. This opens the door: the higher, the louder, up to `most` dB."""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1)
    gain = np.minimum(np.maximum(f / start, 1) ** 1.05, 10 ** (most / 20))
    return np.fft.irfft(np.fft.rfft(x) * gain, len(x))


def level(x, loud):
    """As loud as this on average, in dB."""
    return x * 10 ** (loud / 20) / max(1e-9, np.sqrt(np.mean(x ** 2)))


def loop(x, seconds, fade=1.2):
    """A piece that goes on without a seam. Too short a recording runs into itself first."""
    n, m = int(seconds * RATE), int(fade * RATE)
    while len(x) < n + m:
        k = min(int(.8 * RATE), len(x) // 3)
        t = np.linspace(0, np.pi / 2, k)
        x = np.concatenate([x[:-k], x[-k:] * np.cos(t) + x[:k] * np.sin(t), x[k:]])
    x = x[:n + m].copy()
    t = np.linspace(0, np.pi / 2, m)
    x[:m] = x[:m] * np.sin(t) + x[n:n + m] * np.cos(t)
    return x[:n]


def even(x, seconds=.35, power=.8):
    """Takes out the big swells, so that a loop doesn't pump."""
    n = int(seconds * RATE)
    loud = np.sqrt(np.convolve(x ** 2, np.hanning(n) / np.hanning(n).sum(), "same") + 1e-9)
    return x / (loud / loud.mean()) ** power


def crackle(x, amount):
    """How hard every short moment of a loop cracks, from 0 up. Before its start comes its end."""
    n = int(.004 * RATE)
    m = n * 60
    round_ = np.concatenate([x[-m:], x, x[:m]])
    hard = np.convolve(np.abs(round_), np.ones(n) / n, "same")
    slowly = np.convolve(hard, np.ones(n * 40) / n / 40, "same")[m:-m]
    hard = hard[m:-m]
    return 1 + amount * np.clip(hard / (slowly + 1e-4) - 1, 0, 4)


def lay(length, *parts):
    """Recordings over each other: (start in seconds, sound)."""
    out = np.zeros(int(length * RATE))
    for start, x in parts:
        a = int(start * RATE)
        x = x[:len(out) - a]
        out[a:a + len(x)] += x
    return out


def fade(x, start=.005, end=.1):
    x = x.copy()
    a, b = int(start * RATE), int(end * RATE)
    x[:a] *= np.linspace(0, 1, a)
    x[-b:] *= np.linspace(1, 0, b) ** 2
    return x


def grow(x, points):
    """Its volume over time: (second, volume)."""
    t = np.arange(len(x)) / RATE
    return x * np.interp(t, *zip(*points))


def save(name, x, peak=-3., tops=99.95):
    """tops = the lower this is, the more of the highest tops get rounder, and the louder all the rest is."""
    x = x - x.mean()
    x = np.tanh(x * 1.15 / np.percentile(np.abs(x), tops))
    x *= 10 ** (peak / 20) / np.abs(x).max()
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", path], input=x.astype(np.float32).tobytes(), check=True)
    print(f"{name:18} {len(x) / RATE:5.2f} s   {20 * np.log10(np.sqrt(np.mean(x ** 2))):6.1f} dB")


s = {name: load(name) for name in FILES}
LOOP = 9.

# Only the middle of the recording burns evenly
fire = load("Rocket_Fire")[int(3.95 * RATE):int(10.7 * RATE)]
light = load("Rocket_Start")

# Far away and deep. A headset has small speakers, so the part that it can play is louder
deep = level(even(loop(band(slow(fire, .62), 60, 420), LOOP)), -20) + level(even(loop(band(slow(s["far"], .55), 45, 260), LOOP)), -24)
save("Launch_Rumble", deep, -4)

# Close by: the same, with the tearing of the flame on top. So close to it every crack is a blow
tear = level(even(loop(brighter(fire), LOOP)), -20) + level(even(loop(band(slow(s["rush"], .8), 1400, 6500), LOOP)), -33)
cracks = crackle(loop(slow(s["near"], .8), LOOP), 1.5) * crackle(loop(slow(s["boil"], .7), LOOP), .9)
save("Launch_Roar", band(tear * cracks, 90, 5200) + .5 * deep, -1.5, 98.8)

# It lights: a thump, and then the fire that grows. The engines come up in three steps (RocketView), and each of them hits like thunder
HALF, ALL, LONG = 1.7, 3.8, 7.6
blow = lambda speed, loud: fade(level(band(slow(s["near"][int(.18 * RATE):], speed), 45, 4200)[:int(3 * RATE)], loud), .002, 1.6)
start = lay(LONG, (0, grow(level(brighter(light[int(2.12 * RATE):], 200, 12), -21), [(0, 1), (2.6, .8), (4.88, 0)])),
            (0, grow(level(loop(brighter(slow(fire, .85), 260, 10), LONG, .5), -20), [(0, 0), (.3, .2), (HALF, .3), (HALF + .5, .6), (ALL, .6), (ALL + .5, 1), (LONG, 0)])),
            (HALF, blow(.8, -20)), (ALL, blow(.62, -16)), (ALL + .06, .7 * blow(.95, -19)))
save("Launch_Ignition", fade(start, .004, .5), -1.5, 99.7)

# What still rolls over the steppe when its light is gone
tail = lay(6.4, (0, level(band(slow(s["far"], .74), 45, 700), -20)), (0, grow(level(band(slow(s["gale"], .6)[:int(6.4 * RATE)], 60, 500), -27), [(0, 1), (6.4, 0)])))
save("Launch_Echo", fade(tail, .5, 1.6), -5)

# Oxygen that is so cold that it steams out of the tanks
save("Launch_Steam", level(even(loop(band(slow(s["rush"], 1.12), 1800, 9000), 6.)), -24) + level(even(loop(band(s["boil"], 1500, 8000), 6.)), -33), -9)

# Steel that gives way: the mast that falls back, and the four arms that open
loudest = lambda x, seconds, skip=0.: (lambda e, n: x[max(0, int(np.argmax(e[int(skip * RATE):]) + int(skip * RATE)) - n // 5):][:n])(np.convolve(np.abs(x), np.ones(4410), "same"), int(seconds * RATE))
groan = lambda speed, seconds, skip=0.: fade(level(band(slow(loudest(s["creaks"], seconds * speed, skip), speed), 60, 2600), -20), .05, .4)
clank = lambda speed: fade(level(slow(s["box"], speed), -17), .001, .2)
save("Launch_Mast", fade(lay(5.0, (0, clank(.8) * .7), (.12, groan(.42, 3.4)), (.1, grow(level(slow(s["motor"], .52)[:int(4.2 * RATE)], -26), [(0, 1), (3.4, .8), (4.2, 0)])), (3.5, clank(.42)), (3.62, .5 * clank(.6))), .002, .5), -4)
save("Launch_Arms", fade(lay(3.6, *((.05 + .07 * k, .8 * clank(v)) for k, v in enumerate((.66, .58, .72, .62))), (.1, groan(.5, 2.2, 3.)), *((1.55 + .11 * k, clank(v)) for k, v in enumerate((.40, .46, .38, .43)))), .002, .5), -2)

# Everything on the deck that hangs loose shakes along: rings and glass of the lanterns, the lid of the box, planks. Again and again, never
# at the same moment. The ends of the loop fit, because what goes over the end comes back at the start
def rattle(seconds, every, seed=4):
    n, chance = int(seconds * RATE), np.random.default_rng(seed)
    out = np.zeros(n)
    cut = lambda x: fade(x, .001, min(.12, .6 * len(x) / RATE))
    things = [cut(level(band(slow(s[name], speed), 250, 7500)[:int(.22 * RATE)], loud)) for name, speed, loud in
              (("lamp", 1.5, -24), ("key", 1.25, -22), ("rocker", 1.4, -23), ("box", 1.7, -24), ("key", 1.7, -25), ("wood", 1.3, -23))]
    at = 0.
    while at < seconds:
        x = things[chance.integers(len(things))] * chance.uniform(.35, 1)
        np.add.at(out, (int(at * RATE) + np.arange(len(x))) % n, x)
        at += every * chance.uniform(.5, 1.5)
    return out


planks = level(even(loop(band(slow(loudest(s["creaks"], 5.), 1.2), 120, 3500), 5., .6), .3, .9), -27)
save("Launch_Rattle", level(rattle(5., .055), -21) + planks, -4)

# The four empty parts come loose, high in the sky
save("Launch_Split", fade(lay(2.2, (0, level(band(slow(s["near"], .7)[:int(2.2 * RATE)], 50, 600), -20)), (0, .6 * clank(.45)), (.05, .4 * clank(.6))), .003, .9), -5)

# In space: springs push off the nose, the ball comes loose, and its antennas spring open one by one
save("Launch_Nose", fade(lay(2.0, (0, clank(.9) * .6), (.02, level(slow(s["key"], .55), -19)), (.05, level(slow(s["unroll"], .6), -25))), .001, .5), -5)
save("Launch_Loose", fade(lay(1.8, (0, level(slow(s["rocker"], .5), -20)), (.05, level(slow(s["up"], .62), -22)), (.1, level(band(slow(s["puff"], .8), 300, 5000), -31))), .001, .5), -6)
save("Launch_Antennas", fade(lay(1.5, *((.02 + .14 * k, level(slow(s["rocker"], v), -19)) for k, v in enumerate((.95, 1.05, 1.18, 1.32))), *((.03 + .14 * k, level(slow(s["unroll"], v), -27)) for k, v in enumerate((1.5, 1.6, 1.75, 1.9)))), .001, .4), -6)

# The box on the deck
save("Launch_Key", fade(lay(.7, (0, level(slow(s["key"], .7), -19)), (.2, level(slow(s["rocker"], .62), -20))), .001, .15), -4)
save("Launch_Flap", fade(lay(.7, (0, level(slow(s["rocker"], .8), -20)), (.03, level(slow(s["up"], 1.1), -21))), .001, .15), -4)
save("Launch_Button", fade(lay(.9, (0, level(slow(s["wood"], .55), -17)), (.01, level(slow(s["box"], .85), -19)), (.12, level(slow(s["key"], .6), -23))), .001, .2), -2)
