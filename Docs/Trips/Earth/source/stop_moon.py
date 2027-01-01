"""The Moon: the plain at Hadley, where Apollo 15 landed in 1971. What the astronauts left behind is still there."""
import json
import math
import os

import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
import moon_things as things
from build_stops import at, land, paint, rgb, smooth, fbm

SUN = (-72, 21, .53, 7.0, (1, .97, .92))
EARTH = (47., 35.)        # Yaw and height of the Earth in the sky. In the game it is a real ball. Really twice as high in the sky, and half as big
DROP = (5.5, 4.5)         # Where the hammer and the feather fall: yaw and distance
LANDER, ROVER, FLAG = (46, 15.5), (-13.5, 9.2), (28.5, 12.)
PIT = (37., 6.6, 1.15)    # A small young crater close to the deck: yaw, distance and radius
# What there is to point at. The robot stands at -25 degrees and the lanterns of the deck at 45 and 135 on both sides, so nothing can be there
EAR = (20., 4.7)          # It felt the ground shake
MIRRORS = (-55., 4.5)     # The panel with 300 small mirrors. Observatories on Earth still shine a laser at it
FACING = (98., 56.)       # Where that panel looks. Really straight at the Earth, but then the player only sees its back
HITS = ((15., 16.5, 1.0), (8., 22., 1.15), (23., 21., .95))  # Where the stones from space fall in the game: yaw, distance, radius of the new crater
# The stone that broke in two, as at Taurus-Littrow, higher than the player, and lower ones: yaw, distance, (wide, deep, high), turn, seed, triangles
SPLIT = (86., 4.2, (3.0, 2.5, 2.95), 21, 5200)
STONES = ((-75, 4.6, (1.35, 1.0, .72), 1.1, 3, 1800), (-84, 3.3, (.62, .5, .40), .2, 4, 900), (-94, 5.3, (1.9, 1.35, 1.25), 2.2, 5, 2200), (-114, 3.6, (.9, .7, .55), .7, 6, 900),
          (-141, 4.5, (1.9, 1.5, 1.35), 2.9, 7, 1800), (-167, 4.9, (1.3, .95, .7), 1.9, 28, 1200), (57, 7.4, (1.0, .8, .6), 1.4, 10, 700),
          (-57, 8.2, (.9, .8, .5), .3, 11, 700), (99, 8.8, (1.5, 1.2, .95), 2.4, 12, 1100), (2, 13.2, (1.1, .9, .6), .9, 13, 500))
# Behind the player, where the sun shines on everything: the station with its instruments, the drill, and a white stone
HIT_PART = (-2., 33., -9.5, 1.5)  # The part of the painting around them, in degrees: left, right, below and above
WHITE, STATION, POWER, MAGNET, DRILL = (141., 3.0), (122., 7.2), (113., 10.2), (133., 9.4), (157., 5.4)
ROVER_TURN = 72           # The way that its nose looks
SIZE = 24.                # How wide the picture of the footprints is, in metres


def pits():
    out = []
    for low, high, reach, count in ((.08, .45, 15, 620), (.45, 2.6, 95, 520), (2.6, 22, 900, 520), (22, 160, 7000, 420), (160, 800, 27000, 130)):
        for _ in range(count):
            size = 1 / (1 / low + (1 / high - 1 / low) * land.rng.random())
            away, angle = reach * math.sqrt(land.rng.random()), land.rng.random() * 2 * math.pi
            x, y = away * math.sin(angle), away * math.cos(angle)
            clear = [(0, 0, 2.6), (*at_flat(*DROP), 1.2), (*at_flat(*LANDER), 5.5), (*at_flat(*ROVER), 2.6), (*at_flat(*PIT[:2]), PIT[2] * 2.4), (*at_flat(*SPLIT[:2]), 2.0), (*at_flat(*FLAG), .8)]
            clear += [(*at_flat(*spot), .9) for spot in (EAR, MIRRORS, WHITE, STATION, POWER, MAGNET, DRILL)] + [(*at_flat(*hit[:2]), hit[2] * 2.2) for hit in HITS]
            if size > 160 and away < 6000:
                continue
            if any(math.hypot(x - cx, y - cy) < size * 1.7 + free for cx, cy, free in clear):
                continue
            out.append((x, y, size, land.rng.random() ** 2.1 * .85))
    return out + [(*at_flat(*PIT[:2]), PIT[2], .97), (-16.5, 13., 2.6, .8), (7.6, 33, 6.5, .7), (*at_flat(-122, 7.4), 1.3, .9), (*at_flat(172, 13.), 2.2, .85), (*at_flat(47, 9300), 1050, .55), (*at_flat(-31, 760), 60, .7)]


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


land.PITS = pits()
land.LEVEL = land.craters(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]
if "hits" in b.ARGS:  # The same place, after the stones from space
    land.PITS += [(*at_flat(yaw, away), size, 1.) for yaw, away, size in HITS]
land.BANDS["mercury"] = ((.3, 34000, 1), (2.5, 30, 1.7), (400, 2200, 2), (4500, 22000, 3))
land.EXPOSURE = 1.55


def hill(x, y, yaw, away, wide, high, seed):
    """The mountains of the Moon are round: four billion years of small impacts wore them down."""
    cx, cy = at_flat(yaw, away)
    q = np.hypot((x - cx), (y - cy) / 1.15) / wide * (1 + .10 * fbm(x, y, wide * 1.1, 4, seed=seed))
    rough = .20 * fbm(x, y, wide * .55, 9, .54, seed=seed + 1) + .035 * fbm(x, y, wide * .12, 6, .6, True, seed=seed + 2)
    return high * np.exp(-q ** 1.7 * 1.3) * (1 + rough)


FLOOR = 0.
PRESSED = []  # The picture of prints(), a bit softer


def pressed(x, y):
    """Footprints and tracks are real hollows with an edge, so the low sun finds them."""
    if "prints_deep" not in globals():
        return 0  # Only the height under the player is measured before the rest of this file is read
    if not PRESSED:
        deep = prints_deep()
        for axis in (0, 1):
            deep = sum(np.roll(deep, k, axis) for k in range(-2, 3)) / 5
        PRESSED.append(deep)
    deep = PRESSED[0]
    n = deep.shape[0]
    i, j = (np.asarray(y) / SIZE + .5) * n - .5, (np.asarray(x) / SIZE + .5) * n - .5
    inside = (i > 1) & (i < n - 2) & (j > 1) & (j < n - 2)
    i, j = np.where(inside, i, 1), np.where(inside, j, 1)
    a, c = np.floor(i).astype(int), np.floor(j).astype(int)
    u, v = i - a, j - c
    value = (deep[a, c] * (1 - u) + deep[a + 1, c] * u) * (1 - v) + (deep[a, c + 1] * (1 - u) + deep[a + 1, c + 1] * u) * v
    return value * inside * .030


def ground(x, y, rings=None):
    away = np.hypot(x, y)
    stand = smooth(1.6, 5, away)
    holes, fresh = land.craters(x, y, rings)
    # Soft bumps and hollows close by: a low sun lays its long shadows over them
    z = 2.4 * fbm(x, y, 210, 6, .5, seed=1) * smooth(4, 120, away) + .13 * fbm(x, y, 2.6, 7, .55, seed=3) * stand + .34 * fbm(x, y, 8.5, 4, .5, seed=12) * smooth(3, 11, away) + .012 * fbm(x, y, .22, 4, .6, seed=9)
    z = z + (holes - land.LEVEL) * (.1 + .9 * stand) + pressed(x, y)
    front = y + .18 * x  # The plain goes down to Hadley Rille, a valley that lava once made
    z = z - 24 * smooth(60, 430, front) * smooth(2600, 1500, np.abs(x))
    middle = 1050 + 170 * np.sin(x / 620 + 1.1) + 70 * np.sin(x / 250)
    inside = np.abs(front - middle)
    z = z - 300 * smooth(640, 150, inside + 46 * fbm(x, y, 260, 6, .55, seed=6)) * (1 + .10 * fbm(x, y, 120, 6, .6, True, seed=7)) + 24 * smooth(middle + 350, middle + 800, front) * smooth(2600, 1500, np.abs(x))
    ledge = np.clip((front - middle - 330) / 320, 0, 1) * smooth(2600, 1500, np.abs(x))
    z = z + 9 * (smooth(.2, .8, (ledge * 7) % 1) - (ledge * 7) % 1) * (ledge > 0) * (ledge < 1) * (.5 + fbm(x, y, 150, 5, .6, seed=8))
    for spec in ((47, 10800, 4300, 3300, 11), (76, 15500, 5200, 2900, 13), (108, 14000, 4200, 2300, 15), (-26, 19500, 4300, 3300, 17), (-2, 24500, 5200, 2700, 19), (20, 23000, 4600, 1700, 21), (-58, 17500, 3900, 1900, 23), (-112, 21000, 6000, 2600, 25), (160, 23000, 7000, 2300, 27), (-150, 15000, 3600, 1100, 29)):
        z = z + hill(x, y, *spec)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * 1.737e6), {"fresh": fresh, "high": np.clip(z / 1500, 0, 1).astype(np.float32)}


FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW  # The far mountains also lift the ground here


def sky():
    def colour(d, up, yaw):
        """Black, also when the sun shines: there is no air to light up. The Earth hangs in it."""
        turn = np.degrees(np.arccos(np.clip(d @ land.direction(*SUN[:2]), -1, 1)))
        c = np.array([1, .97, .92]) * (34 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .05, turn) + .5 * np.exp(-turn / 1.1) + .02 * np.exp(-turn / 6))[..., None]
        return c
    b.sky_picture(colour, 1., SUN)
    # A little light comes back from the hills and from the Earth. It has no shadow of its own, and it shows what stands in the shade
    back = b.bpy.data.lights.new("Back", "SUN")
    back.energy, back.color, back.use_shadow = .20, (.86, .93, 1), False
    made = b.bpy.data.objects.new("Back", back)
    made.rotation_euler = Vector(-land.direction(SUN[0] + 165, 42)).to_track_quat("-Z", "Y").to_euler()
    b.bpy.context.scene.collection.objects.link(made)


# --- Footprints and the tracks of the rover ----------------------------------------------------------------------------
def prints_deep():
    """How deep the dust is pressed down, as a picture of SIZE by SIZE metres around the player."""
    n = 4096 if b.FINE else 2048
    deep = np.zeros((n, n), np.float32)
    r = b.random.Random(4)

    def stamp(x, y, reach, make):
        i, j = int((y / SIZE + .5) * n), int((x / SIZE + .5) * n)
        k = int(reach / SIZE * n) + 2
        if i - k < 0 or j - k < 0 or i + k >= n or j + k >= n:
            return
        v, u = np.mgrid[i - k:i + k, j - k:j + k]
        px, py = (u + .5) / n * SIZE - SIZE / 2 - x, (v + .5) / n * SIZE - SIZE / 2 - y
        part = deep[i - k:i + k, j - k:j + k]
        np.copyto(part, make(px, py, part))

    def foot(x, y, turn):
        c, s = math.cos(turn), math.sin(turn)

        def make(px, py, old):
            u, v = px * c - py * s, px * s + py * c  # v = along the foot
            wide = .062 - .012 * np.cos(v / .165 * np.pi) * (v < 0) + .008 * (v > 0)
            inside = smooth(1.06, .94, np.sqrt((u / wide) ** 2 + (np.abs(v) / .168) ** 5))
            tread = .55 + .45 * smooth(-.25, .25, np.sin(v / .0225 * np.pi))
            edge = np.exp(-(np.sqrt((u / wide) ** 2 + (v / .168) ** 4) - 1.16) ** 2 / .02) * .22
            return old * (1 - inside) - inside * tread * .9 + edge
        stamp(x, y, .27, make)

    def walk(path, side=.10, step=.56):
        points = [Vector(p) for p in path]
        left, carry = 1, 0.
        for p, q in zip(points, points[1:]):
            along = q - p
            turn = math.atan2(along.x, along.y)
            while carry < along.length:
                spot = p + along * (carry / along.length)
                foot(spot.x + math.cos(turn) * side * left + r.gauss(0, .025), spot.y - math.sin(turn) * side * left + r.gauss(0, .03), turn + left * .10 + r.gauss(0, .08))
                left, carry = -left, carry + step * r.uniform(.85, 1.15)
            carry -= along.length

    def wheel(path):
        points = [Vector(p) for p in path]
        for p, q in zip(points, points[1:]):
            along = q - p
            turn, count = math.atan2(along.x, along.y), int(along.length / .05)
            c, s = math.cos(turn), math.sin(turn)
            for k in range(count):
                spot, first = p + along * (k / count), k

                def make(px, py, old):
                    u, v = px * c - py * s, px * s + py * c
                    here = smooth(.125, .108, np.abs(u)) * (np.abs(v) < .032)
                    chevron = np.sin(((v + first * along.length / count) + np.abs(u) * .8) / .085 * 2 * np.pi)
                    return old * (1 - here) - here * (.55 + .35 * smooth(-.3, .3, chevron))
                stamp(spot.x, spot.y, .17, make)

    drop, rover, pit, split, ear, glass, white, station, magnet, drill, flag, lander = (Vector(at_flat(*v[:2])) for v in (DROP, ROVER, PIT, SPLIT, EAR, MIRRORS, WHITE, STATION, MAGNET, DRILL, FLAG, LANDER))
    way = lambda *points: walk(smooth_path(points))
    # The rover came from the left, and stopped with its nose to the right
    turn = Matrix.Rotation(math.radians(-ROVER_TURN), 2)
    curve = [rover + turn @ Vector(p) for p in ((0, -1.4), (-.2, -3.4), (-1.3, -6.0), (-3.6, -8.0), (-6.5, -9.0))]
    for side in (-.92, .92):
        wheel([p for p in smooth_path([c + (turn @ Vector((side, 0))) for c in curve])])
    way(rover + Vector((.6, -1.5)), rover + Vector((1.5, -2.6)), drop + Vector((-.3, 1.2)), drop + Vector((0, .5)))
    way(drop + Vector((.5, .3)), ear + Vector((-.9, .4)), ear + Vector((-.5, 1.0)), pit + Vector((-1.75, -.2)), pit + Vector((-1.4, 1.2)), flag + Vector((-.3, -.6)), Vector((8.0, 11.2)))
    way(ear + Vector((.6, -.9)), pit + Vector((-1.0, -1.8)), split + Vector((-.9, 2.2)), split + Vector((-1.75, .6)), split + Vector((-1.7, -.9)), split + Vector((-.6, -2.3)), white + Vector((1.2, .2)), white + Vector((.4, .75)))
    way(rover + Vector((-1.7, -.8)), rover + Vector((-2.6, -2.6)), glass + Vector((.2, 1.1)), glass + Vector((.9, .5)))
    way(white + Vector((.9, -.2)), station + Vector((-.9, .2)), station + Vector((-.2, -1.0)), magnet + Vector((.2, .9)))
    way(white + Vector((.2, -.8)), drill + Vector((.7, .4)), drill + Vector((-.6, -.7)), Vector((-1.0, -7.4)), Vector((-3.6, -6.2)), Vector((-6.3, -3.0)), Vector((-7.6, -1.0)), Vector((-8.6, 3.0)))
    way(Vector((11.6, 6.4)), Vector((9.2, 4.2)), Vector((8.6, 1.0)), station + Vector((1.6, 1.6)), station + Vector((.9, .3)))
    for spot, count, low, high in ((drop + Vector((0, .45)), 26, .25, .95), (rover + turn @ Vector((1.65, 0)), 26, 0, .9), (rover + turn @ Vector((0, -2.1)), 14, .1, .6), (ear, 12, .95, 1.4), (glass + Vector((.6, .1)), 9, .5, .9), (white, 14, .55, 1.0),
                                   (station, 20, .6, 1.2), (magnet, 9, .6, 1.0), (drill, 20, .45, 1.1), (split + Vector((-1.9, 0)), 9, .0, .7), (flag, 14, .3, .9)):
        for _ in range(count):
            a, d = r.uniform(0, 6.283), r.uniform(low, high)
            foot(spot.x + d * math.cos(a), spot.y + d * math.sin(a), r.uniform(0, 6.283))
    return deep


def prints():
    deep = prints_deep()
    n = deep.shape[0]
    picture = b.bpy.data.images.new("Prints", n, n, alpha=False, float_buffer=True)
    picture.colorspace_settings.name = "Non-Color"
    out = np.ones((n, n, 4), np.float32)
    out[..., :3] = (deep * .5 + .5)[..., None]
    picture.pixels.foreach_set(out.ravel())
    picture.pack()
    return picture


def smooth_path(points, steps=7):
    """A bent line through the points."""
    points = [Vector(p) for p in points]
    points = [points[0] * 2 - points[1], *points, points[-1] * 2 - points[-2]]
    out = []
    for p, q, s, t in zip(points, points[1:], points[2:], points[3:]):
        for k in range(steps):
            u = k / steps
            out.append((q * 2 + (s - p) * u + (p * 2 - q * 5 + s * 4 - t) * u ** 2 + (q * 3 - p - s * 3 + t) * u ** 3) * .5)
    return [*out, points[-2]]


def soil(n):
    p, fresh, high = n.place(), n.number("fresh"), n.number("high")
    grit, dirt, wide = n.noise(p, 75, 8, .70), n.noise(p, 5.5, 8, .6), n.noise(p, .19, 8, .6)
    c = n.mix(n.step(wide, .3, .7), rgb("626060"), rgb("7d7b79"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .0035, 9, .62), .42, .66), .4), c, rgb("5a5856"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .45, .75), .3), c, rgb("8f8b85"))
    c = n.mix(n.math("MULTIPLY", fresh, .6), c, rgb("bdb8b0"))
    bands = n.noise(p, .0030, 6, .55, (.6, .6, 2.2))  # The mountains have slanted layers
    slope = n.mix(n.step(bands, .30, .70), rgb("86827d"), rgb("959089"))
    slope = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .0016, 9, .66), .50, .66), .6), slope, rgb("6d6a66"))
    c = n.mix(n.step(high, .04, .5), c, slope)
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 21, 4, .6), .64, .70), .35), c, rgb("aaa59d"))  # Pale crumbs
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .35), c, rgb("4a4744"))
    wrap = n.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    n.put(wrap.inputs[0], p)
    wrap.inputs[1].default_value, wrap.inputs[2].default_value = (1 / SIZE, 1 / SIZE, 0), (.5, .5, 0)
    marks = n.add("ShaderNodeTexImage", image=prints(), extension="CLIP", interpolation="Cubic")
    n.put(marks.inputs[0], wrap.outputs[0])
    flat = n.add("ShaderNodeVectorMath", operation="LENGTH")
    n.put(flat.inputs[0], p)
    near = n.step(flat.outputs["Value"], SIZE * .49, SIZE * .44)
    deep = n.mix(near, (.5, .5, .5), marks.outputs[0])
    tone = n.add("ShaderNodeSeparateColor")
    n.put(tone.inputs[0], deep)
    c = n.mix(n.math("MULTIPLY", n.step(tone.outputs[0], .47, .1), .42), c, rgb("4b4845"))
    up = n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.6)), .014)
    up = n.bump(tone.outputs[0], .085, up)
    land.finish(n, c, .95, up)


def gravel(n):
    p, own = n.local(), n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    c = n.mix(n.step(dirt, .3, .7), rgb("55524f"), rgb("86827d"))
    c = n.mix(n.math("MULTIPLY", own, .35), c, rgb("a39f98"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .85, 1.25)
    land.finish(n, n.mix(n.math("MULTIPLY", dust, .55), c, rgb("77736e")), .9, n.bump(grit, .035, n.bump(dirt, .09)))


# --- Stones ------------------------------------------------------------------------------------------------------------------
def breccia(n):
    """The large stones at the foot of the mountains are pieces of many older stones, melted together by an impact. Dust lies on top."""
    p, w = n.local(), n.place()
    grit, dirt, wide = n.noise(p, 34, 8, .7), n.noise(p, 5.5, 8, .62), n.noise(p, 1.3, 5, .55)
    c = n.mix(n.step(wide, .32, .68), rgb("5d5a57"), rgb("837e78"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 4.1, 3, .5), .60, .645), .42), c, rgb("a5a097"))  # Pale pieces
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 6.3, 3, .5, (1.3, 1, .8)), .62, .655), .5), c, rgb("3f3c3a"))  # Dark ones
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .72), .30), c, rgb("413e3b"))
    pits = n.step(n.noise(p, 58, 2, .5), .66, .74)  # Holes of grains of dust that hit it
    c = n.mix(n.math("MULTIPLY", pits, .5), c, rgb("b9b4aa"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .55)), .92, 1.22)
    c = n.mix(n.math("MULTIPLY", dust, .8), c, rgb("716e6a"))
    land.finish(n, c, .92, n.bump(n.math("SUBTRACT", grit, n.math("MULTIPLY", pits, .5)), .02, n.bump(dirt, .07)))


def stones_close():
    """Large stones on both sides. They are what the player leans past to see more."""
    skin_, detail = paint("Breccia", breccia), 7 if b.FINE else 6
    yaw, away, size, seed, faces = SPLIT
    x, y = at_flat(yaw, away)
    a = math.radians(yaw)
    along = Vector((math.cos(a), -math.sin(a), 0))   # The crack looks at the player, so the land behind it shows through
    lean = Vector((math.cos(a) * .96 + math.sin(a) * .2, -math.sin(a) * .96 + math.cos(a) * .2, .22))
    for name, normal, reach, shift, tip in (("SplitLeft", lean, -.05, -.10, -.03), ("SplitRight", -lean, .05, .26, .075)):
        mesh = far.boulder(name, seed, size, detail, ((normal, reach),), slices=15)
        mesh.materials.append(skin_)
        spot = Vector((x, y, 0)) + along * shift
        axis = Vector((math.sin(a), math.cos(a), 0))
        made = far.stand(name, mesh, spot.x, spot.y, 0, .40, faces)
        made.rotation_euler = Matrix.Rotation(tip, 4, axis).to_euler()
    for yaw, away, size, turn, seed, faces in STONES:
        mesh = far.boulder(f"Stone{seed}", seed, size, 6 if away < 5 else 5)
        mesh.materials.append(skin_)
        far.stand(f"Stone{seed}", mesh, *at_flat(yaw, away), turn, size[2] * .17, faces)
    r = b.random.Random(8)  # Pieces that broke off
    chips = [far.boulder(f"Chip{i}", i + 40, (1, .8, .6), 4) for i in range(5)]
    for mesh in chips:
        mesh.materials.append(skin_)
    for _ in range(34):
        turn, out, s = r.uniform(0, 6.283), r.uniform(1.35, 2.7), .05 + .22 * r.random() ** 3
        px, py = x + out * math.cos(turn), y + out * math.sin(turn)
        if math.hypot(px, py) > 2.2:
            made = far.stand(f"Chip", chips[r.randrange(5)], px, py, r.uniform(0, 6.283), s * .12, 220)
            made.scale = (s,) * 3
            if s < .09:
                land.NEAR.remove(made)


def build():
    stones = [land.rock(i, 5) for i in range(10)]
    clear = [(0, 0, 1.75), (*at_flat(*DROP), 1.1), (*at_flat(*ROVER), 2.3), (*at_flat(*LANDER), 3.2), (*at_flat(*PIT[:2]), PIT[2] * 1.3), (*at_flat(*SPLIT[:2]), 1.7), (*at_flat(*FLAG), .4)]
    clear += [(*at_flat(*spot), size) for spot, size in ((EAR, 1.0), (MIRRORS, .8), (WHITE, 1.05), (STATION, .8), (POWER, .7), (MAGNET, .9), (DRILL, 1.0))]
    clear += [(*at_flat(yaw, away), max(size[:2]) * .55) for yaw, away, size, *_ in STONES] + [(*at_flat(yaw, away), size * 2.4) for yaw, away, size in HITS]

    def keep(px, py, s):
        yaw = np.degrees(np.arctan2(px, py))
        in_view = (np.abs(yaw) < 33) & (np.hypot(px, py) < 12)  # Nothing big in front of what there is to see
        return np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & ((s < .075) | ~in_view) & (s < .004 + .010 * np.hypot(px, py) ** 1.25)
    land.scatter(stones, paint("stone", gravel), 1500, .022, 1.0, 700, 11, keep=keep)
    count = len(land.NEAR)
    pebbles = [mesh.copy() for mesh in stones[:6]]
    for mesh in pebbles:
        mesh.materials.clear()
    land.scatter(pebbles, paint("pebble", gravel), 2200, .008, .05, 14, 0, sink=.12, keep=keep, smallest=.0035)   # Only painted
    blocks = [mesh.copy() for mesh in stones[:5]]
    for mesh in blocks:
        mesh.materials.clear()
    edge = lambda px, py, s: (np.hypot(px, py) > 60) & (np.abs(py + .18 * px - 640) < 330)  # Along the edge of the valley
    land.scatter(blocks, paint("block", gravel), 2600, .5, 6., 1500, 0, keep=edge, smallest=.002)
    del land.NEAR[count:]
    stones_close()
    things.skins()
    earth = land.direction(*EARTH)
    things.lander(*LANDER)
    things.rover(*ROVER, ROVER_TURN, earth)
    things.flag(*FLAG)
    things.ear(*EAR)
    glass = things.mirrors(*MIRRORS, FACING)
    things.white_stone(*WHITE)
    things.station(STATION, POWER, MAGNET, earth)
    hole = things.drill(*DRILL)
    station = at_flat(*STATION)
    things.cable([at_flat(*EAR), at_flat(38, 4.3), at_flat(60, 6.2), at_flat(78, 7.0), at_flat(104, 6.6), station], .04, "EarCable")
    things.cable([hole, at_flat(134, 6.0), station], .03, "HeatCable")
    places(glass)


def places(glass):
    """For Unity: where things are, measured from the eyes of the painter, with y up."""
    unity = lambda p: [round(float(v), 4) for v in (p[0], p[2] - land.EYE, p[1])]
    out = {"glass": [unity(p) for p in glass], "ear": unity(at(*EAR)), "earth": unity(land.direction(*EARTH) + np.array([0, 0, land.EYE])), "hits": [{"at": unity(at(yaw, away)), "size": size} for yaw, away, size in HITS]}
    # A sheet over the ground where the new craters come. It hangs a little towards the eyes, so the ground never shows through
    yaws, aways = np.radians(np.linspace(HIT_PART[0], HIT_PART[1], 40)), np.linspace(12.6, 26.6, 36)
    x, y = np.outer(aways, np.sin(yaws)), np.outer(aways, np.cos(yaws))
    points = np.stack([x, ground(x, y)[0] - land.EYE, y], -1) * .985
    out["sheet"] = {"columns": 40, "rows": 36, "points": np.round(points, 4).ravel().tolist()}
    out["part"] = [(HIT_PART[0] + 180) / 360, (HIT_PART[2] + 90) / 180, (HIT_PART[1] - HIT_PART[0]) / 360, (HIT_PART[3] - HIT_PART[2]) / 180]
    with open(os.path.join(b.OUT, "Moon_places.json"), "w") as f:
        json.dump(out, f)


far.install()
