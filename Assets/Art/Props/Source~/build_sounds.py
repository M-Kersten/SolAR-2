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
