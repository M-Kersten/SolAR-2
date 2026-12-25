"""Two rolls of thunder and the lumps for the cloud bank.   python3 sounds.py OUT/
The game has other thunder now, from ElevenLabs: see Docs/Sound. Don't copy the sounds of this script over it."""
import sys
import wave

import numpy as np
from PIL import Image

RATE = 44100


def noise(seconds, low, high, seed):
    """Noise between two pitches, softly cut off."""
    n = int(seconds * RATE)
    f = np.fft.rfftfreq(n, 1 / RATE)
    tone = np.fft.rfft(np.random.default_rng(seed).standard_normal(n))
    shape = 1 / (1 + (f / high) ** 4) * (1 - 1 / (1 + (f / low) ** 4)) / np.maximum(f, 20) ** .5
    out = np.fft.irfft(tone * shape, n)
    return out / np.abs(out).max()


def thunder(name, seconds, rolls, high, seed):
    """Each roll is a part of the lightning that is further away, so it comes later, lower and longer."""
    t = np.arange(int(seconds * RATE)) / RATE
    out = np.zeros_like(t)
    for i, (start, rise, fall, strength) in enumerate(rolls):
        age = np.clip(t - start, 0, None)
        out += strength * noise(seconds, 28, high / (1 + .25 * i), seed + i) * (1 - np.exp(-age / rise)) * np.exp(-age / fall)
    out *= np.clip((seconds - t) / 1.2, 0, 1) ** 2
    out = np.tanh(out / np.abs(out).max() * 1.3) * .8
    with wave.open(sys.argv[1] + name, "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", ""))
        f.writeframes((out * 32767).astype("<i2").tobytes())


def lumps(size=64):
    """A block of cloud that fits onto itself on all sides, as 8 x 8 slices in one picture. Unity reads that as a 3D texture."""
    random = np.random.default_rng(9)
    total, strength = np.zeros((size,) * 3), 1
    f = np.fft.fftfreq(size) * size
    far = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
    for middle in (2.2, 4.4, 8.8, 16):
        ring = np.exp(-((far - middle) / (middle * .35)) ** 2)
        layer = np.fft.ifftn(np.fft.fftn(random.standard_normal(total.shape)) * ring).real
        layer /= layer.std()
        total += strength * (layer if middle < 4 else 1.3 * np.abs(layer) - 1)  # Folded at zero: round heads with sharp valleys
        strength *= .5
    order = total.ravel().argsort().argsort().reshape(total.shape) / total.size  # Every grey equally often
    flat = np.clip(.5 + (order - .5) * .96, 0, 1)
    sheet = np.concatenate([np.concatenate([flat[row * 8 + column] for column in range(8)], 1) for row in range(8)], 0)
    Image.fromarray((sheet * 255).astype(np.uint8)).save(sys.argv[1] + "CloudLumps.png")


thunder("Thunder_Near.wav", 6.5, [(0, .02, .5, 1), (.35, .08, .9, .7), (1.1, .2, 1.3, .55), (2.3, .3, 1.4, .3)], 190, 1)
thunder("Thunder_Far.wav", 7.5, [(0, .25, 1.1, .7), (.9, .3, 1.4, .8), (2.2, .4, 1.6, .5), (3.4, .4, 1.5, .25)], 85, 20)
lumps()
