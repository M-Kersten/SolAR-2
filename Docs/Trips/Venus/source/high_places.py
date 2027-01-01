"""The things close by at the high places of Venus: the broken edge of the crater, and the rocks under the metal frost.
build_places.py calls dress() when the land is there. Everything here gets a shape of its own in the headset, so it slides in
front of what is behind it when the player moves. Metres. x = right, y = ahead, z = up, and the player stands on (0, 0, 0)."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

MOUTH = (0, 0, 0)  # Of the chimney of lava. Known after dress()
land = ground = None  # Set by dress(): the tools of the painter, and the height of the land
FACES = {"Volcano": ((3, 520), (6, 260), (1000, 90)), "Summit": ((3, 520), (6, 260), (1000, 110))}  # Loose stones need less than the large rocks


def at(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def height(x, y):
    return float(ground(np.array([[float(x)]]), np.array([[float(y)]]))[0][0, 0])


# --- Shapes ------------------------------------------------------------------------------------------------------------
def block(seed, wide, deep, high, square=6., cuts=17, rough=1., layers=0., folds=0., detail=None, taper=0., snow=0.):
    """A piece of broken rock, in metres around its middle. square = how much it is like a box, and not like a ball. layers = thin layers
    that stick out on its sides, in metres. folds = the ropes of lava that was still soft, on its top. taper = how much thinner it is at its
    top. snow = how thick the frost lies on every side that looks up, in metres: it hangs over the edges a little."""
    r = np.random.default_rng(seed * 131 + 7)
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=detail or (7 if land.FINE else 6), radius=1)
    mesh = bpy.data.meshes.new(f"Block{seed}")
    shape.to_mesh(mesh)
    shape.free()
    p = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3).astype(float)
    p = p / (np.abs(p) ** square).sum(1)[:, None] ** (1 / square)
    for _ in range(cuts):
        side = r.normal(0, 1, 3) * (1, 1, .55)
        side /= np.linalg.norm(side)
        over = np.maximum(0, p @ side - r.uniform(.60, .92) * np.abs(side).sum() ** .5)
        p -= over[:, None] * side
    half = np.array((wide, deep, high)) / 2
    out = p / np.maximum(np.linalg.norm(p, axis=1), 1e-6)[:, None]
    p[:, :2] *= (1 - taper * (p[:, 2:] * .5 + .5))
    p = p * half
    small = min(half)
    shift = Vector(r.uniform(-50, 50, 3))
    lumps = np.array([(noise.fractal(v * .9 + shift, .8, 2.1, 4), noise.fractal(v * 4.2 + shift, .7, 2.1, 5)) for v in (Vector(q) for q in p)])
    push = rough * (.24 * min(small, .6) * lumps[:, 0] + .032 * lumps[:, 1])
    side = np.clip(1.25 - np.abs(out[:, 2]) * 1.5, 0, 1)
    if layers:  # Thin flows on top of each other. Where a soft one crumbled away, the hard one above it sticks out
        z = p[:, 2] + .09 * lumps[:, 0]
        steps = np.sin(z * 2 * np.pi / .21 + 3 * lumps[:, 0]) * .6 + np.sin(z * 2 * np.pi / .083 + 5 * lumps[:, 0]) * .4
        push += side * layers * np.clip(steps * 2.2, -1, 1)
    p += out * push[:, None]
    if folds:
        a = p[:, 0] * .5 + p[:, 1] * .87 + .5 * lumps[:, 0]
        p[:, 2] += np.clip(out[:, 2] * 3 - .6, 0, 1) * folds * (np.abs(np.sin(a / .19 * np.pi)) ** .6 - .5)
    mesh.vertices.foreach_set("co", p.astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.update()
    if snow:
        normal = np.empty(len(p) * 3, np.float32)
        mesh.vertices.foreach_get("normal", normal)
        normal = normal.reshape(-1, 3)
        lies = np.clip((normal[:, 2] + .30 * lumps[:, 1] - .42) / .30, 0, 1)
        for _ in range(3):  # A layer has a round edge, so every point goes along with the ones around it
            a, b = pairs_of(mesh)
            total, count = np.bincount(a, lies[b], len(p)) + np.bincount(b, lies[a], len(p)), np.bincount(a, minlength=len(p)) + np.bincount(b, minlength=len(p))
            lies = .4 * lies + .6 * total / count
        p[:, 2] += snow * lies ** .6 * (.85 + .5 * lumps[:, 0])
        p[:, :2] += normal[:, :2] * (snow * .55 * lies)[:, None]
        mesh.vertices.foreach_set("co", p.astype(np.float32).ravel())
        mesh.update()
        mesh.attributes.new("thick", "FLOAT", "POINT").data.foreach_set("value", lies.astype(np.float32))
    return mesh


def pairs_of(mesh):
    pairs = np.empty(len(mesh.edges) * 2, np.int32)
    mesh.edges.foreach_get("vertices", pairs)
    return pairs[::2], pairs[1::2]


def pile(name, parts, skin):
    """Some blocks as one thing. parts = (mesh, place, turns in degrees). It gets a shape of its own."""
    total = bmesh.new()
    for mesh, (x, y, z), (a, b, c) in parts:
        mesh.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(c), 4, "Z") @ Matrix.Rotation(math.radians(b), 4, "Y") @ Matrix.Rotation(math.radians(a), 4, "X"))
        total.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    whole = bpy.data.meshes.new(name)
    total.to_mesh(whole)
    total.free()
    whole.polygons.foreach_set("use_smooth", np.ones(len(whole.polygons), bool))
    whole.materials.append(skin)
    made = bpy.data.objects.new(name, whole)
    bpy.context.scene.collection.objects.link(made)
    land.NEAR.append(made)
    land.log(f"{name}: {len(whole.polygons):,} faces")
    return made


# --- The volcano -------------------------------------------------------------------------------------------------------
def basalt():
    """Lava that is a few weeks old: nearly black, with a dull shine like coal, and rust where the hot air got at it."""
    made = bpy.data.materials.new("Basalt")
    made.use_nodes = True
    n, rgb = land.Nodes(made.node_tree), land.rgb
    p = n.local()
    grit, dirt, wide = n.noise(p, 34, 8, .7), n.noise(p, 5, 8, .62), n.noise(p, .9, 6, .6)
    c = n.mix(n.step(dirt, .3, .7), rgb("090808"), rgb("1d1a18"))
    c = n.mix(n.math("MULTIPLY", n.step(wide, .54, .70), .6), c, rgb("4a2114"))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), 1.0, 1.45), .16), c, rgb("6e5f52"))  # Dust on top
    c = n.mix(n.math("MULTIPLY", n.step(grit, .60, .74), .5), c, rgb("38312c"))
    crack = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    bend = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bend.inputs[0], p)
    n.put(bend.inputs[1], n.noise(p, 2.3, 5, .6))
    n.put(crack.inputs["Vector"], bend.outputs[0])
    crack.inputs["Scale"].default_value = 2.1
    open_ = n.step(crack.outputs["Distance"], .0, .035)
    c = n.mix(open_, rgb("060505"), c)
    up = n.bump(open_, .05, n.bump(grit, .022, n.bump(dirt, .07)))
    land.finish(n, c, n.math("ADD", .30, n.math("MULTIPLY", dirt, .4)), up)
    next(node for node in made.node_tree.nodes if node.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = .13
    return made


def spatter(x, y, high, wide, seed, skin):
    """A chimney of drops of lava that landed on top of each other. There is still something hot in it."""
    turns, rows = 220, 160
    a, t = np.meshgrid(np.arange(turns) / turns * 2 * np.pi, np.linspace(0, 1, rows))
    ca, sa = np.cos(a), np.sin(a)
    lump = land.fbm(ca * 3 + seed, sa * 3 + t * high * 1.2, .8, 4, .6, seed=seed) + .5 * land.fbm(ca * 7 + seed, sa * 7 + t * high * 3, .8, 3, seed=seed + 3)
    # Up along the outside, over the edge, and down again on the inside
    outer = t < .72
    up = np.where(outer, t / .72, 1 - (t - .72) / .28 * .45)
    global MOUTH
    MOUTH = (x + .16 * .55 * high, y - .064 * .55 * high, height(x, y) - .35 + .72 * high)
    r = np.where(outer, wide * (.20 + .80 * (1 - up) ** 1.5), wide * (.20 - .10 * (t - .72) / .28)) * (1 + .42 * lump)
    lean = .16 * up ** 1.6 * high
    px, py = x + ca * r + lean, y + sa * r - lean * .4
    pz = height(x, y) - .35 + up * high * (1 + .06 * np.sin(a * 2 + seed))
    points = np.stack([px, py, pz], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new("Spatter")
    mesh.from_pydata(points.tolist(), [], quads.tolist())
    return pile("Chimney", [(mesh, (0, 0, 0), (0, 0, 0))], skin)


def crater_edge():
    """You stand where the edge broke off. A ledge sticks out over the lake on the left, higher rocks hang over on the right, and in
    between pieces of the wall came down and got stuck."""
    skin = basalt()
    x, y = at(-51, 3.8)
    pile("LedgeLeft", [
        (block(1, 2.3, 4.4, .44, layers=.035, folds=.05), (x, y, -.02), (-5, 4, 38)),
        (block(2, 2.0, 3.3, .46, layers=.035), (x + .25, y - .35, -.42), (-2, -3, 30)),
        (block(3, 1.5, 1.9, .34, layers=.03, folds=.045), (x - .85, y - .75, .36), (5, -7, 62)),
        (block(4, 2.3, 2.4, 1.3), (x - .5, y - .5, -1.1), (0, 6, 20)),
        (block(5, .62, .5, .40), (x - .75, y - .55, .66), (8, 24, 10))], skin)
    # The crust broke into plates here, and something pushed them up
    x, y = at(63, 3.5)
    pile("RocksRight", [
        (block(11, 2.1, 1.9, 1.7), (x + .15, y + .05, .30), (4, -9, 20)),
        (block(12, 2.9, 1.7, .40, layers=.03, folds=.045), (x - .15, y + .55, 1.35), (8, -52, 24)),
        (block(13, 2.3, 1.5, .34, layers=.03, folds=.04), (x + .45, y - .25, 1.05), (-10, -61, 36)),
        (block(17, 1.9, 1.3, .30, layers=.03, folds=.04), (x - .70, y + 1.25, .62), (14, -40, 8)),
        (block(14, 1.2, 1.0, .7), (x + .70, y - .95, .22), (10, 5, 65)),
        (block(15, .9, .7, .5), (x - .95, y - .35, .14), (4, -10, 15)),
        (block(16, 1.7, 1.9, 1.6), (x - .9, y + 1.6, -1.1), (0, 8, 10))], skin)
    parts = []
    for seed, yaw, away, top, wide, lean in ((21, 27, 8.6, -.75, 2.3, 9), (22, 36, 10.5, -.35, 2.8, -7), (23, -31, 11.5, -2.4, 2.6, 8), (24, 17, 10.2, -3.3, 1.9, -11)):
        x, y = at(yaw, away)
        low = height(x, y) - 1
        parts += [(block(seed, wide, wide * .85, top - low, layers=.06, rough=1.6), (x, y, (top + low) / 2), (lean * .6, lean, seed * 37)),
                  (block(seed + 20, wide * 1.2, wide, .8, layers=.05), (x, y, top - .15), (lean, lean, seed * 53))]
    pile("Towers", parts, skin)
    x, y = at(-81, 9.5)
    spatter(x, y, 3.1, 2.1, 3, skin)
    parts = []
    for seed, yaw, away, wide, high in ((31, -128, 2.9, 1.5, 1.3), (32, -141, 3.6, 1.1, .8), (33, 152, 2.7, 1.7, .75), (34, 74, 11, 2.6, 2.4), (35, 68, 13.5, 2.2, 3.3), (36, -92, 13.5, 2.4, 1.5)):
        x, y = at(yaw, away)
        parts.append((block(seed, wide, wide * .8, high, layers=.03), (x, y, height(x, y) + high * .30), (6, -8, seed * 41)))
    pile("RocksAround", parts, skin)


# --- The mountain with metal frost -------------------------------------------------------------------------------------
def frosty():
    """Dark rock, with a crust of metal on every side that looks up. That layer is really there: see block()."""
    made = bpy.data.materials.new("Frosty")
    made.use_nodes = True
    n, rgb = land.Nodes(made.node_tree), land.rgb
    p = n.local()
    grit, dirt, wide = n.noise(p, 30, 8, .7), n.noise(p, 4.5, 8, .62), n.noise(p, .7, 7, .62)
    lines = n.noise(p, 1.0, 7, .66, (.6, .6, 3.))
    c = n.mix(n.step(lines, .34, .66), rgb("211c19"), rgb("4a4038"))
    c = n.mix(n.math("MULTIPLY", n.step(wide, .52, .68), .5), c, rgb("5f4531"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .45), c, rgb("14110f"))
    crack = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    bend = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bend.inputs[0], p)
    n.put(bend.inputs[1], n.noise(p, 1.9, 5, .6))
    n.put(crack.inputs["Vector"], bend.outputs[0])
    crack.inputs["Scale"].default_value = 1.4
    open_ = n.step(crack.outputs["Distance"], .0, .035)
    c = n.mix(open_, rgb("0a0908"), c)
    silver = n.mix(n.step(n.noise(p, 1.6, 7, .6), .3, .7), rgb("b3aca4"), rgb("f3eee6"))
    thick = n.math("ADD", n.number("thick"), n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .7))
    # On the steep sides there is only a thin powder, in the lee of every bump
    lies = n.math("MAXIMUM", n.step(thick, .22, .34), n.math("MULTIPLY", n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", grit, .8)), .72, 1.0), .7))
    c = n.mix(lies, c, silver)
    up = n.bump(open_, .05, n.bump(grit, .025, n.bump(dirt, .06)))
    land.finish(n, c, n.math("ADD", n.math("MULTIPLY", lies, .30), n.math("ADD", .32, n.math("MULTIPLY", grit, .3))), up)
    skin = next(node for node in made.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    n.put(skin.inputs["Metallic"], n.math("MULTIPLY", lies, .45))
    skin.inputs["Specular IOR Level"].default_value = .15
    return made


def snowy_rocks():
    """Rocks as high as the player with a thick white layer on top. They stand like a gate: between the ones on the left you look
    down to the plains. The snowman keeps its room."""
    skin = frosty()

    def stand(name, parts):
        """parts = seed, yaw, distance, width, depth, height, turn, lean, taper, how thick the frost is on top"""
        stones = []
        for seed, yaw, away, wide, deep, high, turn, lean, taper, thick in parts:
            x, y = at(yaw, away)
            stones.append((block(seed, wide, deep, high, layers=.012, rough=1.5, taper=taper, snow=thick), (x, y, height(x, y) + high * .34), (lean * .5, lean, turn)))
        pile(name, stones, skin)
    stand("GateLeft", ((201, -48, 3.9, 1.9, 1.3, 3.3, 20, 17, .45, .20), (202, -60, 3.2, 1.3, 1.0, .9, 50, -8, .2, .18), (203, -38, 5.8, 2.1, 1.4, 1.5, 75, 9, .3, .22), (204, -53, 5.2, 1.5, 1.2, 1.6, 120, -14, .4, .2)))
    stand("GateBehind", ((211, -133, 3.1, 2.0, 1.4, 1.9, 15, -16, .4, .22), (212, -147, 4.2, 1.8, 1.5, 1.0, 60, 6, .2, .2), (213, 148, 3.2, 2.0, 1.5, 1.8, 30, 14, .35, .22)))
    stand("LedgeRight", ((221, 59, 3.4, 2.7, 1.7, .95, -30, 5, .15, .26), (222, 70, 4.6, 2.0, 1.6, 3.2, 10, -19, .5, .24), (223, 84, 3.5, 1.4, 1.0, .7, 45, 9, .2, .18), (224, 47, 5.7, 1.9, 1.4, 1.6, 70, -12, .35, .24)))
    stand("Spires", ((231, 24, 12, 3.6, 2.8, 7.0, 25, 13, .55, .45), (232, 31, 14, 3.2, 2.6, 4.2, 60, -17, .4, .4), (233, -23, 13, 3.4, 2.4, 4.6, 10, -14, .5, .4), (234, 96, 11, 3.4, 2.6, 4.4, 35, 16, .5, .4), (235, 7, 17, 4.2, 2.8, 3.2, 80, 9, .3, .45)))
    # The steep side of the mountain: real rock that sticks out of the frost
    group, parts = np.random.default_rng(29), []
    for i, (yaw, away, high) in enumerate(((-14, 27, 9), (-6, 36, 14), (3, 29, 8), (12, 44, 18), (20, 33, 11), (29, 48, 20), (37, 30, 11), (45, 42, 17), (53, 27, 9), (62, 38, 14), (74, 30, 8), (-20, 52, 17), (0, 62, 24), (36, 70, 27), (57, 66, 25), (105, 28, 8), (128, 24, 8), (158, 34, 10))):
        x, y = at(yaw + group.uniform(-2, 2), away)
        wide = high * group.uniform(.6, 1.0)
        parts.append((block(260 + i, wide, wide * .75, high, layers=.10, rough=5, detail=6, taper=group.uniform(.3, .7), snow=high * .05), (x, y, height(x, y) + high * .12), (group.uniform(-12, 12), group.uniform(-24, 24), group.uniform(0, 180))))
    land.NEAR.remove(pile("Crags", parts, skin))


def dress(spot, painter, heights):
    """The things that belong to this spot."""
    global land, ground
    land, ground = painter, heights
    if spot in FACES:
        land.FACES = FACES[spot]
    if spot == "Volcano":
        crater_edge()
    elif spot == "Summit":
        snowy_rocks()


def clear(spot):
    """Where no loose stones may lie, because something large stands there: x, y and radius."""
    if spot == "Volcano":
        return [(*at(-50, 3.7), 1.9), (*at(63, 3.5), 1.6), (*at(-81, 9.5), 1.8), (*at(-128, 2.9), .7), (*at(152, 2.7), .8)]
    if spot == "Summit":
        return [(*at(-49, 3.9), 1.), (*at(-133, 3), .9), (*at(148, 3.1), .9), (*at(58, 3.5), 1.2), (*at(70, 4.6), 1.)]
    return []
