"""Titan, the moon of Saturn with rain: the dry river bed where Huygens landed on 14 January 2005. build_stops.py of the trips from Earth paints it (see there):
   SOLAR_STOPS=<this folder> .../Blender -b --factory-startup -P ../../Earth/source/build_stops.py -- Titan 8192 96 OUT
Everything here comes from the pictures of Huygens itself: an orange sky without a Sun, dark ground like wet sand, round pebbles of ice as hard as stone,
and pale hills of ice with dark river beds in them. The pools are liquid methane. Huygens saw no pools where it stood, but its warmth made
methane come out of the ground, so it was wet. The parachute lies a bit further away: nobody knows where it came down.
In the game rain falls here, with rings in the pools."""
import json
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import build_stops as b
import far_tools as far
from build_stops import land, lathe, paint, rgb, smooth, fbm, tube

meadow = b.meadow
SUN = (38, 40, 62, 1.15, (1, .74, .42))   # Behind the haze: only a side where it is a bit brighter
PROBE = (3.5, 5.0)                        # Yaw and distance
CHUTE = (-25, 9.6)
MOON_RADIUS = 2575e3
# Pools of methane: yaw, distance, half as wide, how stretched, the way that they are stretched, seed
POOLS = ((34, 4.6, 1.25, 1.7, 60, 1), (-55, 4.3, 1.10, 1.5, 20, 2), (11, 10.4, 1.6, 2.4, 95, 3), (-9, 19, 3.4, 2.6, 80, 4), (98, 5.4, 1.5, 1.5, 0, 5), (-118, 4.9, 1.3, 1.8, 130, 6), (162, 6.0, 1.7, 1.6, 90, 7), (27, 29, 5.5, 2.2, 70, 8), (-32, 40, 7, 2.6, 100, 9),
         (58, 13, 2.4, 1.8, 40, 10), (-80, 15, 2.8, 1.9, 60, 11))
# Hills of ice: yaw, distance, half as wide, half as deep, height, seed
HILLS = ((-44, 330, 190, 120, 62, 1), (-12, 760, 300, 190, 105, 2), (22, 520, 170, 130, 58, 3), (48, 260, 130, 90, 47, 4), (74, 610, 300, 200, 120, 5), (112, 300, 160, 100, 55, 6), (150, 520, 260, 160, 90, 7), (-170, 280, 150, 90, 48, 8),
         (-134, 560, 300, 180, 110, 9), (-96, 240, 130, 90, 44, 10), (-70, 800, 330, 220, 140, 11), (4, 1500, 700, 380, 190, 12), (36, 1300, 460, 300, 170, 13), (-28, 1350, 420, 300, 150, 14))

land.PITS = []
land.LEVEL = 0.
land.HAZE["mars"] = 560.
land.BANDS["mars"] = ((.3, 5200, 1), (2.0, 30, 3.0), (170, 900, 2.0))
land.EXPOSURE = 1.3


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def only(where, make, *values):
    out = np.zeros(np.shape(where), np.float32)
    if np.any(where):
        out[where] = make(*(np.asarray(v)[where] for v in values))
    return out


def in_pool(x, y, spec):
    """0 in the middle of a pool, 1 at its shore."""
    yaw, away, wide, long, way, seed = spec
    cx, cy = at_flat(yaw, away)
    sx, sy = math.sin(math.radians(way)), math.cos(math.radians(way))
    u, v = ((x - cx) * sx + (y - cy) * sy) / long, (x - cx) * sy - (y - cy) * sx
    return np.hypot(u, v) / wide * (1 + .42 * fbm(x, y, wide * .95, 5, .52, seed=300 + seed)) + .10 * fbm(x, y, wide * .22, 4, .55, seed=320 + seed)


def hill(x, y, yaw, away, wide, deep, high, seed):
    """A round hill of ice that rain has cut: dark river beds that come together on the way down. Its height, and where the river beds are."""
    cx, cy = at_flat(yaw, away)
    a = math.radians(-yaw)
    dx, dy = x - cx, y - cy
    u, v = (dx * math.cos(a) + dy * math.sin(a)) / wide, (-dx * math.sin(a) + dy * math.cos(a)) / deep
    part = np.hypot(u, v) < 1.7
    size = min(wide, deep)

    def make(x, y, u, v):
        far_ = np.hypot(u, v) * (1 + .30 * fbm(x, y, size * .9, 4, .5, seed=seed * 9))
        dome = np.clip(1.22 - far_, 0, 1.22) ** 1.15
        return high * dome * (1 + .30 * fbm(x, y, size * .62, 5, .46, seed=seed * 9 + 1))

    def rivers(x, y, u, v):
        """They run down from the top to all sides, in bends, and small ones come in from the side."""
        r = np.hypot(u, v)
        turn = np.arctan2(v, u) + .55 * fbm(x, y, size * .75, 4, .55, seed=seed * 9 + 2) + .16 * fbm(x, y, size * .16, 4, .55, seed=seed * 9 + 3)
        a, c = np.cos(turn), np.sin(turn)
        wide_ = np.abs(fbm(a * (3 + .5 * r), c * (3 + .5 * r), 1.5, 4, .5, seed=seed * 9 + 4))
        thin = np.abs(fbm(a * (7 + 2.6 * r), c * (7 + 2.6 * r), 1.25, 4, .52, seed=seed * 9 + 5))
        return np.maximum(np.exp(-(wide_ / (.030 + .050 * r)) ** 1.5), .72 * np.exp(-(thin / (.040 + .045 * r)) ** 1.5) * smooth(.10, .35, r))
    return only(part, make, x, y, u, v), only(part, rivers, x, y, u, v)


def plain(x, y, away):
    """The river bed before there are pools in it."""
    calm = smooth(1.5, 5, away)
    return .030 * fbm(x, y, 1.6, 4, .5, seed=7) * calm + .13 * fbm(x, y, 7, 4, .45, seed=12) * smooth(3, 11, away) + .55 * fbm(x, y, 42, 4, .46, seed=13) * smooth(12, 70, away) + 3.2 * fbm(x, y, 240, 4, .46, seed=14) * smooth(60, 330, away)


LEVELS = {}


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    away = np.hypot(x, y)
    near = away < 90
    z = plain(x, y, away)
    # Banks on both sides of the bed: low steps of dark sand
    bank = np.abs(x * .82 - y * .57 + 9 * fbm(x, y, 46, 4, .5, seed=20) * smooth(5, 40, away))
    z = z + 1.5 * smooth(17, 27, bank) + 1.1 * smooth(34, 52, bank) * (1 + .5 * fbm(x, y, 18, 4, seed=22))
    height, bed = np.zeros(np.shape(x)), np.zeros(np.shape(x))
    for spec in HILLS:
        here, river = hill(x, y, *spec)
        bed = np.where(here > height, river, bed)
        height = np.maximum(height, here)
    bed = bed * smooth(1.5, 14, height)
    z = z + height * (1 - .17 * bed) + 1.3 * fbm(x, y, 13, 5, .5, seed=47) * smooth(2, 16, height)
    wet, damp = np.zeros(np.shape(x), np.float32), np.zeros(np.shape(x), np.float32)
    for spec in POOLS:
        cx, cy = at_flat(*spec[:2])
        part = np.hypot(x - cx, y - cy) < spec[2] * spec[3] * 3.2
        if not np.any(part):
            continue
        q = np.full(np.shape(x), 9., np.float32)
        q[part] = in_pool(x[part], y[part], spec)
        if spec not in LEVELS:
            LEVELS[spec] = float(plain(np.array([cx]), np.array([cy]), np.array([math.hypot(cx, cy)]))[0]) - .055
        shore = LEVELS[spec] + .035 * np.clip(q - 1, 0, 2) ** .8
        mixed = shore + (np.maximum(z, shore) - shore) * smooth(1.02, 2.1, q)
        z = np.where(q < 2.1, np.where(q < 1, LEVELS[spec], mixed), z)
        wet = np.maximum(wet, smooth(1.012, .992, q))
        damp = np.maximum(damp, smooth(1.75, 1.0, q))
    # Where Huygens fell: a hole as deep as a hand, and then it slid a bit
    px, py = at_flat(*PROBE)
    slid = np.hypot((x - px + .52) / 1.0, (y - py) / .8)
    z = z + (-.085 * np.exp(-(slid / .50) ** 4) + .035 * np.exp(-((slid - .66) / .13) ** 2)) * (1 - wet)
    number = lambda v: np.asarray(v, np.float32)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * MOON_RADIUS), {"wet": number(wet), "damp": number(damp), "bed": number(bed), "high": number(smooth(1.0, 9, height))}


FLOOR = 0.
FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW


def sky():
    middle = land.direction(*SUN[:2])

    def colour(d, up, yaw):
        """Haze without an end. It is brightest low above the ground on the side of the Sun, and dark and brown overhead."""
        c = b.blend(rgb("c07a33"), rgb("a9642a"), smooth(0, 16, up))
        c = b.blend(c, rgb("6f3f1c"), smooth(10, 58, up))
        c = b.blend(c, rgb("4d2b15"), smooth(45, 90, up))
        side = np.degrees(np.arccos(np.clip(d @ middle, -1, 1)))
        c = c * (1 + .75 * np.exp(-(side / 46) ** 2))[..., None] + np.array(rgb("e7a552")) * (.16 * np.exp(-(side / 24) ** 2))[..., None]
        soft = fbm(d[..., 0] * 3 + 9, d[..., 1] * 3 + d[..., 2] * 9, 1.4, 4, .5, seed=91)
        c = c * (1 + .06 * soft * smooth(-2, 12, up))[..., None]
        return b.blend(c, np.array(rgb("5a3a1e")), smooth(-1, -9, up))
    b.sky_picture(colour, 1.35, SUN)
    # The lamp that stands for the light of all that haze is not a thing that a pool can mirror
    for lamp in bpy.context.scene.objects:
        if lamp.type == "LIGHT":
            lamp.visible_glossy = False


# --- What it is made of --------------------------------------------------------------------------------------------------
def finish(n, colour, rough, normal, wet):
    """As the ground of every place, but where it is wet it mirrors."""
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], colour)
    n.put(skin.inputs["Roughness"], rough)
    n.put(skin.inputs["Specular IOR Level"], n.math("ADD", .12, n.math("MULTIPLY", wet, .42)))
    n.put(skin.inputs["Normal"], normal)
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, skin.outputs[0]))


def soil(n):
    p = n.place()
    wet, damp, bed, high = (n.number(name) for name in ("wet", "damp", "bed", "high"))
    grit, dirt, wide = n.noise(p, 60, 8, .7), n.noise(p, 5.5, 8, .6), n.noise(p, .30, 7, .58)
    c = n.mix(n.step(wide, .32, .68), rgb("543c25"), rgb("755636"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .50, .70), .55), c, rgb("8b6a45"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .45), c, rgb("a08057"))
    # Pale ice on the hills, and dark river beds
    ice = n.mix(n.step(dirt, .32, .68), rgb("a98d68"), rgb("cdb48f"))
    ice = n.mix(n.step(n.math("ADD", bed, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .35)), .22, .62), ice, rgb("3a2817"))
    c = n.mix(high, c, ice)
    mud = n.step(n.math("ADD", damp, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .55)), .18, .80)
    c = n.mix(n.math("MULTIPLY", mud, .82), c, rgb("2a1b0f"))
    c = n.mix(wet, c, rgb("0b0603"))
    rough = n.math("SUBTRACT", .92, n.math("ADD", n.math("MULTIPLY", mud, .40), n.math("MULTIPLY", wet, .50)))
    dry = n.math("SUBTRACT", 1., wet)
    up = n.bump(n.math("MULTIPLY", n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.4)), dry), .011)
    finish(n, c, rough, up, n.math("MAXIMUM", wet, n.math("MULTIPLY", mud, .5)))


def pebble_skin(n):
    """Dirty ice: pale on top, and dark and wet where it touches the ground."""
    p = n.local()
    own = n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 22, 8, .68), n.noise(p, 2.6, 7, .6)
    c = n.mix(own, rgb("a88c66"), rgb("d6c09b"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .46, .72), .6), c, rgb("8a6c48"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .74), .35), c, rgb("5d4429"))
    low = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .5)), .05, -.45)
    c = n.mix(n.math("MULTIPLY", low, .8), c, rgb("38261a"))
    finish(n, c, n.math("SUBTRACT", .62, n.math("MULTIPLY", low, .25)), n.bump(grit, .018, n.bump(dirt, .05)), n.math("MULTIPLY", dirt, .4))


def machine(code, other, rough=.5, metal=.4, stain=.5):
    """Painted metal that stood in the rain of Titan since 2005: brown streaks from above."""
    def make(n):
        p = n.local()
        cloud, streak = n.noise(p, 9, 7, .62), n.noise(p, 16, 6, .6, (1, 1, .12))
        c = n.mix(n.step(cloud, .32, .68), rgb(code), rgb(other))
        c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", streak, n.math("MULTIPLY", n.upward(), .10)), .50, .72), stain), c, rgb("5a3b20"))
        skin = n.add("ShaderNodeBsdfPrincipled")
        n.put(skin.inputs["Base Color"], c)
        skin.inputs["Roughness"].default_value, skin.inputs["Metallic"].default_value, skin.inputs["Specular IOR Level"].default_value = rough, metal, .5
        n.put(skin.inputs["Normal"], n.bump(n.noise(p, 60, 5, .6), .0015, n.bump(cloud, .004)))
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, skin.outputs[0]))
    return make


def nylon(n):
    p = n.place()
    dirt, weave = n.noise(p, 3.4, 7, .6), n.noise(p, 40, 5, .6)
    c = n.mix(n.step(dirt, .34, .66), rgb("cdb592"), rgb("efe0c6"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .56, .74), .5), c, rgb("8a6844"))
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    skin.inputs["Roughness"].default_value, skin.inputs["Specular IOR Level"].default_value = .6, .3
    n.put(skin.inputs["Normal"], n.bump(weave, .003, n.bump(dirt, .02)))
    through, both = n.add("ShaderNodeBsdfTranslucent"), n.add("ShaderNodeMixShader")
    n.put(through.inputs[0], c)
    both.inputs[0].default_value = .30
    n.put(both.inputs[1], skin.outputs[0])
    n.put(both.inputs[2], through.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, both.outputs[0]))


# --- Things -----------------------------------------------------------------------------------------------------------------
def pebble(seed):
    r = b.random.Random(seed * 41 + 3)
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=5, radius=.5)
    shift = Vector((seed * 2.3, seed * 1.1, seed * .7))
    stretch = Vector((r.uniform(.95, 1.35), r.uniform(.8, 1.05), r.uniform(.52, .78)))
    for v in shape.verts:
        p = v.co * 2
        p *= 1 + .17 * noise.noise(p * .9 + shift) + .05 * noise.noise(p * 2.7 + shift) + .012 * noise.fractal(p * 9 + shift, .7, 2.1, 3)
        v.co = Vector((p.x * stretch.x, p.y * stretch.y, p.z * stretch.z)) * .5
    mesh = bpy.data.meshes.new(f"Pebble{seed}")
    shape.to_mesh(mesh)
    shape.free()
    return b.rounded(mesh)


def box(middle, size, turn=0., tip=0.):
    """tip = how far it leans outwards"""
    way = Matrix.Rotation(turn, 3, "Z") @ Matrix.Rotation(tip, 3, "Y")
    points = [Vector(middle) + way @ Vector((sx * size[0] / 2, sy * size[1] / 2, sz * size[2] / 2)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return points, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def can(x, y, low, high, wide, n=16, cap=.75):
    return lathe([(.001, low), (wide, low), (wide, high - .012), (wide * cap, high), (.001, high)], n, (x, y, 0))


def huygens():
    """1.3 m wide: a round bottom, a ring with blades that made it spin, and a flat roof full of boxes."""
    yaw, away = PROBE
    x, y = at_flat(yaw, away)
    gold, grey, dark, white = paint("Foil", machine("b98a4c", "93672f", .42, .55)), paint("Plate", machine("aba190", "7f7668", .55, .45)), paint("Dark", machine("3b342c", "241f1a", .5, .3, .3)), paint("White", machine("d6cbb6", "b3a68e", .6, .05))
    turn = lambda a, wide, z: (wide * math.cos(a), wide * math.sin(a), z)
    parts = {gold: [], grey: [], dark: [], white: []}
    parts[gold] += [lathe([(.001, .0), (.24, .012), (.40, .045), (.53, .10), (.615, .18), (.645, .25)], 56), lathe([(.640, .325), (.605, .40), (.555, .47), (.525, .497)], 56)]
    parts[grey] += [lathe([(.645, .25), (.672, .256), (.672, .318), (.640, .325)], 56), lathe([(.525, .497), (.530, .512), (.510, .517), (.001, .517)], 48)]
    for k in range(36):
        a = k / 36 * 2 * math.pi
        parts[grey].append(box(turn(a, .668, .205), (.050, .006, .078), a + .42))
    for k in range(3):  # They let go of Cassini, and of the heat shield
        a = k / 3 * 2 * math.pi + .5
        parts[dark].append(box(turn(a, .675, .345), (.10, .13, .10), a))
        parts[grey].append(box(turn(a, .672, .402), (.075, .10, .018), a))
    for k in range(4):  # The radar that measured how high it was
        a = k / 4 * 2 * math.pi + .22
        parts[white].append(box(turn(a, .742, .236), (.16, .115, .014), a, .16))
    parts[white] += [can(.17, .15, .517, .73, .135, 24, .92), can(-.20, .24, .517, .665, .045), can(-.29, -.12, .517, .675, .045), can(.04, -.33, .517, .64, .075)]
    parts[dark] += [can(-.20, .24, .665, .690, .030), can(-.29, -.12, .675, .70, .030), box((-.05, -.02, .575), (.22, .16, .115), .4), box((.29, -.15, .56), (.13, .17, .085), -.3)]
    parts[gold] += [box((-.33, .06, .55), (.12, .10, .066), .2), box((.02, .37, .553), (.17, .10, .07), .1)]
    # The camera looks out over the edge on the side of the player
    look = math.radians(-62)
    head = [turn(look, r_, z_) for r_, z_ in ((.40, .56), (.52, .565), (.60, .555))]
    parts[grey].append(tube(head, .048, 14, True))
    parts[dark].append(tube([turn(look, r_, z_) for r_, z_ in ((.598, .555), (.622, .551))], .036, 14, True))
    for a in (.35, .35 + math.pi):  # Two arms that felt the wind and the lightning
        parts[white].append(tube([turn(a, .56, .47), turn(a, .78, .50), turn(a, .98, .52)], .010, 6, True))
        parts[dark].append(can(*turn(a, .98, 0)[:2], .47, .57, .022, 10))
    for a in (.9, 3.0, 5.0):  # The belts of the parachute
        parts[white].append(tube([turn(a, .46, .52), turn(a, .30, .62), (.17, .15, .735)], .007, 5))
    tilt = Matrix.Translation((x, y, float(b.level(x, y)[0]) - .085)) @ Matrix.Rotation(math.radians(5.5), 4, "Y") @ Matrix.Rotation(math.radians(-3), 4, "X") @ Matrix.Rotation(math.radians(-yaw + 8), 4, "Z")
    for skin_, all_ in parts.items():
        mesh = meadow.shapes("Huygens" + skin_.name, all_, skin_)
        for face in mesh.polygons:
            face.use_smooth = False
        made = b.put("Huygens" + skin_.name, mesh, near=True)
        made.matrix_world = tilt
        made["faces"] = 100000
        edges = made.modifiers.new("Smooth", "BEVEL")
        edges.width, edges.segments, edges.limit_method = .0035, 1, "ANGLE"
    return x, y


def chute(px, py):
    """The last of the three parachutes: 3 m wide. It fell together, and its lines still run to Huygens."""
    yaw, away = CHUTE
    cx, cy = at_flat(yaw, away)
    turns, rows = 132, 40
    a, t = np.meshgrid(np.arange(turns) / turns * 2 * np.pi, np.linspace(.04, 1, rows))
    wide = 1.75 * (1 + .22 * np.sin(a * 2 + 1) + .10 * np.sin(a * 5 + 2) + .06 * np.sin(a * 11))
    x, y = cx + t * wide * np.cos(a) * 1.15, cy + t * wide * np.sin(a) * .86
    folds = np.abs(np.sin(a * 6 + 1.6 * np.sin(t * 5) + 2.0 * fbm(x, y, .8, 3, seed=61)))
    up = .035 + (.30 * (1 - t ** 1.8) * np.clip(.45 + 1.5 * fbm(x, y, .95, 4, .5, seed=62), .05, 1.2) + .13 * folds ** 1.6 * np.sin(np.pi * np.clip(t * 1.08, 0, 1)) + .05 * np.abs(fbm(x, y, .22, 4, .5, seed=63))) * smooth(1.02, .86, t)
    z = b.level(x.ravel(), y.ravel()).reshape(x.shape) + up
    points = list(zip(x.ravel(), y.ravel(), z.ravel()))
    faces = [(i * turns + j, i * turns + (j + 1) % turns, (i + 1) * turns + (j + 1) % turns, (i + 1) * turns + j) for i in range(rows - 1) for j in range(turns)] + [tuple(range(turns))[::-1]]
    made = b.put("Chute", b.rounded(meadow.shapes("ChuteCloth", [(points, faces)], paint("Nylon", nylon))), near=True)
    made["faces"] = 2600
    lines = []
    for k in range(4):
        r = b.random.Random(k + 5)
        a0 = -.2 - k * .42
        p, q = np.array([cx + 1.55 * math.cos(a0), cy + 1.25 * math.sin(a0)]), np.array([px - .62 + .05 * k, py + .10 * k])
        s = np.linspace(0, 1, 46)
        side = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
        way = p + (q - p) * s[:, None] + side * ((.26 * np.sin(s * 7 + k * 1.7) + .10 * np.sin(s * 19 + k)) * np.sin(s * np.pi))[:, None]
        lines.append(tube([(vx, vy, float(b.level(vx, vy)[0]) + .012) for vx, vy in way], .0085, 5))
    ropes = b.put("Ropes", meadow.shapes("RopesShape", lines, paint("Rope", machine("d8cbb2", "b8a88a", .8, 0., .3))))
    ropes["faces"] = 0


def build():
    px, py = huygens()
    chute(px, py)
    stones = [pebble(i) for i in range(9)]
    skin_ = paint("Pebbles", pebble_skin)
    cx, cy = at_flat(*CHUTE)

    def keep(x, y, s):
        dry = np.ones(np.shape(x), bool)
        for spec in POOLS:
            q = in_pool(x, y, spec)
            dry &= (q > 1.02) | ((s > .07) & (q > .72))
        yaw = np.degrees(np.arctan2(x, y))
        return dry & (np.hypot(x - px, y - py) > .98 + s) & (np.hypot(x - cx, y - cy) > 2.15 + s) & (np.hypot(x, y) > 1.85 + s) & ((s < .11) | (np.hypot(x, y) > 4.5) | (np.abs(yaw) > 70))
    land.scatter(stones, skin_, 2600, .035, .30, 60, 8, sink=.42, keep=keep, power=2.5)
    count = len(land.NEAR)
    small = [mesh.copy() for mesh in stones[:6]]
    for mesh in small:
        mesh.materials.clear()
    land.scatter(small, skin_, 5200, .007, .05, 11, 0, sink=.40, keep=keep, smallest=.0034)
    del land.NEAR[count:]
    places(px, py)


def places(px, py):
    """For Unity: where things are, measured from the eyes of the painter, with y up. A pool: its middle, half as long, half as wide, and the way that it is stretched."""
    turned = lambda way: [round(float(v), 5) for v in land.direction(*way)[[0, 2, 1]]]
    pools = []
    for spec in POOLS:
        x, y = at_flat(*spec[:2])
        pools += [round(x, 3), round(float(b.level(x, y)[0]) - land.EYE, 4), round(y, 3), round(spec[2] * spec[3], 3), spec[2], spec[4]]
    json.dump({"sun": turned(SUN[:2]), "probe": [round(px, 3), round(float(b.level(px, py)[0]) - land.EYE, 3), round(py, 3)], "pools": pools, "below": round(land.EYE + b.BELOW, 4)}, open(os.path.join(b.OUT, "Titan_places.json"), "w"))


far.install()
