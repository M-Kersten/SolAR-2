"""The meadow where you land on Earth: the foothills of the Alps in Italy, on an evening in October 1957. build_land.py uses it for the place
"earth". The deck itself stands in the grass, so the ground is BELOW metres lower than its floor. The deck is in the scene for its
shadow and the light of its lanterns, but the camera does not see it."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

BELOW = .33  # The foot of the deck sinks a little into the grass
LAKE = -92.
HOUSE = (-10., 60., .34)  # x, y, turn
HAY = (-6.6, 8.6)
SUN = (-40., -10.)  # Set about an hour ago
GLOW = 15.  # Your eyes get used to the dark: the sky throws this much more light on things than it seems to


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def height(x, y, fbm):
    """A shoulder of a hill: it falls away in front of you to a lake, and behind you it goes up into the forest."""
    away, yaw = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    stand = smooth(1.7, 6, away)
    front = y + .22 * x
    z = -BELOW + .10 * fbm(x, y, 2.4, 5, .5, seed=1) * stand + .5 * fbm(x, y, 19, 4, .5, seed=2) * smooth(4, 25, away)
    z = z - .098 * np.clip(front - 4, 0, 88) * smooth(3, 16, front) - (-LAKE - 2) * smooth(80, 560, front)  # Straight, or the hill would hide the farm
    z = z + 7 * fbm(x, y, 160, 5, .5, seed=3) * smooth(60, 300, away)
    z = z + 46 * smooth(9, 210, -front) + 130 * smooth(120, 900, -front)
    z = z - 34 * smooth(560, 900, front) * smooth(5600, 4300, away) * smooth(95, 55, np.abs(yaw + 8))  # The bed of the lake
    ahead = np.exp(-((yaw + 6) / 92.) ** 4)
    hills = smooth(4100, 7000, away) * ahead
    z = z + hills * (560 + 620 * fbm(x, y, 3600, 7, .52, True, seed=5) + 260 * fbm(x, y, 1500, 6, .55, seed=6))
    main = np.exp(-((yaw + 21) / 27.) ** 2) + .52 * np.exp(-((yaw - 24) / 26.) ** 2) + .40 * np.exp(-((yaw + 74) / 22.) ** 2)
    wall = smooth(8500, 17500, away + 1400 * fbm(x, y, 7000, 4, .5, seed=7))
    ridge = fbm(x, y, 5200, 8, .55, True, seed=8)
    z = z + wall * main * (2350 + 2100 * ridge + 500 * fbm(x, y, 1700, 7, .6, True, seed=9))
    return z - away ** 2 / (2 * 6.37e6), smooth(26, 60, away), np.clip(z / 3600, 0, 1)


def sky(d, up, turn, mix, rgb, fbm):
    """An hour after sunset. d = direction, up = degrees above the horizon, turn = degrees around from where the Sun went down."""
    side = np.exp(-(np.abs(turn) / 62.) ** 1.7)
    low = mix(rgb("33415f"), np.array(rgb("f08a4b")) * 1.15, side)
    middle = mix(rgb("2a3a60"), rgb("b9807f"), side * .9)
    high = mix(rgb("1d2d55"), rgb("36527f"), side)
    top = np.asarray(rgb("131f42"))
    c = low + (middle - low) * smooth(.5, 10, up)[..., None]
    c = c + (high - c) * smooth(5, 27, up)[..., None]
    c = c + (top - c) * smooth(20, 75, up)[..., None]
    c = c + np.array(rgb("ffb561")) * (.75 * np.exp(-(np.abs(turn) / 30.) ** 2) * np.exp(-np.clip(up + 1, 0, None) / 3.2))[..., None]
    flat = np.abs(d[..., 2]) + .10
    streak = fbm(d[..., 0] / flat * .55 + 3, d[..., 1] / flat * 1.9, 1.25, 6, .56, seed=21)
    bank = smooth(.10, .38, streak) * smooth(2.5, 7, up) * smooth(26, 13, up)
    lit = mix(rgb("26304f"), rgb("d8796a"), side * smooth(17, 5, up))
    c = c + (lit - c) * (bank * .62)[..., None]
    yaw, pitch = np.degrees(np.arctan2(d[..., 0], d[..., 1])), up
    along, across = (yaw + 55) * np.cos(np.radians(28)), pitch - 28 - .10 * (yaw + 55)  # One thin cloud: from here you go up again
    torn = fbm(along * .9, across * 3.4, 6.5, 6, .6, seed=33)
    veil = np.exp(-(along / 11.5) ** 2 - (across / 2.5) ** 2) * (1 + 2.6 * torn)
    c = c + (np.asarray(rgb("c9b4c4")) * .74 - c) * np.clip(veil * .85, 0, .8)[..., None]
    return np.maximum(c, 0)


def shapes(name, parts, material):
    mesh = bpy.data.meshes.new(name)
    corners, faces, start = [], [], 0
    for points, quads in parts:
        corners += [tuple(p) for p in points]
        faces += [tuple(i + start for i in f) for f in quads]
        start += len(points)
    mesh.from_pydata(corners, [], faces)
    mesh.materials.append(material)
    return mesh


def tuft(seed, blades, wide, tall, thick, steps=4):
    r = random.Random(seed)
    parts = []
    for _ in range(blades):
        a, out = r.uniform(0, 6.283), wide * math.sqrt(r.random())
        base = Vector((out * math.cos(a), out * math.sin(a), -.03))
        lean, turn = Vector((math.cos(a + r.gauss(0, .9)), math.sin(a + r.gauss(0, .9)), 0)), r.uniform(0, 3.14)
        side, h, bend = Vector((math.cos(turn), math.sin(turn), 0)), tall * r.uniform(.45, 1.1), r.uniform(.08, .75)
        points = []
        for i in range(steps):
            t = i / (steps - 1)
            p = base + Vector((0, 0, h * (t - .22 * bend * t * t))) + lean * (h * bend * t ** 1.9)
            w = thick * (1 - t) ** .7 * r.uniform(.85, 1.15) * .5
            points += [p - side * w, p + side * w] if i < steps - 1 else [p]
        faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps - 2)] + [(2 * steps - 4, 2 * steps - 3, 2 * steps - 2)]
        parts.append((points, faces))
    return parts


def spruce(seed, layers=58):
    r = random.Random(seed)
    parts = [([(.016 * math.cos(a), .016 * math.sin(a), z) for z in (-.02, .3) for a in (0, 2.1, 4.2)], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])]
    fat, side = r.uniform(.150, .195), (r.uniform(-.03, .03), r.uniform(-.03, .03))
    for i in range(layers):
        t = (i + r.uniform(-.3, .3)) / (layers - 1)
        z, wide, n = .06 + .92 * max(0, t) ** .95, (fat * (1 - min(1, max(0, t))) ** .78 + .008) * r.uniform(.8, 1.15), r.randint(11, 16)
        for k in range(n):  # Separate branches, that hang down and carry their needles underneath
            if r.random() < .10:
                continue
            a, w = (k + r.uniform(-.35, .35)) / n * 6.283 + i * 2.4, wide * r.uniform(.45, 1.25)
            out, across = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)) * w * r.uniform(.10, .19)
            root, tip = Vector((side[0] * t, side[1] * t, z)), Vector((side[0] * t, side[1] * t, z)) + out * w - Vector((0, 0, w * r.uniform(.22, .60)))
            middle, sag = root.lerp(tip, .58), Vector((0, 0, -.008 - w * .16))
            parts.append(([root, middle + across + sag * .6, tip, middle - across + sag * .6, middle + sag], [(0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)]))
    parts.append(([(-.006, 0, .92), (.006, 0, .92), (0, .006, .92), (0, 0, 1.03)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)]))
    return parts


def leafy(seed):
    """A round tree: many small leaves in lumps, so that the sky shines through its edge."""
    r = random.Random(seed)
    parts = [([(w * math.cos(a), w * math.sin(a), z) for z, w in ((-.02, .035), (.42, .020)) for a in (0, 1.57, 3.14, 4.71)], [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)])]
    lumps = [(Vector((r.gauss(0, .15), r.gauss(0, .15), r.uniform(.36, .84))), r.uniform(.11, .20)) for _ in range(13)]
    for middle, size in lumps:
        for _ in range(150):
            d = Vector([r.gauss(0, 1) for _ in "xyz"]).normalized()
            p, a, b = middle + d * size * r.uniform(.7, 1.05), Vector([r.gauss(0, 1) for _ in "xyz"]).normalized() * .021, Vector([r.gauss(0, 1) for _ in "xyz"]).normalized() * .021
            parts.append(([p - a, p + b, p + a, p - b], [(0, 1, 2, 3)]))
    return parts


def block(x0, x1, y0, y1, z0, z1):
    p = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return p, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def roof(x0, x1, y0, y1, z, top, over=.7):
    """Two thick slabs of stone roof, along x."""
    m, parts = (y0 + y1) / 2, []
    for y in (y0, y1):
        drop = over * (top - z) / (m - y0)
        out = y + (over if y > m else -over)
        a = [(x0 - over, out, z - drop), (x1 + over, out, z - drop), (x1 + over, m, top), (x0 - over, m, top)]
        parts.append((a + [(px, py, pz + .22) for px, py, pz in a], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    for x in (x0, x1):
        parts.append(([(x, y0, z), (x, y1, z), (x, m, top)], [(0, 1, 2)]))
    return parts


def person(x, y, tall, up=0.):
    parts, rings = [], ((0, .15), (.30, .19), (.52, .15), (.66, .17), (.80, .18), (.84, .07), (.87, .06))
    n = 10
    points = [(x + w * math.cos(k / n * 6.283), y + w * .7 * math.sin(k / n * 6.283), z * tall) for z, w in rings for k in range(n)]
    parts.append((points, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]))
    head = [(x + .105 * math.sin(t) * math.cos(k / n * 6.283), y + .105 * math.sin(t) * math.sin(k / n * 6.283), tall * .93 + .125 * math.cos(t)) for t in (.01, .6, 1.2, 1.8, 2.4, 3.13) for k in range(n)]
    parts.append((head, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(5) for k in range(n)]))
    if up:  # Pointing at the sky
        a, b = Vector((x + .15, y, tall * .78)), Vector((x + .15 + .5 * math.cos(up), y - .12, tall * .78 + .5 * math.sin(up)))
        side = Vector((0, .05, 0))
        parts.append(([a - side, a + side, b + side, b - side], [(0, 1, 2, 3)]))
        side = Vector((-.04, 0, .04))
        parts.append(([a - side, a + side, b + side, b - side], [(0, 1, 2, 3)]))
    return parts


def build(land):
    Nodes, rgb, finish, ground, rng, near, fine = land.Nodes, land.rgb, land.finish, land.ground, land.rng, land.NEAR, land.FINE
    scene = bpy.context.scene

    def paint(name, make):
        made = bpy.data.materials.new(name)
        made.use_nodes = True
        make(Nodes(made.node_tree))
        return made

    def put(name, mesh, group=None, at=(0, 0, 0), turn=0., size=1.):
        made = bpy.data.objects.new(name, mesh)
        made.location, made.rotation_euler, made.scale = at, (0, 0, turn), (size,) * 3 if np.isscalar(size) else size
        (group or scene.collection).objects.link(made)
        return made

    def level(x, y):
        return ground(np.atleast_2d(np.asarray(x, float)), np.atleast_2d(np.asarray(y, float)))[0][0]

    def collection(name):
        made = bpy.data.collections.new(name)
        scene.collection.children.link(made)
        return made

    def plain(code, rough=.85, spread=None, scale=6.):
        return lambda n: finish(n, n.mix(n.step(n.noise(n.local(), scale, 6, .62), .3, .7), rgb(code), rgb(spread or code)), rough)

    def blades(n):
        up = n.add("ShaderNodeSeparateXYZ")
        n.put(up.inputs[0], n.local())
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        dry = n.mix(own, rgb("5b7a2e"), rgb("8f8c46"))
        c = n.mix(n.step(up.outputs[2], .0, .26), rgb("26331a"), dry)
        finish(n, n.mix(n.math("MULTIPLY", n.step(up.outputs[2], .20, .42), .5), c, rgb("b7a767")), .8)

    def needles(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        larch = n.step(own, .88, .91)  # Larches turn yellow in October
        finish(n, n.mix(larch, n.mix(own, rgb("24361f"), rgb("34482a")), rgb("7d6a35")), .9)

    def leaves(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        finish(n, n.mix(own, rgb("4d5326"), rgb("8a5f2a")), .9)

    def water(n):  # A mirror for the sky, that takes back what GLOW adds
        glossy, deep, both = n.add("ShaderNodeBsdfAnisotropic"), n.add("ShaderNodeBsdfDiffuse"), n.add("ShaderNodeMixShader")
        n.put(glossy.inputs["Color"], [3.4 / GLOW] * 3)
        glossy.inputs["Roughness"].default_value = .12
        n.put(glossy.inputs["Normal"], n.bump(n.noise(n.place(), .05, 4, .5, (1, .35, 1)), 1.7))
        n.put(deep.inputs["Color"], rgb("0b1622"))
        both.inputs[0].default_value = .12
        n.put(both.inputs[1], glossy.outputs[0])
        n.put(both.inputs[2], deep.outputs[0])
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, both.outputs[0]))

    def shine(code, power):
        def make(n):
            lit = n.add("ShaderNodeEmission")
            n.put(lit.inputs[0], rgb(code))
            lit.inputs[1].default_value = power
            n.put(n.add("ShaderNodeOutputMaterial").inputs[0], lit.outputs[0])
        return make

    grass, tree, leaf = paint("Grass", blades), paint("Needles", needles), paint("Leaves", leaves)

    # --- Grass. Nearby it is thick; further away the clumps are larger and thinner, and at last only the ground is left
    group = collection("Grass")
    low = [shapes(f"Tuft{i}", tuft(i, 64, .17, .20, .0052), grass) for i in range(9)]
    count = 26000 if fine else 11000
    away, angle = np.exp(rng.uniform(math.log(1.45), math.log(70), count)), rng.uniform(0, 2 * np.pi, count)
    x, y = away * np.sin(angle), away * np.cos(angle)
    size = np.maximum(1., away / 9.) * rng.uniform(.7, 1.35, count) * (.75 + .5 * smooth(-.25, .3, land.fbm(x, y, 5., 3, seed=41)))
    z = level(x, y)
    for i in range(count):
        put("Tuft", low[int(rng.integers(len(low)))], group, (x[i], y[i], z[i]), rng.uniform(0, 6.283), (size[i], size[i], min(size[i], 2.1)))

    # --- Tall grass around the deck, that also gets a real shape in the game
    tall = [shapes(f"Tall{i}", tuft(100 + i, 13, .07, .50, .011, 4), grass) for i in range(6)]
    placed = 0
    for _ in range(900):
        d, a = math.exp(rng.uniform(math.log(1.95), math.log(7.5))), rng.uniform(-math.pi, math.pi)
        px, py = d * math.sin(a), d * math.cos(a)
        if placed < 230 and land.fbm(np.array([px]), np.array([py]), 1.7, 3, seed=43)[0] > -.03 + (.10 if abs(a) < .45 else 0):
            near.append(put("Tall", tall[int(rng.integers(6))], group, (px, py, level(px, py)[0]), rng.uniform(0, 6.283), rng.uniform(.6, 1.1) * (.8 if abs(a) < .5 else 1) * (.55 + .45 * float(smooth(1.9, 3.2, d)))))
            placed += 1

    # --- Autumn crocuses: they flower when the hay is gone
    petal, stem = paint("Petal", plain("b48fc4", .6, "d9c2e2", 40.)), paint("Stem", plain("d9d0dc", .7))
    parts = []
    for k in range(6):
        a = k / 6 * 6.283
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        row = [(out * w + Vector((0, 0, h)), t) for w, h, t in ((.003, .075, .003), (.014, .098, .010), (.021, .122, .008), (.024, .137, .001))]
        parts.append(([p + side * t * s for p, t in row for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(3)]))
    flower = shapes("Crocus", parts, petal)
    stalk = shapes("CrocusStem", [block(-.002, .002, -.002, .002, -.02, .08)], stem)
    for _ in range(95 if fine else 60):
        d, a = math.exp(rng.uniform(math.log(1.9), math.log(9))), rng.uniform(0, 6.283)
        for _ in range(int(rng.integers(1, 6))):
            px, py = d * math.sin(a) + rng.normal(0, .13), d * math.cos(a) + rng.normal(0, .13)
            if math.hypot(px, py) < 1.75:
                continue
            at, s, w = (px, py, level(px, py)[0] + .05), rng.uniform(.9, 1.5), rng.uniform(0, 6.283)
            put("Crocus", flower, group, at, w, s), put("CrocusStem", stalk, group, at, w, s)

    # --- A fence of split wood on the right, a haystack around a pole on the left
    plank = paint("Plank", plain("6d5a45", .85, "94826a", 9.))
    r, fence = random.Random(6), []
    spots = [(3.6 + i * 1.75 + r.uniform(-.1, .1), 4.3 + i * 1.02 + .35 * math.sin(i * .9)) for i in range(11)]
    feet = [Vector((px, py, level(px, py)[0])) for px, py in spots]
    for foot in feet:
        w, h = r.uniform(.045, .062), r.uniform(.98, 1.14)
        tilt = Vector((r.gauss(0, .035), r.gauss(0, .035), 0))
        points, faces = block(-w, w, -w * .8, w * .8, -.3, h)
        fence.append(([Vector(p) + foot + tilt * max(0, p[2]) for p in points], faces))
    for a, b in zip(feet, feet[1:]):
        for h in (.42, .86):
            p, q = a + Vector((0, 0, h + r.uniform(-.05, .05))), b + Vector((0, 0, h + r.uniform(-.05, .05)))
            along = (q - p).normalized()
            p, q = p - along * .16, q + along * .16
            side, up = Vector((-along.y, along.x, 0)) * .026, Vector((0, 0, .055))
            shift = Vector((-along.y, along.x, 0)) * -.075
            fence.append(([v + shift for v in (p - side - up, p + side - up, p + side + up, p - side + up, q - side - up, q + side - up, q + side + up, q - side + up)],
                          [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    near.append(put("Fence", shapes("Fence", fence, plank)))
    straw = paint("Straw", lambda n: finish(n, n.mix(n.step(n.noise(n.local(), 9, 8, .75, (1, 1, .25)), .35, .65), rgb("6e5a30"), rgb("b99c58")), .95, n.bump(n.noise(n.local(), 34, 6, .75, (1, 1, .3)), .05)))
    rings, turns = [(0, 1.02), (.25, 1.16), (.75, 1.20), (1.2, 1.08), (1.6, .84), (1.95, .52), (2.2, .24), (2.38, .07)], 28
    points = [(w * (1 + .05 * math.sin(k * 1.9 + i) + r.uniform(-.03, .03)) * math.cos(k / turns * 6.283), w * (1 + .05 * math.cos(k * 2.3 + i) + r.uniform(-.03, .03)) * math.sin(k / turns * 6.283), z - .08) for i, (z, w) in enumerate(rings) for k in range(turns)]
    stack = shapes("Hay", [(points, [(i * turns + k, i * turns + (k + 1) % turns, (i + 1) * turns + (k + 1) % turns, (i + 1) * turns + k) for i in range(len(rings) - 1) for k in range(turns)])], straw)
    stack.polygons.foreach_set("use_smooth", np.ones(len(stack.polygons), bool))
    at = (*HAY, level(*HAY)[0])
    near.append(put("Hay", stack, None, at))
    near.append(put("HayPole", shapes("HayPole", [block(-.035, .035, -.035, .035, 2.1, 2.95)], plank), None, at))
    fluff = shapes("HayFluff", tuft(77, 700, .5, .34, .009, 3), straw)
    for k in range(26):
        a, h = r.uniform(0, 6.283), r.uniform(.05, 1.7)
        w = np.interp(h, [q[0] for q in rings], [q[1] for q in rings]) * .72
        put("HayFluff", fluff, group, (HAY[0] + w * math.cos(a), HAY[1] + w * math.sin(a), at[2] + h), r.uniform(0, 6.283), .55)

    # --- Trees: forest behind you, a few around the farm, woods on the slopes
    group, wood = collection("Trees"), [shapes(f"Spruce{i}", spruce(i), tree) for i in range(6)]
    round_ = [shapes(f"Leafy{i}", leafy(i), leaf) for i in range(4)]
    farm = np.array(HOUSE[:2])
    spots = [(-31, 83, 17, 0), (-27, 90, 21, 0), (-36, 91, 19, 0), (4, 92, 13, 1), (-1, 71, 9, 1), (13, 118, 22, 0), (18, 112, 18, 0), (27, 66, 12, 1), (-52, 60, 20, 0), (-58, 66, 24, 0), (-49, 69, 17, 0), (-64, 58, 21, 0), (44, 58, 19, 0), (49, 63, 23, 0), (57, 57, 20, 0)]
    for px, py, h, kind in spots:
        put("Tree", (round_ if kind else wood)[r.randrange(4)], group, (px, py, level(px, py)[0] - .2), r.uniform(0, 6.283), (h * (.9 if kind else 1),) * 2 + (h,))
    count = 9000 if fine else 5000
    away, angle = np.exp(rng.uniform(math.log(24), math.log(3000), count)), rng.uniform(-np.pi, np.pi, count)
    x, y = away * np.sin(angle), away * np.cos(angle)
    front, clump = y + .22 * x, land.fbm(x, y, 240., 4, seed=51)
    z = level(x, y)
    behind = (front < -22 - 9 * land.fbm(x, y, 30., 3, seed=52)) & (away < 900)
    slope = (front > 110) & (np.abs(np.degrees(angle) + 8) > 27) & (clump > -.05) & (away < 1700)
    shore = (away > 420) & (clump > .12) & (z > LAKE + 2.5)
    for i in np.nonzero((behind | slope | shore) & (z > LAKE + 1.5))[0]:
        h = rng.uniform(13, 27)
        put("Tree", wood[int(rng.integers(6))], group, (x[i], y[i], z[i] - .3), rng.uniform(0, 6.283), (h * 1.05, h * 1.05, h))

    # --- The lake
    put("Lake", shapes("Lake", [([(-9000, 500, LAKE), (9000, 500, LAKE), (9000, 7000, LAKE), (-9000, 7000, LAKE)], [(0, 1, 2, 3)])], paint("Water", water)))

    # --- The farm. The door is open: the people came outside to look at the sky
    hx, hy, turn = HOUSE
    base = min(level(np.array([hx - 6, hx + 6, hx, hx]), np.array([hy, hy, hy - 5, hy + 5]))) + 1.1
    frame = Matrix.Translation((hx, hy, base)) @ Matrix.Rotation(turn, 4, "Z")
    wall, slate = paint("Wall", plain("a3937c", .9, "c4b496", 1.2)), paint("Slate", plain("4b4a4c", .85, "6a6662", 2.))
    beam, lit, dark = paint("Beam", plain("54412f", .85, "6d573f", 3.)), paint("Window", shine("ffb45a", 5.2)), paint("Coat", plain("2c2a30", .9, "4a3a34", 3.))
    glass = lambda x, z, w, h: ([(x - w, -4.03, z - h), (x + w, -4.03, z - h), (x + w, -4.03, z + h), (x - w, -4.03, z + h)], [(0, 1, 2, 3)])
    pieces = [("House", [block(-5.5, 5.5, -4, 4, -3, 5.4), block(-5.5, 5.5, -8.8, -4, -4, 0)] + roof(-5.5, 5.5, -4, 4, 5.4, 8.1), wall), ("Barn", [block(6.2, 13, -2.6, 3.6, -4, 3.2)] + roof(6.2, 13, -2.6, 3.6, 3.2, 5.4, .5), beam),
              ("Roof", [p for p in roof(-5.55, 5.55, -4.05, 4.05, 5.45, 8.2, .9)[:2]] + roof(6.1, 13.1, -2.7, 3.7, 3.25, 5.5, .6)[:2] + [block(2.1, 2.9, .6, 1.4, 6.5, 9.3)], slate),
              ("Balcony", [block(-5.2, 5.2, -5.1, -4, 2.75, 2.9), block(-5.2, 5.2, -5.1, -5.03, 3.65, 3.75)] + [block(-5.2 + k * .52, -5.14 + k * .52, -5.1, -5.04, 2.9, 3.7) for k in range(21)], beam),
              ("Lights", [glass(-3.6, 1.35, .42, .55), glass(3.4, 1.35, .42, .55), glass(-.1, 1.05, .52, 1.05), glass(1.9, 4.2, .40, .52)], lit),
              ("Bars", [([(px - .03, -4.06, pz - h), (px + .03, -4.06, pz - h), (px + .03, -4.06, pz + h), (px - .03, -4.06, pz + h)], [(0, 1, 2, 3)]) for px, pz, h in ((-3.6, 1.35, .55), (3.4, 1.35, .55), (1.9, 4.2, .52))], beam),
              ("People", person(-1.1, -7.4, 1.74, 1.05) + person(.2, -7.9, 1.62) + person(.9, -7.2, 1.16, .9) + person(2.6, -6.6, 1.68), dark)]
    for name, parts, skin in pieces:
        put(name, shapes(name, parts, skin)).matrix_world = frame

    def lamp(name, at, power, tint, size):
        light = bpy.data.lights.new(name, "POINT")
        light.energy, light.color, light.shadow_soft_size = power, tint, size
        made = bpy.data.objects.new(name, light)
        made.location = at
        made.visible_camera = False
        scene.collection.objects.link(made)
    lamp("Door", frame @ Vector((-.1, -4.7, 1.5)), 620, (1, .62, .26), .4)

    # --- The deck: only its shadow and its four lanterns
    ring = lambda w, z, n=48: [(w * math.cos(k / n * 6.283), w * math.sin(k / n * 6.283), z) for k in range(n)]
    body = [ring(.22, -.36), ring(.62, -.30), ring(1.24, -.205), ring(1.56, -.06), ring(1.56, .0)]
    points = [p for part in body for p in part]
    faces = [(i * 48 + k, i * 48 + (k + 1) % 48, (i + 1) * 48 + (k + 1) % 48, (i + 1) * 48 + k) for i in range(4) for k in range(48)] + [tuple(range(192, 240))]
    deck = put("Deck", shapes("DeckShape", [(points, faces)], paint("DeckSkin", plain("4a5a58"))))
    deck.visible_camera = False
    for a in (45, 135, 225, 315):
        lamp("Lantern", (1.49 * math.sin(math.radians(a)), 1.49 * math.cos(math.radians(a)), .905), 175, (1, .60, .25), .035)
    land.log(f"meadow, {placed} tall tufts")


def soil(n, land):
    """Grass, then woods, then rock and snow."""
    rgb, p, far, high = land.rgb, n.place(), n.number("one"), n.number("two")
    grit, dirt, wide = n.noise(p, 55, 8, .68), n.noise(p, 3.1, 8, .6), n.noise(p, .13, 8, .6)
    turf = n.mix(n.step(dirt, .3, .7), rgb("2c3618"), rgb("4d5a28"))
    turf = n.mix(n.math("MULTIPLY", n.step(wide, .45, .7), .5), turf, rgb("7a7440"))
    field = n.mix(n.step(n.noise(p, .012, 5, .55), .42, .58), rgb("34421f"), rgb("555730"))
    c = n.mix(far, turf, field)
    woods = n.mix(n.step(n.noise(p, .035, 9, .72), .35, .65), rgb("131d14"), rgb("26331f"))
    away = n.add("ShaderNodeVectorMath", operation="LENGTH")
    n.put(away.inputs[0], p)
    c = n.mix(n.math("MAXIMUM", n.step(high, .004, .012), n.step(away.outputs["Value"], 1500., 2600.)), c, woods)
    stone = n.mix(n.step(n.noise(p, .0045, 10, .68, (1, 1, 2.2)), .35, .65), rgb("38363b"), rgb("5f5a58"))
    rugged = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, .0011, 8, .65), .5), .28)
    c = n.mix(n.step(n.math("ADD", high, rugged), .27, .36), c, stone)
    snow = n.math("MULTIPLY", n.step(n.math("ADD", high, rugged), .40, .52), n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", rugged, .8)), .46, .66))
    c = n.mix(snow, c, rgb("a9a9ad"))
    return c, .92, n.bump(n.math("ADD", grit, dirt), .02)
