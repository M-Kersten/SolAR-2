"""The things at the places on the side: the iron rock that fell from space, and the shell that the parachute was packed in.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_sights.py -- WORK
It writes WORK/sights.npz, with the light shapes, and the pictures sights_color.ppm and sights_normal.ppm. Metres. z = up."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import ball, bake, bumps, log, make, material, rgb, save, simple, unwrap  # noqa: E402

WORK = sys.argv[sys.argv.index("--") + 1]
SIZE = 2048
bpy.ops.wm.read_factory_settings(use_empty=True)


def iron():
    """Falling through the air melted hollows in it, like thumbs in clay. The wind of Mars polished it since."""
    p, faces = ball(7)
    rng = np.random.default_rng(5)
    r = 1 + .16 * bumps(p, 1.5, 3, seed=2) + .05 * bumps(p, .5, 3, seed=5)
    deep = np.zeros(len(p))
    for count, wide, how in ((5, .62, .20), (34, .30, .075), (90, .17, .034)):
        aim = rng.normal(size=(count, 3))
        aim /= np.linalg.norm(aim, axis=1)[:, None]
        for a, w in zip(aim, wide * rng.uniform(.7, 1.25, count)):
            d = np.linalg.norm(p - a, axis=1) / w
            dent = np.clip(1 - d * d, 0, 1) ** .8
            r -= how * dent
            deep = np.maximum(deep, dent * how / .2)
    q = p * r[:, None] * [1.16, .86, .80]
    q[:, 2] = np.where(q[:, 2] < -.42, -.42 + (q[:, 2] + .42) * .3, q[:, 2]) + .42
    q += .006 * bumps(q, .16, 4, seed=8)[:, None] * p
    made, n = material("Iron")
    at = n.local()
    c = n.mix(n.step(n.noise(at, 2.2, 7, .6), .35, .65), rgb("6f7076"), rgb("a19c98"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(at, 9, 6, .65), .52, .72), .55), c, rgb("4b3a35"))
    c = n.mix(n.math("MULTIPLY", n.step(n.number("deep"), .10, .55), .7), c, rgb("7a4330"))  # Red dust stays in the hollows
    n.finish(c, .5, n.bump(n.noise(at, 60, 5, .6), .002))
    heavy = make("IronHeavy", q, faces, {"deep": deep})
    heavy.data.materials.append(made)
    return heavy, simple(heavy, 2600, 0, "Iron")


def shell():
    """The back half of the capsule. It was thrown off together with the parachute, and landed on its side."""
    outline = np.array([(2.25, 0), (2.25, .16), (2.20, .22), (1.68, 1.12), (1.62, 1.18), (1.16, 1.74), (1.12, 1.78), (1.08, 2.02), (1.0, 2.06), (.62, 2.08), (.60, 1.72), (0, 1.70),
                        (0, 1.62), (.70, 1.62), (1.02, 1.66), (1.56, 1.10), (2.10, .16), (2.14, 0), (2.25, 0)])
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(outline, axis=0).T))])
    t = np.unique(np.concatenate([np.linspace(0, along[-1], 420), along]))[:-1]
    r, z = np.interp(t, along, outline[:, 0]), np.interp(t, along, outline[:, 1])
    turns = 900
    a = np.arange(turns) / turns * 2 * np.pi
    rr, aa = np.meshgrid(r, a, indexing="ij")
    zz = np.repeat(z[:, None], turns, 1)
    outside = t < along[8]
    panel = np.minimum(np.abs(((a / (2 * np.pi) * 12) % 1) - .5) * 2 * np.pi / 12 * 2 * 1.8, 1)  # Seams between the tiles
    seam = np.where(outside[:, None], np.maximum(0, 1 - (1 - panel[None]) * 0 - panel[None] / .03), 0)
    for ring in (.62, 1.45):
        seam = np.maximum(seam, np.where(outside, np.clip(1 - np.abs(z - ring) / .018, 0, 1), 0)[:, None])
    rr = rr - .016 * seam
    p = np.stack([rr * np.sin(aa), rr * np.cos(aa), zz], -1).reshape(-1, 3)
    p += .012 * bumps(p, .8, 4, seed=3)[:, None] * np.stack([np.sin(aa), np.cos(aa), 0 * aa], -1).reshape(-1, 3)
    # It hit the ground here, so there is a dent, and a piece is gone
    d = np.linalg.norm(p - [0, -2.2, .1], axis=1)
    p[:, 1] += .42 * np.clip(1 - d / 1.3, 0, 1) ** 2
    p[:, 2] += .20 * np.clip(1 - d / .9, 0, 1) ** 1.5
    i, j = np.meshgrid(np.arange(len(t)), np.arange(turns), indexing="ij")
    k, m = (j + 1) % turns, (i + 1) % len(t)
    quads = np.stack([i * turns + j, m * turns + j, m * turns + k, i * turns + k], -1).reshape(-1, 4)
    numbers = {"seam": seam, "out": np.repeat(outside[:, None], turns, 1) * 1., "high": zz, "round": np.repeat(a[None], len(t), 0)}
    made, n = material("Shell")
    at = n.local()
    paint = n.mix(n.step(n.noise(at, 1.6, 7, .6), .3, .7), rgb("c9b79a"), rgb("e4d8c2"))
    burnt = n.noise(at, 2.6, 7, .66, (1, 1, .22))  # Streaks of the heat, from the edge to the top
    paint = n.mix(n.math("MULTIPLY", n.step(n.math("SUBTRACT", burnt, n.math("MULTIPLY", n.number("high"), .10)), .40, .62), .75), paint, rgb("5d4232"))
    paint = n.mix(n.math("MULTIPLY", n.number("seam"), .85), paint, rgb("3a2a22"))
    paint = n.mix(n.math("MULTIPLY", n.step(n.noise(at, .9, 8, .6), .5, .72), .5), paint, rgb("a4613f"))
    inside = n.mix(n.step(n.noise(at, 3, 7, .6), .35, .65), rgb("4c3a2c"), rgb("7d6146"))
    n.finish(n.mix(n.number("out"), inside, paint), .8, n.bump(n.noise(at, 34, 6, .6), .004))
    heavy = make("ShellHeavy", p, quads, numbers)
    heavy.data.materials.append(made)
    keep = np.unique(np.concatenate([np.searchsorted(t, along[:-1] - 1e-6), np.linspace(0, len(t) - 1, 30).astype(int)]))
    keep = keep[np.concatenate([[True], np.diff(t[keep]) > .02])]
    cols = np.arange(0, turns, 18)
    q = p.reshape(len(t), turns, 3)[keep][:, cols]
    rows, wide = q.shape[:2]
    i, j = np.meshgrid(np.arange(rows), np.arange(wide), indexing="ij")
    k, m = (j + 1) % wide, (i + 1) % rows
    light = make("Shell", q.reshape(-1, 3), np.stack([i * wide + j, m * wide + j, m * wide + k, i * wide + k], -1).reshape(-1, 4))
    return heavy, light


pairs = [iron(), shell()]
for cell, (_, light) in enumerate(pairs):
    unwrap(light, cell, 2)
    light.data.calc_loop_triangles()
    log(f"{light.name}: {len(light.data.loop_triangles)} triangles")
# Two cells of four: the picture is cut in half afterwards
color, normal, dark = bake(pairs, SIZE, .06)
half = SIZE // 2
save(f"{WORK}/sights_color.ppm", (color * (.25 + .75 * dark))[:half])
save(f"{WORK}/sights_normal.ppm", normal[:half], False)
out = {}
for _, light in pairs:
    mesh = light.data
    mesh.calc_loop_triangles()
    p = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", p)
    corners = np.array([t.loops[:] for t in mesh.loop_triangles]).ravel()
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)[corners]
    uv[:, 1] = uv[:, 1] * 2 - 1
    out |= {f"{light.name}_p": p.reshape(-1, 3), f"{light.name}_f": np.array([t.vertices[:] for t in mesh.loop_triangles]), f"{light.name}_u": uv}
np.savez(f"{WORK}/sights.npz", **out)
log("done")
