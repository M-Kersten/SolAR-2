"""Sputnik, the beep of its game and the Morse code of Curiosity are cut from one long tone of ElevenLabs, raw/Tone.mp3.
Asked for beeps it can't keep a rhythm, and the game needs these to the tenth of a second. Needs numpy and ffmpeg."""
import os
import subprocess

import numpy as np

TONE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "Tone.mp3")
PITCH = 447.8  # Measured, in Hz
FROM, TO = .3, 3.7  # The part that is even
EDGE = .008


def long_tone(rate):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", TONE, "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True, check=True)
    sound = np.frombuffer(raw.stdout, "<f4").astype(float)[int(FROM * rate):int(TO * rate)]
    # The radio around the tone goes softer, or every beep is a puff of noise. And nothing above what stays when it goes higher
    f = np.fft.rfftfreq(len(sound), 1 / rate)
    beside = np.abs(f - np.round(f / PITCH) * PITCH)
    gain = np.where(f < PITCH / 2, 0, .22 + .78 * np.exp(-(beside / 30) ** 2)) / (1 + (f / 5500) ** 8)
    sound = np.fft.irfft(np.fft.rfft(sound) * gain, len(sound))
    return sound / np.sqrt(2 * np.mean(sound ** 2))


def notes(seconds, played, rate):
    """Every note is (start, seconds, pitch at the start, pitch at the end, volume)."""
    source, out = long_tone(rate), np.zeros(int(seconds * rate))
    for start, length, low, high, volume in played:
        n = int(length * rate)
        at = np.cumsum(low + (high - low) * np.linspace(0, 1, n) ** 2) / PITCH
        edge = np.minimum(np.minimum(np.arange(n), np.arange(n)[::-1]) / (EDGE * rate), 1)
        first = int(start * rate)
        out[first:first + n] += np.interp(at % (len(source) - 1), np.arange(len(source)), source) * np.sin(edge * np.pi / 2) ** 2 * volume
    return out
