"""Small pictures for the loose ice in the rings of Saturn.   python3 ring_ice.py OUT
Saturn_Lumps.png  4 x 4 lumps of ice: which way every spot faces (RG), how deep a fold is (B), where there is ice (A). The game puts the light on it
Saturn_Grain.png  grain that fits to itself on all sides"""
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image

r = np.random.default_rng(7)


def ball_noise(p, seed, octaves=4):
    """Smooth bumps on a ball: a sum of waves in random directions"""
    q = np.random.default_rng(seed)
    out, size = np.zeros(p.shape[:-1]), 1.
    for o in range(octaves):
        for _ in range(7):
            way = q.normal(size=3)
            way *= (1.7 * 1.9 ** o) / np.linalg.norm(way)
            out += size * np.sin(p @ way + q.uniform(0, 6.28)) / 7 ** .5
        size *= .52
    return out


def fine_noise(p, seed, octaves=3):
    """Dents without a direction (Perlin noise). A sum of waves looks like the ribs of corduroy from close by"""
    q = np.random.default_rng(seed)
    table = np.tile(q.permutation(256), 2)
    ways = q.normal(size=(256, 3))
    ways /= np.linalg.norm(ways, axis=-1, keepdims=True)
    out, size = np.zeros(p.shape[:-1]), 1.
    for _ in range(octaves):
        cell = np.floor(p).astype(int)
        f = p - cell
        cell &= 255
        s = f * f * f * (f * (f * 6 - 15) + 10)
        for corner in np.ndindex(2, 2, 2):
            way = ways[table[table[table[cell[..., 0] + corner[0]] + cell[..., 1] + corner[1]] + cell[..., 2] + corner[2]]]
            share = np.prod([s[..., i] if corner[i] else 1 - s[..., i] for i in range(3)], 0)
            out += size * share * ((f - corner) * way).sum(-1)
        p, size = p * 2.07 + 3.1, size * .42
    return out


def lump(seed, n=256):
    """A few balls of ice that stuck together, with dents. Seen from the front"""
    q = np.random.default_rng(seed)
    balls = [(np.zeros(3), .62)] + [(lambda v: v / np.linalg.norm(v) * q.uniform(.30, .52))(q.normal(size=3)) for _ in range(5)]
    balls = [balls[0]] + [(b, q.uniform(.26, .46)) for b in balls[1:]]
    u, v = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, 1 - (np.arange(n) + .5) / n * 2)

    def rough(p):
        d = np.full(p.shape[:-1], 9.)
        for middle, size in balls:
            e = np.linalg.norm(p - middle, axis=-1) - size
            k = .16
            h = np.clip(.5 + .5 * (d - e) / k, 0, 1)
            d = d * (1 - h) + e * h - k * h * (1 - h)
        return d + .055 * ball_noise(p * 2.2, seed + 50, 2)

    def field(p):
        return rough(p) + .068 * fine_noise(p * 4.6 + 20, seed + 90)
    z = np.full(u.shape, 1.2)
    for step in range(74):
        # The fine dents cost most of the time, and they only matter close to the ice
        z = z - .55 * np.clip((rough if step < 56 else field)(np.stack([u, v, z], -1)) - (.05 if step < 56 else 0), -.05, .3)
    p = np.stack([u, v, z], -1)
    hit = (field(p) < .02) & (z > -1.1)
    e = .009
    g = np.stack([field(p + e * np.eye(3)[i]) - field(p - e * np.eye(3)[i]) for i in range(3)], -1)
    g /= np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9
    fold = np.clip(.5 + field(p + g * .14) / .14 * .5, 0, 1)
    # Outside the lump the colours go on, or its edge gets a line
    face = np.where(hit[..., None], g[..., :2], np.stack([u, v], -1) / np.maximum(np.hypot(u, v), 1e-3)[..., None] * .92)
    return np.stack([face[..., 0] * .5 + .5, face[..., 1] * .5 + .5, np.where(hit, .35 + .65 * fold, .7), np.where(hit, 1., 0.)], -1)


def lumps(out):
    with Pool(4) as workers:
        all_lumps = workers.map(lump, range(100, 116))
    sheet = np.concatenate([np.concatenate(all_lumps[4 * j:4 * j + 4], 1) for j in range(4)], 0)
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(out + "/Saturn_Lumps.png")


def grain(out, n=512):
    """Round noise through a filter in frequencies, so it has no seam"""
    f = np.fft.fftfreq(n) * n
    x, y = np.meshgrid(f, f)
    far = np.hypot(x, y)
    power = np.where(far > 0, 1 / np.maximum(far, 3.) ** 1.15, 0) * np.exp(-(far / 170) ** 2)
    a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * power).real
    a = (a - a.mean()) / a.std()
    Image.fromarray((np.clip(.5 + a * .19, 0, 1) * 255 + .5).astype(np.uint8), "L").save(out + "/Saturn_Grain.png")


if __name__ == "__main__":
    lumps(sys.argv[1])
    grain(sys.argv[1])
