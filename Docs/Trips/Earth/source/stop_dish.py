"""The hills west of Madrid on a summer evening, where a dish of 70 metres wide listens to spacecraft. The big dish turns, so it is a real
model in the game (build_dish.py). Its neighbours of 34 metres are in the picture, with the station and the field around it (dish_station.py).
Run build_dish.py with the same OUT first: the picture needs its shapes."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import close_by
import dish_station as station
from build_stops import land, lathe, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube

PLANTS = 15  # How wide the blades of grass are in the measured distances, in pixels: they get one shape together
DISH = (7., 104.)  # Yaw and distance of the big one
SUN = (-64., -5.)  # It has just set
YARD = (DISH[1] * math.sin(math.radians(DISH[0])), DISH[1] * math.cos(math.radians(DISH[0])))
FLOOR = -7.5
land.BANDS["mars"] = ((.3, 42000, 1), (1.8, 14, 1.5), (4000, 26000, 2.5))
land.HAZE["mars"] = 26000.
land.EXPOSURE = 1.


def track(y):
    """Where the dirt track runs, from the deck to the gate of the station."""
    return -1.0 + .0044 * np.maximum(y - 4, 0) ** 2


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
    # Two ruts of the cars that drive from the gate to this hill
    beside = np.abs(x - track(y))
    rut = smooth(.42, .20, np.abs(beside - .78) + .10 * fbm(x, y, 1.1, 3, seed=9)) * smooth(3.2, 6.5, y) * smooth(60, 54, y)
    z = z - .055 * rut
    # Around the foot of the dish lies concrete, and asphalt where the cars stand
    middle = np.hypot(x - YARD[0], y - YARD[1])
    slab = smooth(21.4, 20.8, middle)
    paved = np.maximum(smooth(45, 44, middle) * smooth(-8, -7, -np.abs(x - YARD[0] + 31) + 15), smooth(31.5, 30.7, middle)) * yard * (1 - slab)
    return z - b.BELOW - away ** 2 / (2 * 6.37e6), {"yard": yard.astype(np.float32), "road": np.maximum(smooth(3.0, 2.4, road), paved).astype(np.float32), "slab": slab.astype(np.float32), "rut": rut.astype(np.float32), "far": smooth(300, 1600, away).astype(np.float32), "high": np.clip(z / 1500, 0, 1).astype(np.float32)}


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
    scrub = n.math("MULTIPLY", n.step(n.noise(p, .045, 8, .7), .50, .64), n.math("SUBTRACT", 1., yard))  # Low green shrubs in the grass
    dry = n.mix(n.math("MULTIPLY", scrub, .62), dry, rgb("6a6a3c"))
    c = n.mix(n.step(n.math("ADD", wide, n.math("MULTIPLY", dirt, .5)), .55, .85), earth, dry)
    oaks = n.step(n.noise(p, .020, 9, .74), .50, .60)  # Far away the trees are only dark dots
    c = n.mix(n.math("MULTIPLY", far, n.math("MULTIPLY", oaks, .9)), c, rgb("2c3520"))
    blue = n.mix(n.step(n.noise(p, .0025, 9, .66), .4, .6), rgb("3a4030"), rgb("6b6654"))
    c = n.mix(n.step(high, .10, .30), c, blue)
    gravel = n.mix(grit, rgb("8d857a"), rgb("b3aa9c"))
    c = n.mix(yard, c, gravel)
    worn = n.step(n.noise(p, .35, 7, .66), .42, .62)
    c = n.mix(road, c, n.mix(worn, n.mix(grit, rgb("4b4a4c"), rgb("5f5d62")), n.mix(grit, rgb("6a676a"), rgb("7d7a7b"))))
    c = n.mix(n.number("slab"), c, n.mix(worn, rgb("a39b8d"), rgb("b9b1a2")))
    c = n.mix(n.number("rut"), c, n.mix(dirt, rgb("9c7f58"), rgb("c2a77c")))
    land.finish(n, c, .93, n.bump(n.math("ADD", grit, dirt), .016))


# Which shape, (x, y, how far its middle is above the ground, half its size in three directions), and how it is turned
STONES = [(0, (4.35, 2.35, .52, 1.12, .98, .82), (.05, .1, .6)), (1, (5.55, 1.55, .5, .95, 1.0, .85), (0, -.1, 2.2)), (2, (4.72, 1.98, 1.72, .86, .78, .62), (.12, -.08, 1.1)), (3, (3.62, 3.35, .20, .46, .42, .36), (.1, 0, 3)),
          (4, (-2.25, 1.62, .16, .46, .40, .34), (0, .1, 1.)), (5, (-2.75, 2.30, .30, .70, .56, .48), (.1, .1, 4.)), (1, (-1.95, 2.45, .09, .24, .22, .18), (0, 0, .4)),
          (2, (-2.7, -2.4, .42, .92, .8, .68), (0, .1, 5.)), (0, (3.1, -2.3, .30, .66, .62, .52), (.1, 0, 2.)), (3, (3.9, -2.9, .5, 1.0, .85, .75), (0, .1, .3))]
TREE = (-4.05, .10)


def rest(high, below):
    """Lets a stone sink until it lies on the others, and then a little bit further."""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    trees = [BVHTree.FromPolygons([made.matrix_world @ v.co for v in made.data.vertices], [tuple(p.vertices) for p in made.data.polygons]) for made in below]
    gaps = []
    for corner in high.data.vertices:
        p = high.matrix_world @ corner.co
        for tree in trees:
            hit = tree.ray_cast(p, Vector((0, 0, -1)))
            if hit[0]:
                gaps.append(hit[3])
    if gaps:
        high.location.z -= min(gaps) + .05
        print("the upper stone went down", round(min(gaps), 2))


def close_things():
    """What is real in the game: an old holm oak, dry grass, lavender, broom and wild fennel, all plants of the hills around Madrid in summer."""
    r, wood, plants = b.random.Random(5), close_by.Heap(), close_by.Heap()
    floor = lambda x, y: float(level(x, y)[0])
    inside = lambda x, y: any(math.hypot((x - s[0]) / s[3], (y - s[1]) / s[4]) < .95 for _, s, _ in STONES)

    def clear(p):  # The light of Mars, the dish and the way up stay in sight
        yaw, up = math.degrees(math.atan2(p[0], p[1])), math.degrees(math.atan2(p[2] - 1.45, math.hypot(p[0], p[1])))
        return -61 < yaw < 90 and up < 49 or -66 < yaw < 90 and up < 34
    x, y = TREE
    close_by.oak(wood, plants, (x, y, floor(x, y)), r, 5., [(0, 0, -.25), (.02, .03, .5), (.16, .10, 1.1), (.10, .22, 1.75), (.25, .20, 2.3)],
        [[(.12, .12, 1.5), (.45, .15, 2.15), (.75, -.1, 2.7)], [(.10, .2, 1.8), (-.4, .5, 2.4), (-.7, .9, 3.0)], [(.25, .2, 2.3), (.7, -.2, 2.9), (1.2, -.7, 3.3)],
         [(.2, .2, 2.1), (-.1, -.6, 2.7), (-.2, -1.2, 3.1)], [(.24, .2, 2.2), (.8, .65, 3.3), (1.55, 1.25, 4.3), (2.35, 1.85, 4.8)], [(.24, .2, 2.2), (.1, .5, 3.1), (.2, .8, 3.9)]],
        [((.95, -.1, 2.95), .62), ((.85, .45, 3.5), .72), ((-.7, 1.0, 3.2), .8), ((1.25, -.7, 3.4), .72), ((.6, 0, 3.9), .85), ((-.2, -1.2, 3.4), .8), ((.3, .8, 4.2), .8), ((-.5, -.1, 3.9), .8), ((1.45, 1.1, 4.55), .62), ((2.3, 1.8, 4.95), .58)], 7000, .21, clear, .068)
    for yaw, d, wide, deep, tall, count in ((-47, 2.35, 9, .5, .72, 26), (50, 2.35, 10, .5, .68, 26), (-72, 2.5, 9, .7, .85, 30), (78, 2.5, 13, .6, .8, 36), (-112, 2.9, 20, .8, .8, 46), (118, 2.6, 16, .7, .75, 40), (178, 2.7, 22, .8, .8, 50), (-150, 3.1, 14, .7, .8, 30), (33, 4.6, 9, .8, .75, 26), (-27, 4.9, 9, .8, .6, 20)):
        for _ in range(round(count * .8)):
            a, d_ = math.radians(r.gauss(yaw, wide * .75)), max(1.9, r.gauss(d, deep * .6))
            px, py = d_ * math.sin(a), d_ * math.cos(a)
            if not inside(px, py):
                close_by.grass(plants, (px, py, floor(px, py)), r, 8, tall * r.uniform(.6, 1.15), .0075, .09, r.choice((1, 2, 2)), "6b5228", "b8965a", "ddc382", "c9a868")
    for _ in range(330):
        d, a = math.exp(r.uniform(math.log(1.85), math.log(8))), r.uniform(-math.pi, math.pi)
        px, py = d * math.sin(a), d * math.cos(a)
        if fbm(np.array([px]), np.array([py]), 1.9, 3, seed=43)[0] > -.02 and not inside(px, py):
            close_by.grass(plants, (px, py, floor(px, py)), r, 7, r.uniform(.25, .48) * (.75 if abs(a) < .5 else 1), .007, .09, r.choice((0, 1, 1)), "6b5228", "b8965a", "ddc382", "c9a868")
    for yaw, d, tall in ((-39, 2.25, .5), (-57, 2.75, .55), (56, 3.0, .5), (41, 3.6, .55), (96, 2.4, .55), (-130, 2.4, .5), (150, 2.6, .5), (-20, 5.6, .55)):  # Lavender
        px, py = d * math.sin(math.radians(yaw)), d * math.cos(math.radians(yaw))
        close_by.shrub(plants, (px, py, floor(px, py)), r, tall, 46, "4a4630", "8b9176", "75628f", .4, .0075)
    for yaw, d, tall in ((71, 3.1, 1.5), (-80, 3.0, 1.2), (134, 3.2, 1.6), (-166, 3.3, 1.5), (27, 7.4, 1.6)):  # Broom
        px, py = d * math.sin(math.radians(yaw)), d * math.cos(math.radians(yaw))
        close_by.shrub(plants, (px, py, floor(px, py)), r, tall, 60, "3c4424", "76824c", None, .5, .0085, .5)
    for yaw, d, tall in ((-52, 2.5, 1.35), (-43, 3.3, 1.55), (46, 2.6, 1.3), (37, 3.9, 1.6), (108, 2.6, 1.5), (-101, 2.5, 1.45), (165, 2.5, 1.4), (-34, 6.2, 1.6)):  # Fennel
        px, py = d * math.sin(math.radians(yaw)), d * math.cos(math.radians(yaw))
        close_by.umbel(plants, (px, py, floor(px, py)), r, tall, "a08a52", "b89a5e")
    station.left_behind(wood, floor, r)
    land.CLOSE += [wood.stand("Wood"), plants.stand("Plants")]
    land.EXTRAS += [("Bats", close_by.bats(r))]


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
    free = 1 - smooth(1.5, 1.15, np.abs(x - track(y))) * smooth(3, 6, y) * (.93 - .55 * smooth(.45, .25, np.abs(x - track(y))))  # Little grows on the track
    for i in np.nonzero(rng.random(count) < (.35 + 1.8 * (thick + .2)) * free)[0]:
        put("Tuft", low[int(rng.integers(8))], (x[i], y[i], z[i]), rng.uniform(0, 6.283), (size[i], size[i], min(size[i], 2.)), field)
    close_things()
    # Granite boulders, round from the weather
    stone, stones = paint("Granite", granite), [land.rock(i + 70, 5, "round") for i in range(6)]
    for made in stones:
        made.materials.append(stone)
    r = b.random.Random(3)
    # The boulders of this land lie on top of each other: granite that fell apart in the ground, and then the rain took the sand away
    placed = []
    for name, size, turn in STONES:
        x_, y_, z_, sx, sy, sz = size
        placed.append(put("Boulder", stones[name], (x_, y_, float(level(x_, y_)[0]) + z_), turn, (sx, sy, sz), None, True))
    rest(placed[2], placed[:2])
    for px, py, s in ((-3.4, 5.2, .5), (-4.3, 5.9, .8), (5.6, 8.4, .8), (-7.4, -1.5, .9), (4.4, -5.6, .8), (12, 14, 1.6), (13.8, 15.4, 2.3), (-15, 17, 2.2), (-13.4, 19, 1.4), (-30, 34, 3.), (33, 37, 3.2)):
        put("Boulder", stones[r.randrange(6)], (px, py, float(level(px, py)[0]) + s * .25), (r.gauss(0, .2), r.gauss(0, .2), r.uniform(0, 6)), (s, s * r.uniform(.8, 1.2), s * r.uniform(.6, .85)), None, py < 10)
    # Holm oaks: low, round and dark
    trees, oaks = b.group("Oaks"), [meadow.shapes(f"Oak{i}", meadow.leafy(i + 60), leaf) for i in range(5)]
    count = 6400 if b.FINE else 3800
    x, y, away, angle = b.spots(count, 26, 1700)
    z = level(x, y)
    clear = station.free(x, y, away, angle) & (np.hypot(x - YARD[0], y - YARD[1]) > 66) & ((np.abs(angle - 5) > 40) | (away > 190)) & (rng.random(count) < .30 + away / 260) & (np.abs(x - (YARD[0] - 34 - .010 * (y - 60) ** 2)) > 6)
    for i in np.nonzero(clear & (fbm(x, y, 130., 4, seed=52) > -.16))[0]:
        h = rng.uniform(3.6, 7.5)
        put("Oak", oaks[int(rng.integers(5))], (x[i], y[i], z[i] - .5 * h * .3), rng.uniform(0, 6.283), (h * 1.35, h * 1.35, h), trees)
    station.build(b.sys.modules[__name__], stones)
    b.deck(300.)
