"""Cuts the sound of the horn for the game "Can you hear me?" out of the recording of one blast of a ship's horn, Ship_Horn.mp3 in
Docs/Sound/source/raw. Nothing in it is calculated.
   python3 cut_horn.py RECORDING.mp3 OUT_FOLDER
It writes Horn_Hum.wav, a soft loop for while the player slides the handle, and Horn_Call.wav, one loud call that starts with
the wind and dies away over the clouds. Both are at the note E4 (329.6 Hz), and the game plays them faster or slower."""
import os
import subprocess
import sys
import wave

import numpy as np

RATE = 48000
NOTE = 329.63
RECORDED = 331.3  # The note of the recording
FROM, TO = .35, 3.45  # Where it blows evenly, in seconds


def read(path):
    found = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(found, np.float32).astype(np.float64)


def write(path, sound):
    with wave.open(path, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((np.clip(sound, -1, 1) * 32767).astype(np.int16).tobytes())


def in_tune(sound):
    """The horn blows a tiny bit too high. A little slower, and it is exactly the note."""
    return np.interp(np.arange(0, len(sound) - 1, NOTE / RECORDED), np.arange(len(sound)), sound)


def without_rumble(sound, note=150.):
    """Below the note there is only the rumble of the harbour."""
    spectrum, notes = np.fft.rfft(sound), np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(spectrum * (1 - 1 / (1 + (notes / note) ** 8)), len(sound))


def even(sound, window=.09):
    """A horn that wind blows doesn't get louder and softer."""
    count = int(window * RATE)
    shape = np.hanning(count * 2)
    loud = np.sqrt(np.convolve(sound ** 2, shape / shape.sum(), "same"))
    return sound / np.maximum(loud, loud.max() * .05) * loud.max()


def loop(sound, long, blend):
    """The end flows over into the start, at a place where the two waves are the most alike."""
    long, blend = int(long * RATE), int(blend * RATE)
    piece = sound[:blend]
    best = max(range(long, min(len(sound) - blend, long + RATE // 2)), key=lambda i: float(np.dot(piece[:4000], sound[i:i + 4000])))
    t = np.linspace(0, np.pi / 2, blend)
    out = sound[:best].copy()
    out[:blend] = piece * np.sin(t) ** 2 + sound[best:best + blend] * np.cos(t) ** 2
    return out


def brighter(sound, amount):
    """A horn that is blown hard sounds sharper. This bends the wave a little, like too much wind does."""
    bent = np.tanh(sound / np.abs(sound).max() * amount + .18)
    spectrum, notes = np.fft.rfft(bent), np.fft.rfftfreq(len(bent), 1 / RATE)
    return np.fft.irfft(spectrum * (1 - 1 / (1 + (notes / 50) ** 4)), len(bent))  # Without the push to one side


def softer(sound, note):
    """Without everything above this note."""
    spectrum, notes = np.fft.rfft(sound), np.fft.rfftfreq(len(sound), 1 / RATE)
    return np.fft.irfft(spectrum / (1 + (notes / note) ** 4), len(sound))


def level(sound, loud):
    """`loud` is for the whole sound, in dB below the loudest possible."""
    sound = sound * 10 ** (loud / 20) / np.sqrt((sound ** 2).mean())
    return sound / max(1, np.abs(sound).max() / .97)


recording, folder = sys.argv[1], sys.argv[2]
os.makedirs(folder, exist_ok=True)
note = even(without_rumble(in_tune(read(recording)))[int(FROM * RATE):int(TO * RATE)])
whole = loop(note, 1.9, .55)
write(os.path.join(folder, "Horn_Hum.wav"), level(softer(brighter(whole, .9), 1500), -20))

# The call: the wind gets in, the note jumps up, stays, and goes on over the clouds
long, tail = int(1.75 * RATE), int(2.9 * RATE)
steady = np.resize(np.concatenate([whole] * 4), long + tail)
low = np.interp(np.arange(0, (long + tail) / 2, .5), np.arange(len(steady)), steady)[:long + tail]  # The same note, one octave lower
t = np.arange(long + tail) / RATE
blown = brighter(steady, 2.6) * .62 + brighter(low, 3.2) * .78
rise = 1 - np.exp(-t / .055)
fall = np.where(t < 1.62, 1, np.exp(-(t - 1.62) / .085))
swell = .82 + .18 * np.clip(t / .8, 0, 1)
dry = blown * rise * fall * swell
echo = np.zeros_like(dry)
for i, (late, much) in enumerate(((.31, .30), (.53, .22), (.79, .17), (1.10, .12), (1.46, .085), (1.88, .055), (2.35, .035))):
    at = int(late * RATE)
    echo[at:] += softer(dry, 1700 / (1 + i * .42))[:len(dry) - at] * much
call = dry + echo
call[-int(.4 * RATE):] *= np.linspace(1, 0, int(.4 * RATE)) ** 2
write(os.path.join(folder, "Horn_Call.wav"), level(call, -16.3))
for name in ("Horn_Hum", "Horn_Call"):
    with wave.open(os.path.join(folder, name + ".wav")) as file:
        print(name, round(file.getnframes() / RATE, 2), "s")
