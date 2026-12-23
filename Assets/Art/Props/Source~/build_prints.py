"""Prints the ticket and the poster that all planets without their own picture share. Run: python3 build_prints.py (needs numpy, Pillow)

Textures/Poster_Planet.png  how dark the ink is: red = a planet of rock, green = one of gas, blue = one with a ring.
                            Alpha = where there is ink. The shader mixes the two colours of the planet with it.
Textures/Ticket.png         the ticket, without the name of the planet"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Textures")
FONTS = os.path.join(HERE, "..", "..", "Fonts")


def cloud(h, w, size, seed):
    """Soft random spots of about `size` pixels that repeat at the edges, from 0 to 1."""
    noise = np.random.default_rng(seed).standard_normal((h, w))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    field = np.fft.ifft2(np.fft.fft2(noise) * np.exp(-2 * (np.pi * size) ** 2 * (fx ** 2 + fy ** 2) / 4)).real
    return np.clip((field - field.mean()) / field.std() * .22 + .5, 0, 1)


def smooth(x, low, high):
    t = np.clip((x - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


# --- The poster, 480 x 520 mm at 2 pixels per mm ---
W, H = 960, 1040
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
u, v = x / 2, y / 2
grain = .62 * cloud(H, W, 1.2, 1) + .38 * cloud(H, W, 3, 2)
grain = (grain - grain.mean()) / grain.std() * .5
CX, CY, R = 240, 186, 104


def ink(art, mask, amount, hard=.18):
    """One shape. `amount` says how dark it is; the grain turns that into dots, like a litho stone."""
    return art * (1 - mask) + smooth(amount + grain * .42, .5 - hard, .5 + hard) * mask


def poster(kind):
    du, dv = u - CX, v - CY
    far = np.hypot(du, dv)
    art = ink(np.zeros((H, W)), np.ones((H, W)), np.clip(.62 - v / 560, 0, 1))
    rays = smooth(np.sin(np.arctan2(dv, du) * 20), -.05, .05)
    art = ink(art, rays * .55, np.clip(.05 + far / 420, 0, 1))
    art = ink(art, 1 - smooth(far, R + 15, R + 16), np.full((H, W), .06))
    disc = 1 - smooth(far, R - .8, R)
    if kind == "rock":
        land = .5 * cloud(H, W, 34, 41) + .5 * cloud(H, W, 11, 42)
        ball = .22 + .42 * smooth(land, .49, .53)
    else:
        ball = .40 + .20 * np.sin((dv + du * .22) / 9.5 + 1.2 * np.sin(du / 46)) + .10 * np.sin((dv + du * .22) / 4.1)
    art = ink(art, disc, np.clip(ball + .62 * smooth(du * .8 + dv * .6, -20, R * 1.05), 0, 1))
    if kind == "ring":
        across, up = du * .94 + dv * .34, dv * .94 - du * .34
        tilt = np.hypot(across, up * 4.2)
        ring = smooth(tilt, 136, 137.5) * (1 - smooth(tilt, 196, 197.5)) * (1 - .9 * (np.abs(tilt - 172) < 2.4))
        art = ink(art, ring * np.maximum(1 - disc, up > 0), np.clip(.10 + .32 * np.sin(tilt / 4.5) + (du > 60) * .2, 0, 1))
    hill = v - 372 - 11 * np.sin(u / 70 + .6) - 4 * np.sin(u / 23)
    art = ink(art, smooth(hill, -34, -33.2), np.clip(.55 + (v - 340) / 120, 0, 1))
    return np.where(hill > 0, 1, art)


rim = np.minimum(np.minimum(u, 480 - u), np.minimum(v, 520 - v))
frame = smooth(rim + (cloud(H, W, 4, 21) - .5) * 1.4, 11.5, 12.3)
covered = frame * (1 - .35 * smooth(cloud(H, W, 1.1, 31), .82, .95))
printed = np.dstack([poster("rock"), poster("gas"), poster("ring"), covered])
Image.fromarray((np.clip(printed, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Poster_Planet.png"))

# --- The ticket, 96 x 118 mm at 8 pixels per mm, drawn larger and made smaller for smooth lines ---
S = 16
w, h = 96 * S, 118 * S
ticket = Image.new("RGB", (w, h), "#efd7a6")
lines = Image.new("L", (w, h), 0)
pen = ImageDraw.Draw(lines)
for k in range(9):  # The thin wavy lines of a real ticket
    pen.line([(px * S, (59 + np.sin(px / 13 + k * .7) * 34 * np.cos(k / 9 * np.pi)) * S) for px in np.arange(8, 88.1, .5)], fill=105, width=int(.45 * S))
for inset, thick in ((0, 1.6), (3, .6)):
    pen.rectangle([(11 + inset) * S, (6 + inset) * S, (85 - inset) * S, (112 - inset) * S], outline=215, width=int(thick * S))
ticket.paste("#a2472b", mask=lines)
bold = ImageFont.truetype(os.path.join(FONTS, "Poppins", "Poppins-Bold.ttf"), 12 * S)
ImageDraw.Draw(ticket).text((48 * S, 40 * S), "ONE WAY", font=bold, fill="#1d2a29", anchor="mm")
ticket = ticket.resize((768, 944), Image.LANCZOS)
art = np.asarray(ticket).astype(np.float32) / 255
y, x = np.mgrid[0:944, 0:768].astype(np.float32)
edge = np.minimum(np.minimum(x, 767 - x), np.minimum(y, 943 - y))
old = np.exp(-edge / 34) * .5 + .22 * smooth(cloud(944, 768, 60, 5), .5, .8) + .10 * cloud(944, 768, 2, 6)
art *= 1 - old[..., None] * np.array([.42, .60, .76])
Image.fromarray((np.clip(art, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Ticket.png"))
print("WROTE Poster_Planet, Ticket")
