"""Makes the light versions of the crater for the game on the headset, from the same land as the page (gale.py).
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_unity.py -- WORK OUT
WORK has rocks.glb, stones.glb, buttes.glb, things.glb, tower.npz, parachute.npz and sights.npz. It writes OUT/Mars_Land.fbx,
OUT/Mars_Sights.fbx (what stands at the places on the side), OUT/River_Things.fbx, OUT/River_Stones.fbx,
OUT/heights.bin (for the ground that nobody sees, but that the game asks how high it is) and OUT/place.json.
In Unity: x = right, y = up, z = ahead."""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import gale, log, only  # noqa: E402

WORK, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
FINE = 6      # Points for every metre of the sharp ground around a stop
CHUNK = 40    # The big sheet in pieces of 40 x 40 m, so the headset skips what is behind the player
NEAR, SMALL = 9, .011  # Rocks: how near a stop they are detailed, and what is too small to see (its size for every metre away)


def make(name, points, faces, uv=None, uv2=None):
    """points: x = right, y = ahead, z = up. uv: for every point"""
    faces = np.asarray(faces)
    used, faces = np.unique(faces, return_inverse=True)
    faces = faces.reshape(-1, 3)
    points = np.asarray(points, np.float32)[used]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], faces.tolist())
    for label, values in (("UVMap", uv), ("More", uv2)):
        if values is not None:
            corners = np.asarray(values, np.float32)[used][faces.ravel()]
            mesh.uv_layers.new(name=label).data.foreach_set("uv", corners.ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.update()
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def size(made):
    made.data.calc_loop_triangles()
    return len(made.data.loop_triangles)


def flat(rows, columns, keep=None):
    faces = gale.sheet_faces(rows, columns, keep)
    return faces[:, [0, 1, 2]]


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            o.data.transform(o.matrix_world)
            o.parent = None
            o.matrix_world.identity()
            o.data.materials.clear()
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return {o.name: o for o in bpy.data.objects if o not in before}


def less(made, faces):
    """A simpler copy of a shape, with the same skin."""
    copy = made.copy()
    copy.data = made.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    cut = copy.modifiers.new("Less", "DECIMATE")
    cut.ratio = min(1, faces / size(made))
    copy.data = bpy.data.meshes.new_from_object(copy.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    copy.modifiers.clear()
    return copy


def raw(made):
    """Points, normals, corners and skin of a shape, for corner after corner."""
    mesh = made.data
    mesh.calc_loop_triangles()
    loops = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    where = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", where)
    p, uv = np.empty(len(mesh.vertices) * 3, np.float32), np.empty(len(mesh.loops) * 2, np.float32)
    mesh.vertices.foreach_get("co", p)
    mesh.uv_layers[0].data.foreach_get("uv", uv)
    return p.reshape(-1, 3), where[loops].reshape(-1, 3), uv.reshape(-1, 2)[loops]


def join(name, parts):
    """Many shapes in one: (points, faces, uv of every corner, number of every corner)."""
    points, faces, uv, more, start = [], [], [], [], 0
    for p, f, u, m in parts:
        points.append(p)
        faces.append(f + start)
        uv.append(u)
        more.append(np.repeat([[m, 0]], len(u), 0))
        start += len(p)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(np.vstack(points).tolist(), [], np.vstack(faces).tolist())
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.vstack(uv).astype(np.float32).ravel())
    mesh.uv_layers.new(name="More").data.foreach_set("uv", np.vstack(more).astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.update()
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def write(name, objects):
    for o in objects:
        o.data.name = o.name
        log(f"{o.name}: {size(o)} triangles")
    log(f"{name}: {sum(size(o) for o in objects)} triangles")
    only(*objects)
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{name}.fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")


# --- Ground ------------------------------------------------------------------------------------------------------------
def ground():
    out = []
    n, xs, ys, table = gale.big_sheet()
    points = np.stack([xs, ys, table], -1).reshape(-1, 3)
    free = np.ones((n - 1, n - 1), bool)
    for stop in [k for k in gale.PLACES if k != "lookout"]:
        cx, cy = gale.corner(stop)
        i, j = int(cx - xs[0, 0]), int(cy - ys[0, 0])
        mine = np.zeros_like(free)
        mine[j:j + gale.PATCH, i:i + gale.PATCH] = True
        free &= ~mine
        out.append(make(f"Coarse_{stop}", points, flat(n, n, mine)))
        m = gale.PATCH * FINE + 1
        px, py = np.meshgrid(cx + np.arange(m) / FINE, cy + np.arange(m) / FINE)
        z, level = gale.height(px, py)[0], gale.coarse(px, py, table)
        edge = np.minimum.reduce([px - cx, py - cy, cx + gale.PATCH - px, cy + gale.PATCH - py])
        z = level + (z - level) * gale.smooth(0, 1.6, edge)
        out.append(make(f"Fine_{stop}", np.stack([px, py, z], -1).reshape(-1, 3), flat(m, m)))
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1))
    for a in range(0, n - 1, CHUNK):
        for b in range(0, n - 1, CHUNK):
            keep = free & (i // CHUNK == a // CHUNK) & (j // CHUNK == b // CHUNK)
            if keep.any():
                out.append(make(f"Sheet_{a // CHUNK}{b // CHUNK}", points, flat(n, n, keep)))
    out += tower()
    # Around it the rest of the crater. It starts as a square, against the edge of the sheet, and ends as a circle
    turns, rows = 160, 34
    a = np.arange(turns) / turns * 2 * np.pi
    edge = gale.HALF / np.maximum(np.abs(np.sin(a)), np.abs(np.cos(a)))
    away = edge * (gale.FAR / edge) ** np.linspace(0, 1, rows)[:, None]
    away = np.vstack([edge * .96, away])
    fx, fy = gale.MIDDLE[0] + away * np.sin(a), gale.MIDDLE[1] + away * np.cos(a)
    fz = gale.height(fx, fy, False)[0]
    fz[0] -= 1  # A bit of it goes under the sheet, so there is no crack
    out.append(make("Far", np.stack([fx, fy, fz], -1).reshape(-1, 3), gale.sheet_faces(rows + 1, turns, None, True)))
    return out


def tower_top(data):
    """The points of the top of the high rock, with the slabs and the sand on it."""
    p = data["fine_p"].copy()
    p[:, 2] += gale.cap_detail(p[:, 0], p[:, 1])[0] * gale.smooth(1, .8, gale.cap(p[:, 0], p[:, 1])[1])
    return p


def tower():
    """The high rock. Its top is seen from up there, and gets the picture from above. Its wall has a skin."""
    data = np.load(f"{WORK}/tower.npz")
    out = []
    for name, part in (("Fine_lookout", "fine"), ("Coarse_lookout", "coarse"), ("Tower", "wall")):
        p, f, uv = (data[f"{part}_{k}"] for k in "pfu")
        if part == "fine":
            p = tower_top(data)
        out.append(join(name, [(p, f, uv, 1.)]))
    return out


def water():
    """The skin of the water is where it is: how high the ground is there, and how far along the river (or from the player)."""
    pick = np.arange(int(np.argmin(np.abs(gale.ALONG - 95))), gale.RIVER_END, 2)
    p, way = gale.LINE[pick], np.gradient(gale.LINE, axis=0)[pick]
    way /= np.hypot(*way.T)[:, None]
    across = np.linspace(-6, 6, 25)
    rx, ry = p[:, :1] + way[:, 1:] * across, p[:, 1:] - way[:, :1] * across
    level = np.maximum(gale.bed(gale.ALONG[pick]) + gale.DEEP, gale.LAKE)[:, None] + 0 * rx
    rz = gale.height(rx, ry, False)[0]
    river = make("River", np.stack([rx, ry, level], -1).reshape(-1, 3), flat(len(pick), 25), np.stack([rz, np.repeat(gale.ALONG[pick, None], 25, 1)], -1).reshape(-1, 2))
    ring = np.concatenate([[0], np.linspace(.8, 26, 34), np.exp(np.linspace(math.log(28), math.log(gale.FAR * .96), 26))])
    turns, (sx, sy, _) = 110, gale.STOPS["lake"]
    a = np.arange(turns) / turns * 2 * np.pi
    lx, ly = sx + np.outer(ring, np.sin(a)), sy + np.outer(ring, np.cos(a))
    lz = gale.height(lx, ly, False)[0]
    faces = gale.sheet_faces(len(ring), turns, None, True)
    faces = faces[(lz < gale.LAKE + .25).ravel()[faces].any(1)]
    lake = make("Lake", np.stack([lx, ly, 0 * lx + gale.LAKE], -1).reshape(-1, 3), faces, np.stack([lz, np.hypot(lx - sx, ly - sy)], -1).reshape(-1, 2))
    for sheet in (river, lake):  # Its front is up
        sheet.data.update()
        if sum(f.normal.z for f in sheet.data.polygons) < 0:
            sheet.data.flip_normals()
    return [river, lake]


# --- Rocks -------------------------------------------------------------------------------------------------------------
def rocks():
    shapes = load(f"{WORK}/rocks.glb")
    names = [f"sharp_{i}" for i in range(5)] + [f"round_{i}" for i in range(4)]
    kinds = {detail: [raw(less(shapes[n], faces)) for n in names] for detail, faces in (("near", 220), ("far", 60), ("tiny", 20))}
    parts = {stop: [] for stop in gale.PLACES}
    count = {k: 0 for k in kinds}
    for x, y, z, s, turn, tip, kind, light in gale.rocks():
        away = {stop: math.hypot(x - sx, y - sy) for stop, (sx, sy, _) in gale.PLACES.items() if stop != "lookout" or z > 10}  # From the high rock, the ground is far away
        stop = min(away, key=away.get)
        seen = s / away[stop]
        detail = "near" if away[stop] < NEAR and seen > .03 or seen > .10 else "far" if seen > .02 else "tiny"
        count[detail] += 1
        p, f, uv = kinds[detail][int(kind)]
        # As in the page, where y is up: first lean over, then turn, both the other way around than here
        a, b = -tip, turn
        q = np.stack([p[:, 0], p[:, 2], -p[:, 1]], -1) @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]).T * s
        parts[stop].append((np.stack([q[:, 0] + x, -q[:, 2] + y, q[:, 1] + z], -1), f, uv, light))
    log(f"rocks: {count}")
    p, f, uv = raw(less(shapes["sharp_2"], 420))  # The one that stands on the high rock
    bx, by, high = gale.BALANCED
    p = (p - (p.min(0) + p.max(0)) / 2) / np.ptp(p, axis=0)
    p = np.stack([p[:, 1] * 2.3, p[:, 2] * 2.5, p[:, 0] * 2 * high], -1) * (1 + .55 * np.clip(p[:, 0:1] + .1, -.5, .5))
    p = p @ np.array([[.985, 0, .17], [0, 1, 0], [-.17, 0, .985]])
    p[:, 2] += gale.stand(bx, by) - p[:, 2].min() - .12
    parts["lookout"].append((p + [bx, by, 0], f, uv, 1.05))
    out = [join(f"Rocks_{stop}", some) for stop, some in parts.items()]
    # A flat boulder where the mug stands on
    p, f, uv = raw(shapes["sharp_1"])
    p = p * [.30, .24, .62] / np.abs(p).max(0)
    p[:, 2] = np.minimum(p[:, 2], .33 + .012 * np.sin(p[:, 0] * 23) * np.cos(p[:, 1] * 19))
    p[:, 2] -= p[:, 2].max()  # Its top is at 0
    return out, join("Boulder", [(p, f, uv, 1.)])


def buttes():
    shapes = load(f"{WORK}/buttes.glb")
    return join("Buttes", [(*raw(less(shapes[n], 1100)), 1.) for n in sorted(shapes)])


def devil():
    """A twister of dust: a round sheet that is wider at the top, one metre high and wide."""
    rows, turns = 13, 28
    u, a = np.linspace(0, 1, rows), np.linspace(0, 2 * np.pi, turns + 1)
    r = .28 + .72 * u
    p = np.stack([np.outer(r, np.sin(a)), np.outer(r, np.cos(a)), np.outer(u, 1 + 0 * a)], -1).reshape(-1, 3)
    return make("Twister", p, flat(rows, turns + 1), np.stack([np.outer(1 + 0 * u, a / 2 / np.pi), np.outer(u, 1 + 0 * a)], -1).reshape(-1, 2))


def paper():
    """What Curiosity says comes out on a strip of paper, that is still a bit rolled up. Its front is to the player. Its lower edge is at 0."""
    x, y = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(0, .46, 11))
    v = y / .23 - 1
    p = np.stack([x, -(.035 * v ** 3 - .012 * np.cos(x * 3)), y], -1).reshape(-1, 3)
    return make("Paper", p, flat(11, 9), np.stack([x + .5, y / .46], -1).reshape(-1, 2))


def sights():
    """Around their own places on the ground, so the game can move and show them."""
    data, chute = np.load(f"{WORK}/sights.npz"), np.load(f"{WORK}/parachute.npz")
    out = [join("Iron", [(data["Iron_p"], data["Iron_f"], data["Iron_u"], 1.)])]
    x, y = gale.SHELL[:2]
    out.append(join("Shell", [(gale.leaning(data["Shell_p"]) - [x, y, gale.at(x, y)], data["Shell_f"], data["Shell_u"], 1.)]))
    out.append(join("Boulders", [(chute[f"rock{i}_p"], chute[f"rock{i}_f"], chute[f"rock{i}_u"], v) for i, v in enumerate((1.02, .94, .98))]))
    # Stones to throw, with their middle at 0
    shapes = {n: o for n, o in bpy.data.objects.items() if n.startswith(("sharp_", "round_"))}
    for i, (name, size) in enumerate((("sharp_0", .21), ("round_1", .19), ("sharp_4", .2))):
        p, f, uv = raw(less(shapes[name], 160))
        p = p - (p.min(0) + p.max(0)) / 2
        out.append(join(f"Throw_{i}", [(p / np.abs(p).max() * size, f, uv, 1.12)]))
    # Of every point of the cloth: how far it goes in the wind, how loose it hangs, and the direction of its front then
    turns, rings = int(chute["turns"]), chute["rings"]
    round_ = lambda v: (lambda a: np.concatenate([a, a[:, :1]], 1).reshape(-1, *v.shape[1:]))(v.reshape(len(rings), turns, *v.shape[1:]))
    rest, blown, loose = round_(chute["rest"]), round_(chute["blown"]), round_(chute["loose"])
    n = turns + 1
    q = chute["quads"]
    q = q[:, :1] // turns * n + q[:, :1] % turns + np.array([[0, 1, n + 1, n]])
    faces = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])

    def front(p):
        side = np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]])
        total = np.zeros_like(p)
        for k in range(3):
            np.add.at(total, faces[:, k], side)
        seam = np.arange(len(rings)) * n
        total[seam] = total[seam + turns] = total[seam] + total[seam + turns]
        return total / np.maximum(np.linalg.norm(total, axis=1), 1e-9)[:, None]
    uv = np.stack([np.tile(np.arange(n) / turns, len(rings)), np.repeat(rings / rings[-1], n)], -1)
    way, then = blown - rest, front(blown)
    cloth = make("Chute", rest, faces, uv, np.stack([way[:, 0], way[:, 2]], -1))  # In Unity up is Y
    for label, values in (("Third", np.stack([way[:, 1], loose], -1)), ("Fourth", then[:, [0, 2]]), ("Fifth", np.stack([then[:, 1], loose], -1))):
        where = np.empty(len(cloth.data.loops), np.int32)
        cloth.data.loops.foreach_get("vertex_index", where)
        cloth.data.uv_layers.new(name=label).data.foreach_set("uv", np.asarray(values, np.float32)[where].ravel())
    assert len(cloth.data.vertices) == len(rest)  # Every point is used, so they are still in the same order
    return out + [cloth]


def heights():
    n = 1025
    line = np.arange(n) / (n - 1) * 2 * gale.HALF - gale.HALF
    rows = []
    for part in np.array_split(line, 24):
        xs, ys = np.meshgrid(gale.MIDDLE[0] + line, gale.MIDDLE[1] + part)
        rows.append(gale.height(xs, ys)[0])
    z = np.vstack(rows).astype("<f4")
    # On the high rock it is as high as what the player sees there, or things sink into it
    data, step = np.load(f"{WORK}/tower.npz"), line[1] - line[0]
    top = tower_top(data) - [*(np.array(gale.MIDDLE) - gale.HALF), 0]
    for a, b, c in top[data["fine_f"]]:
        low, high = np.ceil(np.minimum(np.minimum(a, b), c)[:2] / step).astype(int), np.floor(np.maximum(np.maximum(a, b), c)[:2] / step).astype(int)
        turn = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if (high < low).any() or abs(turn) < 1e-9:
            continue
        x, y = np.meshgrid(np.arange(low[0], high[0] + 1), np.arange(low[1], high[1] + 1))
        px, py = x * step - a[0], y * step - a[1]
        u, v = (px * (c[1] - a[1]) - (c[0] - a[0]) * py) / turn, ((b[0] - a[0]) * py - px * (b[1] - a[1])) / turn
        on = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z[y[on], x[on]] = (a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2]))[on]
    z.tofile(f"{OUT}/heights.bin")
    log(f"heights from {z.min():.2f} to {z.max():.2f}")


def place():
    def there(q):
        return [round(v, 3) for v in (q[0], gale.at(*q), q[1])]
    out = {"lake": gale.LAKE, "river": [95, round(float(gale.ALONG[gale.RIVER_END]), 2)], "middle": gale.MIDDLE, "half": gale.HALF, "patch": gale.PATCH, "far": gale.FAR, "stops": []}
    out["iron"], out["parachute"], out["devil"], out["shell"] = there(gale.IRON), there(gale.PARACHUTE), there(gale.DEVIL), there(gale.SHELL[:2])
    out["tower"] = [gale.LOOKOUT[0], round(gale.stand(*gale.LOOKOUT[:2]), 3), gale.LOOKOUT[1]]
    for stop, (x, y, way) in gale.PLACES.items():
        here = {"name": stop, "at": [x, round(gale.stand(x, y), 3) if stop == "lookout" else there((x, y))[1], y], "way": way, "corner": gale.corner(stop),
                "patch": gale.WIDE.get(stop, gale.PATCH), "along": gale.STOP_ALONG.get(stop, 9999), "stones": [], "turns": []}
        if stop in gale.STOPS and stop != "base":
            here["stones"] = [there(gale.spot(stop, *s)) for s in gale.STONES]
            here["turns"] = [way + s[0] for s in gale.STONES]
            here["rover"] = there(gale.spot(stop, *gale.ROVER))
        out["stops"].append(here)
    with open(f"{OUT}/place.json", "w") as f:
        json.dump(out, f, indent=1)


place()
land = ground() + water()
some, boulder = rocks()
write("Mars_Land", land + some + [buttes(), devil()])
write("Mars_Sights", sights())
things = load(f"{WORK}/things.glb")
write("River_Things", [things[n] for n in ("Mug", "Page", "Wheel", "Grip")] + [boulder, paper()])
stones = load(f"{WORK}/stones.glb")
for s in stones.values():
    s.name = "Stone_" + s.name
write("River_Stones", [less_ for less_ in stones.values()])
heights()
