"""Draws the ink of Curiosity's wheel: ../images/stamp-curiosity.png, white on transparent, for 260 x 58 mm of the passport page.
Run it with: python3 build_stamp.py. The ribs and the Morse code are those of the wheel in build_things.py, rolled out."""
import math
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
LONG, WIDE, DOTS = 260, 58, 6       # mm, mm, pixels for a mm
AROUND = 2 * math.pi * 36           # One turn of the wheel, as large as the page shows it
MORSE = ".--- .--. .-.."            # J P L

x, y = np.meshgrid((np.arange(LONG * DOTS * 2) + .5) / DOTS / 2, (np.arange(WIDE * DOTS * 2) + .5) / DOTS / 2 - WIDE / 2)
zig = np.abs(((y / (WIDE / 2) * 1.5 + .5) % 1) - .5) * 2 - .5
t = (x * 24 / AROUND + zig * .42) % 1
ink = np.abs(t - .5) < .115
marks, place = [], 0.
for sign in MORSE:
    if sign == " ":
        place += 1.4
        continue
    marks.append((place, place + (2.3 if sign == "-" else .8)))
    place = marks[-1][1] + .95
unit = AROUND * .60 / place
for turn in (0, 1):
    first = 16 + turn * AROUND
    ink &= ~((np.abs(y) < 7.4) & (x > first - 5) & (x < first + place * unit + 2))
    for a, b in marks:
        ink |= (np.abs(y) < 4.2) & (x > first + a * unit) & (x < first + b * unit)
rng = np.random.default_rng(4)
worn = Image.fromarray((rng.random((WIDE * 2, LONG * 2)) * 255).astype(np.uint8)).resize((x.shape[1], x.shape[0]), Image.BICUBIC)
blot = Image.fromarray((rng.random((WIDE // 6, LONG // 6)) * 255).astype(np.uint8)).resize((x.shape[1], x.shape[0]), Image.BICUBIC)
alpha = ink * np.clip((np.asarray(worn) / 255. * .55 + np.asarray(blot) / 255. * .6 - .22) * 7, 0, 1)
alpha *= np.clip(np.minimum(x, LONG - x) / 6, 0, 1)
out = Image.fromarray((alpha * 255).astype(np.uint8)).resize((LONG * DOTS, WIDE * DOTS), Image.LANCZOS)
Image.merge("RGBA", [Image.new("L", out.size, 255)] * 3 + [out]).save(os.path.join(HERE, "..", "images", "stamp-curiosity.png"))
