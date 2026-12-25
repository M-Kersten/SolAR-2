"""The nine stones of the game, and the loose rocks that lie around.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_stones.py -- stones|rocks OUT SIZE
It writes OUT/stones.glb with stones_color.ppm and stones_normal.ppm (or rocks...). In metres, standing on z = 0."""
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import SOURCE, ball, bake, bumps, export, gale, log, make, material, rgb, save, simple, unwrap  # noqa: E402,F401

WHAT, OUT, SIZE = sys.argv[sys.argv.index("--") + 1:][:3]
SIZE = int(SIZE)
smooth = gale.smooth
FINE, FINE_FACES = ball(7)
COARSE, COARSE_FACES = ball(4)
BIG = (170, .026, .072)  # Downstream the question is about the shape of the pebbles, so you must see it from 3 metres. Real ones: up to 4 cm


def sliced(points, rng, cuts, low, high, soft=0.):
    """A ball with slices cut off is a broken stone. soft: how much the edges are worn down by rolling."""
    normals = rng.normal(size=(cuts, 3))
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    p = points.copy()
    for normal, reach in zip(normals, rng.uniform(low, high, cuts)):
        over = p @ normal - reach
        p -= np.where(over > 0, over, 0)[:, None] * normal
    return p * (1 - soft) + points * soft * .82


def block(seed, half, cuts=9):
    rng = np.random.default_rng(seed)
    d = FINE
    box = d / (np.abs(d) ** 5).sum(1)[:, None] ** (1 / 5)  # Between a ball and a box
    p = sliced(box, rng, cuts, .80, 1.1)
    p = p * (1 + .10 * bumps(p, .9, 4, seed=seed))[:, None]
    return p * half, rng


def layers(p, seed, tilt, turn, thick, deep, seams):
    """Thin plates on top of each other. Soft ones wear away faster, so hard ones stick out."""
    way = np.array([np.sin(tilt) * np.cos(turn), np.sin(tilt) * np.sin(turn), np.cos(tilt)])
    t = p @ way + .018 * bumps(p, .5, 3, seed=seed + 1)
    zero = np.zeros(len(p)) + .37
    edge = np.zeros(len(p))
    for scale, amount in ((thick * 3.1, .42), (thick, .38), (thick * .43, .20)):
        edge += amount * np.tanh(3.2 * gale.grad(t / scale, zero + p @ np.array([.9, .7, 0]) * .5, seed + int(scale * 900)))
    cracks = smooth(.35, .75, bumps(p * np.array([1, 1, .35]), .28, 3, ridged=True, seed=seed + 4)) * seams
    side = np.linalg.norm(p[:, :2], axis=1) + 1e-6
    out = p.copy()
    flat = np.clip(1 - np.abs(p @ way) / np.linalg.norm(p, axis=1), 0, 1) ** .6  # Only at the sides you see the edges of the plates
    push = deep * edge * flat - .02 * cracks
    out[:, :2] += p[:, :2] / side[:, None] * push[:, None]
    out[:, 2] += .006 * bumps(p, .08, 4, seed=seed + 5)
    return out, t, edge


def lava(seed, half):
    p, rng = block(seed, half, 12)
    p += p / np.linalg.norm(p, axis=1)[:, None] * (.012 * bumps(p, .12, 4, seed=seed))[:, None]
    away = p / np.linalg.norm(p, axis=1)[:, None]
    hole = np.zeros(len(p))
    pick = rng.integers(0, len(p), 520)
    size = .010 + .034 * rng.random(520) ** 2.6  # Bubbles of gas
    for centre, r in zip(p[pick], size):
        d = np.linalg.norm(p - centre, axis=1)
        hole = np.maximum(hole, np.sqrt(np.maximum(0, r * r - d * d)) * 1.15)
    p = p - away * hole[:, None]
    return p, FINE_FACES, {"kind": np.zeros(len(p)), "own": np.zeros(len(p)), "deep": np.clip(hole / .02, 0, 1)}


def pebbles(seed, half, soft, count=300, small=.017, large=.056):
    """Loose stones of a river, stuck together again. soft: 0 = just broken off, 1 = rolled very far. small, large: radius in metres."""
    p, rng = block(seed, half, 7)
    away = p / np.linalg.norm(p, axis=1)[:, None]
    p = p + away * (.010 * bumps(p, .06, 4, seed=seed))[:, None] - away * .012
    points, faces, own, kind = [p], [FINE_FACES], [np.zeros(len(p))], [np.zeros(len(p))]
    spots, sizes = [], []
    start = len(p)
    goal = np.sort(small + (large - small) * rng.random(count * 9) ** 1.9)[::-1]
    for r in goal:  # Big ones first, small ones in between
        c = p[rng.integers(len(p))]
        if spots and (np.linalg.norm(np.array(spots) - c, axis=1) < (np.array(sizes) + r) * .84).any():
            continue
        spots.append(c)
        sizes.append(r)
        if len(spots) == count:
            break
    for c, r in zip(spots, sizes):
        if soft > .9:
            q = COARSE * (1 + .05 * bumps(COARSE, 1.6, 2, seed=int(rng.integers(90))))[:, None]
            q = sliced(q, rng, 3, .86, .97, .35)
        else:
            q = sliced(COARSE, rng, 8 if soft < .3 else 9, .34 if soft < .3 else .52, .66 if soft < .3 else .80, soft)  # Few cuts give big flat sides
            q = q * (1 + (.012 if soft < .3 else .03) * bumps(COARSE, .5, 3, seed=int(rng.integers(90))))[:, None] * (1.22 if soft < .3 else 1.06)
        q = q * r * (rng.uniform(.95, 1.35), rng.uniform(.8, 1.05), rng.uniform(.62, .85))
        a, b, cc = np.linalg.qr(rng.normal(size=(3, 3)))[0]
        n = c / np.linalg.norm(c)
        q = q @ np.stack([a, b, cc]) + c + n * r * .16
        points.append(q)
        faces.append(COARSE_FACES + start)
        start += len(q)
        own.append(np.full(len(q), .05 + .95 * rng.random()))
        kind.append(np.ones(len(q)))
    total = sum(map(len, points))
    return np.vstack(points), np.vstack(faces), {"kind": np.concatenate(kind), "own": np.concatenate(own), "deep": np.zeros(total)}


def dune(seed, half):
    p, _ = block(seed, half, 6)
    # Slanting: made by the wind. Every new dune cut off the top of the one below it, so there are three sets of layers
    level = (p[:, 2] + .012 * bumps(p, .4, 3, seed=seed + 8) + .05 * p[:, 0]) / .165 + .62
    sets = [layers(p, seed + i, tilt, .25 + np.pi, .030, .030, .5) for i, tilt in enumerate((.42, .56, .36))]
    which = np.clip(np.floor(level), -1, 1).astype(int) + 1
    q, t, edge = (np.choose(which[:, None] if a.ndim == 2 else which, [a, b, c]) for a, b, c in zip(*sets))
    seam = np.exp(-((np.abs(level - np.round(level)) * .165 / .0045) ** 2)) * (np.abs(np.round(level) - .5) < 1)
    q[:, :2] *= (1 - .035 * seam)[:, None]
    return q, FINE_FACES, {"kind": np.zeros(len(p)), "own": t + which * 3.7, "deep": np.clip(np.maximum(-edge, seam), 0, 1)}


def mud(seed, half):
    p, _ = block(seed, half, 5)
    p, t, edge = layers(p, seed, .035, 1., .017, .022, 1.)  # Flat and thin: mud that sank down in still water
    return p, FINE_FACES, {"kind": np.zeros(len(p)), "own": t, "deep": np.clip(-edge, 0, 1)}


def skin(name):
    made, n = material(name)
    p, own, kind, deep = n.local(), n.number("own"), n.number("kind"), n.number("deep")
    grit, dirt = n.noise(p, 95, 6, .65), n.noise(p, 9, 7, .6)
    if name == "lava":
        c = n.mix(n.step(dirt, .3, .7), rgb("3a3735"), rgb("5c5653"))
        c = n.mix(n.math("MULTIPLY", n.step(grit, .52, .7), .4), c, rgb("77706b"))
        c = n.mix(n.math("MULTIPLY", deep, .6), c, rgb("241f1d"))
        up = n.bump(grit, .004)
    elif name == "pebbles":
        bed = n.mix(n.step(dirt, .3, .7), rgb("a98a6d"), rgb("c4a888"))
        bed = n.mix(n.math("MULTIPLY", n.step(grit, .5, .7), .45), bed, rgb("7c6350"))
        ramp = n.add("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        tones = ("6d6763", "8c837b", "93604a", "bfb3a5", "574f4b", "a98566", "7a7a7b", "7d5140", "b5a28c")
        steps = ramp.color_ramp.elements
        while len(steps) < len(tones):
            steps.new(.5)
        for i, tone in enumerate(tones):
            steps[i].position, steps[i].color = .05 + i * .95 / len(tones), (*rgb(tone), 1)
        n.put(ramp.inputs[0], own)
        stone = n.mix(n.math("MULTIPLY", n.step(dirt, .30, .75), .45), ramp.outputs[0], rgb("a08672"))
        stone = n.mix(n.math("MULTIPLY", n.step(grit, .55, .72), .25), stone, rgb("4b4441"))
        c = n.mix(kind, bed, stone)
        up = n.bump(grit, .0025)
    else:
        lines = n.add("ShaderNodeTexNoise", noise_dimensions="1D")
        n.put(lines.inputs["W"], own)
        lines.inputs["Scale"].default_value, lines.inputs["Detail"].default_value = (46, 7) if name == "dune" else (62, 5)
        lines = lines.outputs["Fac"]
        if name == "dune":
            c = n.mix(n.step(lines, .34, .66), rgb("a27355"), rgb("cba384"))
            c = n.mix(n.math("MULTIPLY", n.step(dirt, .4, .75), .35), c, rgb("b58d72"))
            c = n.mix(n.math("MULTIPLY", deep, .6), c, rgb("74503d"))
        else:
            c = n.mix(n.step(lines, .36, .64), rgb("857c74"), rgb("b7aca0"))
            c = n.mix(n.math("MULTIPLY", n.step(dirt, .45, .75), .45), c, rgb("a5765a"))
            c = n.mix(n.math("MULTIPLY", deep, .55), c, rgb("5b5049"))
        c = n.mix(n.math("MULTIPLY", n.step(grit, .54, .72), .22), c, rgb("5c4031"))
        up = n.bump(grit, .003)
    n.finish(c, .93, up)
    return made


def field_rock(seed, soft):
    rng = np.random.default_rng(seed)
    p = FINE.copy()
    if soft > .8:
        p = sliced(p * (1 + .10 * bumps(p, 1.5, 3, seed=seed))[:, None], rng, 4, .8, .95, .45)
        p = p * (1 + .012 * bumps(p, .25, 4, seed=seed))[:, None] * (rng.uniform(.95, 1.25), rng.uniform(.8, 1), rng.uniform(.55, .75))
    else:
        p = sliced(p, rng, 15, .52, .9)
        p = p * (1 + .10 * bumps(p, 1.2, 5, seed=seed) + .03 * bumps(p, .2, 5, seed=seed + 1))[:, None] * (rng.uniform(.9, 1.3), rng.uniform(.75, 1.05), rng.uniform(.55, .85))
    return p, FINE_FACES, {"own": np.full(len(p), rng.random())}


def field_skin():
    made, n = material("rock")
    p, own = n.local(), n.number("own")
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    c = n.mix(n.step(dirt, .3, .7), rgb("5a3f33"), rgb("936a52"))
    c = n.mix(n.math("MULTIPLY", own, .4), c, rgb("6a625d"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .45), c, rgb("3f2b22"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .85, 1.25)
    c = n.mix(n.math("MULTIPLY", dust, .75), c, rgb("ab6e4b"))
    n.finish(c, .92, n.bump(grit, .010, n.bump(dirt, .05)))
    return made


bpy.ops.wm.read_factory_settings(use_empty=True)
pairs = []
if WHAT == "stones":
    wide = np.array([.40, .31, .27])
    todo = {  # Stop, place from left to right. The three of one stop have about the same size, so size does not give it away
        "stream_0": ("lava", lava, (3, wide * (1, 1, 1.05))), "stream_1": ("dune", dune, (14, wide * (1.02, 1, 1))), "stream_2": ("pebbles", pebbles, (25, wide, .95)),
        "downstream_0": ("pebbles", pebbles, (36, wide * (1.03, 1, .95), 1., *BIG)), "downstream_1": ("pebbles", pebbles, (47, wide, 0., *BIG)), "downstream_2": ("pebbles", pebbles, (58, wide * (.98, 1, 1.03), .45, *BIG)),
        "lake_0": ("dune", dune, (69, wide * (.98, 1, 1.05))), "lake_1": ("mud", mud, (71, wide * (1.08, 1.05, .92))), "lake_2": ("pebbles", pebbles, (82, wide * (1, 1, .97), .95))}
    skins = {k: skin(k) for k in ("lava", "dune", "pebbles", "mud")}
    for i, (name, (look, how, more)) in enumerate(todo.items()):
        points, faces, numbers = how(*more)
        points[:, 2] -= points[:len(FINE), 2].min() * .72  # It lies a bit in the ground
        heavy = make("Heavy" + name, points, faces, numbers)
        heavy.data.materials.append(skins[look])
        light = simple(heavy, 6000 if look == "pebbles" else 2600, .009 if look == "pebbles" else .016, name, -.03, 3)
        unwrap(light, i, 3)
        pairs.append((heavy, light))
        log(f"{name}: {len(faces)} faces, light {len(light.data.polygons)}")
    reach = .035
else:
    look = field_skin()
    for i in range(9):
        soft = i >= 5
        heavy = make(f"Heavy{i}", *field_rock(200 + i, .9 if soft else 0.))
        heavy.data.materials.append(look)
        light = simple(heavy, 420, 0, f"{'round' if soft else 'sharp'}_{i - 5 if soft else i}")
        unwrap(light, i, 3)
        pairs.append((heavy, light))
    reach = .10
colour, normal, dark = bake(pairs, SIZE, reach)
save(f"{OUT}/{WHAT}_color.ppm", colour * (.35 + .65 * np.clip(dark, 0, 1)))
save(f"{OUT}/{WHAT}_normal.ppm", normal, False)
export(f"{OUT}/{WHAT}.glb", [light for _, light in pairs])
log("done")
