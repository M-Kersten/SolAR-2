"""The sounds of the meadow on Earth and of the game "Listen".   python3 listen_sounds.py OUT/
All loops fit onto themselves: the noise repeats, and what still sounds at the end goes on at the start.
The game has other sounds now, from ElevenLabs: see Docs/Sound. Don't copy these over them."""
import sys
import wave

import numpy as np

RATE = 44100
random = np.random.default_rng(1957)


def noise(seconds, low, high, slope=.5):
    """Noise between two pitches. It repeats after this many seconds."""
    n = int(seconds * RATE)
    f = np.fft.rfftfreq(n, 1 / RATE)
    tone = np.fft.rfft(random.standard_normal(n))
    out = np.fft.irfft(tone / (1 + (f / high) ** 4) * (1 - 1 / (1 + (f / low) ** 4)) / np.maximum(f, 20) ** slope, n)
    return out / np.abs(out).max()


def clock(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def add(out, start, sound):
    """Goes on at the start of the loop when it reaches the end."""
    places = (int(start * RATE) + np.arange(len(sound))) % len(out)
    np.add.at(out, places, sound)


def save(name, sound, loudest=.8):
    sound = sound / np.abs(sound).max() * loudest
    with wave.open(sys.argv[1] + name, "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((sound * 32767).astype("<i2").tobytes())
    print(name, round(len(sound) / RATE, 2), "s")


def tick(pitch, fall, strength=1.):
    t = clock(fall * 6)
    return strength * (np.sin(2 * np.pi * pitch * t) + .6 * random.standard_normal(len(t)) * np.exp(-t / (fall * .25))) * np.exp(-t / fall)


def beep():
    """Sputnik: .3 seconds on, .3 seconds off. The pitch came from the radio, not from Sputnik, so every recording has another one."""
    t = clock(2.4)
    age = t % .6
    gate = np.clip(age / .008, 0, 1) * np.clip((.3 - age) / .012, 0, 1)
    wobble = 2 * np.pi * 905 * t + 1.1 * np.sin(2 * np.pi * t * 5 / 2.4)
    tone = np.sin(wobble) + .22 * np.sin(2 * wobble) + .10 * np.sin(3 * wobble)
    save("Listen_Beep.wav", gate * (tone + .10 * noise(2.4, 500, 2500)), .75)


def static():
    out = noise(5, 250, 4200, .35) * (1 + .25 * noise(5, .4, 2, 0))
    for start in random.uniform(0, 5, 26):  # Crackles
        add(out, start, tick(random.uniform(900, 2600), .004, random.uniform(.2, .8)))
    save("Listen_Noise.wav", np.tanh(out * 1.4), .7)


def switch():
    out = np.zeros(int(.35 * RATE))
    add(out, .005, tick(1900, .006, .8))
    add(out, .040, tick(760, .012))
    save("Listen_Switch.wav", out, .7)


def whirl():
    """The hands of the clock race around."""
    out = .10 * noise(1.2, 300, 1500)
    for i in range(18):
        add(out, i * 1.2 / 18, tick(2300 if i % 2 else 1850, .007, .8 if i % 2 else 1))
    save("Listen_Whirl.wav", out, .6)


def found():
    out = np.zeros(int(1.6 * RATE))
    for start, pitch in ((0, 659.3), (.13, 880), (.26, 1318.5)):
        t = clock(1.2)
        add(out, start, (np.sin(2 * np.pi * pitch * t) + .3 * np.sin(4 * np.pi * pitch * t) * np.exp(-t / .1)) * np.clip(t / .004, 0, 1) * np.exp(-t / .28))
    save("Listen_Found.wav", out, .7)


def visitor():
    """Somebody small flies by."""
    t = clock(3.4)
    rise = np.sin(np.pi * np.clip(t / 3.4, 0, 1)) ** 1.5
    hum = np.sin(2 * np.pi * np.cumsum(420 + 160 * np.sin(np.pi * t / 3.4)) / RATE)
    save("Visitor.wav", rise * (noise(3.4, 250, 1600) + .12 * hum), .6)


def landing():
    """The deck sinks into the grass: a soft thud, and the boards creak."""
    out = np.zeros(int(2 * RATE))
    t = clock(.7)
    add(out, .02, np.sin(2 * np.pi * (62 * t - 14 * t * t)) * np.exp(-t / .13) + .5 * noise(.7, 60, 420) * np.exp(-t / .10))
    grass = clock(.9)
    add(out, .06, .20 * noise(.9, 1500, 5200, .2) * np.clip(grass / .05, 0, 1) * np.exp(-grass / .22))
    for start, pitch in ((.42, 210), (.78, 176)):
        c = clock(.34)
        pulses = np.sin(2 * np.pi * np.cumsum(pitch * (1 + .25 * c / .34)) / RATE) ** 9
        add(out, start, .13 * pulses * np.sin(np.pi * c / .34))
    save("Deck_Down.wav", out, .8)


def night():
    """Wind over the grass, and cows that are far away and go to sleep."""
    long = 20
    t = clock(long)
    gusts = 1 + .35 * np.sin(2 * np.pi * t / long) + .25 * np.sin(2 * np.pi * 3 * t / long + 1)
    out = .55 * noise(long, 70, 480, .8) * gusts + .10 * noise(long, 1800, 5000, .3) * gusts ** 2
    for start, pitch, strength in ((1.2, 612, .10), (1.75, 612, .07), (5.9, 497, .08), (8.3, 612, .06), (8.75, 612, .09), (12.6, 731, .05), (13.1, 731, .04), (16.4, 497, .08), (17.0, 497, .05)):
        b = clock(1.6)
        bell = sum(part * np.sin(2 * np.pi * pitch * ratio * b) * np.exp(-b / fall) for ratio, part, fall in ((1, 1, .34), (1.47, .6, .22), (2.09, .5, .16), (2.83, .25, .09)))
        add(out, start, strength * bell * np.clip(b / .003, 0, 1))
        add(out, start + .37, strength * .3 * bell * np.clip(b / .02, 0, 1))  # Back from the mountain
    save("Meadow_Night.wav", out, .55)


for make in (beep, static, switch, whirl, found, visitor, landing, night):
    make()
