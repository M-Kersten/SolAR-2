"""Makes the sounds of the props out of noise and tones: wood, paper and an old machine. Run: python3 build_sounds.py (needs numpy)"""
import os
import wave

import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Sounds")
random = np.random.default_rng(11)


def noise(seconds, start, end, volume, grain=0):
    """Noise through a filter that slides from one pitch to another. `grain` breaks it into crackles per second, like paper."""
    n = int(seconds * RATE)
    sound = random.uniform(-1, 1, n)
    if grain:
        steps = int(RATE / grain)
        sound *= np.repeat(random.uniform(0, 1, n // steps + 1) ** 2, steps)[:n]
    pitch = start * (end / start) ** (np.arange(n) / n)
    low = band = 0.0
    result = np.empty(n)
    for i in range(n):
        f = 2 * np.sin(np.pi * min(pitch[i], 7000) / RATE)
        low += f * band
        high = sound[i] - low - 1.25 * band
        band += f * high
        result[i] = band
    return result * np.sin(np.pi * np.arange(n) / n) ** .6 * volume


def knock(pitch, volume, seconds):
    """A dull tap that drops an octave while it dies out."""
    t = np.arange(int(seconds * RATE)) / RATE
    falling = pitch * .5 ** (np.minimum(t / (seconds * .7), 1))
    phase = np.cumsum(falling) / RATE
    body = 2 * np.abs(2 * (phase % 1) - 1) - 1
    click = np.minimum(t / .0008, 1)
    return body * volume * np.exp(-6.2 * t / seconds) * click


def ring(pitch, volume, seconds):
    """A pure tone of metal that dies out slowly."""
    t = np.arange(int(seconds * RATE)) / RATE
    return np.sin(2 * np.pi * pitch * t) * volume * np.exp(-6.4 * t / seconds) * np.minimum(t / .001, 1)


def save(name, *parts):
    """Every part is a sound and the moment that it starts."""
    total = np.zeros(max(int(at * RATE) + len(sound) for sound, at in parts) + 200)
    for sound, at in parts:
        first = int(at * RATE)
        total[first:first + len(sound)] += sound
    total = np.tanh(total)
    total *= .85 / np.abs(total).max()
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((total * 32767).astype("<i2").tobytes())
    print("WROTE", name, round(len(total) / RATE, 2), "s")


save("Lamp", (knock(1900, .5, .03), 0))
save("Key", (knock(210, .9, .09), 0), (noise(.03, 2600, 1200, .7), 0), (knock(330, .35, .07), .13))
save("Ticket", *[(noise(.05, 1500, 2600, .8, 300), i * .105) for i in range(4)], *[(knock(420, .3, .03), i * .105) for i in range(4)])
save("Unroll", (noise(.42, 900, 2600, .7, 90), 0), (knock(240, .5, .12), .40))
save("Roll_Up", (noise(.30, 2400, 900, .7, 90), 0))
save("Wood", (knock(310, .9, .14), 0), (knock(250, .4, .12), .07))
save("Tag", (noise(.10, 1800, 3000, .7, 120), 0))

# The travel kiosk
save("Bell", (ring(2093, .5, 1.5), 0), (ring(2101, .2, 1.3), 0), (ring(4210, .22, .9), 0), (ring(6320, .1, .5), 0), (noise(.02, 5000, 3000, .4), 0))
save("Jump", (noise(.30, 500, 1700, .5), 0), (knock(300, .3, .10), .02))
save("Land", (knock(190, .8, .09), 0), (knock(260, .3, .06), .015))
save("Card", (noise(.24, 1500, 3000, .7, 140), 0), (noise(.10, 2600, 1300, .4, 200), .34))
save("Sound_Key", (knock(260, .8, .07), 0), (noise(.03, 3000, 1500, .7), 0), (knock(420, .4, .05), .06), (noise(.02, 3600, 2000, .35), .06))
save("Rocker", (knock(180, .9, .09), 0), (noise(.025, 2200, 1000, .8), 0))
save("Box_Down", (noise(.40, 500, 900, .55, 60), 0), (knock(170, .9, .15), .45), (knock(120, .6, .18), .50))
save("Box_Up", (noise(.34, 900, 500, .35, 60), 0), (knock(200, .5, .11), .40))

# The passport
save("Passport_Open", (noise(.26, 420, 900, .5, 90), 0), (knock(520, .5, .05), 0), (noise(.02, 4200, 2600, .6), 0), (knock(150, .7, .12), .24))
save("Passport_Close", (noise(.20, 800, 420, .45, 90), 0), (knock(170, .8, .11), .20), (knock(560, .5, .04), .23), (noise(.02, 4200, 2600, .6), .23))
save("Page_Corner", (noise(.07, 2600, 3600, .5, 200), 0))
save("Page", (noise(.30, 1700, 3800, .7, 210), 0), (noise(.12, 900, 1500, .4, 90), .30))
save("Stamp", (knock(120, .9, .14), 0), (noise(.05, 900, 400, .8), 0), (knock(74, .7, .22), 0), (noise(.16, 1800, 900, .15, 160), .16))
