"""Makes the light versions of the crater for the game on the headset, from the same land as the page (gale.py).
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_unity.py -- WORK OUT
WORK has rocks.glb, stones.glb, buttes.glb, things.glb, parachute.npz, sights.npz, and what build_ground.py wrote. It writes OUT/Mars_Land.fbx,
OUT/Mars_Sights.fbx (what stands at the places on the side), OUT/River_Things.fbx, OUT/River_Stones.fbx,
OUT/heights.bin (for the ground that nobody sees, but that the game asks how high it is) and OUT/place.json.
With names behind OUT, like Mars_Land, it writes only those. In Unity: x = right, y = up, z = ahead."""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import gale, log, only  # noqa: E402

WORK, OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
CHUNK = 40    # The big sheet in pieces of 40 x 40 m, so the headset skips what is behind the player
NEAR = 9      # Rocks: how near a stop they are detailed, in metres
# Slabs that broke loose on the edge of the high rock: how far aside in degrees, half their width, how thick (of that width), which shape and its turn
EDGE_SLABS = ((-52, .50, .55, 0, .4), (-34, .34, .42, 3, 2.0), (-8, .30, .30, 1, 5.1), (25, .40, .38, 4, 3.6), (41, .56, .50, 2, 1.1))
TOO_SMALL = .002  # Rocks that are smaller than this for every metre away are left out where the player is not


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
    # The file has every point on a seam twice. A simpler copy of such a shape would tear open there
    bpy.ops.import_scene.gltf(filepath=path, merge_vertices=True)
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
    if ONLY and name not in ONLY:
        return
    for o in objects:
        o.data.name = o.name
        log(f"{o.name}: {size(o)} triangles")
    log(f"{name}: {sum(size(o) for o in objects)} triangles")
    only(*objects)
    bpy.ops.export_scene.fbx(filepath=f"{OUT}/{name}.fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")


# --- Ground ------------------------------------------------------------------------------------------------------------
def ground():
    """The sheet of the whole riverbed, with around every stop a light piece, or a sharp one from build_ground.py for when the player is there."""
    out, shapes = [], pebble_shapes()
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
        out.append(sharp(stop, shapes))
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1))
    for a in range(0, n - 1, CHUNK):
        for b in range(0, n - 1, CHUNK):
            keep = free & (i // CHUNK == a // CHUNK) & (j // CHUNK == b // CHUNK)
            if keep.any():
                out.append(make(f"Sheet_{a // CHUNK}{b // CHUNK}", points, flat(n, n, keep)))
    out += tower(shapes)
    drifts = np.load(f"{WORK}/drifts.npz")
    out += [make(f"Drift_{k}", drifts[f"{k}_p"], face_up(drifts[f"{k}_p"], drifts[f"{k}_f"]), drifts[f"{k}_s"] - [0, 1]) for k in ("Shell", "Chute")]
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


def turned(p, x, y, z):
    """First around x, then around y, then around z."""
    (a, b, c), (d, e, f) = (map(math.cos, (x, y, z)), map(math.sin, (x, y, z)))
    p = p @ np.array([[1, 0, 0], [0, a, -d], [0, d, a]]).T
    p = p @ np.array([[b, 0, e], [0, 1, 0], [-e, 0, b]]).T
    return p @ np.array([[c, -f, 0], [f, c, 0], [0, 0, 1]]).T


def face_up(points, faces):
    """Ground is only seen from above."""
    a, b, c = (np.asarray(points)[faces[:, k]] for k in range(3))
    down = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]) < 0
    return np.where(down[:, None], faces[:, ::-1], faces)


def pebble_shapes():
    """The nine rocks again, as light as they can be."""
    shapes = load(f"{WORK}/rocks.glb")
    out = []
    for name in [f"sharp_{i}" for i in range(5)] + [f"round_{i}" for i in range(4)]:
        p, f, _ = raw(less(shapes[name], 44))
        out.append((p, f))
    for one in shapes.values():
        bpy.data.objects.remove(one)
    return out


def sharp(stop, shapes):
    """The ground around the player. The picture on it already has the pebbles, and they get their bumps here: without what is under the ground.
    Its UV is no place in a picture, but how much sand lies there, and how much brighter that is than the ground was."""
    data = np.load(f"{WORK}/near_{stop}.npz")
    points, faces, sand, start = [data["p"]], [face_up(data["p"], data["f"])], [data["sand"] - [0, 1]], len(data["p"])
    for x, y, z, s, kind, lean, tip, turn in data["pebbles"]:
        p, f = shapes[int(kind)]
        p = turned(p, lean, tip, turn) * s
        side = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
        up = side[:, 2] / np.maximum(np.linalg.norm(side, axis=1), 1e-12)
        f = f[(up > .05) & (p[f][..., 2].max(1) > -.3 * s)]
        points.append(p + [x, y, z])
        faces.append(f + start)
        sand.append(np.zeros((len(p), 2)))
        start += len(p)
    log(f"{stop}: {sum(map(len, faces[1:]))} triangles of pebbles")
    return make(f"Fine_{stop}", np.vstack(points), np.vstack(faces), np.vstack(sand))


def tower(shapes):
    """The high rock. Its top is seen from up there, and gets the picture from above. Its wall has a skin."""
    data = np.load(f"{WORK}/near_lookout.npz")
    wall, n = data["wall_p"], int(data["columns"])
    rim = wall[:n]
    # Seen from the ground only its edge counts
    middle = np.array([*gale.LOOKOUT[:2], gale.stand(*gale.LOOKOUT[:2])])
    rings = [middle + (rim - middle) * [k, k, 0] for k in (0, .45, .85)]
    for ring in rings[1:]:
        ring[:, 2] = gale.cap(ring[:, 0], ring[:, 1])[0]
    top = np.vstack([*rings, rim])
    return [sharp("lookout", shapes), make("Coarse_lookout", top, face_up(top, gale.sheet_faces(4, n, None, True))),
            join("Tower", [(wall, data["wall_f"], data["wall_u"], 1.)])]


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
def lift():
    """How much higher a place is than where it was painted, around the stops."""
    grids = {stop: np.load(f"{WORK}/near_{stop}.npz") for stop in gale.PLACES if stop != "lookout"}
    grids = {stop: (d["corner"], d["lift"]) for stop, d in grids.items()}

    def at(stop, x, y):
        if stop not in grids:
            return 0
        (cx, cy, step), grid = grids[stop]
        i, j = round((x - cx) / step), round((y - cy) / step)
        return float(grid[j, i]) if 0 <= j < grid.shape[0] and 0 <= i < grid.shape[1] else 0
    return at


def edge_slabs(shapes):
    """They lie half in the sand, and a bit over the edge: so the eye sees where the ground stops."""
    data, (sx, sy, way) = np.load(f"{WORK}/near_lookout.npz"), gale.PLACES["lookout"]
    rim, ground, parts = data["wall_p"][:int(data["columns"])], data["p"], []
    aside = (np.degrees(np.arctan2(rim[:, 0] - sx, rim[:, 1] - sy)) - way + 180) % 360 - 180
    for i, (turn, half, thick, kind, spin) in enumerate(EDGE_SLABS):
        away = np.hypot(rim[:, 0] - sx, rim[:, 1] - sy)[np.abs(aside - turn) < 4].min() - half * .45
        x, y = gale.spot("lookout", turn, away)
        foot = ground[np.hypot(ground[:, 0] - x, ground[:, 1] - y).argmin(), 2]
        p, f, uv = shapes[kind]
        p = turned(p, .05, -.04, spin) / np.abs(p).max() * half * [1, 1, thick]
        parts.append((p + [x, y, foot - p[:, 2].min() - .5 * half * thick], f, uv, 1.04 - .03 * i))
    return parts


def rocks():
    """Two versions of the rocks around every stop: one for when the player is there, and a light one with only what they see from the other stops."""
    shapes = load(f"{WORK}/rocks.glb")
    names = [f"sharp_{i}" for i in range(5)] + [f"round_{i}" for i in range(4)]
    kinds = {detail: [raw(less(shapes[n], faces)) for n in names] for detail, faces in (("large", 700), ("near", 240), ("far", 64), ("small", 36), ("tiny", 20))}
    here, there = {stop: [] for stop in gale.PLACES}, {stop: [] for stop in gale.PLACES}
    count, higher = {k: 0 for k in kinds}, lift()
    for x, y, z, s, turn, tip, kind, light in gale.rocks():
        away = {stop: math.hypot(x - sx, y - sy) for stop, (sx, sy, _) in gale.PLACES.items() if stop != "lookout" or z > 10}  # From the high rock, the ground is far away
        stop = min(away, key=away.get)
        for parts, far in ((here, away[stop]), (there, min((d for k, d in away.items() if k != stop), default=60))):
            seen = s / far
            if parts is there and seen < TOO_SMALL:
                continue
            detail = "near" if far < NEAR and seen > .03 or seen > .10 else "far" if seen > .02 else "small" if far < NEAR else "tiny"
            count[detail] += 1
            p, f, uv = kinds[detail][int(kind)]
            # As in the page, where y is up: first lean over, then turn, both the other way around than here
            a, b = -tip, turn
            q = np.stack([p[:, 0], p[:, 2], -p[:, 1]], -1) @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]).T @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]).T * s
            parts[stop].append((np.stack([q[:, 0] + x, -q[:, 2] + y, q[:, 1] + z + (higher(stop, x, y) if parts is here else 0)], -1), f, uv, light))
    log(f"rocks: {count}")
    p, f, uv = raw(less(shapes["sharp_2"], 420))  # The one that stands on the high rock
    bx, by, high = gale.BALANCED
    p = (p - (p.min(0) + p.max(0)) / 2) / np.ptp(p, axis=0)
    p = np.stack([p[:, 1] * 2.3, p[:, 2] * 2.5, p[:, 0] * 2 * high], -1) * (1 + .55 * np.clip(p[:, 0:1] + .1, -.5, .5))
    p = p @ np.array([[.985, 0, .17], [0, 1, 0], [-.17, 0, .985]])
    p[:, 2] += gale.stand(bx, by) - p[:, 2].min() - .30  # So deep in the ground that it stands on a broad foot
    for parts in (here, there):
        parts["lookout"].append((p + [bx, by, 0], f, uv, 1.05))
    np.savez_compressed(f"{OUT}/balanced.npz", p=(p + [bx, by, 0]).astype(np.float32), f=f)  # For its shadow: shade_balanced.py
    out = [join(f"Rocks_{stop}", some) for stop, some in here.items()] + [join(f"Rocks_{stop}_Light", some) for stop, some in there.items()]
    for stop, some in gale.FRONT.items():
        parts = []
        for i, (turn, away, size, taller, kind, spin) in enumerate(some):
            (x, y), (p, f, uv) = gale.spot(stop, turn, away), kinds["large"][kind]
            p = turned(p, .1 - .07 * i, .08, spin) * size * [1, 1, taller]
            foot = gale.stand(x, y) if stop == "lookout" else gale.at(x, y)
            parts.append((p + [x, y, foot - p[:, 2].min() - .22 * size], f, uv, 1.02 - .06 * i))
        if stop == "lookout":
            parts += edge_slabs(kinds["large"])
        out.append(join(f"Front_{stop}", parts))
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
    """A twister of dust: a round sheet, one metre high. The shader gives it its shape, and only needs to know where a point is: around, and
    how high. It is made wide, because Unity looks at the size of this shape to know whether the player can see it."""
    rows, turns = 21, 26
    u, a = np.linspace(0, 1, rows) ** 1.35, np.linspace(0, 2 * np.pi, turns + 1)
    p = np.stack([np.outer(1 + 0 * u, 2 * np.sin(a)), np.outer(1 + 0 * u, 2 * np.cos(a)), np.outer(u, 1 + 0 * a)], -1).reshape(-1, 3)
    return make("Twister", p, flat(rows, turns + 1), np.stack([np.outer(1 + 0 * u, a / 2 / np.pi), np.outer(u, 1 + 0 * a)], -1).reshape(-1, 2))


def more_uv(made, layers):
    """Extra numbers for every point, for the shader."""
    where = np.empty(len(made.data.loops), np.int32)
    made.data.loops.foreach_get("vertex_index", where)
    for label, values in layers:
        made.data.uv_layers.new(name=label).data.foreach_set("uv", np.asarray(values, np.float32)[where].ravel())


def pennant():
    """A strip of the parachute that somebody tied to the mast of the camp. It has the same numbers as the parachute, for the same shader:
    where it goes in the wind (nowhere, it always hangs out), how loose it is, and its direction."""
    long, wind = 1.15, math.radians(33.5)
    along, up = np.meshgrid(np.linspace(0, 1, 15), np.linspace(-1, 1, 5))
    half = .21 * (1 - .55 * along)
    s = along * (1 - .16 * (1 - np.abs(up)) * smooth_end(along))  # Its end is cut in like a tail
    p = np.stack([math.sin(wind) * (.03 + s * long), math.cos(wind) * (.03 + s * long), up * half - .13 * s ** 2], -1).reshape(-1, 3)
    made = make("Pennant", p, flat(5, 15), np.stack([s.ravel() * 3 / 24, 1 + 0 * s.ravel()], -1), np.zeros((len(p), 2)))
    loose, one = s.ravel(), np.ones(len(p))
    more_uv(made, (("Third", np.stack([0 * one, loose], -1)), ("Fourth", np.stack([math.cos(wind) * one, 0 * one], -1)), ("Fifth", np.stack([-math.sin(wind) * one, loose], -1))))
    return made


def smooth_end(along):
    return gale.smooth(.7, 1, along)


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
    for i, (name, size) in enumerate((("sharp_0", .21), ("sharp_2", .21), ("sharp_4", .2))):
        p, f, uv = raw(less(shapes[name], 160))
        p = p - (p.min(0) + p.max(0)) / 2
        if i == 1:  # Broad and flat, so it does not look like the one next to it
            p = p * [1.15, 1, .72]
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
    more_uv(cloth, (("Third", np.stack([way[:, 1], loose], -1)), ("Fourth", then[:, [0, 2]]), ("Fifth", np.stack([then[:, 1], loose], -1))))
    assert len(cloth.data.vertices) == len(rest)  # Every point is used, so they are still in the same order
    return out + [cloth]


def heights():
    np.load(f"{WORK}/heights.npy").astype("<f4").tofile(f"{OUT}/heights.bin")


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
write("Mars_Land", land + some + [buttes(), devil(), pennant()])
write("Mars_Sights", sights())
things = load(f"{WORK}/things.glb")
write("River_Things", [things[n] for n in ("Mug", "Page", "Wheel", "Grip")] + [boulder, paper()])
stones = load(f"{WORK}/stones.glb")
for s in stones.values():
    s.name = "Stone_" + s.name
write("River_Stones", [less_ for less_ in stones.values()])
heights()
