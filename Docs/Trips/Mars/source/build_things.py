"""Small things of the Mars trip, used and worn: the mug with water, the page of the passport, and the wheel of Curiosity that is the stamp.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_things.py -- OUT SIZE
It writes OUT/things.glb with things_color.ppm and things_normal.ppm. Metres.
   Mug    stands on z = 0, 9 cm high, handle to the right. The water is made by the page
   Page   .30 x .36 m, its front to -Y
   Wheel  the wheel of the stamp, axle along X, 11 cm across. Its tread has the holes that print J P L in Morse code
   Grip   the fork and the wooden handle of that stamp, upwards from the same axle"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import Nodes, bake, bumps, cycles, export, log, make, material, rgb, save, simple, unwrap  # noqa: E402,F401

OUT, SIZE = sys.argv[sys.argv.index("--") + 1:][:2]
SIZE = int(SIZE)
MORSE = ".--- .--. .-.."  # JPL


def turned(profile, sides=160, kind=None):
    """A line of (radius, height) turned around the upright axis."""
    p = np.array(profile, float)
    a = np.arange(sides) / sides * 2 * np.pi
    points = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], sides, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
    k = (j + 1) % sides
    return points, np.stack([i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j], -1).reshape(-1, 4)


def tube(line, width, thick, sides=20):
    """A bent strip, for the ear of the mug."""
    p = np.array(line, float)
    way = np.gradient(p, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    side = np.array([0, 1., 0])
    up = np.cross(way, side)
    a = np.arange(sides) / sides * 2 * np.pi
    c, s = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .6
    points = (p[:, None] + side * (c * width)[None, :, None] + up[:, None] * (s * thick)[None, :, None]).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(sides), indexing="ij")
    k = (j + 1) % sides
    return points, np.stack([i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j], -1).reshape(-1, 4)


def smoothline(points, n):
    t, p = np.linspace(0, len(points) - 1, n), np.array(points, float)
    return np.stack([np.interp(t, np.arange(len(p)), p[:, i]) for i in range(p.shape[1])], -1)


def join(*parts):
    points, faces, start = [], [], 0
    for p, f in parts:
        points.append(p)
        faces.append(f + start)
        start += len(p)
    return np.vstack(points), np.vstack(faces)


def mug():
    out = smoothline([(.0, .0), (.030, .0), (.0345, .0012), (.0375, .005), (.0382, .012), (.0386, .045), (.0392, .084), (.0402, .0875), (.0412, .0892), (.0410, .0908), (.0398, .0910), (.0384, .0893), (.0378, .084), (.0372, .045), (.0368, .012), (.0350, .0052), (.030, .0040), (.0, .0040)], 420)
    out[:, 0] += .0004 * np.sin(out[:, 1] * 260)
    cup = turned(out)
    a = np.linspace(-1.32, 1.32, 60)
    ear = tube(np.stack([.0270 + .0360 * np.cos(a) ** .8, 0 * a, .046 + .0275 * np.sin(a)], -1), .0068, .0021)
    p, f = join(cup, ear)
    p = p + .0006 * np.stack([bumps(p, .04, 3, seed=s) for s in (1, 2, 3)], -1)  # Dents
    inside = (np.hypot(p[:, 0], p[:, 1]) < .0379) & (p[:, 2] > .0035) & (p[:, 0] < .0379)
    return p, f, {"rim": np.clip((p[:, 2] - .0862) / .002, 0, 1), "inside": inside.astype(float)}


def page():
    w, h, r, t, n = .150, .180, .010, .0011, 300
    x, z = np.meshgrid(np.linspace(-w, w, n), np.linspace(-h, h, int(n * 1.2)))
    q = np.hypot(np.maximum(np.abs(x) - (w - r), 0), np.maximum(np.abs(z) - (h - r), 0))
    k = np.where(q > r, r / np.maximum(q, 1e-9), 1)  # Round corners
    x, z = (np.sign(x) * (np.minimum(np.abs(x), w - r) + np.maximum(np.abs(x) - (w - r), 0) * k), np.sign(z) * (np.minimum(np.abs(z), h - r) + np.maximum(np.abs(z) - (h - r), 0) * k))
    p = np.stack([x, 0 * x, z], -1).reshape(-1, 3)
    bend = .0030 * bumps(p, .22, 3, seed=4) + .0006 * bumps(p, .03, 3, seed=5)
    rows, cols = x.shape
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    f = np.stack([i * cols + j, i * cols + j + 1, (i + 1) * cols + j + 1, (i + 1) * cols + j], -1).reshape(-1, 4)
    front, back = p + [0, -t, 0], p + [0, t, 0]
    front[:, 1] += bend
    back[:, 1] += bend
    rim = np.concatenate([np.arange(cols), np.arange(1, rows) * cols + cols - 1, (rows - 1) * cols + np.arange(cols - 1)[::-1], np.arange(1, rows - 1)[::-1] * cols])
    s = np.stack([rim, np.roll(rim, -1), np.roll(rim, -1) + len(p), rim + len(p)], -1)[:, ::-1]
    return np.vstack([front, back]), np.vstack([f, f[:, ::-1] + len(p), s]), {"edge": np.tile(np.minimum(w - np.abs(x), h - np.abs(z)).ravel(), 2)}


def wheel():
    """Curiosity's wheels are thin aluminium with zigzag ribs. """
    r, half, turns, wide = .052, .042, 1800, 150
    a, x = np.meshgrid(np.arange(turns) / turns * 2 * np.pi, np.linspace(-half, half, wide))
    crown = r - .0035 * (np.abs(x) / half) ** 6
    count = 24
    zig = np.abs(((x / half * 1.5 + .5) % 1) - .5) * 2 - .5
    t = (a * count / (2 * np.pi) + zig * .42) % 1
    rib = np.clip((.075 - np.abs(t - .5)) / .035, 0, 1)
    high = crown + .0042 * rib
    holes = np.zeros(a.shape)
    code, place = [], 0.
    for sign in MORSE:  # Three rows of holes in the real wheel; here one row around, large enough to see
        if sign == " ":
            place += 1.4
            continue
        long = 2.3 if sign == "-" else .8
        code.append((place, place + long))
        place += long + .95
    unit = 2 * np.pi * .60 / place
    for s, e in code:
        s, e = s * unit - .9 * np.pi, e * unit - .9 * np.pi
        inside = np.minimum(np.minimum(a - np.pi - s, e - (a - np.pi)) * r, .0062 - np.abs(x))
        holes = np.maximum(holes, np.clip(inside / .0008, 0, 1))
    band = np.clip((.0098 - np.abs(x)) / .001, 0, 1) * ((a - np.pi > -.93 * np.pi) & (a - np.pi < -.27 * np.pi + .03))
    high = high - .0042 * rib * band - .0045 * holes
    p = np.stack([x, high * np.cos(a), high * np.sin(a)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(wide - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    tread = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)
    parts = [(p, tread)]
    for s in (-1, 1):  # The sides: a dish with a hub
        q, f = turned(smoothline([(.0488, half), (.046, half - .002), (.044, half - .010), (.018, half - .014), (.014, half - .008), (.013, half + .004), (.0001, half + .005)], 120), 200)
        q = q[:, [2, 0, 1]] * (s, 1, 1)
        parts.append((q, f if s > 0 else f[:, ::-1]))
    points, faces = join(*parts)
    return points, faces, {"low": np.concatenate([holes.ravel(), np.zeros(len(points) - turns * wide)])}


def grip():
    half = .042
    fork = [tube(smoothline([(s * (half + .007), 0, -.008), (s * (half + .007), 0, .055), (s * (half - .006), 0, .068), (0, 0, .070)], 60), .0065, .0022) for s in (-1, 1)]
    wood = turned(smoothline([(.0001, .068), (.010, .068), (.012, .071), (.0125, .078), (.0105, .086), (.012, .100), (.0155, .118), (.0165, .130), (.0135, .142), (.006, .147), (.0001, .1475)], 200), 120)
    points, faces = join(*fork, wood)
    return points, faces, {"wood": np.concatenate([np.zeros(len(points) - len(wood[0])), np.ones(len(wood[0]))])}


def skin(kind):
    made, n = material(kind)
    p = n.local()
    dirt, grit = n.noise(p, 34, 7, .62), n.noise(p, 420, 5, .6)
    if kind == "Mug":  # Cream enamel with a blue rim, and chips where the iron shows
        c = n.mix(n.step(dirt, .35, .8), rgb("ede2c8"), rgb("cdbb99"))
        c = n.mix(n.number("rim"), c, rgb("1d5a63"))
        chip = n.math("MULTIPLY", n.step(n.noise(p, 78, 4, .6), .69, .705), n.math("ADD", .5, n.number("rim")), True)
        edge = n.step(n.noise(p, 78, 4, .6), .655, .69)
        c = n.mix(n.math("MULTIPLY", edge, .5), c, rgb("8a5a3a"))
        c = n.mix(chip, c, rgb("2b2624"))
        rough = n.math("ADD", .24, n.math("MULTIPLY", n.math("ADD", chip, n.math("MULTIPLY", dirt, .3)), .55))
        up = n.bump(n.math("SUBTRACT", 1., chip), .0006)
    elif kind == "Page":
        c = n.mix(n.step(n.noise(p, 9, 7, .62), .3, .75), rgb("f0e0bd"), rgb("dcc393"))
        c = n.mix(n.math("MULTIPLY", n.step(grit, .52, .72), .16), c, rgb("9b7d52"))
        c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", n.number("edge"), n.math("MULTIPLY", n.noise(p, 40, 6, .6), .016)), .017, .006), .6), c, rgb("a5803f"))
        rough, up = .9, n.bump(grit, .0002)
    else:
        wood = n.number("wood")
        c = n.mix(n.step(dirt, .3, .75), rgb("b9b6b0"), rgb("86817b"))
        c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 60, 6, .65), .48, .66), .7), c, rgb("a5603c"))  # Dust of Mars
        c = n.mix(n.number("low"), c, rgb("3a2a22"))
        lines = n.noise(p, 60, 6, .6, (1, 1, .08))
        c = n.mix(wood, c, n.mix(n.step(lines, .3, .7), rgb("6b3d22"), rgb("a8683c")))
        rough, up = n.math("ADD", .42, n.math("MULTIPLY", dirt, .4)), n.bump(grit, .0002)
    n.finish(c, rough, up)
    return made


bpy.ops.wm.read_factory_settings(use_empty=True)
pairs = []
for i, (name, how, faces) in enumerate((("Mug", mug, 3400), ("Page", page, 900), ("Wheel", wheel, 9000), ("Grip", grip, 2200))):
    points, corners, numbers = how()
    heavy = make("Heavy" + name, points, corners, numbers)
    heavy.data.materials.append(skin(name))
    light = simple(heavy, faces, 0, name)
    unwrap(light, i, 2, 60, .006)
    pairs.append((heavy, light))
    log(f"{name}: {len(corners)} faces, light {len(light.data.polygons)}")
colour, normal, dark = bake(pairs, SIZE, .0025)
save(f"{OUT}/things_color.ppm", colour * (.45 + .55 * np.clip(dark, 0, 1)))
save(f"{OUT}/things_normal.ppm", normal, False)
for heavy, light in pairs:
    light.name = light.data.name = heavy.name[5:]
export(f"{OUT}/things.glb", [light for _, light in pairs])
log("done")
