"""The sky far behind the solar system in the room: the gas as a picture, and where the stars are.
   python3 far_sky.py OUT
Writes OUT/FarSky.png, the whole sky around the player, and OUT/FarStars.bin for FarStars.asset.

Everything is where it really is. The planets go around the sun in a flat disk, and in the game that disk lies level. So up is the
north of the solar system, and the Milky Way crosses it at a slant, as it does in reality. AHEAD is what is behind the sun for a player
who starts. The nebulae are real too, but they are painted about ten times as large and a lot more colourful than anybody can see them."""
import math
import struct
import sys

import numpy as np
from PIL import Image

AHEAD = 307.  # Degrees along the zodiac. The middle of the Milky Way is 40 degrees to the right then, and its band goes over the sun
TILT = math.radians(23.4393)
WIDTH, HEIGHT = 2048, 1024

# Right ascension in hours, declination in degrees, magnitude, colour (B-V)
BRIGHT = """
2.53 89.26 1.98 .6|14.85 74.16 2.08 1.47|15.35 71.83 3.05 .05|11.06 61.75 1.79 1.07|11.03 56.38 2.37 .0|11.90 53.69 2.44 .0|12.26 57.03 3.31 .1
12.90 55.96 1.77 .0|13.40 54.93 2.27 .0|13.79 49.31 1.86 -.1|14.26 19.18 -.05 1.23|14.75 27.07 2.4 1.0|14.53 38.31 3.0 .2|15.03 40.39 3.5 .95
15.26 33.31 3.5 .95|13.91 18.40 2.7 .6|15.58 26.71 2.23 .0|18.62 38.78 .03 .0|18.83 33.36 3.5 .0|18.98 32.69 3.25 .0|20.69 45.28 1.25 .1
20.37 40.26 2.2 .65|19.75 45.13 2.87 .0|20.77 33.97 2.48 1.0|19.51 27.96 3.05 1.1|21.22 30.23 3.2 1.0|19.85 8.87 .77 .22|19.77 10.61 2.72 1.5
19.92 6.41 3.7 .85|19.09 13.86 2.99 .0|19.42 3.11 3.36 .3|20.19 -.82 3.2 -.1|.68 56.54 2.24 1.17|.15 59.15 2.28 .34|.95 60.72 2.47 -.1
1.43 60.24 2.68 .13|1.91 63.67 3.35 -.1|21.31 62.59 2.45 .22|21.48 70.56 3.2 -.2|23.66 77.63 3.2 1.0|17.94 51.49 2.24 1.52|17.51 52.30 2.79 .95
17.15 65.71 3.17 -.1|19.21 67.66 3.07 1.0|16.40 61.51 2.73 .9|15.42 58.97 3.29 1.2|17.24 14.39 3.1 1.4|16.50 21.49 2.77 .95|16.69 31.60 2.81 .65
17.00 30.93 3.92 .0|17.25 36.81 3.16 1.4|16.71 38.92 3.5 .9|17.58 12.56 2.08 .15|17.72 4.57 2.77 1.17|17.17 -15.72 2.43 .06|16.24 -3.69 2.74 1.6
16.62 -10.57 2.56 .0|15.74 6.43 2.65 1.17|.14 29.09 2.06 -.1|23.06 15.21 2.49 -.04|23.08 28.08 2.42 1.67|.22 15.18 2.83 -.2|21.74 9.88 2.39 1.5
22.72 30.22 2.94 .86|1.16 35.62 2.05 1.57|2.06 42.33 2.1 1.37|3.41 49.86 1.8 .5|3.14 40.96 2.12 -.05|3.08 53.51 2.93 .7|3.96 40.01 2.89 -.2
3.72 47.79 3.0 -.1|5.28 46.00 .08 .8|5.99 44.95 1.9 .03|2.12 23.46 2.0 1.15|1.91 20.81 2.64 .13|12.69 -1.45 2.74 .36|13.04 10.96 2.83 .94
12.93 38.32 2.9 -.1
5.919 7.41 .5 1.85|5.242 -8.20 .13 -.03|5.419 6.35 1.64 -.22|5.604 -1.20 1.69 -.18|5.679 -1.94 1.77 -.2|5.533 -.30 2.23 -.2|5.796 -9.67 2.06 -.17
5.590 -5.91 2.77 -.2|5.585 9.93 3.4 -.2|4.599 16.51 .85 1.54|5.438 28.61 1.65 -.13|3.791 24.11 2.87 -.09|3.819 24.05 3.63 -.1|3.748 24.11 3.7 -.1
3.763 24.37 3.87 -.1|3.772 23.95 4.18 -.1|5.627 21.14 3.0 -.2|4.478 15.87 3.4 .2|4.330 15.63 3.65 1.0|4.382 17.54 3.76 1.0|4.477 19.18 3.53 1.0
7.755 28.03 1.14 1.0|7.577 31.89 1.58 .03|6.629 16.40 1.93 .0|6.732 25.13 3.0 1.4|6.383 22.51 2.9 1.6|6.752 -16.72 -1.46 .0|6.977 -28.97 1.5 -.2
7.140 -26.39 1.84 .68|6.378 -17.96 1.98 -.23|7.402 -29.30 2.45 -.08|7.655 5.22 .34 .42|7.453 8.29 2.9 -.1|10.140 11.97 1.35 -.11|11.818 14.57 2.14 .09
10.333 19.84 2.0 1.13|11.235 20.52 2.56 .12|11.237 15.43 3.3 .0|9.764 23.77 2.98 .8|9.460 -8.66 1.98 1.44|13.420 -11.16 1.0 -.23|12.263 -17.54 2.59 -.11
12.498 -16.52 2.95 .0|12.573 -23.40 2.65 .9|12.169 -22.62 3.0 1.3|16.490 -26.43 .96 1.83|16.006 -22.62 2.3 -.1|16.091 -19.81 2.6 -.07|15.981 -26.11 2.9 -.2
16.353 -25.59 2.9 .1|16.598 -28.22 2.8 -.2|16.836 -34.29 2.29 1.15|16.864 -38.05 3.0 -.2|16.910 -42.36 3.6 1.4|17.203 -43.24 3.3 .4|17.622 -43.00 1.87 .4
17.560 -37.10 1.63 -.22|17.513 -37.30 2.7 -.2|17.708 -39.03 2.4 -.2|18.403 -34.38 1.85 -.03|18.921 -26.30 2.05 -.13|19.044 -29.88 2.6 .08|18.350 -29.83 2.7 1.4
18.466 -25.42 2.8 1.04|18.761 -26.99 3.2 -.1|19.116 -27.67 3.3 1.2|18.097 -30.42 3.0 1.0|14.660 -60.83 -.27 .71|14.064 -60.37 .61 -.23|14.111 -36.37 2.06 1.0
12.692 -48.96 2.17 .0|13.665 -53.47 2.3 -.2|12.443 -63.10 .77 -.24|12.795 -59.69 1.25 -.23|12.519 -57.11 1.63 1.59|12.252 -58.75 2.8 -.2|6.399 -52.70 -.74 .15
9.220 -69.72 1.68 .0|8.375 -59.51 1.86 1.2|9.285 -59.28 2.2 .2|8.158 -47.34 1.8 -.2|8.745 -54.71 1.95 .04|9.133 -43.43 2.2 1.66|9.369 -55.01 2.5 -.2
8.060 -40.00 2.25 -.27|1.629 -57.24 .46 -.16|22.961 -29.62 1.16 .09|20.427 -56.74 1.94 -.2|22.137 -46.96 1.74 -.13|.726 -17.99 2.04 1.02|16.811 -69.03 1.92 1.44
.438 -42.31 2.4 1.1|3.038 4.09 2.5 1.6
"""


def direction(hours, declination):
    """Where something stands for the player: right, up, ahead."""
    a, d = np.radians(np.asarray(hours, float) * 15), np.radians(np.asarray(declination, float))
    x, y, z = np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)
    up, y = z * math.cos(TILT) - y * math.sin(TILT), y * math.cos(TILT) + z * math.sin(TILT)
    return to_player(x, y, up)


def to_player(x, y, up):
    """Along the zodiac goes to the left, for somebody in the middle of it."""
    ahead = math.radians(AHEAD)
    return np.stack([x * math.sin(ahead) - y * math.cos(ahead), up, x * math.cos(ahead) + y * math.sin(ahead)], -1)


# The flat disk of the Milky Way: its north, and its middle
POLE, MIDDLE = direction(12.857, 27.13), direction(17.761, -28.94)
ASIDE = np.cross(POLE, MIDDLE)


# --- Clouds ---

def clouds(p, seed, octaves=5, sharpness=.55):
    """Soft noise around 0, about between -1 and 1. p is where to look, so it has no seams on the whole sky."""
    r = np.random.default_rng(seed)
    table = r.random(4096).astype(np.float32) * 2 - 1
    total, strength, whole = 0, 1., 0
    for _ in range(octaves):
        q = p + r.uniform(0, 99, 3).astype(np.float32)
        base = np.floor(q)
        f = q - base
        f = f * f * f * (f * (f * 6 - 15) + 10)
        i = base.astype(np.int64)
        def at(x, y, z): return table[((i[..., 0] + x) * 73856093 ^ (i[..., 1] + y) * 19349663 ^ (i[..., 2] + z) * 83492791) & 4095]
        value = 0
        for x in (0, 1):
            for y in (0, 1):
                for z in (0, 1):
                    value = value + at(x, y, z) * (f[..., 0] if x else 1 - f[..., 0]) * (f[..., 1] if y else 1 - f[..., 1]) * (f[..., 2] if z else 1 - f[..., 2])
        total, whole = total + value * strength, whole + strength * .55
        p, strength = p * 2.03, strength * sharpness
    return total / whole


def folded(p, seed, by=.5, octaves=5, sharpness=.55):
    """The same, but it curls like smoke."""
    push = np.stack([clouds(p * .8, seed + 50 + i, 3) for i in range(3)], -1)
    return clouds(p + push * by, seed, octaves, sharpness)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def colour(text):
    return (np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255) ** 2.2


def milky_way(d):
    up, along = np.degrees(np.arcsin(np.clip(d @ POLE, -1, 1))), np.arctan2(d @ ASIDE, d @ MIDDLE)
    near = np.exp(-(along / .62) ** 2)  # The thick, warm middle
    curl = folded(d * 5, 1, .6, 6)
    wide = 6.5 + 7 * near
    up = up + 3.5 * clouds(d * 2.4, 5, 3)
    band = np.exp(-(up / wide) ** 2) * (.38 + .62 * near + .16 * np.cos(along * 3 + 1))
    band *= np.clip(.75 + .85 * curl, .08, 2)
    # Dark dust runs through the middle of it, and frays to the sides
    dust = np.exp(-((up - 1) / (2.4 + 2.4 * near)) ** 2) * step(-.25, .4, folded(d * 7, 2, .8, 5) + .12)
    band *= 1 - .82 * dust
    warm, cool = colour("ffc096"), colour("8fa8ff")
    tint = cool + (warm - cool) * np.clip(near * 1.15 + .25 * clouds(d * 3, 3, 3), 0, 1)[..., None]
    light = tint * band[..., None] * .5
    # Here and there new stars light up the gas around them
    pink = step(.12, 1.05, clouds(d * 9, 4, 4)) * np.exp(-(up / 4.5) ** 2)
    return light + colour("ff5c86") * (pink * .30)[..., None]


# --- Nebulae and other galaxies ---

def local(d, hours, declination, size, turn=0.):
    """From -1 to 1 across the thing: to the right and up, and how far from its middle."""
    m = direction(hours, declination)
    right = np.cross([0, 1., 0], m)
    right /= np.linalg.norm(right)
    above, t, s = np.cross(m, right), math.radians(turn), math.tan(math.radians(size))
    front = d @ m
    x, y = (d @ right) / np.maximum(front, .2) / s, (d @ above) / np.maximum(front, .2) / s
    x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
    r = np.where(front > .2, np.hypot(x, y), 9)
    return x, y, r


def cloud(d, place, size, inner, outer, seed, hollow=0., strength=1., stretch=1., turn=0.):
    x, y, r = local(d, *place, size, turn)
    out = np.zeros(d.shape, np.float32)
    here = r < 2.2
    x, y = x[here], y[here] * stretch
    p = np.stack([x, y, np.full_like(x, seed * 3.7)], -1)
    curl, fine = folded(p * 1.3, seed, .8, 4), folded(p * 2.6, seed + 7, .7, 5, .46)
    flat = np.hypot(x, y)
    r = flat + .34 * curl
    body = step(1.15, 0, r) ** 1.3 * np.clip(.72 + .75 * fine, 0, 2)
    if hollow:
        body *= .25 + .75 * step(hollow * .3, hollow * 1.4, r)
    lanes = step(.02, .65, folded(p * 1.8, seed + 13, 1., 4))
    body *= 1 - .6 * lanes
    heart = np.exp(-(r / .34) ** 2) * (0 if hollow else 1)
    blend = np.clip(1.15 - 1.35 * r + .35 * fine, 0, 1)[..., None]
    tint = colour(outer) * (1 - blend) + colour(inner) * blend
    # Without a glow around it, it would look cut out
    halo = np.exp(-((flat + .3 * curl) / .8) ** 2) * np.clip(.8 + .8 * fine, .1, 2) * step(2.2, 1.2, np.hypot(x, y / stretch)) * .22
    out[here] = (tint * (body * (.75 + .6 * heart))[..., None] + colour(outer) * halo[..., None]) * strength
    return out


def shell(d, place, size, inner, outer, seed, strength=1., stretch=1., turn=0., thin=.2, broken=0.):
    """What an old star blew away: a ring with something softer in it."""
    x, y, r = local(d, *place, size, turn)
    out = np.zeros(d.shape, np.float32)
    here = r < 2.2
    x, y = x[here], y[here] * stretch
    p = np.stack([x, y, np.full_like(x, seed * 3.7)], -1)
    fine = folded(p * 3.4, seed, .6, 5)
    r = np.hypot(x, y) + .10 * clouds(p * 2, seed + 3, 3)
    ring = np.exp(-((r - .68) / thin) ** 2) * np.clip(.85 + .7 * fine, 0, 2) * (1 - broken * step(-.25, .3, clouds(p * 1.1, seed + 9, 2)))
    inside = step(.95, .1, r) * .34 * (1 - broken * .8)
    out[here] = (colour(outer) * ring[..., None] + colour(inner) * (inside + .5 * ring * step(.85, .5, r))[..., None]) * strength
    return out


def galaxy(d, place, size, flat, turn, core, arms, seed, strength=1.):
    x, y, r = local(d, *place, size, turn)
    out = np.zeros(d.shape, np.float32)
    here = r < 2.2
    x, y = x[here], y[here] / flat
    r, angle = np.hypot(x, y), np.arctan2(y, x)
    fine = clouds(np.stack([x * 4, y * 4, np.full_like(x, seed)], -1), seed, 4)
    swirl = .5 + .5 * np.cos(2 * (angle - 5.2 * np.log(r + .16)))
    disk = np.exp(-(r / .48) ** 1.6) * (.35 + .65 * swirl) * np.clip(.8 + .6 * fine, 0, 2)
    out[here] = (colour(arms) * disk[..., None] + colour(core) * np.exp(-(r / .15) ** 1.4)[..., None]) * strength
    return out


def whole_sky(d):
    light = milky_way(d)
    for made in (
        cloud(d, (5.588, -5.39), 11, "ffb3c8", "c0307a", 11, strength=1.0),  # The Orion Nebula
        cloud(d, (10.75, -59.9), 11, "ffb080", "d03c40", 12, strength=.7),  # Carina
        cloud(d, (18.06, -24.38), 7.5, "ffc0cc", "e0407c", 13, strength=.95, stretch=1.3, turn=20),  # The Lagoon
        cloud(d, (18.31, -13.8), 7, "a8f0dc", "2f8f9e", 14, strength=.8, stretch=.8),  # The Eagle, in the colours of the Hubble photo
        cloud(d, (20.98, 44.5), 9.5, "ff9aa8", "a82c5c", 15, strength=.75),  # North America
        shell(d, (20.76, 30.8), 8.5, "3a60d0", "7fd8e8", 16, strength=.8, thin=.14, broken=.85),  # The Veil
        cloud(d, (6.53, 4.95), 7, "ffa0a8", "d03058", 17, hollow=.55, strength=.9),  # The Rosette
        shell(d, (18.89, 33.03), 2.6, "58d8e0", "ffb060", 19, strength=.9, stretch=1.3, turn=-30, thin=.2),  # The Ring
        cloud(d, (3.79, 24.1), 5.5, "b8d4ff", "3a68e0", 20, strength=.8, stretch=2.0, turn=25),  # The blue gas of the Seven Sisters
        cloud(d, (16.45, -24.2), 9, "f0b870", "4a70d0", 21, strength=.55),  # Rho Ophiuchi
        cloud(d, (2.60, 61.0), 7.5, "ff9c90", "b03050", 22, hollow=.45, strength=.7),  # The Heart
        cloud(d, (4.05, 36.4), 7, "ff8a98", "982848", 23, strength=.55, stretch=2.2, turn=-30),  # California
        galaxy(d, (.712, 41.27), 9, .30, 35, "ffe2b8", "8fb0ff", 24, .95),  # Andromeda, the galaxy next door
        cloud(d, (5.39, -69.75), 8, "ffe6d8", "7f98f0", 25, strength=.6, stretch=1.5),  # The Large Magellanic Cloud
        cloud(d, (.88, -72.8), 5, "f4ecff", "7f98f0", 26, strength=.5, stretch=1.4, turn=50),  # And the small one
    ):
        light = light + made
    return light


def warmth(colour_index):
    return np.clip(colour_index * .5 + .25, 0, 1)


def stars():
    known = np.array([[float(v) for v in star.split()] for star in BRIGHT.replace("\n", "|").split("|") if star.strip()])
    r = np.random.default_rng(1957)
    # The faint ones are made up, most of them in the Milky Way
    even = r.normal(size=(800, 3))
    along, up = r.uniform(-math.pi, math.pi, 4000), np.radians(r.normal(0, 9, 4000))
    keep = r.random(4000) < .28 + .5 * np.exp(-(along / .9) ** 2)
    along, up = along[keep][:1300], up[keep][:1300]
    band = (np.cos(along)[:, None] * MIDDLE + np.sin(along)[:, None] * ASIDE) * np.cos(up)[:, None] + np.sin(up)[:, None] * POLE
    faint = np.vstack([even / np.linalg.norm(even, axis=1)[:, None], band])
    magnitude = np.concatenate([known[:, 2], 3.6 + 2.2 * r.random(len(faint)) ** .5])
    warm = np.concatenate([warmth(known[:, 3]), warmth(r.uniform(-.2, 1.4, len(faint)))])
    return np.vstack([direction(known[:, 0], known[:, 1]), faint]), magnitude, warm


def main():
    out = sys.argv[1]
    u, v = np.meshgrid((np.arange(WIDTH) + .5) / WIDTH, 1 - (np.arange(HEIGHT) + .5) / HEIGHT)
    yaw, high = (u - .5) * 2 * np.pi, (v - .5) * np.pi  # Straight ahead is in the middle of the picture
    d = np.stack([np.sin(yaw) * np.cos(high), np.sin(high), np.cos(yaw) * np.cos(high)], -1).astype(np.float32)
    light = whole_sky(d)
    light = 1 - np.exp(-light * 1.5)  # Never too bright, and the colours stay
    Image.fromarray((np.clip(light, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)).save(out + "/FarSky.png")
    where, magnitude, warm = stars()
    bright = np.clip(10 ** (-.4 * (magnitude - 1.) * .55), .07, 1.6)
    first = np.argsort(np.argsort(magnitude)) / (len(magnitude) - 1)  # 0 for the brightest, which comes out first
    with open(out + "/FarStars.bin", "wb") as f:
        f.write(struct.pack("<i", len(where)))
        f.write(np.column_stack([where, bright, warm, first]).astype("<f4").tobytes())
    print(len(where), "stars")
    for name, h, dec in (("Middle of the Milky Way", 17.76, -28.9), ("Deneb", 20.69, 45.28), ("Vega", 18.62, 38.78), ("Orion", 5.588, -5.39), ("Eagle", 18.31, -13.8), ("Andromeda", .712, 41.27), ("Carina", 10.75, -59.9), ("Seven Sisters", 3.79, 24.1), ("Lagoon", 18.06, -24.4)):
        x, y, z = direction(h, dec)
        print(f"  {name:24} {math.degrees(math.atan2(x, z)):6.0f} to the right, {math.degrees(math.asin(y)):4.0f} up")


if __name__ == "__main__":
    main()
