"""Repairs in the pictures of the meadow, after meadow_pictures.py:

   python3 dull_cans.py Earth_Meadow_Near.jpg OUT.jpg cans bench trees
   python3 dull_cans.py Earth_Meadow_Far.jpg OUT.jpg trees
Run each of them once on a new picture, never twice on the same one. The places are pixels of a picture of 8192 x 4096.
cans: the two milk cans beside the deck become old grey metal with a dark side, instead of the brightest thing on the left. In the painting
they caught the light of the evening from all sides, so they had no shaded side, and the light of the lanterns that the game adds made them
glow. The closest lantern stands to the right of the cans.
bench: the wood under them had pink and green smudges, as if the grass was printed on it. It gets one colour, and keeps its grain and its shade.
trees: a few orange trees in the dark row of spruces showed every triangle that they are made of. They become nearly as dark and calm as their
neighbours. The night at the end of the game uses the same picture."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
LEFT, TOP, WIDE, HIGH = 2023, 1966, 983, 901
# The outline: how high, and half of how wide it is there
OUTLINE = ((240, 24), (246, 30), (256, 54), (286, 56), (292, 47), (312, 48), (330, 62), (348, 71), (378, 78), (394, 78), (545, 81), (560, 76), (574, 52), (581, 0))
CANS = ((333, 0), (543, 3))
METAL = np.array([.92, 1.0, 1.07])
# The bench: its top, the board below, and its four legs
BENCH_LEFT, BENCH_TOP, BENCH_WIDE, BENCH_HIGH = 2040, 2430, 940, 430
BENCH = (((13, 152), (13, 132), (33, 103), (52, 75), (58, 54), (72, 30), (238, 36), (393, 36), (602, 28), (720, 18), (830, 8), (854, 24), (852, 48),
          (877, 48), (906, 66), (928, 98), (927, 114), (800, 132), (600, 154), (400, 164), (250, 165), (113, 160)),
         ((75, 283), (200, 291), (353, 292), (500, 287), (650, 273), (800, 253), (875, 241), (882, 252), (880, 284), (843, 292), (650, 321),
          (450, 337), (300, 340), (180, 337), (75, 329)),
         ((115, 158), (170, 158), (172, 402), (115, 402)), ((155, 158), (193, 162), (192, 291), (167, 290)),
         ((730, 140), (774, 134), (770, 260), (725, 262)), ((800, 130), (850, 126), (848, 162), (843, 164), (843, 376), (798, 378), (794, 300), (795, 250)))
WOOD = np.array([1.13, .99, .80])
# The rows with the forest, and the columns to the left and to the right of the open side of the valley
FOREST, OPEN = (900, 2140), (2150, 6450)


def cans(picture):
    piece = picture.crop((LEFT, TOP, LEFT + WIDE, TOP + HIGH))
    old = np.asarray(piece, np.float32) / 255
    light = old @ [.2126, .7152, .0722]
    x, y = np.meshgrid(np.arange(WIDE), np.arange(HIGH))
    new = old.copy()
    soft = np.asarray(piece.filter(ImageFilter.GaussianBlur(9)), np.float32) @ np.array([.2126, .7152, .0722]) / 255
    for middle, lower in CANS:
        half = np.interp(y, [h + lower for h, _ in OUTLINE], [w for _, w in OUTLINE])
        body = Image.new("L", (WIDE, HIGH))
        pen = ImageDraw.Draw(body)
        pen.polygon([(middle - w - 2, h + lower) for h, w in OUTLINE] + [(middle + w + 2, h + lower) for h, w in OUTLINE[::-1]], fill=255)
        for side in (-1, 1):  # The handles
            pen.line([(middle + side * a, b + lower) for a, b in ((60, 326), (96, 322), (110, 334), (108, 344), (78, 380))], fill=255, width=15)
        # What is dark in there is the grass behind the can, not metal
        mask = np.asarray(body.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 * np.clip((light - .19) / .10, 0, 1)
        across = np.clip((x - middle) / np.maximum(half, 1), -1, 1)
        # A round thing: bright where it looks at the lantern, dark on the left, and a thin light edge there from the sky
        turned = np.clip(across * .80 + np.sqrt(1 - across ** 2) * .60, 0, 1)
        shade = .30 + .62 * turned ** 1.4 + .13 * np.clip(-across - .8, 0, 1) * 5 * .5
        shade = shade * (1 - .30 * np.clip((y - lower - 470) / 100, 0, 1))
        glint = .13 * np.exp(-((across - .62) / .085) ** 2) * np.clip((y - lower - 398) / 25, 0, 1) * np.clip((560 - y + lower) / 25, 0, 1)
        # Its relief stays, its blotches go
        tone = (.40 + .9 * (light - soft) + .22 * (soft - .55)) * shade * 1.35 + glint
        dirt = .10 * np.sin(x * .11 + 3 * np.sin(y * .017)) * np.clip((y - lower - 420) / 130, 0, 1) * shade
        metal = np.clip(tone - dirt * .35, .02, 1)[..., None] * METAL
        new = new * (1 - mask[..., None]) + metal * mask[..., None]
    done = Image.fromarray((np.clip(new, 0, 1) * 255 + .5).astype(np.uint8))
    picture.paste(done, (LEFT, TOP))


def smooth(low, high, value):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def blurred(values, reach):
    """PIL does not blur numbers behind the comma"""
    steps = np.arange(-int(reach * 3), int(reach * 3) + 1)
    weights = np.exp(-.5 * (steps / reach) ** 2)
    weights /= weights.sum()
    edge = len(steps) // 2
    for axis in (0, 1):
        wide = np.pad(values, [(edge, edge) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        values = np.apply_along_axis(np.convolve, axis, wide, weights, "valid")
    return values


def bench(picture):
    """One colour for all the wood. The light and dark of its grain stay, large blotches in it get weaker."""
    piece = picture.crop((BENCH_LEFT, BENCH_TOP, BENCH_LEFT + BENCH_WIDE, BENCH_TOP + BENCH_HIGH))
    old = np.asarray(piece, np.float32) / 255
    light = old @ [.2126, .7152, .0722]
    body = Image.new("L", piece.size)
    pen = ImageDraw.Draw(body)
    for part in BENCH:
        pen.polygon(part, fill=255)
    for middle, lower in CANS:  # The cans stand in front of it
        x, y = middle + LEFT - BENCH_LEFT, lower + TOP - BENCH_TOP
        pen.polygon([(x - w - 1, h + y) for h, w in OUTLINE] + [(x + w + 1, h + y) for h, w in OUTLINE[::-1]], fill=0)
    inside = np.asarray(body.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    # Dark and green inside the outline is grass in front of the wood
    mask = inside * np.maximum(smooth(.17, .26, light), smooth(.98, 1.08, old[..., 0] / np.maximum(old[..., 1], 1e-3)))
    around = blurred(light * mask, 22) / np.maximum(blurred(mask, 22), 1e-3)
    wide = blurred(light * mask, 90) / np.maximum(blurred(mask, 90), 1e-3)
    tone = light * np.clip(wide / np.maximum(around, 1e-3), .8, 1.25) ** .6
    new = old * (1 - mask[..., None]) + tone[..., None] * WOOD * mask[..., None]
    picture.paste(Image.fromarray((np.clip(new, 0, 1) * 255 + .5).astype(np.uint8)), (BENCH_LEFT, BENCH_TOP))


def trees(picture):
    """The orange trees get the green and the darkness of the ones around them, with a last bit of autumn."""
    top, bottom = FOREST
    for left, right in ((0, OPEN[0]), (OPEN[1], picture.width)):
        old = np.asarray(picture.crop((left, top, right, bottom)), np.float32) / 255
        light = old @ [.2126, .7152, .0722]
        red, green, blue = np.moveaxis(old, -1, 0)
        # Orange has little blue in it. The sky in the evening is pink, with a lot of blue
        orange = smooth(.94, 1.10, red / np.maximum(green, 1e-3)) * smooth(1.02, .90, blue / np.maximum(green, 1e-3))
        spruce = (green > red * 1.12) & (green > blue * 1.0) & (light < .30)
        tint = np.median(old[spruce], 0)
        tint = tint / (tint @ [.2126, .7152, .0722])
        goal, spread = light[spruce].mean(), light[spruce].std()
        ours = orange > .7
        middle, wide = light[ours].mean(), light[ours].std()
        tone = np.clip(goal * 1.08 + (light - middle) * min(1, .9 * spread / wide), .02, 1)
        autumn = np.array([1.12, .98, .78])
        new = tone[..., None] * (tint * .82 + autumn * .18)
        mask = orange[..., None]
        done = old * (1 - mask) + new * mask
        print(f"trees: spruces {goal:.3f} +- {spread:.3f}, orange {middle:.3f} +- {wide:.3f}, {ours.mean():.1%} of the piece")
        picture.paste(Image.fromarray((np.clip(done, 0, 1) * 255 + .5).astype(np.uint8)), (left, top))


def main(source, target, *parts):
    picture = Image.open(source).convert("RGB")
    for part in parts:
        {"cans": cans, "bench": bench, "trees": trees}[part](picture)
    picture.save(target, quality=93, subsampling=0)


if __name__ == "__main__":
    main(*sys.argv[1:])
