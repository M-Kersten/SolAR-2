"""Lapland on a clear winter night: a frozen lake, trees full of snow, and a cabin with a light on. The northern lights themselves
move, so the game draws them. This only paints the light that they throw on the snow."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
from build_stops import land, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube

LAKE = -3.4
CABIN = (22., 39., math.radians(-16))  # x, y, turn
land.BANDS["mars"] = ((.3, 30000, 1), (1.8, 14, 1.5), (1500, 14000, 2.5))
land.HAZE["mars"] = 60000.
land.EXPOSURE = 1.


def ground(x, y, rings=None):
    away, yaw = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    stand = smooth(1.7, 5, away)
    front = y - .10 * x
    drift = .16 * fbm(x, y * 1.6, 3.4, 5, .45, seed=1) * stand + .5 * fbm(x, y, 21, 4, .5, seed=2) * smooth(4, 25, away)
    z = -b.BELOW + drift - 3.0 * smooth(6, 27, front + 4 * fbm(x, y, 26, 3, seed=4)) - 2.5 * smooth(20, 42, front)
    shore = smooth(620, 1250, front + 240 * fbm(x, y, 700, 5, .5, seed=5)) + smooth(12, 60, -front)
    side = smooth(150, 420, np.abs(x + 40) + 60 * fbm(x, y, 180, 4, seed=6) - .22 * np.maximum(front, 0))
    z = z + 9 * np.clip(shore + side, 0, 1) * (1 + .5 * fbm(x, y, 130, 5, seed=7))
    fells = smooth(1300, 6500, away)
    z = z + fells * (150 + 620 * np.clip(fbm(x, y, 5200, 6, .5, seed=8) + .32, 0, None) + 60 * fbm(x, y, 900, 6, .5, seed=9)) * (1 - .55 * np.exp(-((yaw - 6) / 26) ** 2))
    ice = smooth(.25, -.05, z - LAKE)
    z = np.maximum(z, LAKE + .05 * fbm(x, y, 9, 4, .5, seed=10))
    x0, y0, _ = CABIN
    near = smooth(11, 5.5, np.hypot(x - x0, y - y0))
    z = z * (1 - near) + (LAKE + 1.15) * near
    path = np.abs(x - (1.7 + (y - 1.5) * .50 + 2.2 * np.sin(y / 11))) * (y > 1.7) * (y < 36) + 9 * ((y <= 1.7) | (y >= 36))  # Somebody walked from the cabin to here
    z = z - .10 * smooth(.34, .16, path + .10 * fbm(x, y, .5, 3, seed=11))
    return z - away ** 2 / (2 * 6.37e6), {"ice": ice.astype(np.float32), "far": smooth(300, 1500, away).astype(np.float32)}


def sky():
    def colour(d, up, yaw):
        c = b.blend(rgb("172a44"), rgb("0c1730"), smooth(-1, 16, up))
        c = b.blend(c, rgb("070d20"), smooth(12, 70, up))
        return c + np.array(rgb("2f5566")) * (.42 * np.exp(-((yaw - 6) / 60) ** 2) * np.exp(-np.clip(up + 1, 0, None) / 5))[..., None]
    b.sky_picture(colour, 9., (118, 27, 1.2, .16, (.64, .77, 1.)), .3)  # A half moon behind you


def soil(n):
    p, ice, far = n.place(), n.number("ice"), n.number("far")
    grit, dirt, wide = n.noise(p, 60, 8, .70), n.noise(p, 3.1, 7, .55), n.noise(p, .11, 7, .6)
    c = n.mix(n.step(wide, .3, .7), rgb("c9d5e4"), rgb("eef3fa"))
    blown = n.step(n.noise(p, .085, 8, .62, (1, .5, 1)), .54, .68)  # Bare ice where the wind took the snow
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", ice, blown), .75), c, rgb("6f8ea6"))
    woods = n.math("MULTIPLY", far, n.step(n.noise(p, .006, 9, .68), .40, .56))
    c = n.mix(n.math("MULTIPLY", woods, .82), c, rgb("2a333c"))
    shine = n.add("ShaderNodeBsdfPrincipled")
    n.put(shine.inputs["Base Color"], c)
    n.put(shine.inputs["Roughness"], n.math("SUBTRACT", .72, n.math("MULTIPLY", n.math("MULTIPLY", ice, blown), .42)))
    shine.inputs["Specular IOR Level"].default_value = .35
    n.put(shine.inputs["Normal"], n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, 1.4)), .016))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, shine.outputs[0]))


def snowy(dark, light, low, high, scale):
    """Something with snow on everything that points up."""
    def make(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        snow = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", n.noise(n.local(), scale, 6, .6), .55)), low, high)
        land.finish(n, n.mix(snow, n.mix(own, rgb(dark), rgb(light)), rgb("dfe8f3")), .8)
    return make


def birch(seed):
    """A bare tree with thin branches."""
    r = b.random.Random(seed)
    parts = []

    def grow(p, along, length, wide, deep):
        points, q, way = [p], p, along
        for _ in range(4):
            way = (way + Vector((r.gauss(0, .13), r.gauss(0, .13), .10))).normalized()
            q = q + way * (length / 4)
            points.append(q)
        parts.append(tube(points, [wide * (1 - .16 * k) for k in range(5)], 5 if deep < 2 else 3))
        if deep < 3:
            for k in range((7, 5, 4)[deep]):
                t = r.uniform(.3, 1)
                i = min(3, int(t * 4))
                side = Vector((r.gauss(0, 1), r.gauss(0, 1), 0)).normalized()
                grow(points[i].lerp(points[i + 1], t * 4 - i), (way * .8 + side * .85 + Vector((0, 0, .25))).normalized(), length * r.uniform(.38, .55), wide * .42, deep + 1)
    grow(Vector((0, 0, -.03)), Vector((0, 0, 1)), .82, .012, 0)
    return parts


def cabin():
    x, y, turn = CABIN
    base = LAKE + 1.15
    frame = Matrix.Translation((x, y, base)) @ Matrix.Rotation(turn, 4, "Z")
    log = paint("Log", skin("4a2f22", "6b4630", .85, 5.))
    white, trim = paint("RoofSnow", skin("d5e0ee", "eef3fa", .8, 2.)), paint("Trim", skin("cfc7b8", "e3dccd"))
    lit = paint("CabinWindow", b.glowing("ffb056", 3.4))
    logs = [tube([(-3.1, yy, .12 + k * .24), (3.1, yy, .12 + k * .24)], .125, 8, True) for k in range(10) for yy in (-2.2, 2.2)] + [tube([(xx, -2.5, .24 + k * .24), (xx, 2.5, .24 + k * .24)], .125, 8, True) for k in range(9) for xx in (-2.8, 2.8)]
    gable = [([(xx, -2.3, 2.4), (xx, 2.3, 2.4), (xx, 0, 3.95)], [(0, 1, 2)]) for xx in (-2.8, 2.8)]
    over = [(1.0, 0), (.0, 1.0)]
    slabs = []
    for s in (-1, 1):
        a = [Vector((-3.6, s * 3.05, 1.88)), Vector((3.6, s * 3.05, 1.88)), Vector((3.6, 0, 3.98)), Vector((-3.6, 0, 3.98))]
        slabs.append((a + [v + Vector((0, 0, .42)) for v in a], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))
    pane = lambda cx, cz, w, h: ([(cx - w, -2.36, cz - h), (cx + w, -2.36, cz - h), (cx + w, -2.36, cz + h), (cx - w, -2.36, cz + h)], [(0, 1, 2, 3)])
    bars = [meadow.block(cx - .035, cx + .035, -2.41, -2.36, 1.35 - .5, 1.35 + .5) for cx in (-1.55, 1.75)] + [meadow.block(cx - .55, cx + .55, -2.41, -2.36, 1.32, 1.38) for cx in (-1.55, 1.75)]
    for name, parts, material in (("Cabin", logs + gable, log), ("CabinRoof", slabs + [meadow.block(1.0, 1.7, .3, 1.0, 3.2, 4.9)], white), ("CabinPanes", [pane(-1.55, 1.35, .5, .45), pane(1.75, 1.35, .5, .45)], lit), ("CabinBars", bars + [meadow.block(-.45, .55, -2.42, -2.32, 0, 2.05)], trim)):
        put(name, meadow.shapes(name, parts, material)).matrix_world = frame
    b.lamp("Window", frame @ Vector((-1.4, -3.3, 1.3)), 240, (1, .60, .24), .5)
    b.lamp("Window2", frame @ Vector((1.8, -3.3, 1.3)), 240, (1, .60, .24), .5)


def build():
    needles = paint("Needles", snowy("16241d", "22332a", .95, 1.25, 30.))
    bark = paint("Birch", snowy("5d5a5c", "8b888a", 1.05, 1.30, 40.))
    trees, wood = b.group("Trees"), [meadow.shapes(f"Spruce{i}", meadow.spruce(i + 20), needles) for i in range(6)]
    bare = [meadow.shapes(f"Birch{i}", birch(i), bark) for i in range(5)]
    r = b.random.Random(9)
    for x, y, h, kind in ((13.5, 45, 11, 0), (10.5, 51, 14, 0), (31, 46, 12, 0), (35, 40, 9.5, 0), (27, 52, 15, 0), (17, 55, 13, 0), (40, 49, 14, 0), (-21, 20, 9, 0), (-25, 25, 12, 0), (-28, 18, 11, 0), (-19, 15, 5.5, 1), (-33, 29, 13, 0), (14, 9, 5.8, 1), (17.5, 13, 8.5, 0), (21, 9, 11, 0), (10.6, 13.0, 3.0, 0), (-13.0, 13.8, 2.6, 0), (24, 16, 9.5, 0), (47, 33, 6, 1), (14.8, 36.0, 5, 1)):
        away = math.hypot(x, y)
        put("Tree", (bare if kind else wood)[r.randrange(5)], (x, y, float(level(x, y)[0]) - .15), r.uniform(0, 6.283), (h * 1.05,) * 2 + (h,), trees)
    count = 8000 if b.FINE else 4500
    x, y, away, angle = b.spots(count, 13, 2600)
    z, clump = level(x, y), fbm(x, y, 190., 4, seed=51)
    good = (z > LAKE + 1.2) & (clump > -.10) & ((np.abs(angle) > 58) | (away > 130)) & (np.hypot(x - CABIN[0], y - CABIN[1]) > 13)
    for i in np.nonzero(good)[0]:
        h, few = rng.uniform(6, 15), rng.random() < .22 and away[i] < 120
        put("Tree", (bare if few else wood)[int(rng.integers(5))], (x[i], y[i], z[i] - .2), rng.uniform(0, 6.283), ((h * .6,) * 3 if few else (h * 1.05, h * 1.05, h)), trees)
    # Small spruces close to the deck, bent under the snow, and dry stalks that stick out of it
    small = [meadow.shapes(f"Little{i}", meadow.spruce(i + 40, 26), needles) for i in range(3)]
    for x, y, h in ((-3.3, 4.6, 1.25), (-4.4, 6.3, 1.8), (4.4, 3.4, .95), (5.2, 5.3, 1.5), (-5.0, -2.2, 1.7), (3.4, -4.1, 1.4), (-2.6, 7.9, .9)):
        put("Little", small[r.randrange(3)], (x, y, float(level(x, y)[0]) - .08), r.uniform(0, 6.283), (h * 1.5, h * 1.5, h), trees, True)
    stalk = [meadow.shapes(f"Stalk{i}", meadow.tuft(i + 60, 9, .06, .42, .006, 4), paint("Stalk", skin("6d5c44", "8f7c5c"))) for i in range(3)]
    for _ in range(46):
        d, a = math.exp(r.uniform(math.log(1.95), math.log(8))), r.uniform(-math.pi, math.pi)
        x, y = d * math.sin(a), d * math.cos(a)
        if abs(x - 1.7 - (y - 1.5) * .42) > .7:
            put("Stalk", stalk[r.randrange(3)], (x, y, float(level(x, y)[0])), r.uniform(0, 6.283), r.uniform(.6, 1.1), trees)
    cabin()
    b.deck(150.)


def glow():
    """Only the light of the northern lights: first the ones ahead, then a flare that fills the sky."""
    scene = bpy.context.scene
    for thing in scene.objects:
        if thing.type == "LIGHT":
            thing.hide_render = True
        if thing.name.startswith("CabinPanes"):
            thing.hide_render = True
    n = b.Nodes(scene.world.node_tree)
    back, seen = n.add("ShaderNodeBackground"), n.add("ShaderNodeLightPath").outputs["Is Camera Ray"]
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.add("ShaderNodeTexCoord").outputs["Generated"])
    n.put(n.add("ShaderNodeOutputWorld").inputs[0], back.outputs[0])
    for material in bpy.data.materials:  # The air has no light of its own now
        if material.use_nodes:
            for node in material.node_tree.nodes:
                if node.type == "MIX_SHADER" and node.inputs[0].is_linked:
                    material.node_tree.links.remove(node.inputs[0].links[0])
                    node.inputs[0].default_value = 0
    layers = []
    for ahead in (True, False):
        way = n.math("ADD", n.math("MULTIPLY", split.outputs[1], .95), n.math("MULTIPLY", split.outputs[2], .30)) if ahead else n.math("ADD", n.math("MULTIPLY", split.outputs[2], 1.), n.math("MULTIPLY", split.outputs[1], .25))
        power = n.math("MULTIPLY", n.step(way, .55 if ahead else .35, .95), n.step(split.outputs[2], .06, .20))
        n.put(back.inputs[1], n.math("MULTIPLY", power, n.math("SUBTRACT", 1., seen)))
        layers.append(b.read_back(3).mean(-1))
    return layers
