"""The launch site on the steppe, in the night of 4 October 1957. The rocket, its arms, the fire and the smoke are real models in the game
(build_rocket.py). This paints everything around them, once in the light of the floodlights and four times in the light of the flame:
under the platform, just above it, high up, and far away. The moon stands behind the player, like it did that night."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import close_by
from build_stops import land, lathe, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube
from launch_site import ARM_FOOT, DEEP, FAR, HOLE, LEFT, LEVEL, MASTS, NEAR, PAD, POSTS, SLAB, TAIL, TOWERS, WALL

land.BANDS["mars"] = ((.3, 42000, 1), (2, 14, 1.2), (14, 100, 3.6))
land.HAZE["mars"] = 400.  # Dust and mist low over the steppe: far away the ground becomes sky, without a line between them
land.EXPOSURE = 1.
MOON = (-171., 24.6)
PLANTS = 15  # How wide the blades of grass are in the measured distances, in pixels: they get one shape together
MIDDLE = PAD[1] - 1.  # Of the concrete around the pit
# These are real models in the game (build_rocket.py), because they stand so close that a picture of them on the sky would not move along when
# the player leans. The painting only has their light and their shadows
REAL = ("Beam", "Mast", "Lamp", "Glass", "Tower", "Rails", "PadBulb")
AIR = (*REAL, "RadioMast", "RedLamps", "Poles")  # Too thin for the shape of the ground. The last three are so far away that they can stay a picture
NEAR_TOP = -8.  # Degrees: no grass near the deck comes higher than this


def pit(x, y):
    """How deep the pit is here. The flame goes down on the right, over a slope that sends it to the left."""
    wide = np.minimum(np.minimum((y - NEAR) / 11, (FAR - y) / 11), (x - LEFT) / 40)
    ramp = 6.5 + (DEEP - 6.5) * np.clip((WALL - x) / 21, 0, 1) ** .62
    return np.where(x < WALL, np.minimum(np.clip(wide, 0, 1) * DEEP, np.where(wide > 0, ramp, 0)), 0)


def ground(x, y, rings=None):
    away = np.hypot(x, y)
    q = np.where(y > 0, np.hypot(x / 2.0, y), np.hypot(x / 2.0, y / 3.5))
    hill = 1 - smooth(4.3, 14.6, q + .8 * fbm(x, y, 5, 3, seed=1) * smooth(4, 8, away))
    stand = smooth(1.7, 5, away)
    site = smooth(150, 95, np.hypot(x - 10, y - MIDDLE))  # Around the pit everything is levelled
    rough = .10 * fbm(x, y, 2.4, 5, .5, seed=2) * stand + .5 * fbm(x, y, 24, 5, .5, seed=3) * smooth(5, 30, away)
    steppe = 5.5 * fbm(x, y, 420, 5, .5, seed=4) + 24 * fbm(x, y, 5200, 5, .5, seed=5) * smooth(900, 5000, away)
    depth = pit(x, y)
    concrete = np.maximum(smooth(.02, .3, depth), smooth(1.6, 1.3, np.maximum(np.maximum(NEAR - y, y - FAR), x - WALL - 200)) * (x > LEFT) * (x < 60) * (np.abs(y - MIDDLE) < 32))
    yard = (x > WALL - .5) * smooth(62, 56, x) * smooth(33, 30, np.abs(y - MIDDLE))
    z = LEVEL + (5.67 + .0) * hill + rough * (1 - np.maximum(concrete, yard)) * (1 - .6 * site * (1 - hill)) + steppe * (1 - site) - depth
    road = np.abs(x - (58 + .16 * (y - MIDDLE))) * (y > -400) + 99 * (y > MIDDLE)
    track = np.abs(y - MIDDLE) + 99 * (x < 62)
    soot = np.exp(-((y - PAD[1]) / 10) ** 2) * smooth(-62, -8, x) * (depth > 5)
    return z - away ** 2 / (2 * 6.37e6), {
        "concrete": np.maximum(concrete, yard).astype(np.float32), "soot": soot.astype(np.float32), "road": np.maximum(smooth(3.4, 2.8, road), smooth(2.6, 1.8, track)).astype(np.float32),
        "far": smooth(200, 1500, away).astype(np.float32), "bank": (hill * smooth(4.5, 7, q)).astype(np.float32)}


def sky():
    def colour(d, up, yaw):
        """Moonlight makes the sky blue, and the floodlights shine on the dust above the pad."""
        c = b.blend(rgb("24344f"), rgb("121e3c"), smooth(-1, 20, up))
        c = b.blend(c, rgb("0a1128"), smooth(15, 75, up))
        moon = np.array([math.sin(math.radians(MOON[0])) * math.cos(math.radians(MOON[1])), math.cos(math.radians(MOON[0])) * math.cos(math.radians(MOON[1])), math.sin(math.radians(MOON[1]))])
        off = np.degrees(np.arccos(np.clip(d @ moon, -1, 1)))
        dark = np.array([math.cos(math.radians(MOON[0])), -math.sin(math.radians(MOON[0])), 0])  # A sliver on one side of it is dark
        disc = smooth(.40, .33, off) * smooth(-.26, -.12, np.degrees((d - moon) @ dark))
        c = c + np.array(rgb("fff4dc")) * (1.25 * disc + .16 * np.exp(-off / 1.1) + .045 * np.exp(-off / 7))[..., None]
        # Thin veils of cloud, high up. Without anything in it a sky is a ball that is painted blue
        flat = d[..., :2] / (np.maximum(d[..., 2], 0) + .16)[..., None]
        bend = fbm(flat[..., 0], flat[..., 1], 1.9, 3, seed=71)
        veil = fbm(flat[..., 0] * .55 + .45 * bend, flat[..., 1] * 1.5 + .5 * flat[..., 0], .95, 6, .56, seed=72)
        veil = smooth(-.10, .62, veil) * smooth(1, 11, up) * (1 - .35 * smooth(45, 85, up))
        c = c + np.array(rgb("56688c")) * (.27 * veil * (1 + 1.4 * np.exp(-off / 32)))[..., None]
        c = c + np.array(rgb("5b6884")) * (.17 * np.exp(-np.abs(up) / 3.4))[..., None]  # Mist on the horizon, in the light of the moon
        lit = np.exp(-(np.abs(yaw - 3) / 46) ** 1.7) * np.exp(-np.clip(up + 2, 0, None) / 13)
        return c + np.array(rgb("d9b98a")) * (.13 * lit)[..., None]
    b.sky_picture(colour, 6., (*MOON, 1.2, .34, (.66, .78, 1.)), .3)


def soil(n):
    p, concrete, soot, road, far, bank = n.place(), *(n.number(name) for name in ("concrete", "soot", "road", "far", "bank"))
    grit, dirt, wide = n.noise(p, 55, 8, .70), n.noise(p, 2.7, 8, .6), n.noise(p, .11, 8, .62)
    clay = n.mix(n.step(dirt, .3, .7), rgb("7a6548"), rgb("a48d68"))
    dry = n.mix(n.step(wide, .3, .7), rgb("9c8a58"), rgb("bda970"))
    c = n.mix(n.step(n.math("ADD", wide, n.math("MULTIPLY", dirt, .5)), .60, .90), clay, dry)
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .013, 8, .7), .55, .68), .6), c, rgb("d2c6ae"))  # Salt on the ground
    c = n.mix(n.math("MULTIPLY", bank, .55), c, rgb("8a7350"))
    c = n.mix(n.math("MULTIPLY", far, .35), c, rgb("6d6a4c"))
    # Concrete: poured in fields of four metres, with stains that ran down
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    seams = [n.step(n.math("ABSOLUTE", n.math("SUBTRACT", n.math("PINGPONG", n.math("DIVIDE", split.outputs[i], 4.), .5), .0)), .018, .004) for i in (0, 1)]
    layer = n.math("ABSOLUTE", n.math("PINGPONG", n.math("DIVIDE", split.outputs[2], 2.6), .5))
    steep = n.step(n.upward(), .8, .5)  # Only on the walls you see the layers that it was poured in
    seam = n.math("MAXIMUM", n.math("MAXIMUM", *seams), n.math("MULTIPLY", n.step(layer, .030, .008), steep))
    stain = n.noise(p, .55, 8, .66, (1, 1, .16))
    grey = n.mix(n.step(stain, .32, .68), rgb("8b867c"), rgb("b9b3a6"))
    grey = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .19, 8, .6), .5, .72), .45), grey, rgb("6f6656"))
    streak = n.math("MULTIPLY", steep, n.step(n.noise(p, 1.4, 7, .6, (1, 1, .05)), .50, .70))  # Rain ran down here
    grey = n.mix(n.math("MULTIPLY", streak, .5), grey, rgb("565047"))
    grey = n.mix(n.math("MULTIPLY", seam, .62), grey, rgb("3f3b35"))
    grey = n.mix(n.math("MULTIPLY", soot, n.math("ADD", .5, n.math("MULTIPLY", n.noise(p, .3, 8, .65), .5))), grey, rgb("1f1b19"))
    c = n.mix(concrete, c, grey)
    c = n.mix(road, c, n.mix(grit, rgb("776c5c"), rgb("978a76")))
    land.finish(n, c, .93, n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, .8)), .014))


# --- Things of steel -------------------------------------------------------------------------------------------------
def lattice(start, end, wide, high, steps, thick):
    """A beam of four pipes with crosses between them."""
    start, end = Vector(start), Vector(end)
    along = (end - start).normalized()
    side = along.cross(Vector((0, 0, 1)))
    side = side.normalized() if side.length > .1 else Vector((1, 0, 0))
    up = side.cross(along)
    corner = lambda t, k: start.lerp(end, t) + side * wide / 2 * (1, 1, -1, -1)[k] + up * high / 2 * (1, -1, -1, 1)[k]
    parts = [tube([corner(0, k), corner(1, k)], thick, 5) for k in range(4)]
    for i in range(steps):
        t, u = i / steps, (i + 1) / steps
        for k in range(4):
            parts.append(tube([corner(t, k), corner(u, (k + 1) % 4)] if i % 2 else [corner(t, (k + 1) % 4), corner(u, k)], thick * .55, 4))
            parts.append(tube([corner(t, k), corner(t, (k + 1) % 4)], thick * .55, 4))
    return parts


def plate():
    """The platform: a thick slab with a round hole in it, that sticks out over the pit."""
    left, right, front, back, thick = SLAB
    n, points, quads = 64, [], []
    for k in range(n):
        a = (k + .5) / n * 2 * math.pi
        c, s = math.cos(a), math.sin(a)
        reach = min((right - PAD[0]) / c if c > 1e-6 else 1e9, (left - PAD[0]) / c if c < -1e-6 else 1e9, (back - PAD[1]) / s if s > 1e-6 else 1e9, (front - PAD[1]) / s if s < -1e-6 else 1e9)
        for away, z in ((HOLE, LEVEL), (reach, LEVEL), (reach, LEVEL - thick), (HOLE, LEVEL - thick)):
            points.append((PAD[0] + away * c, PAD[1] + away * s, z))
    for k in range(n):
        j = (k + 1) % n
        quads += [(4 * k + i, 4 * k + (i + 1) % 4, 4 * j + (i + 1) % 4, 4 * j + i) for i in range(4)]
    return points, quads


def rail(points, high=1.1, gap=2.4):
    parts = []
    for z in (high, high * .5):
        parts.append(tube([Vector(p) + Vector((0, 0, z)) for p in points], .035, 5))
    for p, q in zip(points, points[1:]):
        p, q = Vector(p), Vector(q)
        count = max(1, int((q - p).length / gap))
        parts += [tube([p.lerp(q, i / count), p.lerp(q, i / count) + Vector((0, 0, high))], .04, 5) for i in range(count + 1)]
    return parts


def beam(n):
    """Light that hangs in the dust: strongest near the lamp, and it has no edge."""
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.local())
    along = n.math("DIVIDE", n.math("MULTIPLY", split.outputs[2], -1.), 46.)
    facing = n.add("ShaderNodeLayerWeight")
    facing.inputs[0].default_value = .5
    soft = n.math("POWER", n.math("SUBTRACT", 1., facing.outputs["Facing"]), 2.6)
    power = n.math("MULTIPLY", n.math("MULTIPLY", soft, n.math("POWER", n.math("MAXIMUM", n.math("SUBTRACT", 1., along), 0.), 2.6)), .072)
    glow, clear, both = n.add("ShaderNodeEmission"), n.add("ShaderNodeBsdfTransparent"), n.add("ShaderNodeAddShader")
    n.put(glow.inputs[0], rgb("ffe4b8"))
    n.put(glow.inputs[1], power)
    n.put(both.inputs[0], glow.outputs[0])
    n.put(both.inputs[1], clear.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], both.outputs[0])


def floodlight(x, y, high, steel, bulb):
    foot = Vector((x, y, float(level(x, y)[0])))
    top = Vector((x, y, LEVEL + high))
    put("Mast", meadow.shapes("Mast", lattice(foot, top, 1.1, 1.1, 14, .07) + [meadow.block(x - 2.3, x + 2.3, y - .5, y + .5, top.z - .1, top.z + .12)], steel), near=False)
    goal = Vector((PAD[0], PAD[1], 1.))
    way = (goal - top).normalized()
    side = way.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(way)
    turn = Matrix((side, up, -way)).transposed().to_4x4()
    for i in range(8):  # Two rows of four lamps
        middle = top + side * ((i % 4 - 1.5) * 1.05) + up * (.7 + .95 * (i // 4))
        put("Lamp", meadow.shapes("Lamp", [lathe([(.01, .35), (.30, .22), (.42, 0), (.46, -.02)], 14)], steel)).matrix_world = Matrix.Translation(middle) @ turn
        put("Glass", meadow.shapes("Glass", [lathe([(.40, .0), (.01, -.01)], 14)], bulb)).matrix_world = Matrix.Translation(middle) @ turn
    light = bpy.data.lights.new("Flood", "SPOT")
    light.energy, light.color, light.spot_size, light.spot_blend, light.shadow_soft_size = 150000, (1, .90, .74), math.radians(62), .75, .9
    made = bpy.data.objects.new("Flood", light)
    made.matrix_world = Matrix.Translation(top + way * .8 + up) @ turn
    made.visible_camera = False
    bpy.context.scene.collection.objects.link(made)
    dust = bpy.data.materials.get("Beam") or paint("Beam", beam)
    cone = put("Beam", rounded(meadow.shapes("Beam", [lathe([(1.6 + 11.5 * k / 12, -46 * k / 12) for k in range(13)], 40)], dust)))
    cone.matrix_world = Matrix.Translation(top + up * .9) @ turn
    for sees in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
        setattr(cone, sees, False)


def wagon(x, y, steel, white):
    frame = Matrix.Translation((x, y, LEVEL + .0))
    tank = tube([(-4.6, 0, 2.3), (-4.5, 0, 2.3), (4.5, 0, 2.3), (4.6, 0, 2.3)], [.4, 1.25, 1.25, .4], 20, True)
    put("Tank", rounded(meadow.shapes("Tank", [tank, tube([(0, 0, 3.4), (0, 0, 3.9)], .4, 10, True)], white))).matrix_world = frame
    put("Bogie", meadow.shapes("Bogie", [meadow.block(-5.4, 5.4, -1.2, 1.2, .75, 1.0)] + [tube([(px, -.85, .48), (px, .85, .48)], .46, 14, True) for px in (-4.2, -2.6, 2.6, 4.2)], steel)).matrix_world = frame


def house(x, y, wide, deep, high, turn, lit, power=3.2, panes=True):
    wall, top, light = paint("Wall", skin("8f8878", "a59d8b", .9, 1.)), paint("Top", skin("4d4a45", "5f5b54", .9, 2.)), paint("Lit", b.glowing("ffc070", power))
    base = min(float(level(x, y)[0]), float(level(x + wide / 3, y)[0]))
    frame = Matrix.Translation((x, y, base)) @ Matrix.Rotation(turn, 4, "Z")
    put("House", meadow.shapes("House", [meadow.block(-wide / 2, wide / 2, -deep / 2, deep / 2, -2, high)], wall)).matrix_world = frame
    put("HouseTop", meadow.shapes("HouseTop", [meadow.block(-wide / 2 - .2, wide / 2 + .2, -deep / 2 - .2, deep / 2 + .2, high, high + .3)], top)).matrix_world = frame
    if panes:
        step = max(2.6, wide / 9)
        count = int(wide / step)
        w, z0, z1 = step * .2, high * .38, high * .74
        shown = [([(px - w, -deep / 2 - .03, z0), (px + w, -deep / 2 - .03, z0), (px + w, -deep / 2 - .03, z1), (px - w, -deep / 2 - .03, z1)], [(0, 1, 2, 3)]) for k in range(count) if (k * 7 + lit) % 3 for px in ((k - (count - 1) / 2) * step,)]
        put("Panes", meadow.shapes("Panes", shown, light)).matrix_world = frame


def plants():
    def stalks(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        land.finish(n, n.mix(n.step(split.outputs[2], 0, .3), rgb("6d5a38"), n.mix(own, rgb("b39a5c"), rgb("d8c284"))), .85)

    def grey(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        land.finish(n, n.mix(own, rgb("5e6a50"), rgb("8b9274")), .9)
    straw, wormwood = paint("Straw", stalks), paint("Wormwood", grey)
    field = b.group("Field")
    low = [meadow.shapes(f"Tuft{i}", meadow.tuft(i + 400, 46, .15, .24, .0050), straw) for i in range(8)]
    bush = [meadow.shapes(f"Bush{i}", meadow.tuft(i + 500, 60, .20, .30, .0075), wormwood) for i in range(6)]
    count = 26000 if b.FINE else 9000
    x, y, away, _ = b.spots(count, 1.65, 95)
    thick = fbm(x, y, 6., 4, seed=41)
    bare = (pit(x, y) > 0) | ((x > WALL - 2) & (x < 62) & (np.abs(y - MIDDLE) < 34)) | ((y > NEAR - 2.4) & (y < FAR + 2) & (x > LEFT) & (x < WALL))
    z, size = level(x, y), np.maximum(1., away / 9.) * rng.uniform(.55, 1.2, count) * (.7 + .6 * smooth(-.25, .3, thick))
    for i in np.nonzero(~bare & (rng.random(count) < .30 + 1.5 * (thick + .2)))[0]:
        kind = bush if rng.random() < .22 else low
        put("Tuft", kind[int(rng.integers(len(kind)))], (x[i], y[i], z[i]), rng.uniform(0, 6.283), (size[i], size[i], min(size[i], 1.8)), field)
    # Feather grass around the deck, with a shape of its own
    tall = [meadow.shapes(f"Tall{i}", meadow.tuft(600 + i, 13, .07, .60, .0070, 4), straw) for i in range(5)]
    placed = 0
    for _ in range(900):
        d, a = math.exp(rng.uniform(math.log(1.95), math.log(6.4))), rng.uniform(-math.pi, math.pi)
        px, py = d * math.sin(a), d * math.cos(a)
        if placed < 150 and fbm(np.array([px]), np.array([py]), 1.9, 3, seed=43)[0] > -.02:
            put("Tall", tall[int(rng.integers(5))], (px, py, float(level(px, py)[0])), rng.uniform(0, 6.283), rng.uniform(.55, 1.) * (.62 if abs(a) < .7 else 1), field, True)
            placed += 1


def cable_reel(heap, at, turn, r):
    """A wooden reel, taller than your hips, with the rest of the cable on it."""
    frame = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((0, 0, .56))
    pale, dark, rubber = close_by.rgb("a08558"), close_by.rgb("4e3b26"), close_by.rgb("1c1e20")
    for side in (-1, 1):
        for k in range(7):  # Every side is made of planks
            z0, z1 = -.56 + k * .16, -.56 + k * .16 + .155
            rows, points = 12, []
            tint = pale * r.uniform(.7, 1.15)
            for y in (side * .30, side * .345):
                for i in range(rows + 1):
                    for z in (z0, z1):
                        half = math.sqrt(max(0, .56 ** 2 - z * z))
                        points.append((-half + 2 * half * i / rows, y, z))
            m = (rows + 1) * 2
            faces = [(s * m + 2 * i, s * m + 2 * i + 2, s * m + 2 * i + 3, s * m + 2 * i + 1) for s in (0, 1) for i in range(rows)] + [(2 * i + e, 2 * i + 2 + e, m + 2 * i + 2 + e, m + 2 * i + e) for e in (0, 1) for i in range(rows)]
            grain = [tint * (.72 + .6 * r.random() ** 2) * (1 - .55 * math.exp(-((p[0] ** 2 + p[2] ** 2) ** .5 - .07) ** 2 / .002)) for p in points]
            heap.add([frame @ Vector(p) for p in points], faces, grain)
        for k in range(6):  # Bolts
            a = k * 1.047 + .3
            p = Vector((.20 * math.cos(a), side * .355, .20 * math.sin(a)))
            points, faces = close_by.pipe([frame @ (p - Vector((0, side * .02, 0))), frame @ p, frame @ (p + Vector((0, side * .001, 0)))], [.022, .022, .001], 7)
            heap.add(points, faces, dark * .8)
    for layer, (count, radius) in enumerate(((13, .30), (12, .335), (6, .37))):  # The cable
        for k in range(count):
            y = -.27 + (k + .5 * (layer % 2)) * .0425
            points, faces = close_by.pipe([frame @ Vector((radius * math.cos(a), y + .02 * a / 6.283, radius * math.sin(a))) for a in (i / 30 * 6.2832 for i in range(31))], .0205, 6)
            heap.add(points, faces, rubber * r.uniform(.8, 1.5))


def close_things():
    """What is real in the game: feather grass and wormwood of the steppe, stones, and the reel of the cable that runs to the rocket."""
    r, wood, grass = b.random.Random(8), close_by.Heap(), close_by.Heap()
    floor = lambda x, y: float(level(x, y)[0])
    cable_reel(wood, (2.55, 1.42, floor(2.55, 1.42)), .12, r)
    for x, y, size in ((-2.3, 1.55, .20), (-2.62, 1.25, .12), (-1.75, 2.6, .10), (2.0, 2.3, .13), (2.35, 2.75, .22), (-3.6, 2.9, .30), (3.4, -.4, .2), (-2.4, -1.4, .24), (1.2, -2.5, .18), (.9, 3.4, .09), (4.2, 3.4, .26)):
        close_by.stone(wood, (x, y, floor(x, y)), r, size, "8c7d66")
    reel = lambda x, y: math.hypot(x - 2.55, y - 1.42) < .62
    for yaw, d, wide, deep, tall, count in ((-48, 2.45, 10, .6, .92, 30), (47, 2.7, 8, .5, .82, 18), (-74, 2.6, 13, .7, .95, 36), (82, 2.7, 13, .7, .95, 32), (-108, 2.8, 18, .8, .9, 40), (120, 2.8, 18, .8, .9, 40), (178, 2.8, 22, .8, .9, 46), (-150, 2.9, 14, .7, .9, 28), (34, 4.4, 9, .8, .85, 22), (-33, 4.6, 9, .8, .8, 20)):
        for _ in range(count):
            a, d_ = math.radians(r.gauss(yaw, wide * .75)), max(1.9, r.gauss(d, deep * .6))
            x, y = d_ * math.sin(a), d_ * math.cos(a)
            if not reel(x, y):
                close_by.feather(grass, (x, y, floor(x, y)), r, tall * r.uniform(.65, 1.15), 12, r.choice((2, 3, 4, 6)))
    for _ in range(300):
        d, a = math.exp(r.uniform(math.log(1.85), math.log(9))), r.uniform(-math.pi, math.pi)
        x, y = d * math.sin(a), d * math.cos(a)
        if fbm(np.array([x]), np.array([y]), 1.9, 3, seed=43)[0] > -.05 and not reel(x, y):
            close_by.feather(grass, (x, y, floor(x, y)), r, r.uniform(.3, .55) * (.7 if abs(a) < .5 else 1), 9, r.choice((0, 1, 1, 2)))
    for yaw, d, tall in ((-38, 2.3, .45), (-60, 2.2, .5), (66, 2.35, .4), (41, 3.4, .5), (-90, 2.4, .55), (100, 2.4, .5), (150, 2.5, .5), (-130, 2.5, .5), (26, 5.2, .5)):  # Wormwood
        x, y = d * math.sin(math.radians(yaw)), d * math.cos(math.radians(yaw))
        if not reel(x, y):
            close_by.shrub(grass, (x, y, floor(x, y)), r, tall, 60, "4b5140", "9aa38a", "a59a68", .4, .0075)
    land.CLOSE += [wood.stand("Wood"), grass.stand("Plants")]


def build():
    steel, dark = paint("Steel", skin("7d8078", "989b92", .55, 3., .35)), paint("DarkSteel", skin("3d3f3c", "55584f", .6, 3., .3))
    grey, white = paint("Slab", skin("8f897e", "b5afa2", .92, .5, bump=.02)), paint("TankWhite", skin("b9bdbb", "d6d9d6", .5, .6))
    bulb = paint("Bulb", b.glowing("ffe9c4", 60.))
    left, right, front, back, thick = SLAB
    put("Platform", meadow.shapes("Platform", [plate()], grey))
    put("Block", meadow.shapes("Block", [meadow.block(WALL, WALL + 3, front - 2, back + 2, LEVEL - 9, LEVEL + .02)], grey))
    legs = [tube([(left + 2.2, y, LEVEL - thick), (WALL + .5, y, LEVEL - thick - 9.5)], 1.05, 4, True) for y in (front + 1.6, back - 1.6)]
    legs += [meadow.block(left + .5, right, y - .7, y + .7, LEVEL - thick - 1.3, LEVEL - thick) for y in (front + 1.6, back - 1.6)]
    put("PlatformLegs", meadow.shapes("PlatformLegs", legs, grey))
    ring = lathe([(HOLE + .15, LEVEL - .3), (HOLE + .15, LEVEL + .45), (ARM_FOOT + .75, LEVEL + .45), (ARM_FOOT + .75, LEVEL - .02)], 64, (*PAD, 0))
    put("TurnRing", meadow.shapes("TurnRing", [ring], dark))
    edge = [(right + 1, front + .2, LEVEL), (left + .2, front + .2, LEVEL), (left + .2, back - .2, LEVEL), (right + 1, back - .2, LEVEL)]
    rails = rail(edge) + rail([(WALL + .4, NEAR - .3, LEVEL), (WALL + .4, front, LEVEL)]) + rail([(WALL + .4, back, LEVEL), (WALL + .4, FAR + .5, LEVEL)])
    hill = [(float(x), NEAR - .9, float(level(x, NEAR - .9)[0])) for x in np.linspace(-84, WALL, 24)]
    rails += rail(hill, 1.05, 3.) + rail([(x, FAR + .9, LEVEL) for x in np.linspace(-84, WALL, 9)], 1.05, 3.)
    with open(os.path.join(b.OUT, "Launch_feet.json"), "w") as f:  # On what height the real ones stand: build_rocket.py
        json.dump({"hill": hill, "masts": [float(level(x, y)[0]) for x, y, _ in MASTS]}, f)
    put("Rails", meadow.shapes("Rails", rails, steel))
    # The service towers lie flat, fifteen minutes before the launch
    for y in TOWERS:
        put("Tower", meadow.shapes("Tower", lattice((12.5, y, LEVEL + 2.2), (37., y, LEVEL + 1.7), 2.6, 2.8, 12, .13) + [meadow.block(12 + k * 4.4, 12.3 + k * 4.4, y - 1.7, y + 1.7, LEVEL + .7, LEVEL + .85) for k in range(6)], steel))
    for mast in MASTS:
        floodlight(*mast, dark, bulb)
    for k in range(5):
        wagon(68 + k * 11.6, MIDDLE, dark, white)
    house(20, 53, 7, 5, 3.1, -.1, 1), house(43, 52, 10, 6, 3.4, .1, 2)
    house(980, 1050, 110, 40, 24, -.75, 0, 2.6)  # Where the rocket was put together
    for k, (yaw, away, wide) in enumerate(((-66, 900, 40), (-70, 960, 34), (-74, 900, 44), (-79, 1000, 36), (88, 700, 40), (95, 760, 40))):
        house(*[away * f(math.radians(yaw)) for f in (math.sin, math.cos)], wide, 11, 5, math.radians(-yaw + 180) * 0 + rng.uniform(-.3, .3), k, 5.)
    # A radio mast with red lamps, and poles along the road
    red = paint("Red", b.glowing("ff3a1c", 26.))
    mx, my = 420 * math.sin(math.radians(-41)), 420 * math.cos(math.radians(-41))
    mz = float(level(mx, my)[0])
    put("RadioMast", meadow.shapes("RadioMast", lattice((mx, my, mz), (mx, my, mz + 62), 1.6, 1.6, 26, .12), dark))
    put("RedLamps", meadow.shapes("RedLamps", [lathe([(.01, z - .6), (.6, z), (.01, z + .6)], 8, (mx, my, mz)) for z in (22, 42, 63)], red))
    poles = [(-210 + k * 38, 150 + 7 * k) for k in range(9)]
    put("Poles", meadow.shapes("Poles", [part for x, y in poles for z in (float(level(x, y)[0]),) for part in (tube([(x, y, z), (x, y, z + 7.5)], .13, 5), tube([(x - .9, y, z + 7), (x + .9, y, z + 7)], .07, 4))], dark))
    # Lamps on the platform
    lit = paint("PadLamp", b.glowing("ffd9a0", 18.))
    for x, y in POSTS:
        put("PadBulbPost", meadow.shapes("PadBulbPost", [tube([(x, y, LEVEL), (x, y, LEVEL + 3.4)], .05, 6)], steel))
        put("PadBulb", meadow.shapes("PadBulb", [lathe([(.01, 3.35), (.15, 3.45), (.15, 3.6), (.01, 3.7)], 10, (x, y, LEVEL))], lit))
        b.lamp("PadLight", (x, y, LEVEL + 3.2), 260, (1, .74, .44), .2)
    # The cable of the box on the deck runs to the rocket
    way = [(-.27, 1.52), (-.33, 1.95), (-.10, 2.9), (-1.0, 4.4), (-.5, 6.6), (-1.5, 9.2), (-.4, 11.7), (3.6, 12.7), (9.2, 13.3), (9.6, 20), (9.3, front + 1)]
    steps = np.linspace(0, len(way) - 1, 420)
    line = np.stack([np.interp(steps, range(len(way)), [w[i] for w in way]) for i in (0, 1)], 1)
    for _ in range(26):  # A cable has no corners
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    line[:, 0] += .13 * np.sin(np.linspace(0, 41, len(line))) * np.clip(np.linspace(0, 9, len(line)), 0, 1)
    fine = [tuple(p) for p in line.tolist()]
    rubber = paint("Rubber", skin("16181a", "2a2c2d", .5, 8.))
    close = [p for p in fine if p[1] < 6.4]
    put("CableNear", meadow.shapes("CableNear", [tube([(x, y, float(level(x, y)[0]) + .02) for x, y in close], .021, 7)], rubber), near=True)
    put("Cable", meadow.shapes("Cable", [tube([(x, y, float(level(x, y)[0]) + .02) for x, y in fine[len(close) - 1:]], .024, 6)], rubber))
    plants()
    b.deck(300.)
    close_things()
    for thing in bpy.context.scene.objects:
        if thing.name.startswith("Beam"):
            thing.hide_render = True
        elif thing.name.startswith(REAL):
            thing.visible_camera = False  # It keeps its shadow
    if os.environ.get("STAND_IN"):  # Only to judge the picture: about the size of the rocket
        x, y = PAD
        put("StandIn", meadow.shapes("StandIn", [lathe([(1.0, TAIL), (1.05, TAIL + 14), (1.47, TAIL + 18), (1.3, TAIL + 25.5), (.45, TAIL + 28.4), (.01, TAIL + 29.17)], 32, (x, y, 0))]
            + [lathe([(1.34, TAIL), (1.3, TAIL + 3), (.25, TAIL + 19), (.01, TAIL + 19.6)], 24, (x + 2.5 * math.cos(a), y + 2.5 * math.sin(a), 0)) for a in (.785, 2.356, 3.927, 5.498)], paint("StandIn", skin("aebbb2", "c4cfc6", .5))))


def shapes():
    """The rocket stands in the hole of the platform, and its flame goes into the pit behind it."""
    return "Platform", "TurnRing", "Block", "PlatformLegs"


# --- The light of the flame ------------------------------------------------------------------------------------------
def glow():
    """Four pictures with nothing but the light of the flame: under the platform, just above it, high up, and far away."""
    scene = bpy.context.scene
    for thing in scene.objects:
        if thing.type == "LIGHT" or thing.name.startswith("Beam"):
            thing.hide_render = True
    for material in bpy.data.materials:
        for node in material.node_tree.nodes if material.node_tree else ():
            if node.type == "EMISSION" and not node.inputs[0].is_linked:
                node.inputs[1].default_value = 0
            if node.type == "MIX_SHADER" and node.inputs[0].is_linked:  # The air has no light of its own now
                material.node_tree.links.remove(node.inputs[0].links[0])
                node.inputs[0].default_value = 0
    for node in scene.world.node_tree.nodes:
        if node.type == "BACKGROUND":
            for link in list(node.inputs[1].links):
                scene.world.node_tree.links.remove(link)
            node.inputs[1].default_value = 0
    x, y = PAD
    layers = []
    for lamps in ([(x, y, TAIL - 5, 3.2, 1.), (x - 9, y, -21, 3.5, .8), (x - 24, y, -21.5, 4, .5)], [(x, y + 1, 5, 4.5, 1.), (x, y, -8, 3, .35)], [(x - 4, y + 12, 62, 9, 1.)], [(x + 40, y + 900, 830, 40, 1.)]):
        made = []
        for lx, ly, lz, size, power in lamps:
            light = bpy.data.lights.new("Flame", "POINT")
            away = max(20., math.hypot(ly, lz - 1.45))
            light.energy, light.color, light.shadow_soft_size = 40 * power * away ** 2, (1, 1, 1), size
            lamp = bpy.data.objects.new("Flame", light)
            lamp.location, lamp.visible_camera = (lx, ly, lz), False
            scene.collection.objects.link(lamp)
            made.append(lamp)
        layers.append(b.read_back().mean(-1))
        land.log("flame light")
        for lamp in made:
            bpy.data.objects.remove(lamp)
    return layers
