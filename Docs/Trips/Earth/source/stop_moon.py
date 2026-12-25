"""The Moon: the plain at Hadley, where Apollo 15 landed in 1971. What the astronauts left behind is still there."""
import math

import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
from build_stops import at, land, lathe, meadow, paint, put, rgb, ring, rounded, skin, smooth, fbm, tube

SUN = (-72, 21, .53, 7.0, (1, .97, .92))
EARTH = (47., 35., 4.6)  # Yaw, height and size in degrees. Really twice as high in the sky, and half as big
DROP = (3., 4.7)          # Where the hammer and the feather fall: yaw and distance
LANDER, ROVER, FLAG = (31, 23), (-13, 10.5), (14, 17)
SIZE = 24.                # How wide the picture of the footprints is, in metres


def pits():
    out = []
    for low, high, reach, count in ((.08, .45, 15, 520), (.45, 2.6, 95, 420), (2.6, 22, 900, 420), (22, 160, 7000, 260)):
        for _ in range(count):
            size = 1 / (1 / low + (1 / high - 1 / low) * land.rng.random())
            away, angle = reach * math.sqrt(land.rng.random()), land.rng.random() * 2 * math.pi
            x, y = away * math.sin(angle), away * math.cos(angle)
            clear = [(0, 0, 2.6), (*at_flat(*DROP), 1.2), (*at_flat(*LANDER), 5.5), (*at_flat(*ROVER), 2.6)]
            if any(math.hypot(x - cx, y - cy) < size * 1.7 + free for cx, cy, free in clear):
                continue
            out.append((x, y, size, land.rng.random() ** 2.1 * .85))
    return out + [(-7.5, 15.5, 2.6, .8), (7.6, 31, 6.5, .7), (*at_flat(47, 9300), 1050, .55), (*at_flat(-31, 760), 60, .7)]


def at_flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


land.PITS = pits()
land.LEVEL = land.craters(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]
land.BANDS["mercury"] = ((.3, 34000, 1), (2.5, 30, 1.7), (400, 2200, 2), (4500, 22000, 3))
land.EXPOSURE = 1.55


def hill(x, y, yaw, away, wide, high, seed):
    """The mountains of the Moon are round: four billion years of small impacts wore them down."""
    cx, cy = at_flat(yaw, away)
    q = np.hypot((x - cx), (y - cy) / 1.15) / wide * (1 + .10 * fbm(x, y, wide * 1.1, 4, seed=seed))
    return high * np.exp(-q ** 1.7 * 1.3) * (1 + .20 * fbm(x, y, wide * .55, 6, .5, seed=seed + 1))


FLOOR = 0.


def ground(x, y, rings=None):
    away = np.hypot(x, y)
    stand = smooth(1.6, 5, away)
    holes, fresh = land.craters(x, y, rings)
    z = 2.4 * fbm(x, y, 210, 6, .5, seed=1) * smooth(4, 120, away) + .075 * fbm(x, y, 2.6, 7, .55, seed=3) * stand + .012 * fbm(x, y, .22, 4, .6, seed=9)
    z = z + (holes - land.LEVEL) * (.1 + .9 * stand)
    front = y + .18 * x  # The plain goes down to Hadley Rille, a valley that lava once made
    z = z - 24 * smooth(60, 430, front) * smooth(2600, 1500, np.abs(x))
    middle = 1050 + 170 * np.sin(x / 620 + 1.1) + 70 * np.sin(x / 250)
    inside = np.abs(front - middle)
    z = z - 300 * smooth(640, 150, inside + 46 * fbm(x, y, 260, 6, .55, seed=6)) * (1 + .10 * fbm(x, y, 120, 6, .6, True, seed=7)) + 24 * smooth(middle + 350, middle + 800, front) * smooth(2600, 1500, np.abs(x))
    for spec in ((47, 10800, 4300, 3300, 11), (76, 15500, 5200, 2900, 13), (108, 14000, 4200, 2300, 15), (-26, 19500, 4300, 3300, 17), (-2, 24500, 5200, 2700, 19), (20, 23000, 4600, 1700, 21), (-58, 17500, 3900, 1900, 23), (-112, 21000, 6000, 2600, 25), (160, 23000, 7000, 2300, 27), (-150, 15000, 3600, 1100, 29)):
        z = z + hill(x, y, *spec)
    return z - FLOOR - b.BELOW - away ** 2 / (2 * 1.737e6), {"fresh": fresh, "high": np.clip(z / 1500, 0, 1).astype(np.float32)}


FLOOR = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0]) + b.BELOW  # The far mountains also lift the ground here


def sky():
    def colour(d, up, yaw):
        """Black, also when the sun shines: there is no air to light up. The Earth hangs in it."""
        turn = np.degrees(np.arccos(np.clip(d @ land.direction(*SUN[:2]), -1, 1)))
        c = np.array([1, .97, .92]) * (34 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .05, turn) + .5 * np.exp(-turn / 1.1) + .02 * np.exp(-turn / 6))[..., None]
        return c + earth(d)
    b.sky_picture(colour, 1., SUN)


def earth(d):
    """Our own planet: seas, land, clouds and the night on its far side."""
    middle = land.direction(*EARTH[:2])
    side = np.cross(middle, [0, 0, 1.])
    side /= np.linalg.norm(side)
    up = np.cross(side, middle)
    scale = 1 / math.tan(math.radians(EARTH[2] / 2))
    x, y, ahead = (d @ side) * scale, (d @ up) * scale, d @ middle
    q = np.sqrt(x * x + y * y)
    on = (ahead > .9) & (q < 1.25)
    c = np.zeros(d.shape)
    x, y, q = x[on], y[on], q[on]
    z = np.sqrt(np.clip(1 - q * q, 0, 1))
    tilt = math.radians(23)
    p = np.stack([x * math.cos(tilt) - y * math.sin(tilt), x * math.sin(tilt) + y * math.cos(tilt), z], -1)
    lon, lat = np.arctan2(p[:, 0], p[:, 2]) + math.radians(12), np.arcsin(np.clip(p[:, 1], -1, 1))
    ground_colour = world_map(np.degrees(lon), np.degrees(lat))
    sun = land.direction(*SUN[:2])
    light = np.clip(x * (sun @ side) + y * (sun @ up) + z * (-(sun @ middle) + .15), 0, None)
    light = smooth(0, .75, light)
    disc = smooth(1.0, 1 - .035 * EARTH[2] / 4.4, q)
    air = np.exp(-np.clip(q - .985, 0, None) / .035) * smooth(1.25, 1.0, q) * smooth(-.15, .5, x * (sun @ side) + y * (sun @ up))
    rim = (1 - z) ** 2.4
    seen = (ground_colour * (1 - .55 * rim[:, None]) + np.array(rgb("6fb4ff")) * .55 * rim[:, None]) * light[:, None] * 1.15
    c[on] = seen * disc[:, None] + np.array(rgb("58a6ff")) * (.55 * air * (1 - disc))[:, None]
    return c


def world_map(lon, lat):
    """The picture of the Earth that the game has. Longitude 0 is in the middle of it."""
    import os
    ours = os.path.join(b.HERE, "..", "..", "..", "..", "Assets", "Art", "Textures", "Space", "earthTexture.jpg")
    picture = b.bpy.data.images.load(os.environ.get("SOLAR_EARTH_MAP", os.path.abspath(ours)))
    w, h = picture.size
    data = np.empty(w * h * picture.channels, np.float32)
    picture.pixels.foreach_get(data)
    data = data.reshape(h, w, -1)[..., :3]
    i = ((lon / 360 + .5) % 1 * (w - 1)).astype(int)
    j = np.clip((lat / 180 + .5) * (h - 1), 0, h - 1).astype(int)
    c = data[j, i]
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) * 1.5


# --- Footprints and the tracks of the rover ----------------------------------------------------------------------------
def prints():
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

    drop, rover, flag = (Vector(at_flat(*v)) for v in (DROP, ROVER, FLAG))
    curve = [rover + Vector((-.92 + .2, -1.6)), rover + Vector((-1.5, -4)), rover + Vector((-2.8, -6.6)), rover + Vector((-5.2, -9)), rover + Vector((-9, -11))]
    for shift in (Vector((0, 0)), Vector((1.75, .35))):
        wheel([Vector(p) + shift for p in smooth_path(curve)])
    ahead = [Vector(p) for p in smooth_path([rover + Vector((.2, 1.8)), rover + Vector((.9, 4.5)), rover + Vector((2.6, 7))])]
    wheel(ahead), wheel([p + Vector((1.7, -.2)) for p in ahead])
    walk(smooth_path([rover + Vector((1.5, 0)), rover + Vector((2.0, -2.5)), drop + Vector((-.3, 1.4)), drop + Vector((0, .5))]))
    walk(smooth_path([drop + Vector((.7, .35)), drop + Vector((1.8, 2)), drop + Vector((4.2, 4.4)), Vector((8.4, 11.5))]))
    walk(smooth_path([rover + Vector((1.7, -.8)), rover + Vector((3.2, .5)), Vector((2.9, 11.6))]))
    walk(smooth_path([Vector((3.4, 5.6)), Vector((3.5, 3.0)), Vector((4.7, .4)), Vector((8, -1.6)), Vector((11.6, -1.9))]))
    for _ in range(26):
        a, d = r.uniform(0, 6.283), r.uniform(.25, .95)
        foot(drop.x + d * math.cos(a), drop.y + .45 + d * math.sin(a) * .8, r.uniform(0, 6.283))
    for _ in range(22):
        foot(rover.x + r.uniform(1.25, 2.1), rover.y + r.uniform(-1.5, 1.6), r.uniform(0, 6.283))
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
    c = n.mix(n.step(high, .1, .8), c, rgb("8f8b86"))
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


# --- What the astronauts left --------------------------------------------------------------------------------------------
def lander():
    """The lower half of the lander Falcon. The upper half took the two astronauts home."""
    gold = paint("Foil", skin("c08a3a", "e0b060", .34, 3., .85, .05, .6))
    dark = paint("FoilDark", skin("2b2926", "45403a", .5, 3., .6, .05, .4))
    grey = paint("Strut", skin("9b978f", "b9b4ab", .5, 4., .5))
    corner = lambda w, cut: [(w, cut), (cut, w), (-cut, w), (-w, cut), (-w, -cut), (-cut, -w), (cut, -w), (w, -cut)]

    def box(w, cut, z0, z1):
        points = [(x, y, z0) for x, y in corner(w, cut)] + [(x, y, z1) for x, y in corner(w, cut)]
        return points, [(k, (k + 1) % 8, (k + 1) % 8 + 8, k + 8)[::-1] for k in range(8)] + [tuple(range(8)), tuple(range(8, 16))[::-1]]
    side = [([Vector(p) for p in box(2.12, 1.0, 1.45, 3.1)[0]], [f]) for f in box(2.12, 1.0, 1.45, 3.1)[1]]
    pieces = [("LanderGold", side[1::2] + [box(2.0, .9, 3.1, 3.16)], gold), ("LanderDark", side[0::2] + [lathe([(.75, 1.5), (.5, 1.25), (.62, .95), (.78, .62)], 24), box(1.0, .5, 3.16, 3.30)], dark)]
    legs = []
    for k in range(4):
        a = math.radians(90 * k)
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        foot = u * 4.55 + Vector((0, 0, .17))
        legs += [tube([u * 2.3 + Vector((0, 0, 3.0)), foot], .085, 10), tube([u * 2.1 + v * .95 + Vector((0, 0, 1.6)), foot.lerp(u * 2.3 + Vector((0, 0, 3)), .42)], .05, 8), tube([u * 2.1 - v * .95 + Vector((0, 0, 1.6)), foot.lerp(u * 2.3 + Vector((0, 0, 3)), .42)], .05, 8),
                 tube([u * 2.1 + v * .95 + Vector((0, 0, 3.0)), foot.lerp(u * 2.3 + Vector((0, 0, 3)), .72)], .04, 8), tube([u * 2.1 - v * .95 + Vector((0, 0, 3.0)), foot.lerp(u * 2.3 + Vector((0, 0, 3)), .72)], .04, 8), lathe([(.05, .22), (.30, .16), (.47, .05), (.40, .0), (.01, 0)], 20, u * 4.55)]
    a = Vector((1, 0, 0))  # The ladder is on one leg
    p, q = a * 2.42 + Vector((0, 0, 3.05)), a * 4.15 + Vector((0, 0, .85))
    for s in (-.2, .2):
        legs.append(tube([p + Vector((.1, s, 0)), q + Vector((.1, s, 0))], .022, 6))
    legs += [tube([p.lerp(q, k / 9) + Vector((.1, -.2, 0)), p.lerp(q, k / 9) + Vector((.1, .2, 0))], .018, 6) for k in range(10)]
    pieces.append(("LanderLegs", legs, grey))
    where = at(*LANDER)
    frame = Matrix.Translation(where) @ Matrix.Rotation(math.radians(-LANDER[0] - 128), 4, "Z") @ Matrix.Rotation(math.radians(5), 4, "Y")
    for name, parts, material in pieces:
        put(name, meadow.shapes(name, parts, material)).matrix_world = frame


def rover():
    """The first car on another world."""
    metal, wire = paint("Frame", skin("a29d94", "c7c1b6", .45, 5., .6)), paint("Wire", skin("6f6b65", "8f8a82", .6, 9., .4))
    cloth, orange, dish = paint("Cloth", skin("b9b2a4", "d4cdbf", .9, 12., 0, .02)), paint("Fender", skin("b5622c", "cc7b3e", .6)), paint("Dish", skin("c9a35a", "e2c27a", .4, 6., .7))
    glass = paint("Lens", skin("101114", "22242a", .2, 6., 0, 0, .6))
    block = lambda x0, x1, y0, y1, z0, z1: meadow.block(x0, x1, y0, y1, z0, z1)
    wheels = []
    for x in (-.92, .92):
        for y in (-1.15, 1.15):
            wheels += [lathe_x([(.34, -.12), (.405, -.08), (.41, 0), (.405, .08), (.34, .12)], 36, (x, y, .41)), lathe_x([(.05, -.10), (.36, -.04), (.36, .04), (.05, .10)], 18, (x, y, .41))]
    pieces = [("RoverWheels", wheels, wire),
              ("RoverFrame", [block(-.62, .62, -1.5, 1.5, .50, .58), block(-.62, .62, 1.0, 1.55, .58, .84), block(-.55, .55, -1.55, -.85, .58, 1.12), tube([(-.62, -1.15, .5), (-.9, -1.15, .41)], .04), tube([(.62, -1.15, .5), (.9, -1.15, .41)], .04), tube([(-.62, 1.15, .5), (-.9, 1.15, .41)], .04), tube([(.62, 1.15, .5), (.9, 1.15, .41)], .04),
                              tube([(0, .52, .55), (0, .60, 1.08)], .03), block(-.16, .16, .48, .72, 1.05, 1.28), tube([(-.46, 1.45, .8), (-.46, 1.45, 1.95)], .02), tube([(.42, 1.45, .8), (.42, 1.45, 1.42)], .02)], metal),
              ("RoverSeats", [block(-.58, -.08, -.55, -.05, .82, .87), block(.08, .58, -.55, -.05, .82, .87), block(-.58, -.08, -.62, -.56, .87, 1.42), block(.08, .58, -.62, -.56, .87, 1.42)], cloth),
              ("RoverFenders", [([(x + s, y + .50 * math.cos(t), .41 + .50 * math.sin(t)) for t in np.linspace(.5, 2.64, 9) for s in (-.15, .15)], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)]) for x in (-.92, .92) for y in (-1.15, 1.15)], orange),
              ("RoverDish", [tilted(lathe([(.02, 0), (.18, .02), (.34, .07), (.48, .15)], 28), (-.46, 1.45, 1.95), -35)], dish),
              ("RoverCamera", [block(.32, .52, 1.32, 1.62, 1.42, 1.60)], metal), ("RoverLens", [lathe([(.01, 0), (.05, 0), (.05, .1), (.01, .1)], 12, (.42, 1.68, 1.46))], glass)]
    frame = Matrix.Translation(at(*ROVER)) @ Matrix.Rotation(math.radians(158), 4, "Z")
    for name, parts, material in pieces:
        mesh = meadow.shapes(name, parts, material)
        if name in ("RoverWheels", "RoverDish"):
            rounded(mesh)
        put(name, mesh).matrix_world = frame


def lathe_x(rows, n, middle):
    """The same as lathe, but lying down: a wheel."""
    points, quads = lathe(rows, n)
    return [(z + middle[0], x + middle[1], y + middle[2]) for x, y, z in points], quads


def tilted(part, where, turn):
    frame = Matrix.Translation(where) @ Matrix.Rotation(math.radians(turn), 4, "X")
    return [frame @ Vector(p) for p in part[0]], part[1]


def flag():
    """Fifty years of sunlight without any air took nearly all of its colour."""
    def cloth(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        stripe = n.step(n.math("SINE", n.math("MULTIPLY", split.outputs[2], 2 * math.pi / .137)), -.2, .2)
        c = n.mix(stripe, rgb("dcd6cc"), rgb("cbb3a8"))
        corner = n.math("MULTIPLY", n.step(split.outputs[0], .50, .48), n.step(split.outputs[2], 1.64, 1.66))
        land.finish(n, n.mix(corner, c, rgb("a9adb6")), .9)
    pole = paint("Pole", skin("b7b2a8", rough=.4, metal=.6))
    wave = lambda u, v: Vector((u * 1.25, .05 * math.sin(u * 9 + v * 2) * (.3 + u) + .03 * math.sin(v * 7), 1.35 + v * .82))
    points = [wave(i / 24, j / 10) for j in range(11) for i in range(25)]
    faces = [(j * 25 + i, j * 25 + i + 1, (j + 1) * 25 + i + 1, (j + 1) * 25 + i) for j in range(10) for i in range(24)]
    frame = Matrix.Translation(at(*FLAG)) @ Matrix.Rotation(math.radians(-18), 4, "Z") @ Matrix.Rotation(math.radians(2.5), 4, "Y")
    put("Flag", rounded(meadow.shapes("Flag", [(points, faces)], paint("Cloth2", cloth)))).matrix_world = frame
    put("FlagPole", meadow.shapes("FlagPole", [tube([(-.02, 0, -.3), (-.02, 0, 2.22)], .014, 8), tube([(-.02, 0, 2.18), (1.27, 0, 2.18)], .010, 8)], pole)).matrix_world = frame


def build():
    stones = [land.rock(i, 5) for i in range(10)]
    x, y = at_flat(*DROP)
    clear = [(0, 0, 1.75), (x, y, 1.1), (*at_flat(*ROVER), 1.7), (*at_flat(*LANDER), 3.2)]
    keep = lambda px, py, s: np.all([np.hypot(px - cx, py - cy) > cr + s for cx, cy, cr in clear], 0) & ((s < .075) | (np.abs(np.degrees(np.arctan2(px, py))) > 33) | (np.hypot(px, py) > 12))  # Nothing big in front of what there is to see
    land.scatter(stones, paint("stone", gravel), 760, .03, 1.1, 700, 11, keep=keep)
    lander(), rover(), flag()
    b.deck()
