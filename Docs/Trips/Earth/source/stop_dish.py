"""The hills west of Madrid on a summer evening, where a dish of 70 metres wide listens to spacecraft. The big dish turns, so it is a real
model in the game (build_dish.py). Two smaller ones are in the picture."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
from build_stops import land, lathe, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube

DISH = (7., 104.)  # Yaw and distance of the big one
SUN = (-64., -5.)  # It has just set
YARD = (DISH[1] * math.sin(math.radians(DISH[0])), DISH[1] * math.cos(math.radians(DISH[0])))
FLOOR = -7.5
land.BANDS["mars"] = ((.3, 42000, 1), (1.8, 14, 1.5), (4000, 26000, 2.5))
land.HAZE["mars"] = 26000.
land.EXPOSURE = 1.


def ground(x, y, rings=None):
    away, yaw = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    stand = smooth(1.7, 6, away)
    z = .09 * fbm(x, y, 2.6, 5, .5, seed=1) * stand + .55 * fbm(x, y, 17, 5, .5, seed=2) * smooth(4, 25, away) + 3.4 * fbm(x, y, 75, 5, .5, seed=3) * smooth(20, 120, away)
    z = z - 7.5 * smooth(10, 62, y) + 15 * smooth(12, 130, -y)
    z = z + 34 * smooth(150, 620, away) * (fbm(x, y, 420, 6, .5, seed=4) + .32) + 95 * smooth(400, 2600, away) * (fbm(x, y, 1500, 6, .5, seed=5) + .25)
    range_ = np.exp(-((yaw + 34) / 62) ** 2) + .5 * np.exp(-((yaw - 60) / 40) ** 2)
    z = z + smooth(7000, 21000, away) * range_ * (980 + 720 * fbm(x, y, 6500, 7, .52, True, seed=6) + 160 * fbm(x, y, 1500, 6, .55, seed=7))
    q = np.hypot(x - YARD[0], (y - YARD[1]) * 1.05)
    yard = smooth(66, 44, q + 6 * fbm(x, y, 40, 3, seed=8))
    z = z * (1 - yard) + FLOOR * yard
    road = np.abs(x - (YARD[0] - 34 - .010 * (y - 60) ** 2)) * (y < YARD[1]) * (y > 5) + 99 * ((y >= YARD[1]) | (y <= 5))
    return z - b.BELOW - away ** 2 / (2 * 6.37e6), {"yard": yard.astype(np.float32), "road": smooth(3.0, 2.4, road).astype(np.float32), "far": smooth(300, 1600, away).astype(np.float32), "high": np.clip(z / 1500, 0, 1).astype(np.float32)}


def sky():
    def colour(d, up, yaw):
        """Half an hour after sunset, without a cloud."""
        turn = (yaw - SUN[0] + 180) % 360 - 180
        side = np.exp(-(np.abs(turn) / 66.) ** 1.7)
        low = b.blend(rgb("46507a"), np.array(rgb("f7924a")) * 1.1, side)
        belt = b.blend(rgb("7a6a93"), rgb("e8a06a"), side)  # Pink above the shadow of the Earth, on the other side of the sky
        middle = b.blend(rgb("44588f"), rgb("a08a9c"), side * .8)
        c = low + (belt - low) * smooth(1, 9, up)[..., None]
        c = c + (middle - c) * smooth(7, 24, up)[..., None]
        c = c + (np.asarray(rgb("22356e")) - c) * smooth(18, 50, up)[..., None]
        c = c + (np.asarray(rgb("131f4a")) - c) * smooth(42, 90, up)[..., None]
        return c + np.array(rgb("ffb45a")) * (.55 * np.exp(-(np.abs(turn) / 26.) ** 2) * np.exp(-np.clip(up + 1, 0, None) / 3.4))[..., None]
    b.sky_picture(colour, 7., (-60, 9, 30., .42, (1, .60, .36)), .55)  # The glow in the west still gives a direction to the light


def soil(n):
    p, yard, road, far, high = n.place(), n.number("yard"), n.number("road"), n.number("far"), n.number("high")
    grit, dirt, wide = n.noise(p, 60, 8, .70), n.noise(p, 3.1, 8, .6), n.noise(p, .13, 8, .6)
    earth = n.mix(n.step(dirt, .3, .7), rgb("6e5636"), rgb("93764a"))
    dry = n.mix(n.step(wide, .3, .7), rgb("a88c50"), rgb("c9ad6c"))
    c = n.mix(n.step(n.math("ADD", wide, n.math("MULTIPLY", dirt, .5)), .55, .85), earth, dry)
    oaks = n.step(n.noise(p, .020, 9, .74), .50, .60)  # Far away the trees are only dark dots
    c = n.mix(n.math("MULTIPLY", far, n.math("MULTIPLY", oaks, .9)), c, rgb("2c3520"))
    blue = n.mix(n.step(n.noise(p, .0025, 9, .66), .4, .6), rgb("3a4030"), rgb("6b6654"))
    c = n.mix(n.step(high, .10, .30), c, blue)
    gravel = n.mix(grit, rgb("8d857a"), rgb("b3aa9c"))
    c = n.mix(yard, c, gravel)
    c = n.mix(road, c, n.mix(grit, rgb("4b4a4c"), rgb("66646a")))
    land.finish(n, c, .93, n.bump(n.math("ADD", grit, dirt), .016))


def small_dish(yaw, away, wide, face, up):
    """One of the neighbours, 34 metres wide."""
    white, steel = paint("White", skin("d9d6d0", "f0ede6", .6, 2.)), paint("Steel", skin("b0aca6", "cfcbc4", .6, 3.))
    x, y = away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))
    z, s = float(level(x, y)[0]), wide / 2
    rows = [(s * k / 14, s * .27 * (k / 14) ** 2) for k in range(1, 15)]
    bowl = lathe(rows + [(w, h - .035 * s) for w, h in rows[::-1]], 40)
    legs = [tube([(s * .72 * math.cos(a), s * .72 * math.sin(a), s * .14), (0, 0, s * .78)], s * .014, 5) for a in (.8, 2.37, 3.94, 5.5)]
    frame = Matrix.Translation((x, y, z + s * 1.12)) @ Matrix.Rotation(math.radians(-face), 4, "Z") @ Matrix.Rotation(math.radians(90 - up), 4, "X") @ Matrix.Scale(-1, 4, (0, 1, 0))
    put("SmallDish", rounded(meadow.shapes("SmallDish", [bowl, lathe([(.01, s * .74), (s * .11, s * .76), (s * .11, s * .79), (.01, s * .82)], 20)], white))).matrix_world = frame
    put("SmallLegs", meadow.shapes("SmallLegs", legs, steel)).matrix_world = frame
    parts = [tube([(s * .5 * cx, s * .5 * cy, -1), (s * .1 * cx, 0, s * 1.05)], s * .035, 6) for cx in (-1, 1) for cy in (-1, 1)] + [meadow.block(-s * .55, s * .55, -s * .55, s * .55, -2, s * .18)]
    put("SmallFoot", meadow.shapes("SmallFoot", parts, steel), (x, y, z), math.radians(-face))


def house(x, y, wide, deep, high, turn, lit):
    wall, top, light = paint("Wall", skin("cfc4b2", "e2d8c6", .9, 1.)), paint("Top", skin("9a6a4c", "b98260", .9, 2.)), paint("Lit", b.glowing("ffc070", 3.6))
    base = float(min(level([x - wide / 2, x + wide / 2], [y, y])))
    frame = Matrix.Translation((x, y, base)) @ Matrix.Rotation(turn, 4, "Z")
    put("House", meadow.shapes("House", [meadow.block(-wide / 2, wide / 2, -deep / 2, deep / 2, -2, high)], wall)).matrix_world = frame
    put("HouseTop", meadow.shapes("HouseTop", [meadow.block(-wide / 2 - .3, wide / 2 + .3, -deep / 2 - .3, deep / 2 + .3, high, high + .35)], top)).matrix_world = frame
    count = int(wide / 2.6)
    panes = [(([(px - .5, -deep / 2 - .03, 1.1), (px + .5, -deep / 2 - .03, 1.1), (px + .5, -deep / 2 - .03, 2.2), (px - .5, -deep / 2 - .03, 2.2)]), [(0, 1, 2, 3)]) for k in range(count) if (k * 7 + lit) % 3 for px in ((k - (count - 1) / 2) * 2.6,)]
    put("Panes", meadow.shapes("Panes", panes, light)).matrix_world = frame


def build():
    def leaves(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        land.finish(n, n.mix(own, rgb("2b3420"), rgb("49512f")), .9)

    def stalks(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        land.finish(n, n.mix(n.step(split.outputs[2], 0, .3), rgb("7a6238"), n.mix(own, rgb("c0a05a"), rgb("dcc27e"))), .85)

    def granite(n):
        p = n.local()
        grit, dirt = n.noise(p, 34, 8, .7), n.noise(p, 2.4, 8, .62)
        c = n.mix(n.step(dirt, .3, .7), rgb("857a6a"), rgb("b3a78f"))
        c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, 4.5, 6, .6), .58, .66), .7), c, rgb("8a8a55"))
        land.finish(n, c, .92, n.bump(grit, .03, n.bump(dirt, .07)))
    leaf, straw = paint("Oak", leaves), paint("Straw", stalks)
    # Dry grass
    field = b.group("Field")
    low = [meadow.shapes(f"Tuft{i}", meadow.tuft(i + 200, 54, .17, .26, .0050), straw) for i in range(8)]
    count = 21000 if b.FINE else 9000
    x, y, away, _ = b.spots(count, 1.6, 70)
    thick = fbm(x, y, 7., 4, seed=41)
    z, size = level(x, y), np.maximum(1., away / 9.) * rng.uniform(.6, 1.3, count) * (.7 + .6 * smooth(-.25, .3, thick))
    for i in np.nonzero(rng.random(count) < .35 + 1.8 * (thick + .2))[0]:
        put("Tuft", low[int(rng.integers(8))], (x[i], y[i], z[i]), rng.uniform(0, 6.283), (size[i], size[i], min(size[i], 2.)), field)
    tall = [meadow.shapes(f"Tall{i}", meadow.tuft(300 + i, 11, .07, .62, .008, 4), straw) for i in range(5)]
    placed = 0
    for _ in range(700):
        d, a = math.exp(rng.uniform(math.log(1.95), math.log(7))), rng.uniform(-math.pi, math.pi)
        px, py = d * math.sin(a), d * math.cos(a)
        if placed < 150 and fbm(np.array([px]), np.array([py]), 1.9, 3, seed=43)[0] > .0:
            put("Tall", tall[int(rng.integers(5))], (px, py, float(level(px, py)[0])), rng.uniform(0, 6.283), rng.uniform(.6, 1.1) * (.7 if abs(a) < .6 else 1), field, True)
            placed += 1
    # Granite boulders, round from the weather
    stone, stones = paint("Granite", granite), [land.rock(i + 70, 5, "round") for i in range(6)]
    for made in stones:
        made.materials.append(stone)
    r = b.random.Random(3)
    for px, py, s in ((-3.4, 5.2, .62), (-4.3, 5.9, .95), (-2.9, 6.3, .36), (5.0, 4.4, .55), (5.9, 5.5, 1.15), (-6.4, -1.5, .9), (4.4, -4.6, .8), (12, 14, 1.6), (13.8, 15.4, 2.3), (-15, 17, 2.2), (-13.4, 19, 1.4), (-30, 34, 3.), (33, 37, 3.2)):
        put("Boulder", stones[r.randrange(6)], (px, py, float(level(px, py)[0]) + s * .25), (r.gauss(0, .2), r.gauss(0, .2), r.uniform(0, 6)), (s, s * r.uniform(.8, 1.2), s * r.uniform(.6, .85)), None, py < 8)
    # Holm oaks: low, round and dark
    trees, oaks = b.group("Oaks"), [meadow.shapes(f"Oak{i}", meadow.leafy(i + 60), leaf) for i in range(5)]
    count = 5200 if b.FINE else 3200
    x, y, away, angle = b.spots(count, 26, 1700)
    z = level(x, y)
    clear = (np.hypot(x - YARD[0], y - YARD[1]) > 66) & ((np.abs(angle - 5) > 40) | (away > 190)) & (rng.random(count) < .30 + away / 260) & (np.abs(x - (YARD[0] - 34 - .010 * (y - 60) ** 2)) > 6)
    for i in np.nonzero(clear & (fbm(x, y, 130., 4, seed=52) > -.16))[0]:
        h = rng.uniform(3.6, 7.5)
        put("Oak", oaks[int(rng.integers(5))], (x[i], y[i], z[i] - .5 * h * .3), rng.uniform(0, 6.283), (h * 1.35, h * 1.35, h), trees)
    # The station
    small_dish(-27, 420, 34, 210, 42)
    small_dish(41, 520, 34, 150, 30)
    cx, cy = YARD
    house(cx - 33, cy - 15, 15, 8, 3.6, .25, 1), house(cx + 37, cy - 6, 11, 7, 3.3, -.35, 2), house(cx + 25, cy + 33, 20, 9, 4.2, -.1, 0)
    post = paint("Post", skin("8c8880", "a5a199"))
    bulb = paint("Bulb", b.glowing("ffd9a0", 14.))
    for k in range(9):
        a = k / 9 * 6.283 + .35
        px, py = cx + 43 * math.cos(a), cy + 41 * math.sin(a)
        put("LampPost", meadow.shapes("LampPost", [tube([(0, 0, 0), (0, 0, 5)], .06, 6)], post), (px, py, FLOOR - b.BELOW))
        put("LampBulb", meadow.shapes("LampBulb", [lathe([(.01, 4.9), (.16, 5), (.16, 5.15), (.01, 5.25)], 10)], bulb), (px, py, FLOOR - b.BELOW))
        b.lamp("YardLamp", (px, py, FLOOR - b.BELOW + 4.7), 420, (1, .74, .44), .2)
    fence = [tube([(cx + 50 * math.cos(k / 90 * 6.283), cy + 48 * math.sin(k / 90 * 6.283), FLOOR - b.BELOW + z) for k in range(91)], .025, 4) for z in (.9, 1.7, 2.2)]
    fence += [tube([(cx + 50 * math.cos(k / 45 * 6.283), cy + 48 * math.sin(k / 45 * 6.283), FLOOR - b.BELOW + z) for z in (0, 2.25)], .05, 5) for k in range(45)]
    put("StationFence", meadow.shapes("StationFence", fence, post))
    b.deck(300.)
