"""Neptune as it is seen from Triton: the same clouds as the small map of the solar system, four times as sharp.

    python3 neptune_map.py OUT.jpg

It borrows the noise and the colors of Docs/Planets/source/solar_system_maps.py."""
import importlib.util, os, sys
import numpy as np
from PIL import Image

MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Planets", "source", "solar_system_maps.py")
spec = importlib.util.spec_from_file_location("maps", MAPS); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
step, sat, lumps, smear, even, curve, mix, color, srgb = m.step, m.sat, m.lumps, m.smear, m.even, m.curve, m.mix, m.color, m.srgb

def spot_and_wind(la, lo, warp):
    aside = lambda o: (lo - o + 180) % 360 - 180
    d = m.spot(la, lo, -21, -30, 15, 7.5); swirl = np.exp(-(d / 1.5) ** 2); dx = aside(-30) * np.cos(np.radians(la)) / 15; dy = (la + 21) / 7.5
    east = (1 - swirl) + swirl * dy * 1.6; north = .10 * np.sin(np.radians(lo * 3 + la * 4)) * (1 - swirl) - swirl * dx * .8 + .16 * warp
    return d, swirl, aside(-30), east, north

def larger(a, W, H):
    """Smooth, and the left side goes on at the right side"""
    pad = 8; b = np.concatenate([a[:, -pad:], a, a[:, :pad]], 1); k = W // a.shape[1]
    return np.asarray(Image.fromarray(b.astype(np.float32)).resize((b.shape[1] * k, H), Image.BICUBIC))[:, pad * k:-pad * k]

W, H = 1536, 768; la, lo, p = m.grid(W, H); warp = lumps(p, 2.2, 3, 4) - .5; d, swirl, aside, east, north = spot_and_wind(la, lo, warp)
streaks = even(smear(lumps(p * [1, 2.4, 1], 8, 24, 5, .6), east, north, 30, 40)); fine = even(smear(lumps(p * [1, 3, 1], 34, 25, 4, .62), east, north, 11, 30))
where = np.exp(-((np.abs(la + 4 * warp) - 33) / 11) ** 2) * step(.40, .62, lumps(p, 2.1, 29, 3)); below = np.exp(-((la + 30.5) / 2.6) ** 2) * np.exp(-(aside / 13) ** 2)
small = step(.55, .74, lumps(p * [1, 3.4, 1], 13, 27, 5, .6)) * where + below * step(.34, .6, lumps(p * [1, 3, 1], 16, 28, 4, .6)) * 1.3
ribbons = smear(small, np.where(la < -26, np.maximum(east, .6), east), north * .55, 15, 90) * 2.6 + .26 * small

W, H = 6144, 3072; big = lambda a: larger(a, W, H); streaks, fine, ribbons, warp, d = big(streaks), big(fine), big(ribbons), big(warp), big(d)
out = np.zeros((H, W, 3), np.uint8); rng = np.random.default_rng(1); rows = 384
for y in range(0, H, rows):
    s = slice(y, y + rows); la = ((.5 - (np.arange(H)[s] + .5) / H) * 180)[:, None] * np.ones((1, W)); lo = ((np.arange(W) + .5) / W * 360 - 180)[None] * np.ones((rows, 1)); c_ = np.cos(np.radians(la))
    calm = 1 - np.exp(-(d[s] / 1.9) ** 2)
    # Threads that are too thin for the small map. They go around the planet, so they are stretched along it
    q = np.stack([np.cos(np.radians(lo)) * 9, la * 1.25 + 9 * warp[s] + 2.2 * streaks[s], np.sin(np.radians(lo)) * 9], -1); thin = lumps(q, 1, 51, 3, .6)
    q = np.stack([c_ * np.cos(np.radians(lo)), np.sin(np.radians(la)) * 3.2, c_ * np.sin(np.radians(lo))], -1); crumbs = lumps(q, 62, 71, 3, .62)
    c = curve([(-90, '3f7fae'), (-68, '1f5c99'), (-50, '3a86bd'), (-30, '1d5a9c'), (-8, '3c8ec6'), (12, '2a72b2'), (32, '3f90c4'), (55, '205f9f'), (75, '3a7fb4'), (90, '5a9cc4')], la + 7 * warp[s])
    c = c * (.70 + .42 * streaks[s] + .20 * fine[s] + .34 * (thin - .5) * calm)[..., None]
    c = mix(c, color('0f3468'), .80 * step(1.12, .5, d[s] + .2 * (fine[s] - .5)))
    white = sat(ribbons[s] * (.62 + .76 * crumbs) + (thin - .5) * .30 * step(.06, .4, ribbons[s])); c = mix(c, np.array([.88, .95, 1.0]), sat(white) ** 1.15 * .94)
    out[s] = (sat(srgb(c)) * 255 + rng.random((rows, W, 1))).clip(0, 255)
Image.fromarray(out).resize((4096, 2048), Image.LANCZOS).save(sys.argv[1], quality=95, subsampling=0); print("done")
