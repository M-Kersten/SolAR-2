"""The land of Mercury around the player, for build_land.py: what stands between their feet and the horizon.
Two places look at the same land. The player lands on the plain, at (0, 0), and meets Mariner 10 at the edge of a fresh crater, at EDGE.
Everything here is given in metres from where the player lands. x = right, y = ahead, z = up. The Sun stands low on the left, so a stone of
one metre throws a shadow of almost four."""
import math

import bpy
import numpy as np

EDGE = (9.5, 11.8)
CRATER, SIZE = (9.5, 21.), 7.5      # The crater of Mariner 10: its middle, and how far its edge is from there
DEEP, RIM = SIZE * .3577, SIZE * .0890
SMALL = (-3.9, 8.6, 2.75)           # A fresh one that the player looks into from the plain
SHADOW = np.array([math.sin(math.radians(130)), math.cos(math.radians(130))])  # Where shadows point

# The large blocks that the crater threw out: x, y, how wide, deep and high they are, how far they are turned and tilted (degrees), which one,
# and which part of it is in the ground
BLOCKS = [
    # Around the place where the player lands
    (2.95, 1.35, 1.75, 1.45, 2.35, 25, 9, 1, .22),     # On the right, higher than your eyes, lit from the left
    (3.95, 2.75, 1.05, .80, .85, -20, 16, 2, .28),
    (1.95, 2.45, .46, .40, .34, 40, 10, 3, .25),
    (-3.9, 1.7, 1.55, 1.15, 1.30, -30, 13, 4, .25),   # On the left, black, with a bright edge
    (-4.6, 3.6, 1.0, .9, .95, 15, 18, 5, .28),
    (-1.95, 2.75, .42, .34, .30, 65, 12, 6, .25),
    (-1.2, -4.2, 2.3, 1.7, 1.9, 35, 11, 7, .24),       # Behind you, in full light
    (2.1, -3.3, .9, .7, .7, -15, 15, 8, .28),
    # Further away
    (2.3, 11.4, 4.4, 2.6, 3.5, -12, 14, 9, .24),       # Ahead: the largest one, stuck in the ground like a ship
    (5.9, 9.4, 1.5, 1.2, 1.1, 50, 15, 10, .28),
    (-9.2, 13.4, 2.7, 2.1, 2.2, 20, 12, 11, .25),
    (9.6, 6.6, 1.9, 1.5, 1.5, 10, 16, 12, .26),
]
# On the edge of the crater, and on its walls: how far around (degrees, 0 is where the player stands, and it goes to the right), how far from the
# middle (1 is the edge), and then the same
RIM_BLOCKS = [
    (-27, .995, 1.25, .95, 1.05, 30, 12, 13, .30),
    (-19, 1.10, .60, .50, .48, -25, 15, 14, .28),
    (31, 1.03, 1.15, .90, .85, 70, 14, 15, .30),
    (-52, 1.02, .95, .70, .70, 15, 14, 16, .30),
    (88, 1.02, 1.7, 1.2, 1.25, -40, 13, 17, .30),
    (118, 1.03, 1.1, .9, .9, 25, 15, 18, .30),
    (150, 1.02, 1.5, 1.1, 1.0, 80, 14, 19, .30),
    (-125, 1.03, 1.6, 1.2, 1.15, 10, 13, 20, .30),
    (62, .80, 1.0, .8, .75, 35, 18, 21, .35),
    (96, .70, .8, .6, .55, -20, 18, 22, .35),
    (38, .74, .7, .55, .5, 60, 18, 23, .35),
]
ROLL = ((7.35, 7.45), (5.0, 8.0), (2.5, 8.6))  # From the edge of the crater: where stones roll down in the game. Nothing lies in their way
RAYS = 13                           # Streaks of light dust around a fresh crater
OWN_SHAPE = 13.                     # Blocks that are closer than this get a shape of their own, in metres


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def around(x, y):
    """Seen from the middle of the crater: how far around (degrees, 0 is where the player stands), and how far away."""
    px, py = x - CRATER[0], y - CRATER[1]
    return np.degrees(np.arctan2(px, -py)), np.hypot(px, py)


def all_blocks():
    """Every large block, with its place in metres from where the player lands."""
    rim = []
    for turn, away, *rest in RIM_BLOCKS:
        a = math.radians(turn)
        rim.append((CRATER[0] + math.sin(a) * away * SIZE, CRATER[1] - math.cos(a) * away * SIZE, *rest))
    return BLOCKS + rim


# --- The ground -------------------------------------------------------------------------------------------------------
def finds(x, y):
    """1 around what lies in the dark for the game, from there it is the land that the game knows. x and y from the edge of the crater"""
    near = np.full(np.shape(x), 9.)
    for cx, cy, reach in ((-5., 10.3, 1.1), (-2.3, 8.5, 2.2), (-.45, 11.5, 1.6), (-1.7, 13.2, 1.2), (-2.6, 14.6, 1.2), (-3.4, 16.3, 1.6)):
        near = np.minimum(near, np.hypot(x - cx, y - cy) / reach)
    return smooth(1.5, .95, near)


def walls(x, y, z, fresh, stand, fbm):
    """The wall of the crater falls away in steps: broken rock comes out of the dust. x and y from where the player lands, z = the smooth crater."""
    turn, away = around(x, y)
    part = np.nonzero(away < SIZE * 1.12)
    if part[0].size == 0:
        return z, fresh
    turn, away, gx, gy, old = turn[part], away[part], x[part], y[part], z[part]
    # The edge has bays and corners, not waves
    edge = SIZE * (.955 + .055 * fbm(gx, gy, 2.6, 4, .55, seed=31) + .020 * fbm(gx, gy, .6, 3, .6, seed=32))
    inward = edge - away
    lean = fbm(gx, gy, 1.9, 4, .55, seed=33)
    t = np.maximum(inward + .30 * lean * smooth(0, .5, inward), 0)
    # First a step down, a ledge, another step, and then dust that slid down
    steps = np.interp(t, (0, .10, .26, .95, 1.10, 1.30, 2.15, 2.3, 3.4, 4.6, 7.6), (0, -.12, -.78, -.98, -1.30, -1.52, -1.72, -1.92, -2.18, -2.36, -2.42))
    steps = steps + .10 * lean * smooth(.2, 1, t)
    # How much of it is rock: most of it close to the player and in the sunlight on the right, nothing where a stone rolled down
    much = np.maximum(smooth(-62, -38, turn) * smooth(150, 112, turn), .0) * (1 - finds(gx - EDGE[0], gy - EDGE[1]))
    much = much * smooth(-.02, .05, inward) * smooth(5.4, 3.2, inward)
    top = np.where(inward > 0, stand[part], 1)
    z = z.copy()
    # Rock may stand out of the smooth wall, but not right at the edge: there it would be a dark kerb that runs along the bright wall like a hose
    most = .5 * smooth(.15, 1.7, inward)
    z[part] = old + (np.minimum(steps + .06 * top, old + most) - old) * much
    # The rock itself is darker than the dust that lies on it, and most of the wall is not white: then you see its shape
    bare = smooth(-.15, .35, fbm(gx, gy, .9, 4, .6, seed=34) + .6 * fbm(turn / 9, away * .25, 1, 3, seed=35))
    fresh = fresh.copy()
    fresh[part] = fresh[part] * (1 - (.45 + .5 * bare) * smooth(-.3, .2, inward) * (1 - finds(gx - EDGE[0], gy - EDGE[1])))
    return z, fresh


def ground(x, y, z, fresh, away, fbm):
    """What this adds to the land. x and y from where the player lands, away = how far that is from where they stand now."""
    turn, far = around(x, y)
    outside = smooth(SIZE * 1.05, SIZE * 1.75, far)
    # Low hills. They hide a part of what lies behind them, and that makes a plain deep
    z = z + (.85 * fbm(x, y, 11, 4, .5, seed=21) + .10) * smooth(3.2, 10, away) * outside
    z = z + 2.1 * fbm(x, y, 38, 4, .5, seed=22) * smooth(12, 40, away) * outside
    # A step in the land: Mercury shrank when it cooled down, and its crust wrinkled like an old apple
    along, across = x * .93 - y * .37, x * .37 + y * .93
    front = 34 + 6.5 * np.sin(along / 13.5 + 1.1) + 3.2 * np.sin(along / 5.7 + 2.) + 5 * fbm(x, y, 17, 4, .55, seed=23) + 1.1 * fbm(x, y, 3.1, 4, .6, seed=24)
    over = across - front
    high = 3.3 * smooth(26, -14, along) * smooth(-150, -60, along)
    step = smooth(-.5, 5.2, over) * (1 - .55 * smooth(8, 70, over)) + .10 * np.exp(-((over + 1.5) / 1.6) ** 2)
    z = z + high * step * smooth(SIZE * 1.4, SIZE * 2.6, far)
    # Dust that the crater threw out lies in streaks
    ray = np.zeros(np.shape(x), np.float32)
    chance = np.random.default_rng(12)
    for i in range(RAYS):
        middle = i * 360 / RAYS + chance.uniform(-9, 9)
        wide = chance.uniform(.30, .75)
        off = (turn - middle + 180) % 360 - 180
        aside = np.abs(np.radians(off)) * np.maximum(far, 1)
        strong = chance.uniform(.45, 1) * smooth(SIZE * chance.uniform(4, 8), SIZE * 1.6, far) * (np.abs(off) < 60)
        ray = np.maximum(ray, strong * np.exp(-(aside / (wide * (.6 + far / 14))) ** 2))
    patchy = smooth(-.35, .30, fbm(x, y, 1.7, 5, .6, seed=26) + .5 * fbm(x, y, 6, 3, .5, seed=27))
    fresh = np.maximum(fresh, (ray * patchy * smooth(SIZE * .98, SIZE * 1.15, far) * .85).astype(np.float32))
    # Dust lies up against every large block, so none of them stands on the land like a toy
    for bx, by, wide, deep, tall, *_ in all_blocks():
        reach = (wide + deep) * .32
        close = np.hypot(x - bx, y - by)
        z = z + .11 * tall * np.exp(-(np.maximum(close - reach, 0) / (reach * .55)) ** 2)
    return z, fresh


def crumbs(x, y, stand, fbm):
    """Small lumps close to the player, wherever they stand. x and y from their feet"""
    away = np.hypot(x, y)
    return (.030 * fbm(x, y, .55, 5, .55, seed=41) + .055 * np.maximum(fbm(x, y, 1.15, 4, .55, seed=42), 0)) * (.18 + .82 * stand) * smooth(16, 7, away)


def rolls(x, y):
    """How far a point is from where stones roll down, in metres. x and y from the edge of the crater"""
    near = np.full(np.shape(x), 99.)
    for (ax, ay), (bx, by) in zip(ROLL, ROLL[1:]):
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
        near = np.minimum(near, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return near


# --- Blocks -----------------------------------------------------------------------------------------------------------
_order = np.random.default_rng(5).permutation(256).astype(np.int32)
_sides = np.random.default_rng(6).normal(size=(256, 3))
_sides = (_sides / np.linalg.norm(_sides, axis=1)[:, None]).astype(np.float32)


def _hash(cell, seed):
    return _order[(_order[(_order[(cell[..., 0] + seed * 31) & 255] + cell[..., 1]) & 255] + cell[..., 2]) & 255]


def noise3(p, size, octaves, gain=.55, seed=0):
    """Hills on hills in three directions, from about -1 to 1."""
    total, sum_ = np.zeros(p.shape[:-1], np.float32), 0
    for i in range(octaves):
        q = p / size + i * 7.7
        cell = np.floor(q).astype(np.int64)
        f = (q - cell).astype(np.float32)
        u = f ** 3 * (f * (f * 6 - 15) + 10)
        value = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    corner = np.array([dx, dy, dz])
                    slope = _sides[_hash(cell + corner, seed + i)]
                    weight = np.prod(np.where(corner, u, 1 - u), -1)
                    value = value + weight * ((f - corner) * slope).sum(-1)
        total += gain ** i * value * 1.6
        sum_ += gain ** i
        size /= 2.03
    return total / sum_


def shards(p, size, seed, depth):
    """Every point belongs to a piece that lies a bit deeper than its neighbours, and at its own angle. How deep that is, in metres."""
    q = p / size
    cell = np.floor(q).astype(np.int64)
    away, who = np.full((2, *p.shape[:-1]), 9., np.float32), np.zeros((2, *p.shape[:-1]), np.int32)
    way = np.zeros((2, *p.shape), np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                there = cell + np.array([dx, dy, dz])
                h = _hash(there, seed)
                off = q - (there + .5 + .44 * _sides[h])
                d = np.linalg.norm(off, axis=-1)
                first, second = d < away[0], (d >= away[0]) & (d < away[1])
                away[1], who[1], way[1] = np.where(first, away[0], away[1]), np.where(first, who[0], who[1]), np.where(first[..., None], way[0], way[1])
                for k, nearer in enumerate((first, second)):
                    away[k], who[k], way[k] = np.where(nearer, d, away[k]), np.where(nearer, h, who[k]), np.where(nearer[..., None], off, way[k])
    chance = np.random.default_rng(seed + 50).random((256, 2))[who]
    deep = chance[..., 0] ** 2 * depth + (way * size * _sides[(who + 91) & 255]).sum(-1) * .16 * np.minimum(1, chance[..., 1] * 1.6)
    own = .5 + .5 * smooth(0, .09, away[1] - away[0])  # A step between two pieces is steep, but the net of points has to be able to follow it
    return deep[0] * own + deep[1] * (1 - own)


def break_off(way, seed, wide, deep, high):
    """A block that came out of the ground in one piece: flat sides that meet in sharp edges, with corners that broke off. Metres, around 0.
    way = the directions of its points, seen from its middle"""
    r = np.random.default_rng(seed * 101 + 7)
    half = np.array([wide, deep, high]) / 2
    # Rock breaks along its joints, so its sides come in pairs that are almost at right angles
    sides, reach = [], []
    for axis in range(3):
        for sign in (-1, 1):
            side = np.zeros(3)
            side[axis] = sign
            side += r.normal(0, .17, 3)
            sides.append(side / np.linalg.norm(side))
            reach.append(half[axis] * r.uniform(.86, 1.05))
    for _ in range(8):  # And corners that came off
        side = r.normal(size=3)
        side /= np.linalg.norm(side)
        sides.append(side)
        reach.append(np.linalg.norm(side * half) * r.uniform(.86, 1.12))
    sides, reach = np.array(sides), np.array(reach)
    size = float(half.min() * 2)
    facing = np.maximum(way @ sides.T / reach, 1e-4)
    away = (facing ** 48).sum(1) ** (-1 / 48)  # Nearly the nearest side. The edges are a bit worn
    side = sides[facing.argmax(1)]
    p = way * away[:, None]
    # Smaller breaks: every piece of the surface lies a bit deeper and at its own angle. All of it goes straight to the middle of the block, so
    # nothing folds over
    in_ = np.zeros(len(p), np.float32)
    for part, depth in ((.62, .085), (.26, .030)):
        in_ += shards(p + noise3(p, size * .4, 2, seed=seed + 3)[:, None] * size * .10, size * part, seed + int(part * 100), depth * size)
    in_ -= .020 * noise3(p, .34, 4, .6, seed + 9) * min(1, size) + .006 * noise3(p, .06, 3, .6, seed + 12)
    p = p - way * (in_ / np.maximum((way * side).sum(1), .55))[:, None]
    return p


def broken(seed, wide, deep, high, detail=6):
    import bmesh
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=detail, radius=1)
    mesh = bpy.data.meshes.new(f"Block{seed}")
    shape.to_mesh(mesh)
    shape.free()
    way = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", way)
    way = way.reshape(-1, 3)
    p = break_off(way / np.linalg.norm(way, axis=1)[:, None], seed, wide, deep, high)
    mesh.vertices.foreach_set("co", p.astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.update()
    return mesh


def chips(count):
    """The shapes of the loose stones: the same blocks, about as large as a ball with a radius of 1."""
    made = []
    for i in range(count):
        r = np.random.default_rng(i + 400)
        mesh = broken(60 + i, *(r.uniform(1.25, 1.95), r.uniform(1.0, 1.5), r.uniform(.8, 1.25)), detail=5)
        made.append(mesh)
    return made


def place_blocks(land, at, skin):
    """Puts the large blocks in the scene, seen from where the player stands. Gives back those that need a shape of their own"""
    from mathutils import Euler
    near = []
    for x, y, wide, deep, tall, turn, tilt, seed, sunk in all_blocks():
        px, py = x - at[0], y - at[1]
        away = math.hypot(px, py)
        mesh = broken(seed, wide, deep, tall, 7 if land.FINE and (away < 6 or wide > 3) else 6)
        mesh.materials.append(skin)
        thing = bpy.data.objects.new("Block", mesh)
        r = np.random.default_rng(seed)
        thing.rotation_euler = Euler((math.radians(tilt * r.uniform(-1, 1)), math.radians(tilt * r.uniform(-1, 1)), math.radians(turn)))
        thing.location = (px, py, height(land, px, py) + tall * (.5 - sunk))
        bpy.context.scene.collection.objects.link(thing)
        if away < OWN_SHAPE:
            near.append(thing)
    land.log(f"{len(all_blocks())} blocks, {len(near)} near")
    return near


def height(land, px, py):
    return float(land.ground(np.array([[px]]), np.array([[py]]))[0][0, 0])


def place_rubble(land, at, meshes):
    """What broke off: stones around every large block, and along the edge of the crater. They have their own chances, so all other stones
    stay where they were."""
    chance = np.random.default_rng(77)
    spots = []
    for x, y, wide, deep, tall, turn, *_ in all_blocks():
        for _ in range(int(9 + 5 * wide)):
            angle, out = chance.uniform(0, 2 * math.pi), chance.uniform(.42, 1.) + chance.exponential(.28)
            spots.append((x + math.sin(angle) * out * wide, y + math.cos(angle) * out * wide, wide * .045 / chance.uniform(.12, 1) ** .8))
    for _ in range(150):
        turn, out = math.radians(chance.uniform(-180, 180)), chance.normal(1.0, .075)
        spots.append((CRATER[0] + math.sin(turn) * out * SIZE, CRATER[1] - math.cos(turn) * out * SIZE, .05 / chance.uniform(.13, 1)))
    group = bpy.data.collections.new("Rubble")
    bpy.context.scene.collection.children.link(group)
    near = []
    for x, y, size in spots:
        shape, turn, high = int(chance.integers(len(meshes))), chance.uniform(0, 6.3), chance.uniform(.7, 1.1)
        px, py = x - at[0], y - at[1]
        away = math.hypot(px, py)
        in_the_way = math.hypot(px, py - 1.1) < .75 + size or math.hypot(px, py + 1.04) < .55 + size or away < .8 + size
        if in_the_way or finds(np.array([x - EDGE[0]]), np.array([y - EDGE[1]]))[0] > 0:
            continue
        thing = bpy.data.objects.new("Rock", meshes[shape])
        thing.location = (px, py, height(land, px, py) + size * .22)
        thing.rotation_euler = (chance.normal(0, .3), chance.normal(0, .3), turn)
        thing.scale = (size * .55, size * .55, size * .55 * high)
        group.objects.link(thing)
        if away < 7 and size > .05 + .008 * away:
            near.append(thing)
    land.log(f"{len(group.objects)} pieces of rubble, {len(near)} near")
    return near


def place_gravel(land, at, meshes, count=9000):
    """Small stones everywhere, more of them around the blocks and the craters. They are only painted: too small for a shape of their own."""
    chance = np.random.default_rng(78)
    away, angle = np.exp(chance.uniform(math.log(1.2), math.log(60), count)), chance.uniform(0, 2 * math.pi, count)
    px, py = away * np.sin(angle), away * np.cos(angle)
    size = np.maximum(.010, .0034 * away) * (1 - chance.random(count)) ** -.55
    x, y = px + at[0], py + at[1]
    thick = np.full(count, .25)
    for cx, cy, reach in [(b[0], b[1], b[2] * 1.5) for b in all_blocks()] + [(*CRATER, SIZE * 1.5), (*SMALL[:2], SMALL[2] * 1.8)]:
        thick = np.maximum(thick, smooth(1.5, .7, np.hypot(x - cx, y - cy) / reach))
    ex, ey = x - EDGE[0], y - EDGE[1]
    good = (chance.random(count) < thick) & (size < .045 * away) & (size < .4) & (np.hypot(px, py - 1.1) > .8 + size) & (finds(ex, ey) <= 0) & (rolls(ex, ey) > .3 + size)
    z = land.ground(px[None], py[None])[0][0]
    group = bpy.data.collections.new("Gravel")
    bpy.context.scene.collection.children.link(group)
    for i in np.nonzero(good)[0]:
        thing = bpy.data.objects.new("Gravel", meshes[int(chance.integers(len(meshes)))])
        thing.location, thing.scale = (px[i], py[i], z[i] + size[i] * .15), (size[i] * .55,) * 3
        thing.rotation_euler = chance.uniform(0, 6.3, 3)
        group.objects.link(thing)
    land.log(f"{len(group.objects)} small stones")


def clear_the_way(at, near):
    """Takes away what lies where stones roll down in the game, and on what the player has to find there."""
    for thing in list(bpy.data.objects):
        if thing.name.startswith("Rock"):
            x, y = thing.location.x + at[0] - EDGE[0], thing.location.y + at[1] - EDGE[1]
            if rolls(np.array([x]), np.array([y]))[0] < .32 + max(thing.scale) or finds(np.array([x]), np.array([y]))[0] > .5:
                if thing in near:
                    near.remove(thing)
                bpy.data.objects.remove(thing)


def fill(land, at, stones, near):
    """Everything that lies on the ground, except the stones that build_land.py scatters."""
    near.extend(place_blocks(land, at, rock(land)))
    near.extend(place_rubble(land, at, stones))
    place_gravel(land, at, stones)
    clear_the_way(at, near)
    bpy.context.view_layer.update()  # Or Blender does not know yet how large they are
    # As many triangles as you can see: about one for every eight points of the screen of a headset. A block shows its corners more than that
    for thing in near:
        is_block, x, y, _ = thing.name.startswith("Block"), *thing.location
        wide = max(thing.dimensions) if is_block else max(thing.scale) * 1.7
        points = (math.degrees(wide / max(math.hypot(x, y), .5)) * 12.1) ** 2 * .55
        thing["faces"] = next((count for count in (120, 200, 350, 600) if points / 8 < count), 900) if not is_block else int(min(5000, max(500, points / 11)))


# --- Looks ------------------------------------------------------------------------------------------------------------
def soil(n, land):
    """Grey dust, full of tiny craters, with lighter streaks where it is fresh."""
    p, one = n.place(), n.number("one")
    grit, dirt, wide = n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6), n.noise(p, .21, 8, .6)
    c = n.mix(n.step(wide, .3, .7), land.rgb("665d56"), land.rgb("877c72"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .004, 9, .62), .42, .66), .55), c, land.rgb("5d5a5b"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .45, .75), .35), c, land.rgb("9f9386"))
    c = n.mix(n.math("MULTIPLY", one, .68), c, land.rgb("cfc7bc"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .4), c, land.rgb("4a443f"))
    return c, .95, n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.6)), .016)


def rock(land):
    """Stone that was smashed and baked together again: light and dark pieces, and dust on what lies flat."""
    made = bpy.data.materials.new("Block")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p = n.local()
    grit, dirt, wide = n.noise(p, 34, 8, .68), n.noise(p, 4.2, 8, .62), n.noise(p, .9, 6, .6)
    c = n.mix(n.step(wide, .3, .7), land.rgb("5a524c"), land.rgb("7f756b"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .42, .7), .5), c, land.rgb("93887c"))
    # Splinters of other stone, baked into it. No two are equally large, and their edges are ragged
    bend = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bend.inputs[0], p)
    twist = n.add("ShaderNodeCombineXYZ")
    for i, scale in enumerate((9, 10.5, 12)):
        n.put(twist.inputs[i], n.math("MULTIPLY", n.noise(p, scale, 4, .7), .22))
    n.put(bend.inputs[1], twist.outputs[0])
    pieces = n.add("ShaderNodeTexVoronoi", feature="F1")
    n.put(pieces.inputs["Vector"], bend.outputs[0])
    pieces.inputs["Scale"].default_value, pieces.inputs["Randomness"].default_value = 7.5, 1.
    split = n.add("ShaderNodeSeparateColor")
    n.put(split.inputs[0], pieces.outputs["Color"])
    reach = n.math("ADD", .16, n.math("MULTIPLY", split.outputs[2], .42))
    inside = n.math("MULTIPLY", n.step(n.math("SUBTRACT", n.math("ADD", pieces.outputs["Distance"], n.math("MULTIPLY", grit, .3)), reach), .22, .08), n.step(split.outputs[0], .55, .62))
    c = n.mix(n.math("MULTIPLY", inside, .42), c, n.mix(n.step(split.outputs[1], .35, .7), land.rgb("443d38"), land.rgb("a99d90")))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .58, .74), .4), c, land.rgb("3f3935"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .90, 1.22)
    c = n.mix(n.math("MULTIPLY", dust, .62), c, land.rgb("948a7e"))
    land.finish(n, c, .9, n.bump(grit, .016, n.bump(dirt, .05)))
    return made
