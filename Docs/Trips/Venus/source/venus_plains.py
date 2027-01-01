"""The four places on the plains of Venus: the landing, Venera 13, the twin and the pancakes. Puts the rocks of venus_rocks.py in Blender, with what
they look like, loose slabs and blocks, and the low haze of the plains. build_places.py calls it, only for these four places.

The rocks close to the player are "things of their own": they get their own shape in the headset, and are only in the near picture."""
import math

import bpy
import numpy as np
from mathutils import Matrix

import venus_land as world
import venus_rocks as rocks

PLACES = rocks.PLACES
# Between these distances the rings of the ground lie closer to each other: first the soil at the feet, and far away the folds in the plain
RINGS = ((1.2, 17, 2.2), (17, 75, 2.0), (250, 2600, 2.0), (2600, 9500, 2.0))
LOW_HAZE = ((.46, 12., 110., 14.), (.50, 60., 800., 70.))  # How much at most, from where, how far, and how high it hangs. All in metres
EYES_REACH = .55     # The head of the player stays within this many metres of the painter. What nobody can see from there gets no shape
NEAR_FACES = 60000   # Triangles for all rocks close by together
BLOCK_FACES = 900    # And for one block that fell off the lava
STONE_FACES = ((3, 420), (6, 240), (1000, 120))  # And for a loose stone, closer than so many metres

# Slabs that lie loose: yaw, distance, half its length and width, thick, turned, how steep it leans, and around which line
LOOSE = {
    "Landing": [(-41, 2.75, .62, .44, .11, 20, 11, 200), (-34, 3.35, .40, .30, .085, 75, 6, 40), (47, 2.45, .50, .36, .10, -35, 24, 150),
                (84, 2.7, .55, .42, .12, 40, 9, 250), (-97, 2.6, .46, .34, .09, 10, 28, 100), (150, 2.5, .60, .45, .11, 60, 12, 20)],
    "DrillSite": [(-58, 2.5, .72, .50, .12, 15, 31, 235), (-66, 2.15, .52, .40, .10, 70, 7, 60), (-88, 2.55, .66, .46, .11, 100, 38, 80),
                  (43, 2.55, .42, .32, .09, 30, 11, 230), (78, 2.3, .52, .38, .11, -20, 10, 300), (-150, 2.6, .60, .42, .12, 35, 14, 120)],
    "Twin": [(41, 2.7, .82, .56, .15, 50, 9, 200), (62, 2.35, .46, .34, .10, 10, 33, 260), (-38, 2.6, .44, .34, .09, 80, 8, 30),
             (172, 2.6, .70, .50, .13, 20, 8, 330)],
    "Pancakes": [(-39, 2.6, .46, .36, .09, 20, 13, 210), (-82, 2.5, .62, .44, .11, 65, 22, 100)],
}
# Blocks that fell off the edge of thick lava: yaw, distance, half their size, and which stone
FALLEN = [(30, 3.05, .46, 1), (39, 2.35, .30, 4), (24, 4.35, .55, 7), (51, 2.0, .21, 2), (17, 5.6, .42, 3), (34, 3.75, .22, 5), (108, 2.35, .38, 6), (124, 2.9, .52, 8), (96, 1.95, .20, 9), (137, 3.9, .44, 2),
          (20, 3.55, .16, 0), (45, 2.85, .19, 8), (27, 2.55, .15, 6), (13, 4.4, .20, 9), (116, 1.9, .14, 3)]

OUT = ["."]  # Where the worked out rocks are kept
TOP = {}  # The height of the rocks around the player, in squares of CELL metres
CELL, HALF = .03, 16.5


# --- Air ---------------------------------------------------------------------------------------------------------------
def through_air(land, far):
    """The air of the plains. It is the same everywhere, but dust hangs low, so the feet of far hills fade away and their tops don't."""
    def air(n, last):
        ray = n.add("ShaderNodeLightPath")
        long = ray.outputs["Ray Length"]
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.place())
        high = n.math("MAXIMUM", split.outputs[2], 0.)
        clear = n.math("EXPONENT", n.math("DIVIDE", long, -far))
        for most, start, reach, tall in LOW_HAZE:
            thick = n.math("SUBTRACT", 1., n.math("EXPONENT", n.math("DIVIDE", n.math("MAXIMUM", n.math("SUBTRACT", long, start), 0.), -reach)))
            thick = n.math("MULTIPLY", thick, n.math("EXPONENT", n.math("DIVIDE", high, -tall)))
            clear = n.math("MULTIPLY", clear, n.math("SUBTRACT", 1., n.math("MULTIPLY", thick, most)))
        amount = n.math("MULTIPLY", n.math("SUBTRACT", 1., clear), ray.outputs["Is Camera Ray"])
        turn, join = n.add("ShaderNodeSeparateXYZ"), n.add("ShaderNodeCombineXYZ")
        n.put(turn.inputs[0], n.add("ShaderNodeNewGeometry").outputs["Incoming"])
        for i in (0, 1):
            n.put(join.inputs[i], n.math("MULTIPLY", turn.outputs[i], -1.))
        n.put(join.inputs[2], n.math("MAXIMUM", n.math("MULTIPLY", turn.outputs[2], -1.), .03))
        sky = n.add("ShaderNodeTexEnvironment", image=land.SKY)
        n.put(sky.inputs[0], join.outputs[0])
        shine, blend = n.add("ShaderNodeEmission"), n.add("ShaderNodeMixShader")
        n.put(shine.inputs[0], sky.outputs[0])
        n.put(blend.inputs[0], amount)
        n.put(blend.inputs[1], last)
        n.put(blend.inputs[2], shine.outputs[0])
        return blend.outputs[0]
    return air


# --- What the rocks look like --------------------------------------------------------------------------------------------
def hidden(n, reach, samples=6):
    """How open a place is to the sky, from 0 to 1. Dark soil and shade gather where it is not."""
    node = n.add("ShaderNodeAmbientOcclusion", samples=samples, only_local=False)
    node.inputs["Distance"].default_value = reach
    return node.outputs["AO"]


def rock_skin(land, lava=False):
    """Layered rock: every layer has its own colour, the soft ones are dark. Dust lies on what is flat, and dark soil in what is deep."""
    rgb = land.rgb
    made = bpy.data.materials.new("Rock")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p, own, layer = n.place(), n.number("own"), n.number("layer")
    grit, dirt, wide = n.noise(p, 62, 8, .70), n.noise(p, 6.5, 8, .62), n.noise(p, .8, 6, .6)
    join = n.add("ShaderNodeCombineXYZ")  # A line of colour for every few millimetres of height, that waves a bit
    n.put(join.inputs[2], n.math("ADD", layer, n.math("MULTIPLY", dirt, .035)))
    n.put(join.inputs[0], n.math("MULTIPLY", own, 3.))
    bands = n.noise(join.outputs[0], 21., 6, .72)
    if lava:  # One mass, with holes of gas and a few rough bands
        bands = n.math("ADD", n.math("MULTIPLY", bands, .30), n.math("ADD", n.math("MULTIPLY", n.noise(p, 2.3, 8, .68), .42), n.math("MULTIPLY", n.noise(p, 11, 6, .7), .28)))
    colours = ("41362f", "7d6b5d", "b09a82") if lava else ("51453c", "7c6e61", "9c8a77")
    c = n.mix(n.step(bands, .28, .60), rgb(colours[0]), rgb(colours[1]))
    c = n.mix(n.math("MULTIPLY", n.step(n.math("ADD", n.math("MULTIPLY", bands, .5), n.math("MULTIPLY", dirt, .5)), .48, .66), .8), c, rgb(colours[2]))
    # On top: worn and dusty, and not every plate the same
    top = n.step(n.upward(), .62, .93)
    face = n.mix(n.step(n.math("ADD", n.math("MULTIPLY", wide, .6), n.math("MULTIPLY", dirt, .4)), .36, .62), rgb("5e5148" if not lava else "62524a"), rgb("a08d79" if not lava else "9a8773"))
    face = n.mix(n.math("MULTIPLY", n.step(own, .45, 1.), .35), face, rgb("574a42"))
    face = n.mix(n.math("MULTIPLY", n.step(dirt, .54, .70), .55), face, rgb("c0aa8f" if not lava else "b59f86"))
    c = n.mix(top, c, face)
    c = n.mix(n.math("MULTIPLY", n.step(grit, .57, .70), .5), c, rgb("2a2320"))
    # In the cracks and under the edges
    open_ = hidden(n, .22)
    c = n.mix(n.step(open_, .62, .22), c, rgb("1d1714"))
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    n.put(skin.inputs["Roughness"], n.math("ADD", .66, n.math("MULTIPLY", dirt, .25)))
    skin.inputs["Specular IOR Level"].default_value = .22
    n.put(skin.inputs["Normal"], n.bump(n.math("ADD", grit, dirt), .012 if not lava else .022, n.bump(n.noise(p, 17, 7, .62), .016 if not lava else .034)))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, skin.outputs[0]))
    return made


def dough(n, rgb, p, wide):
    """The skin of the pancakes, seen from the plains: grey and gold rock that crumbled along its steep edge, dark in the cracks and at its foot."""
    c = n.mix(n.step(wide, .35, .65), rgb("86705a"), rgb("b79a72"))
    c = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .16, 8, .68), .46, .66), .6), c, rgb("cfb48a"))
    c = n.mix(n.math("MULTIPLY", n.step(hidden(n, 60., 5), .80, .40), .8), c, rgb("4c382a"))
    return n.mix(n.step(hidden(n, 3., 4), .70, .30), c, rgb("33261e"))


# --- From numbers to shapes ----------------------------------------------------------------------------------------------
def join(parts, spot, seen_only=False):
    """One mesh from many nets of points. The points are in the world or in the directions of the player, see LOCAL. seen_only leaves out what looks
    away from every place where the head of the player can be."""
    points, own, layer, faces, first = [], [], [], [], 0
    for net, number, depth, local in parts:
        net = np.asarray(net, float)
        rows, around = net.shape[:2]
        flat = net.reshape(-1, 3).copy()
        if not local:
            flat[:, 0], flat[:, 1] = rocks.outwards(spot, flat[:, 0], flat[:, 1])
        i, j = np.meshgrid(np.arange(rows - 1), np.arange(around), indexing="ij")
        k = (j + 1) % around
        quads = np.stack([i * around + j, i * around + k, (i + 1) * around + k, (i + 1) * around + j], -1).reshape(-1, 4)
        if seen_only:
            a, b, c, d = (flat[quads[:, m]] for m in range(4))
            way = np.cross(c - a, d - b)
            size = np.linalg.norm(way, axis=1)
            to_eye = np.array([0, 0, world.EYE]) - (a + b + c + d) / 4
            quads = quads[((way * to_eye).sum(1) > -EYES_REACH * size) & (size > 1e-9)]
        points.append(flat)
        own.append(np.full(len(flat), number))
        layer.append(np.asarray(depth, float).ravel())
        faces.append(quads + first)
        first += len(flat)
    return np.concatenate(points), np.concatenate(own), np.concatenate(layer), np.concatenate(faces)


def thing(name, parts, spot, skin, seen_only=False):
    points, own, layer, quads = join(parts, spot, seen_only)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.astype(np.float32).ravel())
    mesh.loops.add(quads.size)
    mesh.loops.foreach_set("vertex_index", quads.astype(np.int32).ravel())
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", (np.arange(len(quads)) * 4).astype(np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), bool))
    mesh.update()
    for label, values in (("own", own), ("layer", layer)):
        mesh.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", values.astype(np.float32))
    mesh.materials.append(skin)
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


def loose(spot, fine):
    """The slabs that lean, and lie on the ground. The kind is 300 and up: each one is a thing of its own. A steep one leans on a block."""
    made = []
    for i, (yaw, far, long, wide, thick, turned, steep, side) in enumerate(LOOSE[spot]):
        step = max(.006, .004 * far)
        net = rocks.slab((long, wide), thick, 40 + i * 7 + len(spot), step * fine)
        depth = net[..., 2] + .9 + i * .23
        a, lean = math.radians(turned), math.radians(steep)
        x, y = net[..., 0] * math.cos(a) - net[..., 1] * math.sin(a), net[..., 0] * math.sin(a) + net[..., 1] * math.cos(a)
        net = rocks.tilt(np.stack([x, y, net[..., 2]], -1), np.array([0, 0, thick / 2]), math.radians(side), lean)
        net = net + np.array([far * math.sin(math.radians(yaw)), far * math.cos(math.radians(yaw)), 0.])
        up = np.array([-math.sin(math.radians(side)), math.cos(math.radians(side))])
        along = (net[..., :2] - net[..., :2].reshape(-1, 2).mean(0)) @ up
        # It lies on what is there: down until it touches the ground with its low side
        low = along < np.percentile(along, 30)
        net[..., 2] += np.max(np.maximum(height(net[..., 0], net[..., 1]), -.02)[low] - net[..., 2][low]) - .012
        made.append((net, (i * .37 + .13) % 1, depth, True, 300 + i))
        if steep > 14:
            middle, deep = net.reshape(-1, 3).mean(0), .24
            out = long * .42
            under = middle[2] - thick / 2 / math.cos(lean) + math.tan(lean) * (out - deep)
            block = rocks.slab((wide * .85, deep * 1.1), max(.1, under + .05), 90 + i * 5, step * fine)
            layer = block[..., 2] + .4 + i * .3
            b = math.radians(side)
            bx, by = block[..., 0] * math.cos(b) - block[..., 1] * math.sin(b), block[..., 0] * math.sin(b) + block[..., 1] * math.cos(b)
            made.append((np.stack([bx + middle[0] + up[0] * out, by + middle[1] + up[1] * out, block[..., 2] - .05], -1), (i * .29 + .6) % 1, layer, True, 300 + i))
    return made


def everything(spot, fine, fine_map=True):
    """All rocks around a place: (points, own, layer, in the directions of the player, kind)."""
    plates, wall = rocks.ready(spot, float(fine), OUT[0])
    parts = [(net, own, layer, False, kind) for net, own, layer, kind in plates] 
    if fine_map or "map" not in TOP:
        remember_height(parts, spot)
    parts += loose(spot, fine)
    if spot == "Pancakes":  # The edge of thick lava in three parts, or one shape gets too few triangles
        for net, own, layer, _ in wall:
            yaw = math.degrees(math.atan2(net[..., 0].mean(), net[..., 1].mean()))
            parts.append((net, own, layer, True, 200 + (0 if yaw < 38 else 1 if yaw < 66 else 2 if yaw < 100 else 3)))
    return parts


def remember_height(parts, spot):
    """The top of all rocks, to put the small stones on."""
    count = int(2 * HALF / CELL)
    top = np.full((count, count), -1., np.float32)
    for net, _, _, local, _ in parts:
        flat = net.reshape(-1, 3).astype(float)
        x, y = (flat[:, 0], flat[:, 1]) if local else rocks.outwards(spot, flat[:, 0], flat[:, 1])
        i, j = ((x + HALF) / CELL).astype(int), ((y + HALF) / CELL).astype(int)
        good = (i >= 0) & (j >= 0) & (i < count) & (j < count)
        np.maximum.at(top, (j[good], i[good]), flat[good, 2].astype(np.float32))
    for _ in range(3):  # Between the points
        top = np.max([top, np.roll(top, 1, 0), np.roll(top, -1, 0), np.roll(top, 1, 1), np.roll(top, -1, 1)], 0)
    TOP["map"] = top


def height(x, y):
    """How high the rocks are there. -1 is no rock."""
    count = TOP["map"].shape[0]
    i, j = ((np.asarray(x) + HALF) / CELL).astype(int), ((np.asarray(y) + HALF) / CELL).astype(int)
    inside = (i >= 0) & (j >= 0) & (i < count) & (j < count)
    return np.where(inside, TOP["map"][np.clip(j, 0, count - 1), np.clip(i, 0, count - 1)], -1.)


def build(land, spot, stone, fine):
    """The rocks, the loose slabs, the fallen blocks and the small stones."""
    parts = everything(spot, fine)
    kinds = sorted({part[4] for part in parts if part[4] is not None})
    plain, lava = rock_skin(land), rock_skin(land, True) if spot == "Pancakes" else None
    thing("Plates", [part[:4] for part in parts if part[4] is None], spot, plain)
    for kind in kinds:
        made = thing(f"Ledge{kind}", [part[:4] for part in parts if part[4] == kind], spot, lava if 200 <= kind < 300 else plain)
        made["kind"] = kind
        land.NEAR.append(made)
    land.log(f"{len(parts)} plates and slabs, {len(kinds)} near ones, {sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('Plates', 'Ledge'))):,} faces")
    if spot == "Pancakes":
        blocks(land, lava)
    pebbles(land, spot, stone)


def blocks(land, skin):
    for i, (yaw, far, size, seed) in enumerate(FALLEN):
        mesh = land.rock(20 + seed, 6 if size > .3 else 5)
        for label, value in (("own", .1 + seed * .09), ("layer", .4 + seed * .31)):
            mesh.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", np.full(len(mesh.vertices), value, np.float32))
        mesh.materials.append(skin)
        made = bpy.data.objects.new("Block", mesh)
        x, y = far * math.sin(math.radians(yaw)), far * math.cos(math.radians(yaw))
        made.location, made.rotation_euler, made.scale = (x, y, size * .42), (.4 * math.sin(i * 2.1), .4 * math.cos(i * 1.3), i * 2.4), (size, size * .86, size * .95)
        bpy.context.scene.collection.objects.link(made)
        land.NEAR.append(made)


def pebbles(land, spot, stone):
    """Small stones and flat chips of the same rock. They lie on the plates and between them."""
    chips = []
    for i in range(6):
        net = rocks.slab((1.1, .8), .34 + .05 * i, 11 + i, .07)
        made = thing("Chip", [(net, .5, net[..., 2], True)], spot, stone)
        made.data.transform(Matrix.Translation((0, 0, -.2)))
        chips.append(made.data)
        made.data.materials.clear()
        bpy.data.objects.remove(made)
    stones = chips + [land.rock(i, 5) for i in range(4)]
    clear = {"Landing": [(0, 1.1, .75), (1.3, 6, 1.1), (2.1, 10, 1.5), (3.3, 15.6, 2.6)], "DrillSite": [(0, 1.1, .75), (1.04, 2.87, 1.0)], "Twin": [(0, 1.1, .8), (0, 3.7, 1.35)], "Pancakes": [(0, 1.1, .8), (0, 4.6, 2.3)]}[spot]

    def keep(x, y, size):
        good = np.all([np.hypot(x - cx, y - cy) > cr + size for cx, cy, cr in clear], 0)
        up = height(x, y)
        around = np.max([np.abs(height(x + size * a, y + size * b) - up) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))], 0)
        return good & (up < .5) & (around < .12 + size * .5)  # Not halfway up a ledge
    land.scatter(stones, stone, 1000, .022, .30, 150, 11, {"Landing": .3, "DrillSite": .34, "Twin": .3, "Pancakes": .3}[spot], keep=keep, power=2.5)
    rubble(land, spot, stones)
    for made in bpy.data.collections["Rocks"].objects:
        x, y, z = made.location
        made.location.z += max(0., float(height(x, y)) - (z - made.scale[2] * .2))


def rubble(land, spot, stones):
    """Broken pieces at the feet of every ledge: what falls off stays where it falls."""
    r = np.random.default_rng(len(spot) * 7 + 3)
    x, y = r.uniform(-13, 13, (2, 26000))
    away, size = np.hypot(x, y), .028 * (1 - r.random(26000)) ** -.62
    turn, reach = r.uniform(0, 6.28, 26000), .12 + size + .42 * r.random(26000) ** 2
    good = (height(x, y) < .2) & (height(x + reach * np.sin(turn), y + reach * np.cos(turn)) > .34) & (away > 1.5 + size) & (size < .17) & (size > .006 * away) & (np.hypot(x, y - 1.1) > .8 + size)
    group = bpy.data.collections["Rocks"]
    for i in np.nonzero(good)[0][:420]:
        made = bpy.data.objects.new("Rock", stones[int(r.integers(len(stones)))])
        s = float(size[i])
        made.location, made.rotation_euler = (x[i], y[i], -.02 + s * .22), (r.normal(0, .35), r.normal(0, .35), r.uniform(0, 6.3))
        made.scale = (s * r.uniform(.8, 1.3), s * r.uniform(.7, 1.2), s * r.uniform(.6, 1.1))
        group.objects.link(made)
        if away[i] < 6 and s > .05 + .012 * away[i]:
            land.NEAR.append(made)
    land.log(f"{min(420, int(good.sum()))} broken pieces, {len(land.NEAR)} near things")


def light_shapes(land, spot):
    """Simple versions of the near rocks, in the place of the fine ones. Returns how to put the fine ones back."""
    parts = everything(spot, 3.4, False)  # On the same heights, or a slab would lie somewhere else
    kept = []
    near = [made for made in land.NEAR if "kind" in made]
    for made in near:
        simple = thing("Simple", [part[:4] for part in parts if part[4] == made["kind"]], spot, made.data.materials[0], True)
        kept.append((made, made.data))
        made.data = simple.data
        bpy.data.objects.remove(simple)
    # Who fills more of the view gets more triangles
    share = {}
    for made in near:
        points = np.empty(len(made.data.vertices) * 3, np.float32)
        made.data.vertices.foreach_get("co", points)
        away = np.linalg.norm(points.reshape(-1, 3) - np.array([0, 0, world.EYE]), axis=1)
        share[made.name] = len(made.data.polygons) ** .5 / max(1.2, float(np.percentile(away, 20)))
    total = sum(share.values())
    for made in near:
        goal = NEAR_FACES * share[made.name] / total
        less = made.modifiers.new("Less", "DECIMATE")
        less.ratio = min(1., goal / (2 * len(made.data.polygons)))
        mesh = bpy.data.meshes.new_from_object(made.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        made.modifiers.remove(less)
        made.data = mesh
        land.log(f"{made.name}: {len(mesh.polygons):,} triangles")

    for made in land.NEAR:
        if made.name.startswith("Block"):
            kept.append((made, made.data))
            less = made.modifiers.new("Less", "DECIMATE")
            less.ratio = BLOCK_FACES / sum(len(face.vertices) - 2 for face in made.data.polygons)
            mesh = bpy.data.meshes.new_from_object(made.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            made.modifiers.remove(less)
            made.data = mesh
    land.FACES = STONE_FACES

    def back():
        for made, mesh in kept:
            made.data = mesh
    return back
