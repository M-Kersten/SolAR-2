"""Paints the places on Venus, each from the eyes of a player who stands there, and makes the simple shapes to lay the paintings over.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_places.py -- SPOT WIDTH SAMPLES OUT [quick, land, look or paint]
SPOT is one of the names in venus_land.py. It writes OUT/SPOT_far.ppm, OUT/SPOT_near.ppm and OUT/SPOT.fbx, like build_land.py of the
planets, whose tools it uses. For the volcano also OUT/Volcano_glow.npy, with light on everything around the lake of lava: red = the
left half of the lake, blue = its right half, green = a fountain in the middle, alpha = the hot seams in the ground and the chimney. It is the square root of the light, which leaves more steps for faint light.
"quick" makes one small picture to look at, and "crop=.4,.6,.2,.4" only that part of the big one. At full size, first "land" and then
"paint", in two programs: that takes half of the memory, and after an interruption "paint" goes on where it was. "look" makes one small
picture in between. OUT/things has balloon.glb and venera.glb and suitcase.glb, for what the player sees in the distance."""
import gc
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:]
SPOT, WIDTH, SAMPLES, OUT = ARGS[0], int(ARGS[1]), int(ARGS[2]), ARGS[3]
QUICK = "quick" in ARGS
CROP = next(([float(v) for v in a[5:].split(",")] for a in ARGS if a.startswith("crop=")), None)  # Left, right, bottom and top, from 0 to 1
sys.argv = [*sys.argv[:sys.argv.index("--") + 1], "venus", str(WIDTH), str(SAMPLES), OUT]
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.environ.get("SOLAR_PLANETS", os.path.join(HERE, "..", "..", "..", "Planets", "source"))]
import build_land as land  # noqa: E402
import high_places  # noqa: E402
import less_memory  # noqa: E402
import venus_land as world  # noqa: E402
import venus_plains as plains  # noqa: E402
import venus_rocks as rocks  # noqa: E402

rgb = land.rgb
MADE = {}      # What the ground is made of, for the last sheet
CLOSER = {"Landing": ((9, 24, 2), (1000, 2400, 3), (2400, 9500, 2.5)), "DrillSite": ((1000, 2400, 3), (2400, 9500, 2.5)), "Twin": ((1000, 2400, 3), (2400, 9500, 2.5)), "Volcano": ((1, 14, 2.6), (60, 420, 3.5), (3000, 9000, 1.6)), "Pancakes": ((250, 2600, 3),), "Summit": ((1, 14, 2.6), (40, 1500, 2.2))}
# Between these distances the rings of the light sheet lie closer to each other. The edge of the crater hides a part of the moving lava, and the snowy
# rocks have so many edges behind each other that a measured net comes out ragged. A fine sheet is better there
SHEETS = {"Volcano": (1.8, 40, 2.4), "Summit": (4, 60, 2.5)}
HAZE = {"Summit": 9000., "Volcano": 6200.}  # Higher up there is less air


PLAIN = SPOT in plains.PLACES  # The landing, Venera 13, the twin and the pancakes: their rocks are things of their own
land_at = rocks.ground if PLAIN else world.ground
if PLAIN:
    CLOSER[SPOT] = plains.RINGS
    plains.OUT[0] = OUT


def ground(x, y, rings=None):
    if np.ndim(x) == 2 and np.size(x) > 500000:  # In slices, because the whole land at once takes a lot of memory
        slices = [land_at(SPOT, x[i:i + 100], y[i:i + 100]) for i in range(0, len(x), 100)]
        z = np.concatenate([part for part, _ in slices])
        made = {label: np.concatenate([part[label] for _, part in slices]) for label in slices[0][1]}
    else:
        z, made = land_at(SPOT, x, y)
    if np.ndim(x) == 2 and np.shape(x)[0] > 1:
        MADE.clear()
        MADE.update(made)
    return z, made["plate"], made["frost"]


land.ground = ground
land.BANDS["venus"] = ((.3, 17000, 1), *CLOSER[SPOT])
land.HAZE["venus"] = HAZE.get(SPOT, 4200.)
plain_sheet = land.sheet
if PLAIN:
    land.through_air = plains.through_air(land, 5200.)


def sheet(name, turns, count, reach=None, extra=True):
    if name == "GroundLow" and SPOT in SHEETS:
        turns, count = 288, 150
        land.BANDS["venus"] = ((.3, 17000, 1), SHEETS[SPOT])
    made = plain_sheet(name, turns, count, reach, extra)
    if extra:
        for label in ("black", "ember", "cake", "frost", "rock"):
            values = MADE[label]
            made.data.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", np.append(values.ravel(), values[0].mean()).astype(np.float32))
    return made


land.sheet = sheet


# --- What everything looks like ----------------------------------------------------------------------------------------
def lava(n, p, size, crust="1a1210"):
    """A dark skin with glowing cracks. Returns the colour, the glow and how strong it is."""
    wide = n.add("ShaderNodeVectorMath", operation="MULTIPLY")
    n.put(wide.inputs[0], p)
    wide.inputs[1].default_value = (1 / size, 1 / size, 0)
    bend = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bend.inputs[0], wide.outputs[0])
    n.put(bend.inputs[1], n.add("ShaderNodeTexNoise").outputs["Color"])
    n.put(bend.inputs[1].links[0].from_node.inputs["Vector"], wide.outputs[0])
    edge = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", voronoi_dimensions="2D")
    n.put(edge.inputs["Vector"], bend.outputs[0])
    edge.inputs["Scale"].default_value = 1.
    crack = n.step(edge.outputs["Distance"], .085, .0)
    soft = n.step(edge.outputs["Distance"], .30, .03)
    heat = n.math("ADD", n.math("MULTIPLY", crack, .85), n.math("MULTIPLY", soft, .22))
    glow = n.mix(n.step(heat, .15, .9), rgb("8c1a04"), rgb("ffb13c"))
    return rgb(crust), glow, heat


def soil():
    made = bpy.data.materials.new("Ground")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p, plate = n.place(), n.number("one")
    black, ember, cake, frost = (n.number(k) for k in ("black", "ember", "cake", "frost"))
    grit, dirt, wide = n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6), n.noise(p, .035, 8, .62)
    # The plain: plates of rock with grit in between
    rock = n.mix(n.step(n.noise(p, 1.3, 8, .62), .3, .7), rgb("4c4642"), rgb("7a7068"))
    rock = n.mix(n.math("MULTIPLY", n.step(dirt, .5, .8), .5), rock, rgb("948677"))
    c = n.mix(n.step(n.math("ADD", plate, n.math("MULTIPLY", dirt, .3)), .35, .75), n.mix(grit, rgb("2e2925"), rgb("5a4f46")), rock)
    # The pancakes: lighter, with a brown skin in clouds
    dough = n.mix(n.step(wide, .35, .65), rgb("a88a5e"), rgb("dcb87c"))
    if PLAIN:
        dough = plains.dough(n, rgb, p, wide)
    dough = n.mix(n.math("MULTIPLY", n.step(n.upward(), .45, .90), n.step(n.noise(p, .011, 8, .66), .25, .52)), dough, rgb("7d5029" if not PLAIN else "8a6442"))
    c = n.mix(cake, c, dough)
    # Fresh lava
    fresh = n.mix(n.step(n.noise(p, .9, 8, .64), .35, .7), rgb("120e0c"), rgb("332a25"))
    fresh = n.mix(n.math("MULTIPLY", n.step(wide, .5, .68), .6), fresh, rgb("553c2e"))
    if SPOT == "Volcano":  # Here it is younger, and black
        fresh = n.mix(n.math("MULTIPLY", n.step(wide, .5, .7), .4), n.mix(n.step(n.noise(p, .9, 8, .64), .35, .7), rgb("040404"), rgb("121010")), rgb("29160f"))
    c = n.mix(n.math("MULTIPLY", black, .94), c, fresh)
    # The mountain: bare dark rock in layers, and frost that shines
    bare = n.mix(n.step(n.noise(p, .02, 9, .66, (1, 1, 6)), .38, .62), rgb("3c3530"), rgb("6b5e52"))
    c = n.mix(n.number("rock"), c, bare)
    c = n.mix(n.math("MULTIPLY", n.step(grit, .6, .74), .55), c, rgb("25201d"))
    if SPOT == "Volcano":  # The wall shows all the flows that made the mountain: black, grey and rusty ones on top of each other
        flows = n.noise(p, .11, 6, .62, (.10, .10, 3.2))
        band = n.mix(n.step(flows, .34, .47), rgb("3b1a10"), n.mix(n.step(flows, .50, .60), rgb("171311"), rgb("5a4a40")))
        c = n.mix(n.math("MULTIPLY", n.step(n.upward(), .90, .62), .8), c, band)
    patches = n.step(n.math("ADD", frost, n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 3.2, 9, .66), .5), .7)), .40, .62)
    if SPOT == "Summit":  # Frost doesn't stay on what is steep. Without this its edges run straight down the slope, like a curtain
        steep = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, .22, 8, .66), .5), .9)), .80, .62)
        patches = n.math("MULTIPLY", patches, n.math("SUBTRACT", 1., steep))
    silver = n.mix(n.step(n.noise(p, 1.1, 7, .6), .3, .7), rgb("a9a39b"), rgb("ece6dc"))
    c = n.mix(patches, c, silver)
    rough = n.mix(patches, n.math("ADD", .62, n.math("MULTIPLY", dirt, .3)), n.math("ADD", .30, n.math("MULTIPLY", grit, .25)))
    up = n.bump(n.math("ADD", grit, dirt), .010)
    if SPOT == "Volcano":  # Threads of glass, a few millimetres apart, and bubbles
        up = n.bump(n.noise(p, 19, 7, .7), .035, n.bump(n.noise(p, 3.1, 7, .62), .06, up))
    up = n.bump(n.noise(p, .16, 7, .60), .45, up) if SPOT in ("Volcano", "Summit") else up
    rough = n.mix(n.math("MULTIPLY", black, .8), rough, n.math("ADD", .26, n.math("MULTIPLY", n.noise(p, 2.2, 6), .42))) if SPOT == "Volcano" else rough
    # The rivers of lava
    _, glow, heat = lava(n, p, 9 if SPOT == "Volcano" else 60)
    hot = n.math("MULTIPLY", ember, n.math("ADD", .55, heat))
    seen = n.add("ShaderNodeLightPath").outputs["Is Camera Ray"]
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    n.put(skin.inputs["Roughness"], rough)
    n.put(skin.inputs["Metallic"], n.math("MULTIPLY", patches, .55))
    skin.inputs["Specular IOR Level"].default_value = .25
    if SPOT == "Volcano":  # Fresh lava is black, and in some places its skin is like glass
        n.put(skin.inputs["Specular IOR Level"], n.math("ADD", .05, n.math("MULTIPLY", n.step(n.noise(p, 1.3, 7, .62), .47, .64), .46)))
    n.put(skin.inputs["Normal"], up)
    n.put(skin.inputs["Emission Color"], glow)
    n.put(skin.inputs["Emission Strength"], n.math("MULTIPLY", n.math("MULTIPLY", hot, seen), RIVER_POWER))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, skin.outputs[0]))
    return made


FINENESS = 1.2 if land.FINE else 2.2  # Of the rocks on the plains
FOUNTAIN = 88.  # Straight ahead, in metres: closer than the middle of the lake, so that it is really big
RIVER_POWER = 5.5 if SPOT != "Volcano" else 2.2  # Far away the haze takes most of it
land.soil = soil


def stone(kind):
    """Loose rocks. Near the volcano they are black, and on the mountain there is frost on top of them."""
    made = bpy.data.materials.new(kind)
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p, own = n.local(), n.add("ShaderNodeObjectInfo").outputs["Random"]
    grit, dirt = n.noise(p, 26, 8, .68), n.noise(p, 3.1, 8, .62)
    dark, light, top = {"Volcano": ("17120f", "463a32", "5a4335"), "Summit": ("37312c", "685c51", "e4ddd2")}.get(SPOT, ("463b34", "83735f", "a08d79"))
    c = n.mix(n.step(dirt, .3, .7), rgb(dark), rgb(light))
    c = n.mix(n.math("MULTIPLY", own, .35), c, rgb(dark))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .56, .72), .45), c, rgb(dark))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .85, 1.25 if SPOT != "Summit" else 1.05)
    c = n.mix(n.math("MULTIPLY", dust, .95 if SPOT == "Summit" else .45), c, rgb(top))
    land.finish(n, c, .5 if SPOT == "Summit" else .9, n.bump(grit, .035, n.bump(dirt, .09)))
    return made


# --- Things ------------------------------------------------------------------------------------------------------------
def local(place):
    """Where a place in the world is for the painter."""
    yaw, _, _ = world.seen_from(SPOT, place)
    far = math.hypot(place[0] - world.SPOTS[SPOT][0][0], place[1] - world.SPOTS[SPOT][0][1])
    x, y = far * math.sin(math.radians(yaw)), far * math.cos(math.radians(yaw))
    return x, y, float(ground(np.array([[x]]), np.array([[y]]))[0][0, 0]), math.radians(-yaw)


def bring(file, place, turn, size=1., lift=0., seen=True):
    """A model in the distance. It is in the painting, so the headset doesn't have to draw it."""
    path = os.path.join(OUT, "things", file)
    if not os.path.exists(path):
        land.log(f"no {file}, left out")
        return
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    x, y, z, face = local(place)
    root = bpy.data.objects.new("Thing", None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        o.visible_camera = seen
        if o.parent is None:
            o.parent = root
        for slot in getattr(o, "material_slots", ()):  # The same air in front of it as in front of the ground
            tree = slot.material.node_tree
            end = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
            n = land.Nodes.__new__(land.Nodes)
            n.tree = tree
            if not end.get("air"):
                tree.links.new(land.through_air(n, end.inputs[0].links[0].from_socket), end.inputs[0])
                end["air"] = True
    root.location, root.rotation_euler, root.scale = (x, y, z + lift), (0, 0, face + math.radians(turn)), (size,) * 3
    land.log(f"{file} at {x:.1f}, {y:.1f}")


def lake():
    """The lake of lava, for the picture. In the game a moving one lies over it."""
    turns, rows = 220, 26
    a = np.arange(turns) / turns * 2 * np.pi
    shore = world.LAKE * (1 + .030 * np.sin(a * 3 + 1.4) + .02 * np.sin(a * 5) + .012 * np.sin(a * 11 + 1)) * 1.05
    r = np.linspace(.02, 1, rows)[:, None] * shore[None]
    X, Y = world.VOLCANO[0] + r * np.sin(a), world.VOLCANO[1] + r * np.cos(a)
    (sx, sy), heading = world.SPOTS[SPOT]
    c, s = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    x, y = (X - sx) * c - (Y - sy) * s, (X - sx) * s + (Y - sy) * c
    level = LAKE_LEVEL
    points = np.stack([x, y, np.full(x.shape, level)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(turns), indexing="ij")
    k = (j + 1) % turns
    quads = np.stack([i * turns + j, i * turns + k, (i + 1) * turns + k, (i + 1) * turns + j], -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new("Lake")
    mesh.from_pydata(points.tolist(), [], quads.tolist())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), bool))
    made = bpy.data.objects.new("Lake", mesh)
    bpy.context.scene.collection.objects.link(made)
    skin = bpy.data.materials.new("Lava")
    skin.use_nodes = True
    n = land.Nodes(skin.node_tree)
    _, glow, heat = lava(n, n.place(), 17)
    shine, seen = n.add("ShaderNodeEmission"), n.add("ShaderNodeLightPath").outputs["Is Camera Ray"]
    n.put(shine.inputs[0], n.mix(n.step(heat, .0, .22), rgb("1c120e"), glow))
    n.put(shine.inputs[1], n.math("MULTIPLY", seen, 1.))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, shine.outputs[0]))
    mesh.materials.append(skin)
    return made


def level_of_lake():
    """How far the lake is below the feet of the player."""
    world._away = np.zeros((1, 1)) + 3.
    (sx, sy), _ = world.SPOTS["Volcano"]
    top = np.clip(1 - world.RIM / 5400, 0, 1) ** 1.35 * 780 + np.clip(1 - world.RIM / 1650, 0, 1) ** 1.12 * 760
    return float(top - world.LAKE_BELOW_RIM - world.big(np.array([[sx]]), np.array([[sy]]))[0][0, 0])


LAKE_LEVEL = level_of_lake() if SPOT == "Volcano" else 0


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    land.sky_picture()
    land.log("sky")
    made = sheet("Ground", *((2200, 1400) if land.FINE else (1100, 800) if PLAIN else (1500, 1000)))
    made.data.materials.append(soil())
    MADE.clear()
    world._away = 0.
    gc.collect()
    land.log("ground")
    if PLAIN:
        plains.build(land, SPOT, stone("stone"), FINENESS)
        craft()
        return
    stones = [land.rock(i, 5) for i in range(10)]
    # Room for the robot, the signpost, and what there is to see
    clear = {"Volcano": [(0, 1.1, 1.)], "Summit": [(0, 1.1, .8), (0, 3.4, 1.3)]}[SPOT] + high_places.clear(SPOT)
    keep = lambda x, y, s: np.all([np.hypot(x - cx, y - cy) > cr + s for cx, cy, cr in clear], 0)
    many = {"Volcano": (1500, .03, .7, 120), "Summit": (700, .03, .6, 160)}[SPOT]
    land.scatter(stones, stone("stone"), *many, 11, keep=keep)
    high_places.dress(SPOT, land, ground)
    if SPOT == "Volcano":
        lake()


def craft():
    """Who the player sees in the distance on the plains."""
    if SPOT == "Landing":
        bring("venera.glb", world.VENERA, 12, 1.5, seen=False)  # Only its shadow: in the game it moves
    elif SPOT == "DrillSite":
        bring("venera.glb", world.TWIN, 12, 1.5)
    elif SPOT == "Twin":
        bring("venera.glb", world.VENERA, 87, 1.5)  # Where they stand in the game, with their face to the drill site
        bring("suitcase.glb", (-.01, .98), 113)
        bring("balloon.glb", world.BALLOON, 0)


def export_lake():
    """For the moving lava in the game. Measured from the eyes, like the other shapes."""
    copy = bpy.data.objects.new("LavaLake", bpy.data.objects["Lake"].data.copy())
    bpy.context.scene.collection.objects.link(copy)
    copy.data.materials.clear()
    copy.data.transform(land.Matrix.Translation((0, 0, -world.EYE)))
    for other in bpy.context.scene.objects:
        other.select_set(other == copy)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "LavaLake.fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")
    bpy.data.objects.remove(copy)


def glow():
    """Only the light of the lava, on ground without a colour of its own: red is the lake, green a fountain."""
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = min(WIDTH, 4096), min(WIDTH, 4096) // 2
    sun, sky = bpy.data.objects["Sun"], bpy.context.scene.world.node_tree.nodes["Background"]
    sun.hide_render = True
    sky.inputs[1].default_value = 0
    white = bpy.data.materials.new("White")
    white.use_nodes = True
    n = land.Nodes(white.node_tree)
    skin = n.add("ShaderNodeBsdfDiffuse")
    skin.inputs[0].default_value = (.32, .30, .28, 1)
    p = n.place()
    n.put(skin.inputs["Normal"], n.bump(n.noise(p, .16, 7, .60), .45, n.bump(n.math("ADD", n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6)), .010)))
    seams, both = n.add("ShaderNodeEmission"), n.add("ShaderNodeAddShader")
    hot = n.add("ShaderNodeValue")
    n.put(seams.inputs[1], n.math("MULTIPLY", n.number("ember"), hot.outputs[0]))
    n.put(both.inputs[0], skin.outputs[0])
    n.put(both.inputs[1], seams.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], both.outputs[0])
    white.cycles.emission_sampling = "NONE"
    for made in scene.objects:
        if made.type == "MESH" and made.name != "Lake":
            for slot in range(len(made.data.materials)):
                made.data.materials[slot] = white
    pool = bpy.data.objects["Lake"]
    shine = bpy.data.materials.new("Shine")
    shine.use_nodes = True
    n = land.Nodes(shine.node_tree)
    light, half = n.add("ShaderNodeEmission"), n.add("ShaderNodeSeparateXYZ")
    n.put(half.inputs[0], n.place())
    side = n.add("ShaderNodeValue")
    share = n.step(n.math("MULTIPLY", half.outputs[0], side.outputs[0]), -45, 45)
    n.put(light.inputs[1], n.math("MULTIPLY", share, n.math("SUBTRACT", 1., n.add("ShaderNodeLightPath").outputs["Is Camera Ray"])))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], light.outputs[0])
    pool.data.materials[0] = shine
    chimney = bpy.data.lights.new("Chimney", "POINT")
    chimney.energy, chimney.shadow_soft_size = 0, .15
    mouth = bpy.data.objects.new("ChimneyLight", chimney)
    mouth.location, mouth.visible_camera = scene["mouth"], False
    scene.collection.objects.link(mouth)
    x, y = 0, FOUNTAIN
    lamp = bpy.data.lights.new("Fountain", "POINT")
    lamp.energy, lamp.shadow_soft_size = 0, 7
    fountain = bpy.data.objects.new("Fountain", lamp)
    fountain.location = (x, y, LAKE_LEVEL + 14)
    fountain.visible_camera = False
    scene.collection.objects.link(fountain)
    out = []
    w, h = scene.render.resolution_x, scene.render.resolution_y

    def light(size):
        path = os.path.join(OUT, "_glow.exr")
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shot = bpy.data.images.load(path)
        data = np.empty(size[0] * size[1] * shot.channels, np.float32)
        shot.pixels.foreach_get(data)
        bpy.data.images.remove(shot)
        os.remove(path)
        return data.reshape(size[1], size[0], -1)[::-1, :, 0]
    for source in ("left", "fountain", "right", "seams"):
        pool.hide_render = source not in ("left", "right")
        side.outputs[0].default_value = -1 if source == "left" else 1
        lamp.energy = 5.2e5 if source == "fountain" else 0
        chimney.energy = 60 if source == "seams" else 0
        hot.outputs[0].default_value = 6 if source == "seams" else 0
        out.append(in_parts(f"Volcano_glow_{source}", light, w, h, 4, 2))
        land.log(f"light of the {source}: at most {out[-1].max():.2f}, 99% below {np.percentile(out[-1], 99):.2f}")
    # The two halves of the lake keep their strength beside each other
    most = [max(np.percentile(out[0], 99.7), np.percentile(out[2], 99.7)), np.percentile(out[1], 99.7), 0, max(1e-6, np.percentile(out[3], 99.9))]
    most[2] = most[0]
    code = [np.sqrt(np.clip(c / m, 0, 1)) for c, m in zip(out, most)]
    np.save(os.path.join(OUT, "Volcano_glow.npy"), (np.stack(code, -1) * 255 + .5).astype(np.uint8))


def in_parts(name, take, wide, high, columns, rows, edge=64):
    """A picture in parts, because the whole one at once takes too much memory. They overlap a little: to clean up the grain, the computer
    has to see what is next to a part. A part that is ready stays on disk, so after an interruption it goes on from there."""
    frame = bpy.context.scene.render
    frame.use_border = frame.use_crop_to_border = True
    places = [(column, row) for row in range(rows) for column in range(columns)]
    ready = [os.path.join(OUT, f"_part_{name}_{column}_{row}.npy") for column, row in places]
    for (column, row), part in zip(places, ready):
        if os.path.exists(part):
            continue
        left, right, top, bottom = column * wide // columns, (column + 1) * wide // columns, row * high // rows, (row + 1) * high // rows
        x0, x1, y0, y1 = max(0, left - edge), min(wide, right + edge), max(0, top - edge), min(high, bottom + edge)
        frame.border_min_x, frame.border_max_x, frame.border_min_y, frame.border_max_y = x0 / wide, x1 / wide, 1 - y1 / high, 1 - y0 / high
        shot = take((x1 - x0, y1 - y0))
        np.save(part + ".tmp.npy", shot[top - y0:bottom - y0, left - x0:right - x0])
        os.replace(part + ".tmp.npy", part)
    frame.use_border = frame.use_crop_to_border = False
    made = np.concatenate([np.concatenate([np.load(part) for part in ready[row * columns:(row + 1) * columns]], 1) for row in range(rows)])
    for part in ready:
        os.remove(part)
    return made


def paint():
    names = {"near": f"{SPOT}_near", "far": f"{SPOT}_far"}
    if not os.path.exists(os.path.join(OUT, names["far"] + ".ppm")):
        for made in land.NEAR:
            made.visible_camera = False
        land.shoot(names["far"])
        for made in land.NEAR:
            made.visible_camera = True
    if not os.path.exists(os.path.join(OUT, names["near"] + ".ppm")):
        land.shoot(names["near"])
    if SPOT == "Volcano" and not os.path.exists(os.path.join(OUT, "Volcano_glow.npy")):
        glow()


def no_lamps():
    """The haze and the lava are light that only the camera sees. Without this every triangle of the ground counts as a lamp: that takes
    3 GB, and most of the samples look for light where there is none."""
    for made in bpy.data.materials:
        made.cycles.emission_sampling = "NONE"


def main():
    if "paint" in ARGS or "look" in ARGS:
        bpy.ops.wm.open_mainfile(filepath=LAND)
        land.NEAR[:] = [made for made in bpy.context.scene.objects if made.get("near")]
        less_memory.reserve()
        land.camera()
        bpy.context.scene.cycles.use_auto_tile = False
        if "look" in ARGS:
            land.shoot(f"{SPOT}_look")
        else:
            paint()
        return
    build()
    if QUICK or CROP:
        no_lamps()
        land.camera()
        if CROP:
            frame = bpy.context.scene.render
            frame.use_border = frame.use_crop_to_border = True
            frame.border_min_x, frame.border_max_x, frame.border_min_y, frame.border_max_y = CROP
        land.shoot(f"{SPOT}_near")
        return
    land.camera()
    loose = [made for made in bpy.context.scene.objects if made.name == "Lake"]  # In the game a moving one lies there
    back = plains.light_shapes(land, SPOT) if PLAIN else lambda: None
    land.export(true=SPOT != "Summit", loose=loose)
    back()
    for end in (".fbx", ".glb", "_distance.npz"):
        if os.path.exists(os.path.join(OUT, "venus" + end)):
            os.replace(os.path.join(OUT, "venus" + end), os.path.join(OUT, SPOT + end))
    if SPOT == "Volcano":
        export_lake()
    if SPOT == "Summit":  # A sheet is not measured, and ready_high.py wants to know how far away everything is: for the haze, and for the crystals
        import relief
        for name, hidden in (("Summit_distance", land.NEAR), ("Summit_all", ())):
            simple = [bpy.data.objects[low] for low in ("GroundLow", "Rim", "Near") if low in bpy.data.objects]
            np.savez_compressed(os.path.join(OUT, name + ".npz"), near=relief.measure(OUT, [*hidden, *simple]).astype(np.float16))
    if land.SAMPLES == 0:  # Only the shapes
        return
    for low in ("GroundLow", "Rim", "Near"):
        if low in bpy.data.objects:
            bpy.data.objects[low].hide_render = True
    for made in land.NEAR:
        made["near"] = True
    no_lamps()
    bpy.context.scene["mouth"] = high_places.MOUTH
    bpy.ops.wm.save_as_mainfile(filepath=LAND, compress=True)
    land.log("the land is ready to paint")


LAND = os.path.join(OUT, f"_land_{SPOT}.blend")
main()
