"""Makes the sounds of the river game, and copies what Curiosity already recorded: python3 build_game_sounds.py OUT
Everything is calculated, so it costs nothing. The recordings come from Docs/Characters/Voices; it records nothing new.
The game has other sounds now, from ElevenLabs: see Docs/Sound. Don't copy these over them."""
import os
import shutil
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "..", "..", "..", "Characters", "Voices")
sys.path.append(VOICES)
from build_voices import all_lines  # noqa: E402

OUT, RATE = sys.argv[1], 44100
rng = np.random.default_rng(2012)
SAYS = {"Hello": "Oh! A visitor!", "Girl": "A girl from Kansas", "Name": "Before I left", "Birthday": "After one year", "Thanks": "Nobody was here", "Good": "It's a good name", "Beeps": "Beeps? My wheels",
        "Sputnik": "Tell Sputnik", "Russian": "One of my tools", "Venera": "Venera speaks Russian"}


def t(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def noise(seconds, low, high, round_=False):
    """Noise between two pitches. round_: its end fits on its start."""
    n = int(seconds * RATE)
    f = np.fft.rfftfreq(n, 1 / RATE)
    shape = np.exp(-(np.maximum(0, np.log2(np.maximum(f, 1) / high)) ** 2) * 3) * np.exp(-(np.maximum(0, np.log2(low / np.maximum(f, 1))) ** 2) * 3) / np.sqrt(np.maximum(f, 20))
    x = np.fft.irfft(shape * np.exp(2j * np.pi * rng.random(len(f))), n)
    return x / np.abs(x).max()


def fade(x, start=.01, end=.05):
    a, b = int(start * RATE), int(end * RATE)
    x = x.copy()
    x[:a] *= np.linspace(0, 1, a) ** 2
    x[-b:] *= np.linspace(1, 0, b) ** 2
    return x


def tone(pitch, seconds, slide=1., kind="sine", end=.4):
    s = t(seconds)
    p = 2 * np.pi * np.cumsum(pitch * slide ** (s / seconds)) / RATE
    x = {"sine": np.sin(p), "soft": np.sin(p) + .32 * np.sin(2 * p) + .12 * np.sin(3 * p), "saw": sum(np.sin(k * p) / k for k in range(1, 9))}[kind]
    return fade(x, .006, seconds * end)


def put(track, x, at, loud=1., around=False):
    i = int(at * RATE)
    if around:
        track[(i + np.arange(len(x))) % len(track)] += x * loud
    else:
        x = x[:max(0, len(track) - i)]
        track[i:i + len(x)] += x * loud


def drop(pitch):
    """A bubble that comes up and pops: a short tone that gets higher."""
    s = t(rng.uniform(.03, .09))
    return np.sin(2 * np.pi * np.cumsum(pitch * (1 + 9 * s)) / RATE) * np.exp(-s * 60) * np.minimum(1, s * 900)


def save(name, x, loud=.8):
    x = x / np.abs(x).max() * loud
    with wave.open(f"{OUT}/{name}.wav", "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((x * 32767).astype("<i2").tobytes())
    print(f"{name}: {len(x) / RATE:.1f} s")


os.makedirs(OUT, exist_ok=True)

s = t(1.3)
save("River_Laser", fade(tone(190, 1.3, 1.5, "saw") * .5 + tone(1240, 1.3, 1.12) * .3 + noise(1.3, 1800, 6000) * .25 * (.6 + .4 * np.sin(s * 170)), .02, .12), .5)
s = t(1.1)
save("River_Puff", noise(1.1, 160, 1500) * np.minimum(1, s * 60) * np.exp(-s * 4.5) + noise(1.1, 2500, 7000) * .25 * np.minimum(1, s * 30) * np.exp(-s * 6), .75)

x = np.zeros(int(2 * RATE))
s = t(2)
x += noise(2, 300, 1500) * (.55 + .45 * np.sign(np.sin(s * 2 * np.pi * 11))) * .6 + sum(np.sin(2 * np.pi * 92 * k * s * (1 + .03 * s)) / k for k in range(1, 7)) * .35
save("River_Drill", fade(x, .05, .35), .6)

# Boiling in a tin mug, a loop
x = noise(6, 2600, 9000) * .10
for _ in range(150):
    put(x, drop(rng.uniform(260, 900)), rng.uniform(0, 6), rng.uniform(.15, .6), True)
save("River_Boil", x, .6)
x = np.zeros(int(1.6 * RATE))
for _ in range(26):
    crack = noise(.05, 2200, 8000) * np.exp(-t(.05) * 90)
    put(x, crack, rng.uniform(0, 1) ** 1.5 * 1.4, rng.uniform(.2, 1))
put(x, tone(2300, .5, .8, "sine", .9), .05, .18)
save("River_Ice", x, .5)

# A small river over stones, a loop
x = noise(9, 220, 1300, True) * .42 + noise(9, 1400, 5200, True) * .16 * (1 + .4 * np.sin(2 * np.pi * t(9) / 3))
for _ in range(330):
    put(x, drop(rng.uniform(300, 1300)), rng.uniform(0, 9), rng.uniform(.05, .32), True)
save("River_Water", x, .6)
s = t(7)
rise = np.interp(s, [0, 2.4, 3.4, 7], [0, .75, 1, 0]) ** 1.6
x = noise(7, 90, 900) * rise + noise(7, 1200, 5000) * .4 * rise ** 1.5
for _ in range(90):
    put(x, drop(rng.uniform(220, 900)), rng.uniform(2, 6), .22)
save("River_Rush", fade(x, .3, 1.2), .8)

x = np.zeros(int(1.6 * RATE))
for i, p in enumerate((523, 659, 784, 1047)):
    put(x, tone(p, .9, 1, "soft", .9), i * .11, .5)
save("River_Right", x, .5)
x = np.zeros(int(.8 * RATE))
put(x, tone(300, .28, .66, "soft"), 0)
put(x, tone(215, .42, .62, "soft"), .2)
save("River_Wrong", x, .42)

# The wheel of the stamp, that rolls over paper
s = t(1.7)
x = noise(1.7, 250, 900) * .5
for i in range(12):
    put(x, noise(.05, 90, 420) * np.exp(-t(.05) * 70), .06 + i * .13, .9)
save("River_Roll", fade(x, .08, .25), .7)

x, at = np.zeros(int(3.6 * RATE)), .05
for sign in ".--- .--. .-..":  # J P L
    if sign == " ":
        at += .18
        continue
    long = .21 if sign == "-" else .075
    put(x, tone(740, long, 1, "soft", .12), at, .6)
    at += long + .07
save("River_Morse", x[:int((at + .1) * RATE)], .42)

# Its own beeps, for what is not recorded
for i, song in enumerate((((520, 1.4), (760, .8), (640, 1.3)), ((610, 1.2), (610, 1.2), (880, .75), (700, 1.2)), ((450, 1.5), (680, 1.25), (900, .7)))):
    x = np.zeros(int(.75 * RATE))
    for k, (p, slide) in enumerate(song):
        put(x, tone(p, .13, slide, "soft"), k * .125, .6)
    save(f"Curiosity_Beep_{i + 1}", x, .4)

for name, start in SAYS.items():
    found = [file for file, (who, text, *_) in all_lines().items() if who == "Curiosity" and text.startswith(start)]
    assert len(found) == 1, (name, found)
    shutil.copy(os.path.join(VOICES, "robot", found[0] + ".wav"), f"{OUT}/Curiosity_{name}.wav")
print(len(SAYS), "recordings")
