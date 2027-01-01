"""The maps of the eight planets, the rings and the sun, for the solar system in the room of the player.

    python3 solar_system_maps.py              all of them, in about a minute
    python3 solar_system_maps.py venus sun    only these

It reads pictures that are already in the project, and writes into Assets/Art/SolarSystem/Textures. Mercury, Earth, Mars and Jupiter are
real maps with the colors of the places that the player travels to. The clouds of Earth are real too: the difference between a picture
with clouds and one without. Nobody has a good map of the clouds of Venus, Saturn, Uranus and Neptune, so those are painted: noise that
is smeared along the wind. All noise is made on a ball, so there is no seam, and nothing is pinched at the poles.

SOLAR_ROOT is another copy of the project, SOLAR_OUT another place for the results."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT = os.environ.get('SOLAR_ROOT', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
SPACE = os.path.join(ROOT, 'Assets/Art/Textures/Space')
EARTH = os.path.join(ROOT, 'Assets/Plugins/CW/SpaceGraphicsToolkit/Features/Planet/Examples/Textures')
OUT = os.environ.get('SOLAR_OUT', os.path.join(ROOT, 'Assets/Art/SolarSystem/Textures'))

# --- Numbers and colors ---

def sat(x): return np.clip(x, 0, 1)
def step(a, b, x): t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t)
def lin(c): return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
def srgb(c): c = np.maximum(c, 0); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def color(h): return lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t
def grey(c): return c @ np.array([.2126, .7152, .0722])
def saturate(c, s): g = grey(c)[..., None]; return np.maximum(g + (c - g) * s, 0)

def load(name, W, H, mode='RGB'):
    im = Image.open(name)
    if im.format == 'JPEG' and im.width > W: im.draft(mode, (W, H))
    return np.asarray(im.convert(mode).resize((W, H), Image.BOX if im.width >= W else Image.BICUBIC)).astype(np.float32) / 255

def save(name, a):
    os.makedirs(OUT, exist_ok=True); r = np.random.default_rng(1)
    # A bit of noise instead of bands in the soft colors
    Image.fromarray((sat(a) * 255 + r.random(a.shape[:2] + (1,)) if a.ndim == 3 else sat(a) * 255 + r.random(a.shape)).clip(0, 255).astype(np.uint8)).save(f'{OUT}/{name}.png', optimize=True)
    print(f'{name}.png {a.shape[1]} x {a.shape[0]}, {os.path.getsize(f"{OUT}/{name}.png") // 1024} KB')

def blur(a, sigma):
    """Soft, and the left side goes on at the right side"""
    pad = int(sigma * 3) + 1; b = np.pad(np.pad(a, ((0, 0), (pad, pad)), 'wrap'), ((pad, pad), (0, 0)), 'edge')
    k = np.exp(-.5 * (np.arange(-pad, pad + 1) / sigma) ** 2); k /= k.sum(); size = b.shape[1] + 2 * pad, b.shape[0] + 2 * pad
    f = np.fft.irfft(np.fft.rfft(b, size[0], 1) * np.fft.rfft(k, size[0])[None], size[0], 1)[:, pad:pad + b.shape[1]]
    f = np.fft.irfft(np.fft.rfft(f, size[1], 0) * np.fft.rfft(k, size[1])[:, None], size[1], 0)[pad:pad + b.shape[0]]
    return f[pad:-pad, pad:-pad]

# --- Noise on a ball ---

def grid(W, H):
    """Latitude and longitude in degrees, and the place on a ball with a radius of 1"""
    la = ((.5 - (np.arange(H) + .5) / H) * 180)[:, None] * np.ones((1, W)); lo = ((np.arange(W) + .5) / W * 360 - 180)[None] * np.ones((H, 1))
    c = np.cos(np.radians(la)); return la, lo, np.stack([c * np.cos(np.radians(lo)), np.sin(np.radians(la)), c * np.sin(np.radians(lo))], -1)

def hash3(i, j, k, seed):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return (h ^ (h >> 16)) & 0xffffffff

def noise(p, size, seed=0):
    """From 0 to 1, with lumps of about 1 / size"""
    q = p * size + 100; i = np.floor(q).astype(np.int64); f = (q - i).astype(np.float32); f = f * f * f * (f * (f * 6 - 15) + 10); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                out = out + w * (hash3(i[..., 0] + a, i[..., 1] + b, i[..., 2] + c, seed) / 4294967295).astype(np.float32)
    return out

def lumps(p, size, seed=0, octaves=5, gain=.5):
    out, total, strong = 0, 0, 1
    for o in range(octaves): out = out + strong * noise(p, size * 2 ** o, seed + o * 17); total += strong; strong *= gain
    return out / total

def cells(p, size, seed=0):
    """How far it is to the edge between two cells: 0 on the edge, about 1 in the middle of a large cell"""
    q = p * size + 100; i = np.floor(q).astype(np.int64); f = (q - i).astype(np.float32); near = np.full(p.shape[:-1], 9, np.float32); next_ = near.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                n = i[..., 0] + a, i[..., 1] + b, i[..., 2] + c
                d = sum((k + (hash3(*n, seed + s) / 4294967295).astype(np.float32) - f[..., s]) ** 2 for s, k in enumerate((a, b, c)))
                next_ = np.where(d < near, near, np.minimum(next_, d)); near = np.minimum(near, d)
    return np.sqrt(next_) - np.sqrt(near)

def at(m, la, lo):
    """A map at other places"""
    H, W = m.shape[:2]; x = (lo + 180) / 360 * W - .5; y = np.clip((.5 - la / 180) * H - .5, 0, H - 1.001); i = np.floor(x).astype(int); j = np.floor(y).astype(int); fx = x - i; fy = y - j
    if m.ndim == 3: fx = fx[..., None]; fy = fy[..., None]
    return (m[j, i % W] * (1 - fx) + m[j, (i + 1) % W] * fx) * (1 - fy) + (m[j + 1, i % W] * (1 - fx) + m[j + 1, (i + 1) % W] * fx) * fy

def smear(m, east, north, length, steps=24):
    """Along the wind, to both sides: that makes streaks. Length in degrees"""
    H, W = m.shape; la, lo, _ = grid(W, H); out = m.copy(); speed = np.maximum(np.hypot(east, north), 1e-6); total = 1
    for way in (-1, 1):
        a, o = la.copy(), lo.copy()
        for s in range(1, steps + 1):
            e, n = at(east / speed, a, o), at(north / speed, a, o); d = way * length / steps
            a = np.clip(a + n * d, -89.9, 89.9); o = o + e * d / np.maximum(np.cos(np.radians(a)), .06); w = 1 - s / (steps + 1); out = out + w * at(m, a, o); total += w / 2 * 1
    return out / (1 + 2 * sum(1 - s / (steps + 1) for s in range(1, steps + 1)))

def even(m, low=2, high=98):
    """From 0 to 1, with as much light as dark"""
    a, b = np.percentile(m, [low, high]); return sat((m - a) / (b - a))

def curve(points, x):
    k = np.array([p[0] for p in points], float); c = np.array([color(p[1]) for p in points]); return np.stack([np.interp(x, k, c[:, i]) for i in range(3)], -1)

def spot(la, lo, at_la, at_lo, wide, high):
    """An ellipse: 0 in the middle, 1 on the edge"""
    return np.hypot(((lo - at_lo + 180) % 360 - 180) * np.cos(np.radians(la)) / wide, (la - at_la) / high)

def relief(height, steep):
    """Which way the ground looks: to the east in red, to the north in green"""
    H, W = height.shape; la, _, _ = grid(W, H); e = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / np.maximum(np.cos(np.radians(la)), .12); n = np.roll(height, 1, 0) - np.roll(height, -1, 0)
    k = steep * W / (4 * np.pi); n[0] = n[-1] = 0; v = np.stack([-e * k, -n * k, np.ones_like(e)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5

# --- The planets ---

def mercury():
    # The picture has strong false colors. As grey it is a real map, and a bit of its color is left
    W, H = 2048, 1024; c = lin(load(f'{SPACE}/mercuryTexture.jpg', W, H)); la, _, p = grid(W, H); g = c @ np.array([.34, .56, .10]); g = g / g.mean()
    # At the poles the map is smeared out, so there it gets even
    pole = step(72, 84, np.abs(la)); g = g * (1 - pole) + (.75 + .5 * lumps(p, 7, 3)) * pole; light = .215 * np.clip(g, .22, 3.4) ** 1.12
    tint = c / np.maximum(grey(c)[..., None], .02); tint = np.stack([blur(tint[..., i], 5) for i in range(3)], -1); tint = 1 + (tint - tint.mean((0, 1))) * .10 * (1 - pole[..., None])
    save('Mercury_Color', srgb(light[..., None] * tint * np.array([1.07, 1, .915])))
    b = Image.fromarray((sat(srgb(light)) * 255).astype(np.uint8)).resize((1024, 512), Image.BOX); b = np.asarray(b).astype(np.float32) / 255; save('Mercury_Relief', relief(blur(b, 1) - blur(b, 9), .055))

def venus():
    W, H = 1024, 512; la, lo, p = grid(W, H)
    # The clouds race to the west and drift to the poles, which turns every streak into an arrow
    warp = lumps(p, 1.6, 5, 4) - .5; turn = np.radians(9 + 30 * (np.abs(la) / 90) ** 1.3 + 34 * warp); east = -np.cos(turn); north = np.sign(la + 14 * warp) * np.sin(turn)
    streaks = even(smear(lumps(p * [1, 1.5, 1], 5, 11, 5, .62), east, north, 34)); fine = even(smear(lumps(p, 22, 12, 3, .6), east, north, 12))
    # Dark arms that come together behind the middle of the day
    arms = np.exp(-((np.abs(la + 8 * warp) - (12 + 30 * step(-150, 60, lo + 30 * warp))) / 10) ** 2) * step(-175, -60, lo) * step(178, 60, lo)
    k = sat(.60 * streaks + .28 * fine + .20 - .34 * arms); hood = step(56, 74, np.abs(la) + 10 * warp) * .30
    save('Venus_Color', srgb(mix(mix(color('b8823e'), color('e6c68a'), step(0, .52, k)), color('fbf0d2'), step(.45, 1, k) * .85 + hood * (1 - k))))

def earth():
    W, H = 2048, 1024; la, lo, p = grid(W, H); bare = load(f'{EARTH}/world.topo.200404.3x21600x10800.jpg', W, H); cloudy = load(f'{SPACE}/earthTexture.jpg', W, H)
    sea = np.exp(-((np.abs(bare - np.array([.0078, .0196, .0784]))).sum(-1) / .05) ** 2)
    # Everything that is lighter in the picture with clouds is a cloud. That picture has one even color for the sea
    over_sea = sat((cloudy[..., 0] - .12) / .88); ground = sat(bare * 1.18 + .03); whiter = sat((cloudy - ground) / np.maximum(1 - ground, .12))
    over_land = sat((np.minimum(whiter[..., 2], whiter[..., 1] * 1.4) - .17) / .75); cloud = over_sea * sea + over_land * (1 - sea)
    snow = step(.45, .75, bare.min(-1)); fill = step(.52, .74, smear(lumps(p, 6, 31, 6, .6), np.cos(np.radians(25 + 0 * la)), .4 * np.sin(np.radians(lo * 3)), 9, 12)); cloud = np.maximum(cloud, fill * .75 * snow * (np.abs(la) < 80) * .8)
    # The ice around the pole must not turn along with the clouds
    ice = step(68, 78, la + 9 * (lumps(p, 9, 20, 5) - .5)) * sea * step(.25, .6, over_sea); cloud = cloud * (1 - step(70, 78, la)) * (1 - step(-66, -72, la) * .7)
    c = lin(bare); land = saturate(c * 1.75, 1.12) + .004; water = color('0b2c55') * (1 + .5 * (1 - np.abs(la)[..., None] / 90)) + np.maximum(c - lin(np.array([.0078, .0196, .0784])), 0) * 1.5
    c = mix(land, water, sea); c = mix(c, np.array([.70, .76, .82]), ice); save('Earth_Color', srgb(c))
    lights = lin(load(f'{SPACE}/2k_earth_nightmap.jpg', W, H)); lights = sat((lights[..., 0] - .010) * 3.4)
    save('Earth_Sky', np.stack([sat(cloud * 1.12) ** .92, np.sqrt(lights), sea * (1 - ice)], -1))

def mars():
    W, H = 2048, 1024; c = lin(load(f'{SPACE}/marsTexture.jpg', W, H)); la, _, p = grid(W, H); g = grey(c); white = step(.42, .66, c.min(-1)) * step(58, 66, np.abs(la))
    # From the bright orange of the picture to the rusty sand of the place itself
    k = even(g * (1 - white) + .2 * white, 1, 99.5); land = mix(mix(color('4a2a1e'), color('a8522c'), step(0, .42, k)), color('e0a067'), step(.38, 1, k)); land = land * .72 + c * np.array([.62, .55, .55]) * .42
    save('Mars_Color', srgb(mix(land, np.array([.86, .84, .82]), white)))
    b = load(f'{SPACE}/marsBump.jpg', 1024, 512, 'L'); save('Mars_Relief', relief(blur(b, .8) - .7 * blur(b, 22), .050))

def jupiter():
    W, H = 2048, 1024; c = lin(load(f'{SPACE}/jupiterTexture.jpg', W, H)); la, lo, p = grid(W, H)
    # The red spot is as red as in the place itself. 
    red = spot(la, lo, -25.6, -89.6, 11.2, 6.6); inside = step(1.05, .5, red + .22 * (lumps(p, 14, 8, 3) - .5)); g = grey(c); c = mix(c, (.17 + .52 * g)[..., None] * np.array([1.85, .52, .22]), inside * .92)
    pole = step(46, 78, np.abs(la)); c = mix(c, grey(c)[..., None] * np.array([1.16, .99, .76]), pole * .75); band = saturate(c, 1.08); detail = smear(lumps(p * [1, 2.4, 1], 30, 40, 3, .6), 0 * la + 1, .25 * (lumps(p, 9, 41, 3) - .5) * 4, 3.5, 10)
    save('Jupiter_Color', srgb(np.clip(band, 0, None) ** 1.06 * 1.04 * (1 + .22 * (even(detail) - .5))[..., None]))

def saturn():
    W, H = 1024, 512; la, lo, p = grid(W, H); wavy = la + 1.1 * (lumps(p, 6, 7, 3) - .5) * step(70, 30, np.abs(la))
    bands = [(-90, '7d7256'), (-74, 'a08f63'), (-60, 'cdb67e'), (-50, 'b99e66'), (-41, 'dcc48c'), (-33, 'c7a96e'), (-24, 'e8d29b'), (-17, 'cfae72'), (-9, 'f0dfae'), (0, 'fbeec6'), (9, 'f2e0ad'), (16, 'd0ad70'),
             (24, 'ecd8a2'), (33, 'c9ac73'), (41, 'e2cc95'), (50, 'bda46e'), (60, 'c8b683'), (70, '9d9a7c'), (78, '7f8a7c'), (90, '66776f')]
    rng = np.random.default_rng(3); fine = np.interp(wavy, np.linspace(-90, 90, 150), rng.random(150)); finer = smear(lumps(p * [1, 3, 1], 16, 9, 3, .6), 0 * la + 1, 0 * la, 16, 14)
    save('Saturn_Color', srgb(curve(bands, wavy) * (1 + .13 * (fine - .5) + .16 * (even(finer) - .5))[..., None]))

def uranus():
    # The pole that is in the light has a pale cap. For the rest there is not much to see, just like in the real one
    W, H = 1024, 512; la, lo, p = grid(W, H); haze = smear(lumps(p * [1, 2, 1], 7, 4, 4), 0 * la + 1, 0 * la, 40, 16); wavy = la + 3 * (lumps(p, 3, 6, 3) - .5)
    c = curve([(-90, '6fa9b4'), (-45, '7ab6bf'), (-12, '86c2c9'), (14, '8ccad0'), (30, '99d3d6'), (42, 'b4e0e0'), (50, 'a9dadb'), (66, 'd2eeec'), (90, 'ecfaf6')], wavy); c = c * (1 + .10 * (even(haze) - .5))[..., None]
    for a, o, s in ((31, 40, 2.6), (26, -95, 1.8), (35, 150, 2.2)): c = mix(c, np.array([.86, .95, .95]), .45 * np.exp(-spot(la, lo, a, o, s * 2.6, s * .55) ** 2))
    save('Uranus_Color', srgb(c))

def neptune():
    W, H = 1024, 512; la, lo, p = grid(W, H); warp = lumps(p, 2.2, 3, 4) - .5; aside = lambda o: ((lo - o + 180) % 360 - 180)
    # The wind goes around the dark spot
    d = spot(la, lo, -21, -30, 15, 7.5); swirl = np.exp(-(d / 1.5) ** 2); dx = aside(-30) * np.cos(np.radians(la)) / 15; dy = (la + 21) / 7.5
    east = (1 - swirl) + swirl * dy * 1.6; north = .10 * np.sin(np.radians(lo * 3 + la * 4)) * (1 - swirl) - swirl * dx * .8 + .16 * warp
    streaks = even(smear(lumps(p * [1, 2.4, 1], 8, 24, 5, .6), east, north, 30)); fine = even(smear(lumps(p * [1, 3, 1], 30, 25, 3, .6), east, north, 12))
    c = curve([(-90, '3f7fae'), (-68, '1f5c99'), (-50, '3a86bd'), (-30, '1d5a9c'), (-8, '3c8ec6'), (12, '2a72b2'), (32, '3f90c4'), (55, '205f9f'), (75, '3a7fb4'), (90, '5a9cc4')], la + 7 * warp); c = c * (.70 + .42 * streaks + .20 * fine)[..., None]
    c = mix(c, color('0f3468'), .80 * step(1.12, .5, d + .2 * (fine - .5)))
    # White clouds high above it. They begin as small lumps, and the wind pulls them out to long thin ribbons
    where = np.exp(-((np.abs(la + 4 * warp) - 33) / 11) ** 2) * step(.40, .62, lumps(p, 2.1, 29, 3)); below = np.exp(-((la + 30.5) / 2.6) ** 2) * np.exp(-(aside(-30) / 13) ** 2)
    small = step(.55, .74, lumps(p * [1, 3.4, 1], 13, 27, 4, .6)) * where + below * step(.34, .6, lumps(p * [1, 3, 1], 16, 28, 3, .6)) * 1.3
    ribbons = smear(small, np.where(la < -26, np.maximum(east, .6), east), north * .55, 15, 60) * 2.6 + .30 * small; c = mix(c, np.array([.88, .95, 1.0]), sat(ribbons) ** 1.15 * .94); save('Neptune_Color', srgb(c))

def rings():
    """From left to right 1.0 to 2.3 times the radius of the planet. Alpha is how much light they stop, seen at an angle"""
    r = 1 + 1.3 * (np.arange(1024) + .5) / 1024; rng = np.random.default_rng(6); fine = np.interp(np.arange(1024), np.arange(0, 1024, 3), rng.random(342)); wide = np.interp(np.arange(1024), np.arange(0, 1024, 17), rng.random(61))
    # The D, C and B ring, the dark gap of Cassini, and the A ring with the thin gap of Encke. Real places and how thick they are
    parts = np.array([(1.0, 0), (1.11, 0), (1.13, .02), (1.235, .03), (1.245, .16), (1.50, .26), (1.525, .30), (1.535, .86), (1.945, .96), (1.952, .10), (2.02, .16), (2.03, .72), (2.21, .62), (2.2135, .02), (2.2165, .02), (2.22, .60), (2.267, .55), (2.272, 0), (9, 0)])
    thick = np.interp(r, parts[:, 0], parts[:, 1]) * (1 - .22 * (fine * .6 + wide * .4)); ice = color('9d9282') + (color('efe0c2') - color('9d9282')) * sat((r - 1.2) / .5)[:, None]; ice = ice * (1 + .24 * (fine - .5) + .22 * (wide - .5))[:, None]
    save('Saturn_Rings', np.repeat(np.concatenate([srgb(ice), (1 - (1 - np.clip(thick, 0, .985)) ** 1.6)[:, None]], -1)[None], 4, 0))
    # Uranus has thin dark rings. In real life they are only some kilometres wide: here they are wide enough to see
    thick = np.zeros(1024)
    for at_, w, t in ((1.637, .004, .3), (1.652, .004, .3), (1.666, .004, .3), (1.750, .006, .42), (1.786, .006, .42), (1.834, .004, .3), (1.863, .005, .36), (1.900, .005, .36), (2.006, .013, .85)): thick = np.maximum(thick, t * np.exp(-((r - at_) / w) ** 2))
    save('Uranus_Rings', np.repeat(np.concatenate([np.repeat(srgb(color('b9c4c6'))[None], 1024, 0), thick[:, None]], -1)[None], 4, 0))

def sun():
    """Two pictures of the bubbles of hot gas (red and green), that come and go in turn. Blue is the dark spots (under .5) and the bright fields around them"""
    W, H = 2048, 1024; la, lo, p = grid(W, H); bend = np.stack([lumps(p, 9, s, 3) - .5 for s in (1, 2, 3)], -1); big = lumps(p, 2.6, 9, 4) - .5; layers = []
    for seed, size in ((26, 19), (71, 21)):
        q = p + bend * .055; c = sat(cells(q, size, seed) * 1.9); small = sat(cells(q, size * 2.3, seed + 5) * 1.9); layers.append(sat((.60 * c ** .8 + .26 * small ** .8 + .20 * lumps(p, 60, seed, 2)) * (1 + .75 * big)))
    # Spots come in pairs, and never close to the poles or on the equator. Around them the gas lies like iron filings around a magnet
    rough = lumps(p, 40, 32, 3); dark = np.zeros((H, W)); bright = np.zeros((H, W)); hair = np.zeros((H, W))
    for lo_, la_, size in ((-150, 17, 3.4), (-143, 14.5, 2.1), (-68, -14, 2.9), (-61.5, -17, 1.7), (12, 21, 2.2), (55, 12, 3.7), (63.5, 9, 2.4), (59, 15, 1.1), (128, -19, 2.6), (134, -21.5, 1.5)):
        x = ((lo - lo_ + 180) % 360 - 180) * np.cos(np.radians(la)); y = la - la_; d = np.hypot(x, y) / size; ray = .5 + .5 * np.sin(np.arctan2(y, x) * 17 + 9 * (rough - .5)); d = d * (.86 + .34 * rough)
        dark = np.maximum(dark, np.maximum(step(.78, .52, d), step(1.75, 1.25, d) * (.34 + .22 * ray))); hair = np.maximum(hair, np.exp(-((d - 2.5) / 1.1) ** 2) * ray)
        bright = np.maximum(bright, np.exp(-(np.hypot(x + 3, y * 1.5) / (size * 4.6)) ** 2))
    bright = sat(bright * step(.36, .64, .6 * lumps(p, 15, 33, 4) + .4 * rough) * 1.25 + hair * .22) * (1 - step(0, .2, dark)); save('Sun_Surface', np.stack([layers[0], layers[1], .5 - .5 * dark + .5 * bright], -1))
    # A picture that repeats, for the fire: soft noise twice, and hair
    N = 256; y, x = np.mgrid[0:N, 0:N] / N * 2 * np.pi; tube = lambda k: np.stack([np.cos(x), np.sin(x), np.cos(y), np.sin(y)], -1) * k
    def around(size, seed):
        a = noise(np.stack([np.cos(x) * size, np.sin(x) * size, np.cos(y) * size], -1) / 6.28 + 9, 1, seed); b = noise(np.stack([np.cos(x) * size + 40, np.sin(x) * size, np.sin(y) * size], -1) / 6.28 + 9, 1, seed + 3); return a * .5 + b * .5
    soft = sum(.55 ** o * around(5 * 2 ** o, 60 + o) for o in range(5)); soft2 = sum(.55 ** o * around(7 * 2 ** o, 80 + o) for o in range(5)); save('Sun_Fire', np.stack([even(soft), even(soft2), 0 * soft], -1))

if __name__ == '__main__':
    everything = dict(mercury=mercury, venus=venus, earth=earth, mars=mars, jupiter=jupiter, saturn=saturn, uranus=uranus, neptune=neptune, rings=rings, sun=sun)
    for name in sys.argv[1:] or everything: everything[name]()
