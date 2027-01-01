"""Lapland on a clear winter night: a frozen lake, trees full of snow, and a cabin with a light on. The northern lights themselves
move, so the game draws them. This only paints the light that they throw on the snow."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import far_tools as far
from build_stops import land, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube

PLANTS = 15  # How wide the needles and twigs are in the measured distances, in pixels: they get one shape together
LAKE = -3.4
CABIN = (22., 39., math.radians(-16))  # x, y, turn
# Spruces close by, whose branches hang over the rail: x, y, height, seed
SPRUCES = ((-3.15, .35, 5.2, 3), (3.25, 1.75, 4.7, 8), (-3.0, 3.75, 1.9, 5), (2.3, -3.7, 3.0, 6), (-2.7, -2.7, 1.5, 7), (4.7, 5.6, 1.6, 9), (-5.6, 5.2, 2.7, 12))
SKIS = (-2.75, 1.85)
land.BANDS["mars"] = ((.3, 30000, 1), (1.8, 14, 1.5), (1500, 14000, 2.5))
land.HAZE["mars"] = 60000.
land.EXPOSURE = 1.


def path_at(y):
    """Somebody walked from the cabin to here."""
    return 1.7 + (y - 1.5) * .50 + 2.2 * np.sin(y / 11)


def tracks():
    """The steps of that somebody, and of a mountain hare: its small front feet land first, and the large back feet in front of them."""
    marks, r = far.Marks(), b.random.Random(5)
    foot = lambda u, v: smooth(1.18, .72, np.sqrt((u / (.070 + .012 * (v > 0))) ** 2 + (np.abs(v) / .17) ** 4))
    for k in range(20):
        y = 1.95 + k * .56
        turn = math.atan(.5 + .2 * math.cos(y / 11))
        x = float(path_at(y)) + (.11 if k % 2 else -.11) + r.gauss(0, .015)
        marks.stamp(x, y, turn + r.gauss(0, .06), .3, foot)
    paw = lambda wide, long: lambda u, v: smooth(1.25, .65, np.sqrt((u / wide) ** 2 + (v / long) ** 2))
    for path in (((-7.5, 9.5), (-4.2, 6.2), (-1.2, 3.1), (1.1, 2.45), (3.6, 4.0), (6.5, 6.6), (8, 10)), ((-6.5, -6), (-4.2, -3.6), (-1.0, -2.6), (1.2, -2.35), (4.5, -4.4), (9, -5))):
        for spot, turn in far.along(path, .86):
            c, s = math.cos(turn), math.sin(turn)
            for side, ahead, wide, long in ((-.02, -.17, .024, .034), (.025, -.05, .024, .034), (-.062, .13, .032, .068), (.062, .155, .032, .068)):
                u, v = side + r.gauss(0, .006), ahead + r.gauss(0, .012)
                marks.stamp(spot.x + u * c + v * s, spot.y - u * s + v * c, turn + r.gauss(0, .08), .11, paw(wide, long))
    return marks


MARKS = tracks()


def blown(x, y):
    """The wind blows snow into waves with a steep side. They are as high as a hand, and that is what makes a field of snow a landscape."""
    way = x * .80 + y * .60 + .75 * fbm(x, y, 3.0, 4, .5, seed=31) + .12 * fbm(x, y, .7, 3, .5, seed=32)
    part = (way / 1.45) % 1
    wave = np.where(part < .74, part / .74, 1 - (part - .74) / .26)
    wave = wave * wave * (3 - 2 * wave)
    return (.085 * wave + .035 * fbm(x * 1.7, y * .8, .9, 4, .5, seed=33)) * (.45 + 1.1 * np.clip(fbm(x, y, 5.5, 3, seed=34) + .35, 0, 1))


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
    path = np.abs(x - path_at(y)) * (y > 1.7) * (y < 36) + 9 * ((y <= 1.7) | (y >= 36))
    on = smooth(.42, .18, path + .10 * fbm(x, y, .5, 3, seed=11))
    z = z + blown(x, y) * smooth(1.6, 2.6, away) * smooth(60, 25, away) * (1 - ice) * (1 - on)
    for cx, cy, high, _ in SPRUCES:  # Snow slides off the branches and piles up under the tree
        z = z + .05 * high * np.exp(-np.hypot(x - cx, y - cy) ** 2 / (.10 * high) ** 1.2) * smooth(1.6, 2.2, away)
    z = z - .10 * on - .085 * MARKS.at(x, y)
    return z - away ** 2 / (2 * 6.37e6), {"ice": ice.astype(np.float32), "far": smooth(300, 1500, away).astype(np.float32)}


def sky():
    def colour(d, up, yaw):
        c = b.blend(rgb("172a44"), rgb("0c1730"), smooth(-1, 16, up))
        c = b.blend(c, rgb("070d20"), smooth(12, 70, up))
        return c + np.array(rgb("2f5566")) * (.42 * np.exp(-((yaw - 6) / 60) ** 2) * np.exp(-np.clip(up + 1, 0, None) / 5))[..., None]
    b.sky_picture(colour, 9., (118, 27, 1.2, .16, (.64, .77, 1.)), .3)  # A half moon behind you


def soil(n):
    p, ice, far = n.place(), n.number("ice"), n.number("far")
    grit, wide = n.noise(p, 45, 4, .55), n.noise(p, .11, 7, .6)
    c = n.mix(n.step(wide, .3, .7), rgb("c9d5e4"), rgb("eef3fa"))
    blown = n.step(n.noise(p, .085, 8, .62, (1, .5, 1)), .54, .68)  # Bare ice where the wind took the snow
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", ice, blown), .75), c, rgb("6f8ea6"))
    woods = n.math("MULTIPLY", far, n.step(n.noise(p, .006, 9, .68), .40, .56))
    c = n.mix(n.math("MULTIPLY", woods, .82), c, rgb("2a333c"))
    shine = n.add("ShaderNodeBsdfPrincipled")
    n.put(shine.inputs["Base Color"], c)
    n.put(shine.inputs["Roughness"], n.math("SUBTRACT", .85, n.math("MULTIPLY", n.math("MULTIPLY", ice, blown), .55)))
    shine.inputs["Specular IOR Level"].default_value = .12
    # Low and soft bumps: the lanterns shine so low over the snow that sharp ones turn their light into streaks
    n.put(shine.inputs["Normal"], n.bump(grit, .0016, n.bump(n.noise(p, 5.5, 2, .4), .035)))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, shine.outputs[0]))


def snowy(dark, light, low, high, scale):
    """Something with snow on everything that points up."""
    def make(n):
        own = n.add("ShaderNodeObjectInfo").outputs["Random"]
        snow = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", n.noise(n.local(), scale, 6, .6), .55)), low, high)
        land.finish(n, n.mix(snow, n.mix(own, rgb(dark), rgb(light)), rgb("dfe8f3")), .8)
    return make


def soft_snow(bump):
    """Fresh snow, white on all sides, with small soft bumps."""
    def make(n):
        small = n.noise(n.local(), 11, 3, .5)
        land.finish(n, n.mix(n.step(small, .3, .7), rgb("d6e0ec"), rgb("e9eff7")), .9, n.bump(n.noise(n.local(), 130, 3, .5), .0015, n.bump(small, bump)))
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
    b.lamp("Window", frame @ Vector((-1.4, -3.3, 1.3)), 460, (1, .60, .24), .5)
    b.lamp("Window2", frame @ Vector((1.8, -3.3, 1.3)), 460, (1, .60, .24), .5)


def skis():
    """Whoever walked to the lookout left his wooden skis and poles standing in the snow."""
    wood, iron = paint("SkiWood", skin("7a4a22", "a56c36", .5, 9., 0, .01, .5)), paint("SkiIron", skin("2a2320", "4b4038", .6, 9., .4))
    x, y = SKIS
    z = float(level(x, y)[0])
    parts, dark = [], []
    for s, lean, high in ((-.075, -.04, 1.86), (.075, .05, 1.90)):
        row = []
        for t in np.linspace(-.35, high, 26):
            tip = max(0, (t - high + .34) / .34)
            wide, thick = .040 * (1 - .15 * math.sin(math.pi * max(0, t) / high)) * math.sqrt(max(.02, 1 - tip ** 3)), .009 - .004 * tip
            row += [(s + lean * t - wide, .16 * tip ** 2 - thick, t), (s + lean * t + wide, .16 * tip ** 2 - thick, t), (s + lean * t + wide, .16 * tip ** 2 + thick, t), (s + lean * t - wide, .16 * tip ** 2 + thick, t)]
        parts.append((row, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(25) for k in range(4)] + [(100, 101, 102, 103)]))
        dark.append(meadow.block(s + lean * .86 - .045, s + lean * .86 + .045, -.03, .0, .80, .90))
    for s, lean in ((-.32, -.10), (.36, .13)):
        foot, top = Vector((s, .05, -.25)), Vector((s + lean, .02, 1.28))
        parts.append(tube([foot, top], .0085, 8))
        dark.append(tube([foot.lerp(top, .86), top + Vector((0, 0, .01))], .014, 8, True))
        middle = foot.lerp(top, .27)
        dark += [tube([middle + Vector((.062 * math.cos(a), .062 * math.sin(a), 0)) for a in np.linspace(0, 6.283, 17)], .005, 5), tube([middle - Vector((.06, 0, 0)), middle + Vector((.06, 0, 0))], .003, 4), tube([middle - Vector((0, .06, 0)), middle + Vector((0, .06, 0))], .003, 4)]
    for name, made, material in (("SkisWood", parts, wood), ("SkisIron", dark, iron)):
        put(name, meadow.shapes(name, made, material), (x, y, z), math.radians(20), 1., None, True)


def build():
    needles = paint("Needles", snowy("16241d", "22332a", .95, 1.25, 30.))
    bark = paint("Birch", snowy("5d5a5c", "8b888a", 1.05, 1.30, 40.))
    trees, wood = b.group("Trees"), [meadow.shapes(f"Spruce{i}", meadow.spruce(i + 20), needles) for i in range(6)]
    edge = [far.forest_spruce(f"Edge{i}", i + 3, paint(f"EdgeNeedles{i}", snowy("15261d", "22382b", 1.0, 1.7, 60.)), paint(f"EdgeSnow{i}", soft_snow(.03))) for i in range(3)]
    bare = [meadow.shapes(f"Birch{i}", birch(i), bark) for i in range(5)]
    r = b.random.Random(9)
    for x, y, h, kind in ((13.5, 45, 11, 0), (10.5, 51, 14, 0), (31, 46, 12, 0), (35, 40, 9.5, 0), (27, 52, 15, 0), (17, 55, 13, 0), (40, 49, 14, 0), (-21, 20, 9, 0), (-25, 25, 12, 0), (-28, 18, 11, 0), (-19, 15, 5.5, 1), (-33, 29, 13, 0), (14, 9, 5.8, 1), (17.5, 13, 8.5, 0), (21, 9, 11, 0), (10.6, 13.0, 3.0, 0), (-13.0, 13.8, 2.6, 0), (24, 16, 9.5, 0), (47, 33, 6, 1), (14.8, 36.0, 5, 1)):
        away = math.hypot(x, y)
        some = r.randrange(5)
        put("Tree", bare[some] if kind else edge[some % 3], (x, y, float(level(x, y)[0]) - .15), r.uniform(0, 6.283), (h * 1.05,) * 2 + (h,), trees)
    count = 8000 if b.FINE else 4500
    x, y, away, angle = b.spots(count, 13, 2600)
    z, clump = level(x, y), fbm(x, y, 190., 4, seed=51)
    good = (z > LAKE + 1.2) & (clump > -.10) & ((np.abs(angle) > 58) | (away > 130)) & (np.hypot(x - CABIN[0], y - CABIN[1]) > 13)
    for i in np.nonzero(good)[0]:
        h, few = rng.uniform(6, 15), rng.random() < .22 and away[i] < 120
        some = int(rng.integers(5))
        put("Tree", bare[some] if few else edge[some % 3] if away[i] < 90 else wood[some], (x[i], y[i], z[i] - .2), rng.uniform(0, 6.283), ((h * .6,) * 3 if few else (h * 1.05, h * 1.05, h)), trees)
    # Spruces close to the deck, bent under thick cushions of snow, and dry stalks that stick out of it
    white, green = paint("Cushion", snowy("a9b7ca", "bccada", 2., 3., 20.)), paint("NeedlesNear", snowy("223c28", "456239", 1.2, 1.5, 40.))
    trunk = paint("Trunk", skin("3a2c24", "5d4838", .9, 14., 0, .02))
    deep = paint("Pillow", soft_snow(.012))
    count = sum(far.spruce(*spec[:3], green, white, trunk, spec[3], heavy=deep if spec[2] > 4 else None) for spec in SPRUCES)
    land.log(f"{count} branches close by")
    skis()
    stalk = [meadow.shapes(f"Stalk{i}", meadow.tuft(i + 60, 9, .06, .42, .006, 4), paint("Stalk", skin("6d5c44", "8f7c5c"))) for i in range(3)]
    for _ in range(46):
        d, a = math.exp(r.uniform(math.log(2.1), math.log(9))), r.uniform(-math.pi, math.pi)
        x, y = d * math.sin(a), d * math.cos(a)
        if abs(x - 1.7 - (y - 1.5) * .42) > .7:
            put("Stalk", stalk[r.randrange(3)], (x, y, float(level(x, y)[0])), r.uniform(0, 6.283), r.uniform(.6, 1.1), trees)
    cabin()
    b.deck(48.)
    for lamp in bpy.context.scene.objects:  # The flame burns this high above the rail. The glass around it makes the light soft
        if lamp.name.startswith("Lantern"):
            lamp.location.z, lamp.data.shadow_soft_size = 1.10, .13
    for material in bpy.data.materials:  # The air on every material glows for the camera only. As lamps all those triangles would cost 1 GB
        if material.name != "CabinWindow":
            material.cycles.emission_sampling = "NONE"


def glow():
    """Only the light of the northern lights: the ones ahead on the left and on the right, so their light can wander over the snow, and then
    a flare that fills the sky."""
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

    def shoot():
        layers = []
        for x, y, z, low in ((-.62, .72, .30, .50), (.62, .72, .30, .50), (0., .25, 1., .35)):  # Ahead on the left, on the right, and overhead
            way = n.math("ADD", n.math("ADD", n.math("MULTIPLY", split.outputs[0], x), n.math("MULTIPLY", split.outputs[1], y)), n.math("MULTIPLY", split.outputs[2], z))
            power = n.math("MULTIPLY", n.step(way, low, .95), n.step(split.outputs[2], .06, .20))
            n.put(back.inputs[1], n.math("MULTIPLY", power, n.math("SUBTRACT", 1., seen)))
            layers.append(b.read_back(3).mean(-1))
        return layers
    return far.both_lights(shoot)


far.install()
