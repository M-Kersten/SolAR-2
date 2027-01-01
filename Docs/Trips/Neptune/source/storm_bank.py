# storm_bank.py BANK.jpg COVER.png OUT.jpg   The white clouds behind the deck become a thunderhead: the tops stay in the sunlight, and below them it gets dark
import sys
import numpy as np
from PIL import Image, ImageFilter
bank = np.asarray(Image.open(sys.argv[1]).convert("RGB"), np.float32) / 255; cover = np.asarray(Image.open(sys.argv[2]).convert("L"), np.float32) / 255; H, W = cover.shape
linear = np.where(bank <= .04045, bank / 12.92, ((bank + .055) / 1.055) ** 2.4)
yaw = (np.arange(W) + .5) / W * 360 - 180; pitch = 90 - (np.arange(H) + .5) / H * 180
def soft(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# The highest cloud in every direction, without its small heads
solid = cover > .5; top = np.where(solid.any(0), pitch[np.argmax(solid, 0)], -40); ring = np.concatenate([top] * 3); width = int(W * 7 / 360); kernel = np.hanning(width * 2 + 1); top = np.convolve(ring, kernel / kernel.sum(), "same")[W:2 * W]
# How far below that top. The edge of the dark follows the heads of the clouds a little
light = linear.mean(2); PAD = 128; round_ = np.concatenate([light[:, -PAD:], light, light[:, :PAD]], 1)  # the picture goes all the way around
wide = np.asarray(Image.fromarray((np.clip(round_, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), np.float32)[:, PAD:-PAD] / 255
below = top[None, :] - pitch[:, None] + (wide - wide[solid].mean()) * -26
behind = soft(72, 116, abs(yaw))[None, :]; dark = soft(1, 15, below) * behind * soft(-74, -30, pitch)[:, None]
# In the dark there is more difference between the heads and the folds, and it is blue
shade = np.array([.058, .078, .124], np.float32); folds = np.clip(light / np.maximum(wide, .02), .3, 1.9) ** 1.35
out = linear * (1 - dark[..., None]) + (shade * folds[..., None] * (.55 + .9 * wide[..., None])) * dark[..., None]
# A little sunlight on the very tops
out *= 1 + .12 * (soft(5, -1, below) * behind * cover)[..., None]
out = np.clip(out, 0, 1); srgb = np.where(out <= .0031308, out * 12.92, 1.055 * out ** (1 / 2.4) - .055)
noise = np.random.default_rng(3).uniform(-.5, .5, (H, W, 1)); Image.fromarray(np.clip(srgb * 255 + noise + .5, 0, 255).astype(np.uint8)).save(sys.argv[3], quality=93, subsampling=0); print("tops", top.min().round(1), top.max().round(1), "dark", float(dark.mean().round(3)))
