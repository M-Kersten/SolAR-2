"""The bottom of the Mediterranean, some twelve metres deep: sand, rocks with sponges and sea fans, a meadow of seagrass, and jars
from a Roman ship. The fish and the bubbles move, so the game draws them. The glow is the sunlight that ripples over everything."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import land, lathe, level, meadow, paint, put, rgb, rng, rounded, smooth, fbm

PLANTS = 15  # How wide the leaves of the seagrass are in the measured distances, in pixels: they get one shape together
SUN = (38, 58, 7., 3.1, (.72, .95, 1.))
REEFS = ((-9.5, 11, 3.4, 2.7), (-14, 15.5, 4.2, 4.6), (9.5, 12.5, 2.6, 2.1), (15, 14, 4.6, 5.2), (-15, -4, 4., 3.4), (12, -9, 3.6, 3.), (3.4, 23, 5.2, 4.2), (-4, 34, 9, 7.5), (22, 33, 10, 9))  # x, y, width and height
# Close by, higher than the rail on the right and lower on the left and behind: x, y, (wide, deep, high), turn, seed, triangles
LEDGE = ((3.95, 1.55, (3.0, 1.9, 2.75), -.35, 3, 4200), (3.55, -.75, (2.3, 1.7, 2.0), .5, 5, 2600), (3.6, 3.35, (1.5, 1.3, .95), 1.2, 6, 1500), (4.9, .5, (2.6, 2.2, 3.3), .2, 11, 1800),
         (-3.35, 1.75, (1.7, 1.3, 1.05), .4, 7, 2200), (-3.5, -.9, (1.9, 1.5, 1.6), 2.1, 8, 2200), (-4.4, 3.4, (1.5, 1.4, 1.5), 1.0, 12, 1500), (1.1, -3.9, (2.2, 1.5, 1.3), .1, 9, 1800), (-1.9, -3.5, (1.1, .9, .6), .8, 10, 900))
land.BANDS["mars"] = ((.3, 400, 1), (1.8, 14, 2.2))
land.HAZE["mars"] = 15. if "lamp" not in b.ARGS else 1e9  # The game itself takes away what the water swallows of a lamp
land.EXPOSURE = .86


def grass(x, y):
    """Where the seagrass grows: not on the sand in front of the player, and not on the rocks."""
    lane = np.abs(x - 1.2 - 1.8 * np.sin(y / 6.5)) - (2.1 + .10 * np.maximum(y, 0))
    here = smooth(-.3, 1.2, lane + 2.6 * fbm(x, y, 6.5, 4, .5, seed=21))
    for cx, cy, wide, _ in REEFS:
        here = here * smooth(wide * .7, wide * 1.0, np.hypot(x - cx, y - cy))
    for cx, cy, size, *_ in LEDGE:
        here = here * smooth(size[0] * .34, size[0] * .52, np.hypot(x - cx, y - cy))
    return here * smooth(1.9, 2.6, np.hypot(x, y))


def ground(x, y, rings=None):
    away = np.hypot(x, y)
    stand = smooth(1.6, 4, away)
    green = grass(x, y)
    wave = (y * .94 + x * .34 + .40 * fbm(x, y, 3.1, 3, seed=2) + .07 * fbm(x, y, .6, 3, seed=3)) / .30
    crest = (1 - np.abs((wave % 1) - .5) * 2) ** 1.4
    z = -b.BELOW + .042 * crest * (1 - green) * smooth(26, 8, away) + .10 * fbm(x, y, 5, 5, .5, seed=4) * stand + .55 * fbm(x, y, 19, 5, .5, seed=5) * smooth(5, 26, away)
    z = z + green * (.16 + .10 * fbm(x, y, 1.1, 4, seed=6)) * stand  # It grows on its own old roots
    return z + 3.5 * smooth(20, 70, away) * fbm(x, y, 45, 4, seed=7), {"green": green.astype(np.float32)}


def sky():
    def colour(d, up, yaw):
        """Everything is blue-green water. Straight above you see through the surface, in a round window."""
        c = b.blend(rgb("0a3d5c"), rgb("1a7795"), smooth(-40, 12, up))
        c = b.blend(c, rgb("3fa9bd"), smooth(5, 42, up))
        c = b.blend(c, rgb("8fdfe0"), smooth(38, 70, up))
        flat = np.maximum(d[..., 2], .2)
        px, py = d[..., 0] / flat, d[..., 1] / flat
        ripple = fbm(px * 1.6 + 5, py * 1.6, .8, 5, .55, seed=31) + .6 * np.abs(fbm(px * 2.1, py * 2.1 + 3, .42, 4, .5, seed=33))
        window = smooth(40.5, 46, up + 11 * ripple)
        c = c * (1 + (.55 * ripple * smooth(20, 45, up))[..., None])
        c = c + np.array(rgb("c9fbf2")) * (window * (.30 + .5 * np.clip(ripple, 0, 1)))[..., None]
        turn = np.degrees(np.arccos(np.clip(d @ land.direction(*SUN[:2]), -1, 1)))
        c = c + np.array(rgb("f4fff0")) * ((1.5 * np.exp(-turn / 5.5) + .42 * np.exp(-turn / 17)) * (1 + 1.6 * ripple) * smooth(25, 45, up))[..., None]
        return c
    b.sky_picture(colour, 1.35, SUN)


def soil(n):
    p, green = n.place(), n.number("green")
    grit, dirt, wide = n.noise(p, 90, 8, .7), n.noise(p, 6, 7, .6), n.noise(p, .35, 6, .55)
    sand = n.mix(n.step(wide, .3, .7), rgb("b7ae92"), rgb("d8d0b4"))
    sand = n.mix(n.math("MULTIPLY", n.step(grit, .57, .72), .5), sand, rgb("7f765f"))
    roots = n.mix(n.step(dirt, .3, .7), rgb("3b3a26"), rgb("5b5638"))
    c = n.mix(n.step(n.math("ADD", green, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .7)), .2, .55), sand, roots)
    land.finish(n, c, .95, n.bump(n.math("ADD", grit, dirt), .012))


def reef(n):
    """Rock with everything that grows on it: brown weed on top, orange and pink sponges on the steep sides."""
    p = n.place()
    grit, dirt, patch, other = n.noise(p, 22, 8, .7), n.noise(p, 3.4, 8, .62), n.noise(p, 1.9, 6, .6), n.noise(p, 2.7, 6, .6)
    c = n.mix(n.step(dirt, .3, .7), rgb("4b4a40"), rgb("7d7660"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", n.upward(), dirt), .75, 1.35), .85), c, n.mix(grit, rgb("4d5a2c"), rgb("8b8648")))
    steep = n.step(n.upward(), .55, .15)
    c = n.mix(n.math("MULTIPLY", n.step(patch, .55, .60), steep), c, n.mix(grit, rgb("c4501c"), rgb("f0913a")))
    c = n.mix(n.math("MULTIPLY", n.step(other, .60, .64), steep), c, n.mix(grit, rgb("a03a5e"), rgb("dd86a2")))
    land.finish(n, c, .9, n.bump(grit, .05, n.bump(dirt, .14)))


def fan(seed):
    """A sea fan: branches in one flat plane, across the current."""
    r = b.random.Random(seed)
    parts = []

    def grow(p, angle, length, wide, deep):
        if deep > 5 or length < .025:
            return
        q = p + Vector((math.sin(angle), r.gauss(0, .05), math.cos(angle))) * length
        side = Vector((math.cos(angle), 0, -math.sin(angle)))
        thick = Vector((0, 1, 0))
        points = [p - side * wide, p + thick * wide, p + side * wide, p - thick * wide, q - side * wide * .7, q + thick * wide * .7, q + side * wide * .7, q - thick * wide * .7]
        parts.append((points, [(k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4) for k in range(4)]))
        for turn in ((-.42, .38) if deep < 5 else (0,)):
            grow(q, angle * .90 + turn * r.uniform(.6, 1.2), length * r.uniform(.72, .92), max(.0035, wide * .74), deep + 1)
        if r.random() < .5:
            grow(p.lerp(q, .5), angle + r.choice((-.7, .7)), length * .6, max(.0035, wide * .6), deep + 1)
    for start in (-.3, .05, .35):
        grow(Vector((0, 0, -.02)), start, .19, .013, 0)
    return parts


def jar():
    """An amphora of a Roman ship, for wine: a solid foot, high shoulders, a long neck and two straight ears. Four of them stood on a square metre."""
    rows = [(.004, 0), (.030, .004), (.037, .03), (.038, .10), (.066, .165), (.110, .29), (.138, .44), (.150, .58), (.147, .665), (.118, .725), (.075, .765), (.056, .80), (.051, .88), (.050, .985),
            (.056, 1.0), (.071, 1.012), (.074, 1.05), (.070, 1.085), (.058, 1.09), (.046, 1.075), (.040, .98), (.038, .86), (.002, .85)]
    parts = [lathe(rows, 32)]
    for s in (-1, 1):
        parts.append(b.tube([(s * .045, 0, .985), (s * .082, 0, .992), (s * .108, 0, .965), (s * .113, 0, .90), (s * .114, 0, .82), (s * .110, 0, .742), (s * .098, 0, .715)], .0165, 8))
    return parts


def broken_jar():
    """The lower half: a wall with a jagged edge, and sand inside."""
    n, jag = 40, b.random.Random(6)
    edge = [jag.gauss(0, .020) + .055 * math.sin(k / n * 6.283 + 1) + .03 * math.sin(k / n * 25.1) for k in range(n)]
    out = [(.004, 0), (.030, .004), (.037, .03), (.038, .10), (.066, .165), (.110, .29), (.138, .44), (.148, .54)]
    inside = [(.134, .54), (.124, .44), (.100, .33), (.07, .30), (.002, .285)]
    points, quads = lathe(out + inside, n)
    for i, share in ((len(out) - 2, .45), (len(out) - 1, 1), (len(out), 1), (len(out) + 1, .45)):
        for k in range(n):
            x, y, z = points[i * n + k]
            points[i * n + k] = (x, y, z + edge[k] * share)
    return [(points, quads)]


def shard(seed):
    """A piece of the wall of a jar."""
    r = b.random.Random(seed)
    wide, high, bend = r.uniform(.5, 1.1), r.uniform(.10, .2), .145
    grid = [(i / 6 - .5, j / 5 - .5) for j in range(6) for i in range(7)]
    points = []
    for deep in (0, .011):
        for u, v in grid:
            torn = 1 - .35 * abs(math.sin(math.atan2(v, u) * 2.3 + seed))
            a = u * wide * torn
            points.append(((bend - deep) * math.sin(a), v * high * torn, (bend - deep) * math.cos(a) - bend))
    quads = [(j * 7 + i, j * 7 + i + 1, (j + 1) * 7 + i + 1, (j + 1) * 7 + i) for j in range(5) for i in range(6)]
    quads += [tuple(42 + k for k in q[::-1]) for q in quads]
    round_ = [i for i in range(7)] + [j * 7 + 6 for j in range(1, 6)] + [35 + i for i in range(5, -1, -1)] + [j * 7 for j in range(4, 0, -1)]
    quads += [(round_[k - 1], round_[k - 1] + 42, round_[k] + 42, round_[k]) for k in range(len(round_))]
    return [(points, quads)]


def urchin(seed):
    r = b.random.Random(seed)
    parts = [lathe([(.001, -.02), (.028, -.012), (.036, .004), (.028, .022), (.001, .030)], 12)]
    for _ in range(170):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.45, .8))).normalized()
        side = d.orthogonal().normalized() * .0022
        parts.append(([d * .028 - side, d * .028 + side, d * r.uniform(.07, .095)], [(0, 1, 2)]))
    return parts


def starfish():
    """Five arms, a little bent, with a ridge along the middle."""
    points, faces = [(0, 0, .024)], []
    for k in range(10):
        a = k / 10 * 6.283
        if k % 2:
            points.append((.034 * math.cos(a), .034 * math.sin(a), .004))
        else:
            points += [(w * math.cos(a + s), w * math.sin(a + s), h) for w, s, h in ((.075, .10, .018), (.150, .26, .004))]
    start = 1
    ring_ = []
    for k in range(10):
        ring_.append((start,) if k % 2 else (start, start + 1))
        start += 1 if k % 2 else 2
    for k in range(0, 10, 2):
        ridge, tip = ring_[k]
        left, right = ring_[(k + 1) % 10][0], ring_[k - 1][0]
        faces += [(0, ridge, left), (ridge, tip, left), (0, right, ridge), (right, tip, ridge)]
    return [(points, faces)]


def clay(n):
    p = n.local()
    grit, dirt = n.noise(p, 30, 7, .7), n.noise(p, 7, 7, .6)
    c = n.mix(n.step(dirt, .3, .7), rgb("9a6a48"), rgb("c79870"))
    c = n.mix(n.step(n.math("ADD", n.noise(n.place(), 9, 7, .65), n.math("MULTIPLY", n.upward(), .16)), .52, .66), c, n.mix(grit, rgb("6d6a4c"), rgb("b9b498")))
    land.finish(n, c, .9, n.bump(grit, .01))


def ribbon(seed, blades=22):
    return meadow.tuft(seed, blades, .11, .74, .0135, 6)


def reach_down(tree, x, y, names):
    """Where something can grow on the near rocks, seen from above."""
    hit, spot, normal, _, thing, _ = bpy.context.scene.ray_cast(tree, Vector((x, y, 6)), Vector((0, 0, -1)))
    return (spot, normal) if hit and thing.name.startswith(names) else None


def ledge(tufts, green, fans):
    """A ledge of rock beside the deck, higher than the rail, with everything that grows on it. In front of it and behind it stands seagrass."""
    stone, r = paint("ReefNear", reef), b.random.Random(31)
    for i, (x, y, size, turn, seed, faces) in enumerate(LEDGE):
        mesh = far.boulder(f"Ledge{i}", seed, size, 7 if b.FINE and size[2] > 1 else 6, rough=1.7, slices=9)
        mesh.materials.append(stone)
        far.stand(f"Ledge{i}", mesh, x, y, turn, size[2] * .24, faces, (r.gauss(0, .06), r.gauss(0, .06)))
        for _ in range(9 if x > 0 and y > -1.5 else 0):  # Grass in front of the rock and behind it
            turn_, out = r.uniform(0, 6.283), size[0] * r.uniform(.50, .66)
            px, py = x + out * math.cos(turn_), y + out * math.sin(turn_)
            if math.hypot(px, py) > 2.05:
                put("Tall", tufts[r.randrange(8)], (px, py, float(level(px, py)[0])), (.14, .1, r.uniform(0, 6.283)), r.uniform(.7, 1.25), None, True)["sway"] = .62
    bpy.context.view_layer.update()
    tree = bpy.context.evaluated_depsgraph_get()
    weed = paint("Weed", b.skin("5a5a2a", "94883e", .8, 14.))
    weeds = [meadow.shapes(f"Weed{i}", meadow.tuft(i + 80, 34, .06, .13, .011, 4), weed) for i in range(4)]
    sponge = [paint(f"Sponge{i}", b.skin(*two, .75, 26., 0, .012, .3)) for i, two in enumerate((("d8641a", "f79a3c"), ("8d3a6b", "c86a9e"), ("c9a53a", "ecd070")))]
    lumps = [far.boulder(f"Lump{i}", i + 60, (1, .9, .55), 5, rough=2.4, slices=2) for i in range(6)]
    for i, mesh in enumerate(lumps):
        mesh.materials.append(sponge[i % 3])
    black = [meadow.shapes(f"Urchin{i}", urchin(i), paint("Urchin", b.skin("120f18", "2b2236", .45, 30., 0, 0, .5))) for i in range(3)]
    places = []
    for x, y, size, *_ in LEDGE:
        for _ in range(int(130 * size[0] * size[1] / 3)):
            places.append((x + r.uniform(-.6, .6) * size[0], y + r.uniform(-.6, .6) * size[0]))
    spots = [(found, p) for p in places if (found := reach_down(tree, *p, "Ledge"))]
    tall = grown = 0
    for (spot, normal), _ in spots:
        kind = r.random()
        if normal.z > .72 and kind < .30 and tall < 34 and spot.z > .15:
            s = r.uniform(.55, .95)
            made = put("Tall", tufts[r.randrange(8)], spot - Vector((0, 0, .02)), (r.gauss(.1, .1), r.gauss(.08, .1), r.uniform(0, 6.283)), s, None, True)
            made["sway"], tall = .62, tall + 1
        elif normal.z > .35 and kind < .72:
            made = put("Weed", weeds[r.randrange(4)], spot - Vector((0, 0, .008)), (r.gauss(0, .3), r.gauss(0, .3), r.uniform(0, 6.283)), r.uniform(.5, 1.25), None, True)
            made["faces"], grown = (110 if grown < 70 else 0), grown + 1
        elif kind < .90:
            made = put("Sponge", lumps[r.randrange(6)], spot, (r.gauss(0, .4), r.gauss(0, .4), r.uniform(0, 6.283)), r.uniform(.05, .17), None, True)
            made["faces"] = 0
        elif normal.z > .5 and kind < .935:
            made = put("Urchin", black[r.randrange(3)], spot + normal * .02, tuple(normal.to_track_quat("Z", "Y").to_euler()), r.uniform(.8, 1.2), None, True)
            made["faces"] = 0
    # Sponges and fans on the sides that the player sees: a ray from the eyes finds them
    placed = 0
    for _ in range(900):
        yaw, down = math.radians(r.choice((r.uniform(38, 118), r.uniform(-125, -40), r.uniform(140, 215)))), math.radians(r.uniform(-42, 14))
        way = Vector((math.sin(yaw) * math.cos(down), math.cos(yaw) * math.cos(down), math.sin(down)))
        hit, spot, normal, _, thing, _ = bpy.context.scene.ray_cast(tree, Vector((0, 0, 1.45)), way)
        if not hit or not thing.name.startswith("Ledge") or spot.length > 7:
            continue
        kind = r.random()
        turn = tuple(normal.to_track_quat("Z", "Y").to_euler())
        if kind < .30 and land.fbm(np.array([[spot.x]]), np.array([[spot.y + spot.z]]), .9, 3, seed=41)[0, 0] > -.05:
            for _ in range(r.randrange(1, 5)):
                made = put("Sponge", lumps[r.randrange(6)], spot + Vector((r.gauss(0, .06), r.gauss(0, .06), r.gauss(0, .06))) - normal * .01, turn, r.uniform(.03, .15), None, True)
                made["faces"] = 0
        elif kind < .345 and placed < 13 and spot.z > .25:
            face = math.atan2(-spot.x, spot.y) + r.gauss(0, .4)
            made = put("Fan", fans[r.randrange(7)], spot - normal * .02, (r.gauss(0, .12) - .25 * normal.y, .45 * normal.x, face), r.uniform(.42, .8), None, True)
            made["faces"], made["sway"], placed = 1100, 1.6, placed + 1
        elif kind > .8:
            made = put("Weed", weeds[r.randrange(4)], spot, turn, r.uniform(.4, .9), None, True)
            made["faces"] = 0
    land.log(f"ledge: {len(spots)} places on top, {tall} tufts, {placed} fans")


def build():
    def leaf(n):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.local())
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        c = n.mix(n.step(split.outputs[2], 0, .55), rgb("2c4a1c"), n.mix(own, rgb("5b8a30"), rgb("8fae48")))
        old = n.math("MULTIPLY", n.step(split.outputs[2], .38, .7), n.step(n.noise(n.place(), 5, 5, .6), .45, .7))
        c = n.mix(n.math("MULTIPLY", old, .8), c, rgb("8d7a4c"))
        body = n.add("ShaderNodeBsdfPrincipled")
        n.put(body.inputs["Base Color"], c)
        body.inputs["Roughness"].default_value = .7
        through, both = n.add("ShaderNodeBsdfTranslucent"), n.add("ShaderNodeMixShader")
        n.put(through.inputs[0], c)
        both.inputs[0].default_value = .4
        n.put(both.inputs[1], body.outputs[0])
        n.put(both.inputs[2], through.outputs[0])
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, both.outputs[0]))
    green = paint("Seagrass", leaf)
    tufts = [meadow.shapes(f"Grass{i}", ribbon(i + 5), green) for i in range(8)]
    field = b.group("Field")
    count = 46000 if b.FINE else 20000
    x, y, away, _ = b.spots(count, 1.9, 48)
    keep = (grass(x, y) > rng.random(count) * .9 + .05)
    z = level(x, y)
    for i in np.nonzero(keep)[0]:
        s = rng.uniform(.6, 1.1) * (.62 if away[i] < 3.4 else 1)
        w = max(1., away[i] / 11)
        lean = (rng.normal(.16, .07), rng.normal(.10, .07), rng.uniform(0, 6.283))
        put("Grass", tufts[int(rng.integers(8))], (x[i], y[i], z[i]), lean, (s * w, s * w, s), field)
    # Some of it gets a real shape in the game, so that it moves in front of the rest when the player leans
    clumps = 0
    for _ in range(1500):
        d, a = math.exp(rng.uniform(math.log(2.1), math.log(6))), rng.uniform(-math.pi, math.pi)
        px, py = d * math.sin(a), d * math.cos(a)
        if clumps < 120 and grass(np.array([px]), np.array([py]))[0] > .6:
            put("Tall", tufts[int(rng.integers(8))], (px, py, float(level(px, py)[0])), (.16, .1, rng.uniform(0, 6.283)), rng.uniform(.9, 1.35) * (.9 if d < 2.8 else 1), field, True)["sway"] = .62
            clumps += 1
    # The rocks
    stone, stones = paint("Reef", reef), [land.rock(i + 30, 6 if b.FINE else 5) for i in range(7)]
    for made in stones:
        made.materials.append(stone)
    r = b.random.Random(12)
    red, yellow = paint("Fan", b.skin("8c1d3a", "c23a54", .8, 9.)), paint("Fan2", b.skin("b5772a", "e2b04a", .8, 9.))
    fans = [meadow.shapes(f"Fan{i}", fan(i), red if i < 5 else yellow) for i in range(7)]
    for cx, cy, wide, high in REEFS:
        for k in range(7):
            px, py = cx + r.gauss(0, wide * .32), cy + r.gauss(0, wide * .32)
            s = wide * r.uniform(.30, .62)
            put("Reef", stones[r.randrange(7)], (px, py, float(level(px, py)[0]) + s * .22), (r.gauss(0, .3), r.gauss(0, .3), r.uniform(0, 6.283)), (s, s, high * r.uniform(.35, .75)))
    ledge(tufts, green, fans)
    tree = bpy.context.evaluated_depsgraph_get()
    placed = 0
    for cx, cy, wide, high in REEFS[:8]:
        for _ in range(60):
            px, py = cx + r.uniform(-1, 1) * wide * .8, cy + r.uniform(-1, 1) * wide * .8
            hit, spot, normal, _, thing, _ = bpy.context.scene.ray_cast(tree, Vector((px, py, high + 4)), Vector((0, 0, -1)))
            if hit and thing.name.startswith("Reef") and spot.z > .1 and placed < 90:
                face = math.atan2(-spot.x, spot.y) + r.gauss(0, .5)
                put("Fan", fans[r.randrange(7)], spot, (r.gauss(0, .15), r.gauss(0, .15), face), r.uniform(.55, 1.25))
                placed += 1
    small = [land.rock(i + 50, 4) for i in range(5)]
    for made in small:
        made.materials.append(stone)
    for _ in range(150):
        d, a = math.exp(r.uniform(math.log(2.4), math.log(22))), r.uniform(-math.pi, math.pi)
        px, py, s = d * math.sin(a), d * math.cos(a), r.uniform(.04, .2) * (1 + d / 14)
        if grass(np.array([px]), np.array([py]))[0] < .35:
            put("Pebble", small[r.randrange(5)], (px, py, float(level(px, py)[0]) + s * .2), (0, 0, r.uniform(0, 6)), (s, s, s * .7), None, d < 7 and s > .07)
    # The jars
    pot, whole, half = paint("Clay", clay), None, None
    whole, half = rounded(meadow.shapes("Jar", jar(), pot)), rounded(meadow.shapes("JarHalf", broken_jar(), pot))
    for x, y, tip, turn, up, kind, s in ((2.5, 5.2, 82, 40, .10, whole, 1.15), (3.5, 5.9, 74, -35, .06, whole, 1.15), (1.5, 6.6, 86, 112, .09, whole, 1.1), (2.9, 7.1, 38, 200, -.22, whole, 1.15), (4.3, 7.4, 88, 60, .10, whole, 1.1), (.5, 7.6, 60, 165, -.1, half, 1.15), (3.4, 8.9, 25, 20, -.3, whole, 1.15), (1.7, 9.4, 84, 280, .08, whole, 1.1), (5.6, 8.6, 80, 130, .05, half, 1.1), (4.9, 10.2, 85, 10, .1, whole, 1.1), (.1, 10.6, 70, 330, 0, half, 1.1)):
        frame = Matrix.Translation((x, y, float(level(x, y)[0]) + up)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "X") @ Matrix.Scale(s, 4)
        made = put("Jar", kind, near=True)
        made["faces"] = 1000 if y < 8 else 600
        made.matrix_world = frame
        made.location = frame.translation
    pieces = [rounded(meadow.shapes(f"Shard{i}", shard(i), pot)) for i in range(5)]
    for _ in range(26):
        x, y = r.gauss(2.4, 1.3), r.uniform(3.2, 9)
        tip = (r.gauss(.15, .3) + (math.pi if r.random() < .5 else 0), r.gauss(0, .3), r.uniform(0, 6.283))
        put("Shard", pieces[r.randrange(5)], (x, y, float(level(x, y)[0]) + .03), tip, r.uniform(.7, 1.3))
    star = meadow.shapes("Star", starfish(), paint("Star", b.skin("b8321c", "e2703a", .8, 60.)))
    for x, y, turn in ((1.45, 2.75, .3), (2.55, 3.75, 1.1), (.75, 4.9, 2.0)):
        put("Star", star, (x, y, float(level(x, y)[0]) + .012), (0, 0, turn), 1.0)
    b.deck()


far.install(("Grass",))


def glow():
    """The net of light that the waves throw on the bottom, at three moments."""
    sun = Vector(land.direction(*SUN[:2]))
    n = b.Nodes(bpy.data.materials.new("Ripple").node_tree) if False else None
    net = bpy.data.materials.new("Ripple")
    net.use_nodes = True
    n = b.Nodes(net.node_tree)
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place())
    join, colour = n.add("ShaderNodeCombineXYZ"), n.add("ShaderNodeCombineColor")
    for k in (0, 1):  # Along the rays of the sun, so that it also runs over the sides of the rocks
        n.put(join.inputs[k], n.math("SUBTRACT", split.outputs[k], n.math("MULTIPLY", split.outputs[2], sun[k] / sun.z)))
    for k in range(3):
        bend = n.add("ShaderNodeTexNoise", noise_dimensions="4D")
        n.put(bend.inputs["Vector"], join.outputs[0])
        bend.inputs["Scale"].default_value, bend.inputs["W"].default_value, bend.inputs["Detail"].default_value = .9, k * 1.7, 3
        moved = n.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
        n.put(moved.inputs[0], bend.outputs["Color"])
        moved.inputs[1].default_value = (.85, .85, 0)
        n.put(moved.inputs[2], join.outputs[0])
        cell = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", voronoi_dimensions="3D")
        lift = n.add("ShaderNodeVectorMath", operation="ADD")
        n.put(lift.inputs[0], moved.outputs[0])
        lift.inputs[1].default_value = (k * .21, k * .17, k * .34)
        n.put(cell.inputs["Vector"], lift.outputs[0])
        cell.inputs["Scale"].default_value = 1.55
        line = n.math("EXPONENT", n.math("MULTIPLY", cell.outputs["Distance"], -17.))
        n.put(colour.inputs[k], n.math("ADD", line, n.math("MULTIPLY", n.math("EXPONENT", n.math("MULTIPLY", cell.outputs["Distance"], -5.)), .16)))
    facing = n.add("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    n.put(facing.inputs[0], n.add("ShaderNodeNewGeometry").outputs["Normal"])
    facing.inputs[1].default_value = sun
    ray = n.add("ShaderNodeLightPath")
    shown = n.math("MULTIPLY", n.math("MAXIMUM", facing.outputs["Value"], 0.), n.math("EXPONENT", n.math("DIVIDE", ray.outputs["Ray Length"], -11.)))
    shine = n.add("ShaderNodeEmission")
    n.put(shine.inputs[0], colour.outputs[0])
    n.put(shine.inputs[1], n.math("MULTIPLY", shown, ray.outputs["Is Camera Ray"]))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shine.outputs[0])
    scene = bpy.context.scene
    for thing in scene.objects:
        if thing.type == "LIGHT":
            thing.hide_render = True
        elif thing.type == "MESH":
            for k in range(len(thing.data.materials)):
                thing.data.materials[k] = net
    back = b.Nodes(scene.world.node_tree)
    dark = back.add("ShaderNodeBackground")
    dark.inputs[0].default_value = (0, 0, 0, 1)
    back.put(back.add("ShaderNodeOutputWorld").inputs[0], dark.outputs[0])

    def shoot():
        data = b.read_back(3)
        return [data[..., k] for k in range(3)]
    return far.both_lights(shoot)


def lamp():
    """Everything in the light of the diving lamp, without the Sun and without water: the real colours. The lamp is just as bright everywhere, because
    the game knows how far away something is."""
    scene = bpy.context.scene
    for thing in scene.objects:
        if thing.type == "LIGHT" or thing.name.startswith("Deck"):
            thing.hide_render = True
    b.lamp("DivingLamp", (.24, .30, 1.22), 1., (1, .97, .92), .06)
    light = bpy.data.objects["DivingLamp"].data
    light.use_nodes = True
    n = b.Nodes(light.node_tree)
    fall, shine = n.add("ShaderNodeLightFalloff"), n.add("ShaderNodeEmission")
    fall.inputs["Strength"].default_value = 44.
    n.put(shine.inputs[1], fall.outputs["Constant"])
    n.put(n.add("ShaderNodeOutputLight").inputs[0], shine.outputs[0])
    back = b.Nodes(scene.world.node_tree)
    dim = back.add("ShaderNodeBackground")
    dim.inputs[0].default_value = (.10, .10, .10, 1)  # What the light finds back between the rocks and the leaves
    back.put(back.add("ShaderNodeOutputWorld").inputs[0], dim.outputs[0])
