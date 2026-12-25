"""Everything on the extra places on Earth that moves, and the lights in orbit that make the player curious.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_moving.py -- OUT
It writes EarthSights.fbx. Colours come from one small picture with stripes (sight_pictures.py): the U of a face is its colour.
Metres. x = right, y = ahead, z = up, like in build_stops.py."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

OUT = sys.argv[sys.argv.index("--") + 1]
COLOURS = ["white", "shade", "steel", "dark", "red", "wood", "metal", "feather", "feather2", "quill", "lamp", "concrete", "back", "belly", "fin", "eye"]
bpy.ops.wm.read_factory_settings(use_empty=True)


def look(yaw, pitch, away=1.):
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    return Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * away


def u_of(colour):
    return (COLOURS.index(colour) + .5) / len(COLOURS)


def make(name, parts, at=(0, 0, 0), smooth=False, parent=None):
    """parts = (points, faces, colour) or (points, faces, places in the picture for every point, second places)."""
    corners, faces, one, two, start = [], [], [], [], 0
    for part in parts:
        points, quads, colour = part[:3]
        corners += [tuple(p) for p in points]
        faces += [tuple(i + start for i in f) for f in quads]
        one += [(u_of(colour), .5)] * len(points) if isinstance(colour, str) else list(colour)
        two += list(part[3]) if len(part) > 3 else [(0, 0)] * len(points)
        start += len(points)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)
    for label, values in (("UVMap", one), ("Second", two)):
        layer = mesh.uv_layers.new(name=label)
        index = np.empty(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", index)
        layer.data.foreach_set("uv", np.asarray(values, np.float32)[index].ravel())
    mesh.polygons.foreach_set("use_smooth", np.full(len(mesh.polygons), smooth))
    made = bpy.data.objects.new(name, mesh)
    made.location = at
    bpy.context.scene.collection.objects.link(made)
    print(f"{name}: {sum(len(p.vertices) - 2 for p in mesh.polygons)} triangles")
    return made


def tube(points, wide, n=6):
    points, rings, last = [Vector(p) for p in points], [], None
    for i, p in enumerate(points):
        along = (points[min(len(points) - 1, i + 1)] - points[max(0, i - 1)]).normalized()
        side = (last - along * last.dot(along)) if last else along.orthogonal()
        last = side.normalized()
        w, up = wide if np.isscalar(wide) else wide[i], along.cross(last)
        rings += [p + (last * math.cos(k / n * 6.2832) + up * math.sin(k / n * 6.2832)) * w for k in range(n)]
    return rings, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(points) - 1) for k in range(n)]


def lathe(rows, n=32):
    points = [(w * math.cos(k / n * 6.2832), w * math.sin(k / n * 6.2832), z) for w, z in rows for k in range(n)]
    return points, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)]


def block(x0, x1, y0, y1, z0, z1):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


# --- The dish of 70 metres. Three parts: the foot stands still, the frame turns around, and the bowl tips ----------------
R, AXLE = 35., 38.  # Half as wide as it is, and how high its axle is
make("DishFoot", [(*lathe([(13, -3), (13, 5.4), (11.6, 6.2), (0.01, 6.2)], 40), "concrete"), (*block(-5, 5, -16.5, -11, -3, 4.2), "concrete")])
frame = [(*block(-10.5, 10.5, -10.5, 10.5, 6.2, 9.4), "shade"), (*lathe([(11.8, 6.2), (11.8, 6.9), (10, 6.9)], 40), "dark")]
for s in (-1, 1):  # Two towers carry the axle
    top = Vector((s * 11.5, 0, AXLE))
    for y in (-9.5, 9.5):
        frame.append((*tube([(s * 10, y, 9), top + Vector((0, y * .12, -1))], .95, 6), "white"))
        frame.append((*tube([(s * 10, y, 9), (s * 10.8, -y * .45, 24)], .45, 5), "steel"))
    frame += [(*tube([(s * 10.9, -4.6, 25), (s * 10.9, 4.6, 25)], .5, 5), "steel"), (*block(top.x - 2.2, top.x + 2.2, -2.6, 2.6, AXLE - 2.6, AXLE + 2.2), "shade")]
frame += [(*block(-7, 7, -9.2, -4.5, 9.4, 14.6), "white"), (*tube([(-10, -10, 9.4), (-10, -10, 10.6), (10, -10, 10.6), (10, -10, 9.4)], .12, 4), "steel"), (*tube([(-10.4, 8.2, 9), (10.4, 8.2, 9)], .7, 5), "steel")]
make("DishFrame", frame)

# The bowl looks up (z), and its axle is the origin
low = 6.2
deep = lambda w: low + .150 * R * (w / R) ** 2 * 1.75
rows = [(w, deep(w)) for w in np.linspace(.01, R, 13)]
bowl = [(*lathe(rows, 64), "white"), (*lathe([(w, h - .55 - 1.3 * (1 - w / R)) for w, h in rows[::-1]], 64), "shade"), (*lathe([(R, deep(R) - .55), (R + .25, deep(R) - .2), (R, deep(R) + .1)], 64), "white")]
for k in range(24):  # The ribs on its back
    a = k / 24 * 6.2832
    d, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * .16
    line = [(d * w + Vector((0, 0, deep(w) - .6)), d * w + Vector((0, 0, deep(w) - 1.0 - 5.6 * (1 - w / R) ** 1.3))) for w in (7, 14, 21, 28, 34)]
    points = [p + side * s for pair in line for p in pair for s in (-1, 1)]
    bowl.append((points, [f for i in range(4) for f in ((4 * i, 4 * i + 2, 4 * i + 6, 4 * i + 4), (4 * i + 3, 4 * i + 1, 4 * i + 5, 4 * i + 7), (4 * i + 2, 4 * i + 3, 4 * i + 7, 4 * i + 6))], "steel"))
for w in (13, 21, 29):
    bowl.append((*tube([(w * math.cos(k / 36 * 6.2832), w * math.sin(k / 36 * 6.2832), deep(w) - 1.0 - 5.2 * (1 - w / R) ** 1.3) for k in range(37)], .22, 4), "steel"))
bowl += [(*block(-9.2, 9.2, -5.5, 5.5, -3.2, 5.2), "shade"), (*block(-3.2, 3.2, -9.5, 9.5, -4.6, 3.6), "steel")]
bowl += [(*lathe([(4.6, deep(4)), (2.6, 11), (1.9, 15.5), (0.01, 15.7)], 20), "shade")]  # The three horns in the middle
focus = 27.5
for a in (.7854, 2.3562, 3.9270, 5.4978):
    foot = Vector((17 * math.cos(a), 17 * math.sin(a), deep(17)))
    for s in (-.7, .7):
        side = Vector((-math.sin(a), math.cos(a), 0)) * s
        bowl.append((*tube([foot + side, Vector((3.2 * math.cos(a), 3.2 * math.sin(a), focus)) + side * .5], .20, 4), "steel"))
bowl += [(*lathe([(.01, focus - .9), (2, focus - .5), (3.9, focus + .5), (3.9, focus + .9), (2.6, focus + 1.7), (.01, focus + 1.9)], 24), "white")]
make("DishBowl", bowl, (0, 0, 0))
make("DishLamp", [(*lathe([(.01, 0), (.45, .3), (.45, .8), (.01, 1.2)], 8), "lamp")])

# --- The hammer and the feather on the Moon. A bit larger than they were, or the player hardly sees them -------------------
make("Hammer", [(*tube([(0, 0, 0), (0, 0, .30)], [.017, .015], 10), "metal"), (*tube([(0, 0, -.12), (0, 0, .02)], [.024, .023], 12), "dark"), (*tube([(-.075, 0, .315), (.045, 0, .315)], .026, 8), "metal"), (*tube([(-.078, 0, .315), (-.074, 0, .315)], [.001, .026], 8), "metal"), (*tube([(.045, 0, .315), (.115, 0, .300), (.117, 0, .299)], [.024, .009, .001], 8), "metal")])
r = random.Random(3)
vane, bend = [], lambda t: Vector((.055 * math.sin(t * 2.2), 0, t * .30 - .13))
steps = 34
for s in (-1, 1):
    points, last = [], 1.
    for k in range(steps + 1):
        t = .16 + .84 * k / steps
        wide = .042 * math.sin(math.pi * min(1, (t - .10) * .98)) ** .55 * (1 if s > 0 else .62) * r.uniform(.93, 1.04)
        if k in (11, 22, 27) and s > 0:  # Here the barbs have come apart
            wide *= .55
        points += [bend(t), bend(t) + Vector((s * wide, .006 * s, .030))]
    for k in range(steps):
        colour = "feather2" if (k // 4) % 2 else "feather"
        four = [points[2 * k], points[2 * k + 1], points[2 * k + 3], points[2 * k + 2]]
        vane.append((four + [p + Vector((0, -.0006, 0)) for p in four], [(0, 1, 2, 3), (7, 6, 5, 4)], colour))
make("Feather", vane + [(*tube([bend(k / 12) for k in range(13)], [.0032 * (1 - k / 14) for k in range(13)], 5), "quill")])

# --- A school of fish. Each fish swims by itself in the shader: the second place in the picture is its number and its size ---
FISH = 130
small = random.Random(8)
body = [(-.5, .0, .012, .004), (-.36, .0, .045, .022), (-.12, .0, .092, .040), (.10, .0, .098, .042), (.30, .0, .062, .028), (.43, .0, .030, .012)]
school = []
for i in range(FISH):
    points, places, faces = [], [], []
    for z, _, high, wide in [(-b[0], *b[1:]) for b in body]:  # The nose is ahead (y)
        for a, v in ((90, .95), (20, .62), (-20, .42), (-90, .06), (200, .42), (160, .62)):
            points.append((wide * math.cos(math.radians(a)) * 1.05, z, high * math.sin(math.radians(a))))
            places.append((.02 + (.5 - z) * .74, v))
    n = 6
    faces += [(q * n + k, q * n + (k + 1) % n, (q + 1) * n + (k + 1) % n, (q + 1) * n + k) for q in range(5) for k in range(n)]
    s = len(points)
    points += [(0, -.42, 0), (0, -.60, .13), (0, -.53, 0), (0, -.60, -.13), (0, .12, .09), (0, -.14, .155), (0, -.24, .08)]
    places += [(.80, .5), (.98, .95), (.90, .5), (.98, .05), (.84, .7), (.93, .86), (.97, .7)]
    faces += [(s, s + 1, s + 2), (s, s + 2, s + 3), (s + 4, s + 5, s + 6)]
    school.append((points, faces, places, [((i + .5) / FISH, small.random())] * len(points)))
make("FishSchool", school, smooth=True)


# --- Northern lights: curtains around the player, at a distance of 1. U = along the curtain, V = up; second: number, strength
def curtain(name, bands, steps=72):
    parts = []
    for number, (path, high, strength, turns) in enumerate(bands):
        points, one, two = [], [], []
        length = 0.
        spots = [Vector(path(k / steps)) for k in range(steps + 1)]
        for k, (yaw, low_, tall) in enumerate(spots):
            if k:
                length += abs(yaw - spots[k - 1].x) * math.cos(math.radians(low_)) + abs(low_ - spots[k - 1].y) * .6
            fade = math.sin(math.pi * k / steps) ** .6
            for row in range(5):
                v = (row / 4) ** 1.35
                points.append(look(yaw + v * 2.5, low_ + v * tall))
                one.append((length / 90 * turns, v))
                two.append(((number + .5) / 8, strength * fade))
        faces = [(k * 5 + j, k * 5 + 5 + j, k * 5 + 6 + j, k * 5 + 1 + j) for k in range(steps) for j in range(4)]
        parts.append((points, faces, one, two))
    make(name, parts, smooth=True)


wave = lambda t, a, b, c: a * math.sin(t * 6.5 + b) + c * math.sin(t * 14 + b * 2.3)
curtain("NorthernLights", [
    (lambda t: (-88 + 176 * t, 15 + 9 * math.sin(math.pi * t) + wave(t, 3.2, .4, 1.6), 24 + 6 * math.sin(t * 9)), 0, .85, 1.),
    (lambda t: (-62 + 150 * t, 33 + 10 * math.sin(math.pi * t) + wave(t, 5.5, 2.1, 2.2), 26 + 5 * math.sin(t * 7 + 1)), 0, 1., 1.2),
    (lambda t: (-110 + 120 * t, 47 + 6 * math.sin(math.pi * t) + wave(t, 5, 4, 2), 24), 0, .6, 1.1),
    (lambda t: (28 + 95 * t, 52 + wave(t, 5, 1, 2.5), 22), 0, .5, .9)])
curtain("NorthernGlow", [(lambda t: (-190 + 84 * t, -18.9 + 1.5 * math.sin(math.pi * t) + wave(t, .25, 1, .14), 3.2), 0, 1., 1.6), (lambda t: (-178 + 60 * t, -17.6 + 1.4 * math.sin(math.pi * t) + wave(t, .3, 3, .16), 2.6), 0, .55, 2.)], 60)


# --- Small lights on a ball around the player, for the shader of the stars. U and V = the corner; second = half the brightness, warmth
def specks(name, lights):
    parts = []
    for direction, wide, bright, warm in lights:
        d = Vector(direction).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .99 else Vector((1, 0, 0))
        up = side.cross(d)
        w = math.tan(math.radians(wide / 2))
        parts.append(([d + (side * a + up * b) * w for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], [(bright / 2, warm)] * 4))
    make(name, parts)


g = random.Random(12)
glitter = []
for _ in range(90):  # Sunlight on the waves
    a, d = g.uniform(0, 6.283), abs(g.gauss(0, 1))
    glitter.append((look(55 + 4.4 * d * math.cos(a), -26 + 1.7 * d * math.sin(a)), g.uniform(.22, .62) * (1.25 - .3 * min(d, 3)), g.uniform(.35, 1.) * math.exp(-d * d * .35), g.uniform(.35, .8)))
specks("SeaGlitter", glitter)
# These look straight ahead. In the game they are turned to where they belong
AHEAD = (0, 1, 0)
specks("DishBlink", [(AHEAD, 2.6, 1., .75)])
specks("Station", [(AHEAD, 1.7, 1., .35), (AHEAD, .55, 1., .3)])
specks("MarsLight", [(AHEAD, 1.9, .75, 1.), (AHEAD, .65, 1., 1.)])
specks("VoyagerLight", [(AHEAD, 1.1, .5, .1), (AHEAD, .45, .6, .1)])

# The Moon as a flat round picture, one metre wide, that looks back at the player
edge = [(math.sin(k / 48 * 6.2832), math.cos(k / 48 * 6.2832)) for k in range(48)]
make("MoonDisc", [([(0, 0, 0)] + [(x / 2, 0, z / 2) for x, z in edge], [(0, 1 + (k + 1) % 48, 1 + k) for k in range(48)], [(.5, .5)] + [(.5 + x * .495, .5 + z * .495) for x, z in edge])])


# --- Sunbeams in the water. U = across, V = down; second = its own moment, its strength
beams = random.Random(5)
sun = look(38, 58)
shafts = []
for yaw, away in ((-34, 6.5), (-17, 9.5), (2, 12), (19, 8), (36, 6), (54, 9), (74, 11), (-58, 9), (-82, 11), (128, 8), (175, 9), (-130, 8)):
    foot = look(yaw, 0, away) + Vector((0, 0, -1.2))
    top = foot + sun * 11
    face = Vector((foot.x + top.x, foot.y + top.y, 0)).normalized()
    side = (top - foot).cross(face).normalized() * beams.uniform(.35, .95)
    points, one = [], []
    for k in range(4):
        t = k / 3
        p = foot.lerp(top, t)
        points += [p - side * (1.25 - .5 * t), p + side * (1.25 - .5 * t)]
        one += [(0, t), (1, t)]
    shafts.append((points, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(3)], one, [(beams.random(), beams.uniform(.5, 1))] * 8))
make("SunBeams", shafts)

for made in bpy.context.scene.objects:
    made.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "EarthSights.fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")
