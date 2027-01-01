"""The sea below the ice of Europa, right under the ceiling. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Ocean 8192 96 OUT
The whole place is painted UPSIDE DOWN, because the tools only know a ground: what stands here, hangs there. In the game the painting and its shapes
get a scale of -1 upwards, and then the ground is a ceiling of ice.
Nobody has ever seen this place, so it is made of what we know from the sea ice near the South Pole: cups that the water melted out of the ice, plates
of ice as thin as paper that grow in it, and hollow pipes of ice around the salt water that sinks. The only light comes from the lanterns of the deck.
Water swallows red first, so far away everything gets blue, and then black."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import land, paint, rgb, smooth, fbm

CEILING = 4.7   # From the eyes to the ice above them
LOST = (.085, .028, .019)  # How much red, green and blue is gone after a metre of water
# Hanging pipes: yaw, distance, how far they come down from the ceiling, how thick at the ceiling, seed, triangles
PIPES = ((-53, 3.7, 6.3, .40, 1, 2600), (-67, 5.0, 4.9, .34, 2, 1500), (-41, 7.6, 6.9, .58, 3, 1500), (38, 4.4, 5.7, .36, 4, 2200), (54, 6.3, 7.3, .58, 5, 1800), (31, 9.8, 6.1, .55, 6, 1100), (79, 3.5, 4.3, .30, 7, 1900),
         (97, 5.5, 6.7, .50, 8, 1700), (127, 4.2, 5.2, .36, 9, 1900), (152, 7.0, 7.1, .64, 10, 1300), (-95, 4.5, 6.8, .46, 11, 2200), (-119, 6.5, 5.5, .50, 12, 1300), (-150, 3.9, 4.8, .34, 13, 1900), (178, 5.1, 5.6, .40, 14, 1500),
         (-15, 13., 6.6, .74, 15, 900), (11, 17., 7.7, .92, 16, 900), (-27, 19., 7.2, .9, 17, 800), (3, 28., 9.4, 1.4, 18, 700), (22, 24., 8.0, 1.1, 19, 700), (-6, 40., 13., 2.2, 20, 600), (-36, 31., 10., 1.6, 21, 600))
CRACK = ((-3.4, -19, .9), (-1.7, -9, .62), (-.2, -3, .50), (.5, 1.5, .46), (-.2, 5.5, .56), (1.5, 11, .74), (.8, 19, 1.0), (4.5, 34, 1.5), (3., 60, 2.2))  # Where the deck came through, over the head of the player

land.HAZE["mars"] = 34.
land.EXPOSURE = 1.6
land.BANDS["mars"] = ((.3, 400, 1), (2.0, 16, 2.4))


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def to_crack(x, y):
    best = np.full(np.shape(x), 1e4)
    for (ax, ay, aw), (cx, cy, cw) in zip(CRACK, CRACK[1:]):
        t = np.clip(((x - ax) * (cx - ax) + (y - ay) * (cy - ay)) / ((cx - ax) ** 2 + (cy - ay) ** 2), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - t * (cx - ax), y - ay - t * (cy - ay)) - (aw + (cw - aw) * t))
    return best


def ground(x, y, rings=None):
    """How far the ice hangs down. Up is down here."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    wx, wy = x + .5 * fbm(x, y, 3.2, 4, seed=4), y + .5 * fbm(x, y, 3.2, 4, seed=5)
    big, _ = land.cells(wx, wy * 1.15, 2.6, 3)
    small, _ = land.cells(wx + .1 * fbm(x, y, .5, 3, seed=6), wy, .74, 5)
    near = smooth(60, 20, away)
    hang = (.46 * np.exp(-big / .16) + .13 * np.exp(-small / .055)) * near
    hang = hang + 1.0 * fbm(x, y, 8.5, 5, .5, seed=12) * smooth(1, 5, away) + 2.6 * fbm(x, y, 34, 5, .5, seed=13) * smooth(6, 30, away) + .05 * fbm(x, y, .6, 5, .6, seed=14) + .016 * fbm(x, y, .13, 4, .6, seed=15)
    # Far away whole ridges hang down: the other side of the ridges on top of the ice
    for yaw, far_, way, high, wide, seed in ((-20, 34, 78, 6.5, 5, 31), (28, 58, 118, 11, 9, 32), (110, 30, 20, 6, 5, 33), (-120, 40, -30, 8, 7, 34), (170, 46, 95, 8, 7, 35)):
        cx, cy = at_flat(yaw, far_)
        sx, sy = math.sin(math.radians(way)), math.cos(math.radians(way))
        across = (x - cx) * sy - (y - cy) * sx + wide * .8 * fbm(x, y, wide * 4, 4, .5, seed=seed)
        hang = hang + high * np.exp(-(np.abs(across) / wide) ** 1.5) * (1 + .7 * fbm(x, y, wide * 1.4, 5, .6, True, seed=seed + 9))
    edge = to_crack(x + .22 * fbm(x, y, 1.7, 5, .6, seed=61), y + .22 * fbm(x, y, 1.7, 5, .6, seed=64))
    deep = smooth(.10, -.30, edge)
    hang = hang + .22 * np.exp(-(np.clip(edge, 0, None) / .35) ** 1.3) - deep * (1.2 + 14 * np.clip(-edge, 0, 3) + .5 * fbm(x, y, .8, 4, .6, True, seed=71))
    stain = np.exp(-(np.clip(edge, 0, None) / 1.1) ** 1.2)
    number = lambda v: np.asarray(v, np.float32)
    return land.EYE - CEILING + hang, {"deep": number(deep), "stain": number(stain), "rib": number(np.clip(np.exp(-big / .10) + .7 * np.exp(-small / .05), 0, 1) * near)}


def sky():
    def colour(d, up, yaw):
        """Only water, and it gets darker the deeper you look. Up is down here."""
        c = b.blend(rgb("063247"), rgb("021320"), smooth(-14, 16, up))
        return b.blend(c, rgb("00060c"), smooth(12, 62, up))
    b.sky_picture(colour, 1.1)


# --- What it is made of --------------------------------------------------------------------------------------------------
def through_water(n, colour, ways):
    """What is left of a colour after the light went through the water. ways = 2 from the lantern and back, 1 for what shines itself."""
    away = n.add("ShaderNodeCameraData").outputs["View Distance"]
    split, join = n.add("ShaderNodeSeparateColor"), n.add("ShaderNodeCombineColor")
    n.put(split.inputs[0], colour)
    for i, lost in enumerate(LOST):
        n.put(join.inputs[i], n.math("MULTIPLY", split.outputs[i], n.math("EXPONENT", n.math("MULTIPLY", away, -lost * ways))))
    return join.outputs[0]


def soil(n):
    p = n.place()
    deep, stain, rib = n.number("deep"), n.number("stain"), n.number("rib")
    grit, dirt, wide = n.noise(p, 60, 8, .70), n.noise(p, 5.0, 8, .62), n.noise(p, .42, 7, .6)
    c = n.mix(n.step(wide, .30, .70), rgb("9fc9d8"), rgb("d6e9ee"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .46, .72), .5), c, rgb("6fb0ca"))
    c = n.mix(n.math("MULTIPLY", rib, .72), c, rgb("f1f8fa"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", stain, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .8)), .45, 1.05), .55), c, rgb("b98a5c"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .74), .35), c, rgb("fbfdfd"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.6)), .020)
    shine = through_water(n, n.mix(rib, rgb("0b4a63"), rgb("2f93b0")), 1)
    land.finish(n, through_water(n, c, 2), .38, up, shine, .035)


def crystal(n):
    """A plate of ice as thin as paper. The light goes through it, and its edges are bright."""
    p, own = n.local(), n.add("ShaderNodeObjectInfo").outputs["Random"]
    dirt = n.noise(p, 5, 6, .6)
    c = n.mix(n.step(dirt, .3, .7), rgb("a8d2e0"), rgb("eef7fa"))
    c = n.mix(n.math("MULTIPLY", n.step(own, .72, .95), .5), c, rgb("7fc0d8"))
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], through_water(n, c, 2))
    skin.inputs["Roughness"].default_value, skin.inputs["Specular IOR Level"].default_value = .16, .8
    n.put(skin.inputs["Emission Color"], through_water(n, rgb("3aa3c0"), 1))
    skin.inputs["Emission Strength"].default_value = .05
    through, both = n.add("ShaderNodeBsdfTranslucent"), n.add("ShaderNodeMixShader")
    n.put(through.inputs[0], through_water(n, n.mix(.5, c, rgb("8fd4e6")), 2))
    both.inputs[0].default_value = .45
    n.put(both.inputs[1], skin.outputs[0])
    n.put(both.inputs[2], through.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, both.outputs[0]))


def pipe_skin(n):
    p = n.local()
    grit, dirt = n.noise(p, 30, 8, .7), n.noise(p, 5, 8, .62)
    lines = n.noise(p, 3.2, 6, .66, (1.7, 1.7, .5))
    c = n.mix(n.step(lines, .34, .66), rgb("8cc3d6"), rgb("e6f2f5"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .50, .72), .55), c, rgb("5fa5c2"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .4), c, rgb("fafdfd"))
    shine = through_water(n, n.mix(n.step(lines, .4, .7), rgb("0d5672"), rgb("3aa3c0")), 1)
    land.finish(n, through_water(n, c, 2), .30, n.bump(grit, .02, n.bump(dirt, .07)), shine, .05)


def plate(seed, count):
    """A tuft of plates that grew out of one spot, each with six straight sides."""
    r, points, faces = b.random.Random(seed), [], []
    for _ in range(count):
        out = Vector((r.gauss(0, .62), r.gauss(0, .62), r.uniform(.35, 1.1))).normalized()
        flat = out.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized()
        long, wide, thick = r.uniform(.45, 1.), r.uniform(.22, .52), .008
        normal = out.cross(flat).normalized() * thick
        rim = [(-.05, -.30), (.35, -.5), (.78, -.42), (1., -.06), (.90, .34), (.45, .5), (-.05, .28)]
        start = len(points)
        for side in (-1, 1):
            points += [tuple(out * (u * long) + flat * (v * wide) + normal * side) for u, v in rim]
        k = len(rim)
        faces += [tuple(start + i for i in range(k))[::-1], tuple(start + k + i for i in range(k))]
        faces += [(start + i, start + (i + 1) % k, start + k + (i + 1) % k, start + k + i) for i in range(k)]
    mesh = bpy.data.meshes.new(f"Plates{seed}")
    mesh.from_pydata(points, [], faces)
    return mesh


SIMPLE = {}  # The shapes of the pipes for the game


def simple(grid, rows, turns):
    """The same pipe with fewer points: each is the middle of the ones around it. Blender itself makes planks of a pipe, when it has to take away this much."""
    grid = np.stack([part.mean(0) for part in np.array_split(grid, rows)])
    grid = np.stack([part.mean(1) for part in np.array_split(grid, turns, axis=1)], 1)
    grid[0, :, 2] = 0.
    a = np.arange(rows - 1)[:, None] * turns + np.arange(turns)[None]
    c = np.arange(rows - 1)[:, None] * turns + (np.arange(turns)[None] + 1) % turns
    mesh = bpy.data.meshes.new("Simple")
    mesh.from_pydata([tuple(p) for p in grid.reshape(-1, 3)], [], [tuple(int(v) for v in f) for f in np.stack([a, c, c + turns, a + turns], -1).reshape(-1, 4)] + [tuple(int((rows - 1) * turns + v) for v in range(turns))])
    return mesh


def seen_side(tuft):
    """The shape of a tuft in the game: of every plate only the side that the player looks at. Without a shape it would hang loose next to its pipe."""
    place, points, faces = tuft.matrix_basis, [], []
    for side in tuft.data.polygons:
        corners = [tuft.data.vertices[i].co for i in side.vertices]
        if len(corners) == 7 and (place.to_3x3() @ side.normal).dot(Vector((0, 0, land.EYE)) - place @ corners[0]) > 0:
            faces.append(tuple(range(len(points), len(points) + 7)))
            points += [tuple(corner) for corner in corners]
    mesh = bpy.data.meshes.new(tuft.name + "Side")
    mesh.from_pydata(points, [], faces)
    return mesh


def pipe(name, yaw, away, long, foot, seed, faces, skin, tufts):
    """Very salt water sinks out of the ice. It is so cold that the sea freezes around it, in a pipe that grows down, crooked and full of knobs."""
    r = b.random.Random(seed)
    turns, rows = (220, 420) if b.FINE else (90, 170)
    a, t = np.meshgrid(np.arange(turns) / turns * 2 * np.pi, np.linspace(0, 1, rows))
    ca, sa = np.cos(a), np.sin(a)
    thin = .06 * foot + .022
    wide = thin + (foot - thin) * (.62 * (1 - t) ** 1.2 + .38 * np.exp(-t / .07)) + foot * .55 * np.exp(-t / .03)
    knobs = fbm((ca * 1.7 + seed) * 9, (sa * 1.7 + t * long * 1.9) * 9, 8., 5, .58, seed=seed) * .46 + fbm((ca * 4.4 + seed) * 9, (sa * 4.4 + t * long * 4.6) * 9, 9., 4, .6, True, seed=seed + 1) * .20
    # At its end it is open, and thin as an eggshell: broken off in teeth
    end = 1 - (.05 + .10 * np.abs(fbm((ca + seed) * 9, sa * 9, 5., 4, .7, seed=seed + 5))) / max(1., long * .4)
    wide = wide * (1 + knobs) * (1 + .5 * smooth(.90, 1., t)) * smooth(1.0, .965, t / np.maximum(end, .5)) ** .5
    bend = lambda s: (foot * 1.1 * math.sin(seed * 1.7) * t ** 1.5 + .30 * foot * np.sin(t * long * 1.3 + s * 2.1) * t ** .5)
    px, py, z = ca * wide + bend(seed), sa * wide + bend(seed + 3), t * long
    points = np.stack([px, py, z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(p) for p in points], [], [tuple(int(v) for v in q) for q in quads] + [tuple(int((rows - 1) * turns + v) for v in range(turns))])
    mesh.materials.append(skin)
    x, y = at_flat(yaw, away)
    made = far.stand(name, b.rounded(mesh), x, y, 0., .25, faces, near=away < 12)
    if away < 12:
        SIMPLE[name] = simple(np.stack([px, py, z], -1), min(rows, int(26 + long * 7)), 18)
    foot_ = Vector(made.location)
    # Plates of ice grow on it, most of all where it hangs on the ceiling
    for _ in range(int((46 if away < 12 else 16) * long / 6)):
        s = r.random() ** 1.5
        row, col = int(s * (rows - 1)), r.randrange(turns)
        spot = Vector(points[row * turns + col])
        out = Vector((math.cos(a[0, col]), math.sin(a[0, col]), r.uniform(.1, .9))).normalized()
        tuft = b.put("Tuft", tufts[r.randrange(len(tufts))], foot_ + spot - out * .02, tuple(out.to_track_quat("Z", "Y").to_euler()), r.uniform(.10, .30) * (1.25 - .7 * s) * (1 + away / 14), None, away < 12)
        tuft["faces"] = 1000
    return made


def build():
    ice, plates = paint("Pipe", pipe_skin), paint("Plate", crystal)
    tufts = [plate(i + 3, 7 + i % 5) for i in range(9)]
    for mesh in tufts:
        mesh.materials.append(plates)
    for i, spec in enumerate(PIPES):
        pipe(f"Pipe{i}", *spec, ice, tufts)
    # Tufts all over the ceiling, most of them on the ribs between the cups
    r, field = np.random.default_rng(8), b.group("Field")
    count = 26000 if b.FINE else 9000
    x, y, away, _ = b.spots(count, .3, 62)
    z, marks = ground(x[None], y[None])
    rib, deep = marks["rib"][0], marks["deep"][0]
    patch = fbm(x, y, 4.2, 4, .55, seed=81)
    for i in np.nonzero((rib * .8 + patch * 1.3 + .12 > r.random(count)) & (deep < .1))[0]:
        s = float(np.clip(r.lognormal(-1.75, .55), .05, .75)) * (1 + away[i] / 11)
        made = b.put("Tuft", tufts[int(r.integers(9))], (x[i], y[i], z[0, i] - .03 * s), (r.normal(0, .35), r.normal(0, .35), r.uniform(0, 6.283)), s, field)
        made["faces"] = 0
    for angle in (45, 135, 225, 315):  # The lanterns of the deck. They hang below the eyes, so here they are above them
        px, py = at_flat(angle, 1.49)
        b.lamp("Lantern", (px, py, land.EYE + .545), 235., (1., .80, .55), .05)


far.install()
_export = land.export


def export(*args, **more):
    whole = [(thing, thing.data) for thing in land.NEAR if thing.name.startswith("Tuft") or thing.name in SIMPLE]
    for thing, _ in whole:
        thing.data = SIMPLE[thing.name] if thing.name in SIMPLE else seen_side(thing)
        thing["faces"] = 100000
    _export(*args, **more)
    for thing, mesh in whole:
        thing.data = mesh


land.export = export
