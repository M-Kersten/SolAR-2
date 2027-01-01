"""Paints the surfboard for the rings of Saturn: the top half of the picture is the top of the board, with its nose to the right, and the bottom half is what is
under it.   python3 surfboard.py READY"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1]
W, H = 2048, 512                      # Of one side: 2.2 by .56 metres
rng = np.random.default_rng(4)


def noise(wide, high, seed=0):
    """Soft spots, so many next to each other"""
    small = np.random.default_rng(seed).random((max(2, int(high)), max(2, int(wide))))
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255


def rgb(hex_):
    return np.array([int(hex_[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


x = (np.arange(W) + .5) / W * 2 - 1    # -1 is the tail and 1 the nose
y = (np.arange(H) + .5) / H * 2 - 1    # Across
X, Y = np.meshgrid(x, y)


def outline(t):
    """Half as wide as the board there, from 0 to 1. The same as in BuildSaturnWaves.cs"""
    a = np.abs(t)
    return np.where(t < 0, (1 - a ** 4.5) ** .55, (1 - a ** 2.5) ** .60)


def wood():
    planks = 9
    which = np.floor((Y + 1) / 2 * planks).astype(int).clip(0, planks - 1)
    tones = np.array([rgb(c) for c in ("c98d52", "b87a41", "d39a5e", "bd8147", "a96b37", "c48a4f", "d09659", "b57a43", "c88f55")])
    colour = tones[which]
    lines = noise(9, 170, 1) * .6 + noise(22, 330, 2) * .4
    colour = colour * (.80 + .36 * lines)[..., None]
    knots = noise(14, 6, 3)
    colour *= (1 - .22 * np.clip((knots - .72) / .2, 0, 1))[..., None]
    # Between two planks is a thin dark line of glue
    gap = np.abs((Y + 1) / 2 * planks - np.round((Y + 1) / 2 * planks)) * H / planks
    return colour * (1 - .55 * np.exp(-(gap / 1.6) ** 2))[..., None]


def paint(colour, shape, tone, wear=.5):
    """Old paint: here and there the wood comes through."""
    grain = noise(60, 150, 5) * .6 + noise(260, 300, 6) * .4
    there = np.clip((grain - .30 * wear) / .10, 0, 1) * shape
    return colour * (1 - there[..., None]) + rgb(tone) * (.90 + .16 * noise(40, 20, 7))[..., None] * there[..., None]


def mask(draw_it, soft=1.2):
    picture = Image.new("L", (W, H), 0)
    draw_it(ImageDraw.Draw(picture))
    return np.asarray(picture.filter(ImageFilter.GaussianBlur(soft))).astype(float) / 255


edge = outline(X)
inside = np.abs(Y) / np.maximum(edge, 1e-3)
top = wood()
# Three stripes that run around the nose, and one across the tail
for a, b, tone in ((.80, .90, "f3e6c6"), (.90, 1.2, "1f5f63")):
    top = paint(top, np.clip((inside - a) / .012, 0, 1) * np.clip((b - inside) / .012, 0, 1), tone, .45)
for a, tone in ((-.70, "e0663a"), (-.62, "f3e6c6"), (-.54, "1f5f63")):
    top = paint(top, np.clip((X - a) / .004, 0, 1) * np.clip((a + .055 - X) / .004, 0, 1) * (inside < .80), tone, .5)
# Saturn, near the nose. The rings go behind it on one side
cx, cy, r = W * .725, H * .5, 74
aspect = (W / 2.2) / (H / .56)


def ring(d, part):
    for a, w in ((2.12, 17), (1.62, 11)):
        box = [cx - r * a, cy - r * a * .34, cx + r * a, cy + r * a * .34]
        d.arc(box, *(part), fill=255, width=w)


def turned(draw_it, soft=1.1):
    picture = Image.new("L", (W, H), 0)
    draw_it(ImageDraw.Draw(picture))
    # From the deck the player sees it with the nose of the board to the right
    return np.asarray(picture.rotate(20, center=(cx, cy), resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(soft))).astype(float) / 255


top = paint(top, turned(lambda d: ring(d, (180, 360))), "1f5f63", .4)
top = paint(top, turned(lambda d: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)), "f0b24a", .4)
for a, b in ((-.42, -.24), (.08, .22)):
    band = turned(lambda d: d.chord([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=255)) * turned(lambda d: d.rectangle([cx - r, cy + a * r, cx + r, cy + b * r], fill=255))
    top = paint(top, band, "d98a35", .4)
top = paint(top, turned(lambda d: ring(d, (0, 180))), "f3e6c6", .4)
# Wax, where feet stand
top *= (1 + .07 * np.clip(noise(120, 34, 9) - .55, 0, 1) * 4 * np.exp(-(X / .55) ** 4))[..., None]
under = paint(wood() * .82, np.ones_like(X), "f1e4c4", .55)
under = paint(under, (np.abs(Y) < .14).astype(float), "e0663a", .5)
picture = np.concatenate([top, under])
Image.fromarray((picture.clip(0, 1) * 255 + .5).astype(np.uint8)).resize((1024, 512), Image.LANCZOS).save(os.path.join(OUT, "Saturn_Board_Color.png"))
# Occlusion, roughness and metal: old varnish, and duller where the paint is worn
dull = .38 + .22 * noise(70, 60, 11)
surface = np.stack([np.ones((2 * H, W)), np.concatenate([dull, dull]), np.zeros((2 * H, W))], -1)
Image.fromarray((surface * 255).astype(np.uint8)).resize((256, 128), Image.BOX).save(os.path.join(OUT, "Saturn_Board_Surface.png"))
print("board", picture.mean((0, 1)).round(3))
