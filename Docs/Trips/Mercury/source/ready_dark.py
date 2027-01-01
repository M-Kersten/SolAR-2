"""Makes the pictures of build_dark.py ready for the game. Needs ffmpeg.
   python3 ready_dark.py IN OUT
OUT/Mercury_Crater_Dark.png   the crater in the light of the mirror. Alpha is where the ice is
OUT/Mirror_Photos.jpg         the three photos of Mariner 10 next to each other, on paper with a white edge"""
import os
import subprocess
import sys

import numpy as np

IN, OUT = sys.argv[1:3]
rng = np.random.default_rng(1974)
PHOTOS = ("flake", "rock", "ice")
# Of one photo in the picture, with its edge
WIDE, HIGH = 680, 512
EDGE, LOW_EDGE = 26, 48


def read(name):
    raw = open(os.path.join(IN, name + ".ppm"), "rb").read()
    w, h = (int(v) for v in raw.split(b"\n", 3)[1].split())
    return np.frombuffer(raw[-w * h * 3:], np.uint8).reshape(h, w, 3) / 255


def write(name, picture, *how):
    h, w, channels = picture.shape
    kind = "rgba" if channels == 4 else "rgb24"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", kind, "-s", f"{w}x{h}", "-i", "-", *how, os.path.join(OUT, name)],
                   input=(np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8).tobytes(), check=True)
    print(name, w, h)


def smaller(picture, w, h):
    """Every new pixel is the mean of what it covers."""
    def along(p, count):
        total = np.concatenate([np.zeros((1, *p.shape[1:])), np.cumsum(p, 0)])
        ends = np.linspace(0, p.shape[0], count + 1)
        low = np.floor(ends).astype(int)
        part = (ends - low)[:, None]
        at = total[low] + part * (total[np.minimum(low + 1, p.shape[0])] - total[low])
        return np.diff(at, axis=0) / np.diff(ends)[:, None]
    return along(along(picture, h).T, w).T


def printed(name):
    """A television camera of 1974: lines, a bit of snow, and a grid of small crosses to measure with. Then on paper."""
    w, h = WIDE - 2 * EDGE, HIGH - EDGE - LOW_EDGE
    p = smaller(read("photo_" + name)[..., 0], w, h)
    low, high = np.quantile(p, (.01, .995))
    p = np.clip((p - low) / (high - low), 0, 1) ** 1.12
    p = p * (1 - .10 * (np.arange(h) % 4 == 0))[:, None] + rng.normal(0, .022, (h, w)) + rng.normal(0, .010, (h, 1))
    y, x = np.mgrid[0:h, 0:w]
    p *= 1 - .30 * (((x / w - .5) * 2) ** 2 + ((y / h - .5) * 2) ** 2) ** 1.5 / 2
    for i in range(1, 6):
        for j in range(1, 5):
            cx, cy = int(w * i / 6), int(h * j / 5)
            p[cy - 7:cy + 8, cx:cx + 2] = p[cy:cy + 2, cx - 7:cx + 8] = .06
    ink = np.array([.115, .110, .125]) + p[..., None] * (np.array([.930, .915, .870]) - np.array([.115, .110, .125]))
    fibres = 1 + rng.normal(0, .008, (HIGH, WIDE, 1))
    paper = np.array([.965, .945, .890]) * fibres
    edge = np.minimum.reduce([np.arange(WIDE)[None].repeat(HIGH, 0), np.arange(WIDE)[::-1][None].repeat(HIGH, 0),
                              np.arange(HIGH)[:, None].repeat(WIDE, 1), np.arange(HIGH)[::-1][:, None].repeat(WIDE, 1)])
    paper = paper * (1 - .13 * np.exp(-edge / 5.))[..., None]  # Handled by many hands
    paper[EDGE:EDGE + h, EDGE:EDGE + w] = ink
    return paper


light, ice = read("dark_light"), read("dark_ice")[..., :1]
write("Mercury_Crater_Dark.png", np.concatenate([light, ice], -1))
write("Mirror_Photos.jpg", np.concatenate([printed(name) for name in PHOTOS], 1), "-q:v", "2", "-pix_fmt", "yuvj444p")
