"""Paints the places in the distance on Mercury, each from the eyes of a player who stands there, and makes the shapes to lay the paintings over.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_places.py -- SPOT WIDTH SAMPLES OUT [quick, land or paint]
SPOT is one of the names in mercury_places.py. It writes OUT/SPOT_far.ppm, OUT/SPOT_near.ppm and OUT/SPOT.fbx, like build_land.py of the planets,
whose tools it uses. OUT needs stars.ppm:   clang++ -O3 -std=c++17 paint_space.cpp -o paint_space && ./paint_space stars 4096 OUT/
"only=4,5" paints only those strips of the eight again, and takes the others from the pictures that are there. It leaves OUT/_SPOT_far.redone and
OUT/_SPOT_near.redone, to know what is done after an interruption: remove them before the next repair.
"quick" makes one small picture to look at, and "crop=.4,.6,.2,.4" only that part of the big one (left, right, bottom and top, from 0 to 1).
At full size, first "land" and then "paint", in two programs: that takes half of the memory, and "paint" goes on after an interruption.
The Sunrise gets two more pictures, see morning(). With "quick" as well."""
import gc
import math
import os
import sys

import bpy
import mathutils
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:]
SPOT, WIDTH, SAMPLES, OUT = ARGS[0], int(ARGS[1]), int(ARGS[2]), ARGS[3]
QUICK = "quick" in ARGS
ONLY = next(([int(v) for v in a[5:].split(",")] for a in ARGS if a.startswith("only=")), [])
CROP = next(([float(v) for v in a[5:].split(",")] for a in ARGS if a.startswith("crop=")), None)
sys.argv = [*sys.argv[:sys.argv.index("--") + 1], "mercury", str(WIDTH), str(SAMPLES), OUT]
sys.dont_write_bytecode = True
DOCS = os.environ.get("SOLAR_DOCS", os.path.join(HERE, "..", "..", ".."))
sys.path[:0] = [HERE, os.path.join(DOCS, "Planets", "source"), os.path.join(DOCS, "Trips", "Venus", "source")]
import build_land as land  # noqa: E402
import less_memory  # noqa: E402
import mercury_land as rocks  # noqa: E402
import mercury_places as world  # noqa: E402

rgb = land.rgb
SUN = ((world.SUN_YAW - world.SPOTS[SPOT][1] + 180) % 360 - 180, world.SUN_PITCH, world.SUN_WIDE) if SPOT != "Sunrise" else (world.SUNRISE_YAW, world.SUNRISE_HIGH, 1.7)
land.SUN = SUN
# Where the rings of points lie closer to each other: from, to, how much closer
land.BANDS["mercury"] = {
    "Cliff": ((.3, 30000, 1), (1, 14, 1.6), (250, 1150, 4.5)), "Hollows": ((.3, 30000, 1), (3, 45, 2.4), (45, 170, 3), (2300, 4600, 1.6)),
    "Messenger": ((.3, 30000, 1), (2, 12, 2.4), (30, 240, 2.6), (2300, 4600, 1.6)), "Pencil": ((.3, 30000, 1), (4, 16, 4.), (2300, 4600, 2)),
    "Sunrise": ((.3, 30000, 1), (2000, 11000, 3.))}[SPOT]
land.PITS[:] = world.pits_of(SPOT)
LEVEL = float(land.craters(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0])
MADE = {}
FEET = 0.  # How high the land is where the player stands. That becomes zero


def ground(x, y, rings=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.ndim == 2 and x.size > 500000:  # In slices, because the whole land at once takes a lot of memory
        parts = [world.ground(SPOT, x[i:i + 100], y[i:i + 100], land.craters(x[i:i + 100], y[i:i + 100], None if rings is None else rings[i:i + 100]), LEVEL) for i in range(0, len(x), 100)]
        z, made = np.concatenate([part for part, _ in parts]), {key: np.concatenate([part[key] for _, part in parts]) for key in parts[0][1]}
    else:
        z, made = world.ground(SPOT, x, y, land.craters(x, y, rings), LEVEL)
    if x.ndim == 2 and x.shape[0] > 1:
        MADE.clear()
        MADE.update(made)
    return z - FEET, made["bright"], made["dark"]


FEET = float(ground(np.zeros((1, 1)), np.zeros((1, 1)))[0][0, 0])
land.ground = ground
plain_sheet = land.sheet


def sheet(name, turns, count, reach=None, extra=True):
    made = plain_sheet(name, turns, count, reach, extra)
    if extra:
        made.data.attributes.new("scarp", "FLOAT", "POINT").data.foreach_set("value", np.append(MADE["scarp"].ravel(), 0).astype(np.float32))
    return made


land.sheet = sheet


# --- What everything looks like ----------------------------------------------------------------------------------------
def soil():
    """Grey dust. White where the ground is fresh, black where there is graphite in it, and bare rock in layers on the great cliff."""
    made = bpy.data.materials.new("Ground")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    c, rough, up = rocks.soil(n, land)
    p, bright, dark, scarp = n.place(), n.number("one"), n.number("two"), n.number("scarp")
    grit, dirt = n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6)
    if SPOT == "Cliff":
        layers = n.noise(p, .022, 9, .66, (.09, .09, 1.))
        rock = n.mix(n.step(layers, .40, .60), rgb("5a524c"), rgb("94897d"))
        rock = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .055, 8, .66), .50, .70), .55), rock, rgb("4a443f"))
        rock = n.mix(n.math("MULTIPLY", n.step(n.upward(), .62, .86), .75), rock, rgb("a39889"))  # Dust lies on the ledges
        c = n.mix(n.math("MULTIPLY", scarp, .85), c, rock)
        up = n.bump(n.math("MULTIPLY", n.noise(p, .11, 9, .68), scarp), 4.5, up)
    if SPOT == "Hollows":  # Almost white, a bit blue, with a crust that is eaten away
        eaten = n.noise(p, 2.2, 9, .70)
        white = n.mix(n.step(eaten, .34, .62), rgb("8f9398"), rgb("c4c8cc"))
        white = n.mix(n.math("MULTIPLY", n.step(grit, .58, .74), .3), white, rgb("73767b"))
        white = n.mix(n.math("MULTIPLY", n.step(n.upward(), .93, .70), .62), white, rgb("55585c"))  # A side that looks at the Sun would be too bright to see
        c = n.mix(n.step(n.math("ADD", bright, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .35)), .22, .80), c, white)
        up = n.bump(eaten, .05, up)
    else:
        c = n.mix(n.math("MULTIPLY", bright, .55), c, rgb("d9d1c5"))
    coal = n.mix(n.step(n.noise(p, 2.6, 9, .66), .34, .66), rgb("050505"), rgb("101010"))
    coal = n.mix(n.math("MULTIPLY", n.step(grit, .62, .76), .3), coal, rgb("242425"))
    c = n.mix(dark, c, coal)
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    n.put(skin.inputs["Roughness"], n.math("SUBTRACT", rough, n.math("MULTIPLY", dark, n.math("MULTIPLY", n.step(dirt, .30, .74), .30))))  # Graphite shines a bit
    n.put(skin.inputs["Specular IOR Level"], n.math("ADD", .05, n.math("MULTIPLY", dark, .20)))
    n.put(skin.inputs["Normal"], up)
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], skin.outputs[0])
    return made


land.soil = soil


def graphite():
    """Black and shiny, like the lead of a pencil, with thin layers that come off."""
    made = bpy.data.materials.new("Graphite")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p = n.local()
    grit, dirt, flakes = n.noise(p, 34, 8, .68), n.noise(p, 4.2, 8, .62), n.noise(p, 2.2, 8, .62, (1, 1, 7))
    c = n.mix(n.step(flakes, .38, .62), rgb("060606"), rgb("131314"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .62, .76), .35), c, rgb("2a2a2c"))
    dust = n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .5)), .98, 1.32)
    c = n.mix(n.math("MULTIPLY", dust, .40), c, rgb("5e564f"))
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    n.put(skin.inputs["Roughness"], n.math("ADD", .34, n.math("MULTIPLY", dirt, .4)))
    skin.inputs["Specular IOR Level"].default_value = .35
    n.put(skin.inputs["Normal"], n.bump(flakes, .05, n.bump(grit, .012)))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], skin.outputs[0])
    return made


def chalk():
    """The pale slab. Smooth, so that a black line shows on it. The Sun shines straight on it, so the stone itself is not that light."""
    made = bpy.data.materials.new("Chalk")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p = n.local()
    grit, dirt, wide = n.noise(p, 90, 8, .66), n.noise(p, 9, 8, .62), n.noise(p, 2.4, 6, .6)
    c = n.mix(n.step(wide, .3, .7), rgb("615b54"), rgb("7a736b"))
    crack = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    bent = n.add("ShaderNodeVectorMath", operation="ADD")
    n.put(bent.inputs[0], p)
    n.put(bent.inputs[1], n.add("ShaderNodeTexNoise").outputs["Color"])
    n.put(bent.inputs[1].links[0].from_node.inputs["Vector"], p)
    n.put(crack.inputs["Vector"], bent.outputs[0])
    crack.inputs["Scale"].default_value = 2.1
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", n.step(crack.outputs["Distance"], .012, .002), n.step(wide, .42, .6)), .55), c, rgb("3a342f"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .52, .76), .35), c, rgb("5a534c"))
    c = n.mix(n.math("MULTIPLY", n.step(grit, .60, .76), .28), c, rgb("4b4540"))
    land.finish(n, c, .92, n.bump(grit, .0022, n.bump(dirt, .006)))
    return made


# --- Things ------------------------------------------------------------------------------------------------------------
def slab():
    """A pale plate of rock that leans against a heap of stones, to draw on. Its front is nearly flat, its edges are broken."""
    s = world.SLAB
    turns, rows = 220, 60
    across, up = 141, 151
    u, v = np.meshgrid(np.linspace(-1, 1, across), np.linspace(-1, 1, up))
    fbm = world.fbm
    world._away = np.zeros(u.shape) + .8
    # The outline: a plate that broke along straight lines, with chips off its edges
    angle, far = np.arctan2(v, u), np.maximum(np.abs(u), np.abs(v))
    cx, cz = np.cos(angle), np.sin(angle)
    reach = np.full(u.shape, 9.)
    for way, out in ((3, .96), (81, .90), (131, 1.16), (184, .97), (272, .95), (321, 1.20)):
        facing = cx * math.cos(math.radians(way)) + cz * math.sin(math.radians(way))
        reach = np.minimum(reach, np.where(facing > .05, out / np.maximum(facing, .05), 9.))
    edge = reach - .035 * np.abs(fbm(cx * 3 + 3, cz * 3, .9, 4, .6, seed=111)) - .05 * world.smooth(.25, .6, fbm(cx * 7, cz * 7, 1.1, 2, .6, seed=112))
    x, z = cx * edge * far * s["wide"] / 2, cz * edge * far * s["high"] / 2
    front = .0045 * fbm(x, z, .34, 4, .5, seed=113) + .0012 * fbm(x, z, .05, 3, .5, seed=114)
    drop = world.smooth(.93, 1., far) ** 2 * .035 * (1 + .9 * fbm(x, z, .08, 3, .6, seed=115))
    y_front = -(s["thick"] / 2 + front - drop)
    y_back = s["thick"] / 2 * (.7 + .5 * fbm(x, z, .4, 4, .6, seed=116)) * world.smooth(1.02, .8, far)
    points = np.concatenate([np.stack([x, y_front, z], -1).reshape(-1, 3), np.stack([x, y_back, z], -1).reshape(-1, 3)])
    i, j = np.meshgrid(np.arange(up - 1), np.arange(across - 1), indexing="ij")
    a = (i * across + j).ravel()
    face = np.stack([a, a + 1, a + across + 1, a + across], -1)
    back = face[:, ::-1] + across * up
    rim = [*range(across), *range(2 * across - 1, across * up, across), *range(across * up - 2, across * (up - 1) - 1, -1), *range(across * (up - 2), 0, -across)]
    side = [(rim[k], rim[(k + 1) % len(rim)], rim[(k + 1) % len(rim)] + across * up, rim[k] + across * up) for k in range(len(rim))]
    mesh = bpy.data.meshes.new("Slab")
    mesh.from_pydata(points.tolist(), [], [*face.tolist(), *back.tolist(), *[q[::-1] for q in side]])
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.materials.append(chalk())
    import bmesh
    fix = bmesh.new()
    fix.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(fix, faces=fix.faces)
    fix.to_mesh(mesh)
    fix.free()
    made = bpy.data.objects.new("Slab", mesh)
    made.rotation_euler = (math.radians(-s["leans"]), 0, math.radians(180 - s["looks"]))
    made.location = (*s["at"], s["middle"])
    made["faces"] = 9000
    bpy.context.scene.collection.objects.link(made)
    land.NEAR.append(made)
    return made


def props(stones, skin):
    """What holds the slab up: a heap of pale and black stones behind and under it."""
    s, chance = world.SLAB, np.random.default_rng(120)
    way = math.radians(s["looks"])
    out = np.array([math.sin(way), math.cos(way)])  # Where its front looks
    aside = np.array([out[1], -out[0]])
    for across, behind, size, high in ((-.30, .30, .34, .16), (.32, .28, .36, .17), (.02, .42, .46, .28), (-.42, .10, .22, .09), (.46, .06, .20, .08), (.0, .16, .30, .12), (-.12, .52, .40, .52), (.24, .55, .34, .46), (-.2, -.12, .13, .04), (.27, -.10, .11, .04)):
        x, y = np.array(s["at"]) + aside * across - out * behind
        made = bpy.data.objects.new("Rock", stones[int(chance.integers(len(stones)))])
        made.location = (x, y, rocks.height(land, x, y) + high)
        made.rotation_euler = chance.uniform(0, 6.3, 3)
        made.scale = (size * .62,) * 3
        bpy.context.scene.collection.objects.link(made)
        land.NEAR.append(made)


def table(x, y, wide, deep, top, turn, which, skin):
    """A block with a flat top, to put something on."""
    foot = rocks.height(land, x, y) - .10
    tall = (top - foot) / .78  # The rest of it is broken off
    mesh = rocks.broken(which, wide, deep, tall, 7 if land.FINE else 6)
    p = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    level = tall * .28 + .0022 * rocks.noise3(p, .09, 3, .6, which) - .10 * np.maximum(np.hypot(p[:, 0] / wide, p[:, 1] / deep) - .34, 0) ** 2
    soft = .010  # Its edge is worn, not cut
    p[:, 2] = level - soft * np.logaddexp(0, (level - p[:, 2]) / soft)
    mesh.vertices.foreach_set("co", p.ravel())
    mesh.update()
    mesh.materials.append(skin)
    made = bpy.data.objects.new("Table", mesh)
    made.location = (x, y, foot + tall / 2)
    made.rotation_euler = (0, 0, math.radians(turn))
    made["faces"], made["table"] = 4000, True
    bpy.context.scene.collection.objects.link(made)
    land.NEAR.append(made)


def own_mesh_for_tables():
    """Real things lie on the tables and move in front of the slab, so those have to catch their shadows. Everything else that is near never does. Here
    they get out of the shape of the near things, into one of their own. They are the last ones in it."""
    tables = [made for made in land.NEAR if made.get("table")]
    if not tables:
        return
    count = 0
    for made in tables:  # The same as land.export did
        cut = made.modifiers.new("Less", "DECIMATE")
        cut.ratio = min(1, made["faces"] / sum(len(p.vertices) - 2 for p in made.data.polygons))
        less = bpy.data.meshes.new_from_object(made.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        count += len(less.polygons)
        made.modifiers.remove(cut)
    near = bpy.data.objects["Near"]
    import bmesh
    own = near.data.copy()
    for mesh, keeps in ((near.data, lambda i, all_: i < all_ - count), (own, lambda i, all_: i >= all_ - count)):
        cut = bmesh.new()
        cut.from_mesh(mesh)
        all_ = len(cut.faces)
        bmesh.ops.delete(cut, geom=[face for i, face in enumerate(cut.faces) if not keeps(i, all_)], context="FACES")
        cut.to_mesh(mesh)
        cut.free()
    places = [corner for corner in own.vertices]
    for corner in places:
        assert any(math.hypot(corner.co.x - made.location.x, corner.co.y - made.location.y) < .85 for made in tables), "not a table"
    things = bpy.data.objects.new("Table", own)
    bpy.context.scene.collection.objects.link(things)
    bpy.ops.object.select_all(action="DESELECT")
    for name in ("GroundLow", "Rim", "Near"):
        if name in bpy.data.objects:
            bpy.data.objects[name].select_set(True)
    things.select_set(True)
    bpy.context.view_layer.objects.active = things
    things.name = own.name = "Tables"
    land.log(f"tables: {len(own.polygons):,} faces, near {len(near.data.polygons):,}")
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "mercury.fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    land.sky_picture()
    land.log("sky")
    made = sheet("Ground", *((2600, 1700) if land.FINE else (1400, 1000)))
    made.data.materials.append(soil())
    MADE.clear()
    gc.collect()
    land.log("ground")
    # The same stones as around the landing place, at other spots
    rocks.BLOCKS, rocks.RIM_BLOCKS = world.BLOCKS[SPOT], []
    rocks.EDGE = (1e6, 1e6)
    cx, cy, size = world.STONY.get(SPOT, (0, -4e4, 5))
    rocks.CRATER, rocks.SIZE, rocks.SMALL = (cx, cy), size, (0, -4e4, 1)
    stones = rocks.chips(10)
    clear = [(0, 1.1, .75), (-.5, 1.1, .7)] + {"Hollows": [(*world.SHADOW_PLACE, world.SHADOW_REACH), (1.1, 1.6, 1.6)], "Pencil": [(*world.SLAB["at"], .85), (0, 0, 1.3)], "Messenger": [(0, 1.8, 1.0)]}.get(SPOT, [])
    clear += [(x, y, .36) for x, y, *_ in world.TABLES.get(SPOT, [])]
    keep = lambda x, y, s: np.all([np.hypot(x - cx, y - cy) > cr + s for cx, cy, cr in clear], 0)
    land.scatter(stones, land.stone("stone"), 900, .035, 1.5, 700, 11, keep=keep)
    rocks.fill(land, (0, 0), stones, land.NEAR)
    for thing in list(bpy.data.objects):  # What the rubble and the gravel put in the way
        x, y = thing.location.x, thing.location.y
        in_view = SPOT == "Messenger" and 2.4 < y < 60 and abs(x) < 3 + y * .45 and max(thing.scale) > .16  # The player looks down on the plain here
        # A stone on the steep side of the black wall would hang in the air
        hangs = SPOT == "Pencil" and thing.name.startswith(("Rock", "Gravel")) and -.45 < float(world.wall_line(np.array([[x]]), np.array([[y]]))[0][0, 0]) < 2.1
        if thing.name.startswith(("Rock", "Gravel")) and (in_view or hangs or any(math.hypot(thing.location.x - cx, thing.location.y - cy) < cr + max(thing.scale) * .6 for cx, cy, cr in clear)):
            if thing in land.NEAR:
                land.NEAR.remove(thing)
            bpy.data.objects.remove(thing)
    if SPOT == "Pencil":
        coal = graphite()
        for thing in bpy.data.objects:
            if thing.name.startswith("Block") and int(thing.data.name[5:].split(".")[0]) in world.DARK_BLOCKS:
                thing.data.materials[0] = coal
        slab()["table"] = True
        props(stones, coal)
    if SPOT in world.TABLES:
        skin = next(thing for thing in bpy.data.objects if thing.name.startswith("Block") and int(thing.data.name[5:].split(".")[0]) not in world.DARK_BLOCKS).data.materials[0]
        for one in world.TABLES[SPOT]:
            table(*one, skin)
        land.NEAR.sort(key=lambda made: bool(made.get("table")))


# --- The sunrise ---------------------------------------------------------------------------------------------------------
# How high the middle of the Sun is in each picture that only shows where it shines, in degrees
HEIGHTS = (-1.9, -1.4, -1., -.65, -.35, -.1, .15, .4, .75, 1.2, 1.8, 2.6, 3.7, 5.2, 7., 9.)
LOWEST, RANGE = -2., 12.  # The game reads them from red: 0 is the lowest, .95 is 9.4 degrees, 1 is sky
NIGHT_LAMP = (-75, 34)    # Starlight, made stronger, from the side. So the land has a shape before the Sun is there


def black_sky(starlight=0.):
    """The stars are no part of the painting here: they turn, so the game draws them."""
    world_ = bpy.context.scene.world
    n = land.Nodes(world_.node_tree)
    seen, back = n.add("ShaderNodeLightPath"), n.add("ShaderNodeBackground")
    back.inputs[0].default_value = (.62, .76, 1, 1)
    n.put(back.inputs[1], n.math("MULTIPLY", n.math("SUBTRACT", 1., seen.outputs["Is Camera Ray"]), starlight))
    n.put(n.add("ShaderNodeOutputWorld").inputs[0], back.outputs[0])


def aim(lamp, yaw, pitch):
    lamp.rotation_mode = "XYZ"
    lamp.rotation_euler = mathutils.Vector(-land.direction(yaw, pitch)).to_track_quat("-Z", "Y").to_euler()


def shoot(name):
    """The same picture as land.shoot, but every strip stays on the disk until all of them are ready. So after an interruption, "paint" goes on
    with the next strip. Strips that do not have to change come from the picture that is there."""
    scene, w, h, strips, margin = bpy.context.scene, WIDTH, WIDTH // 2, 8, 40
    path = os.path.join(OUT, f"_{name}.exr")
    scene.render.filepath = path
    parts = [os.path.join(OUT, f"_{name}_strip{strip + 1}.npy") for strip in range(strips)]
    for strip, part in enumerate(parts):
        if os.path.exists(part) or ONLY and strip + 1 not in ONLY:
            continue
        top, bottom = h * strip // strips, h * (strip + 1) // strips
        first, last = max(0, top - margin), min(h, bottom + margin)
        scene.render.use_border = scene.render.use_crop_to_border = True
        scene.render.border_min_x, scene.render.border_max_x = 0, 1
        scene.render.border_min_y, scene.render.border_max_y = 1 - last / h, 1 - first / h
        bpy.ops.render.render(write_still=True)
        shot = bpy.data.images.load(path)
        data = np.empty(shot.size[0] * shot.size[1] * shot.channels, np.float32)
        shot.pixels.foreach_get(data)
        np.save(part + ".new.npy", data.reshape(shot.size[1], w, -1)[::-1, :, :3][top - first:bottom - first])
        os.replace(part + ".new.npy", part)
        bpy.data.images.remove(shot)
        os.remove(path)
        land.log(f"strip {strip + 1} of {strips}")
    if ONLY:
        with open(os.path.join(OUT, f"{name}.ppm"), "rb") as f:
            before = np.frombuffer(f.read()[-w * h * 3:], np.uint8).reshape(h, w, 3)
    c = np.concatenate([np.load(part) if os.path.exists(part) else np.zeros((h * (strip + 1) // strips - h * strip // strips, w, 3), np.float32) for strip, part in enumerate(parts)])
    # From here on it is the same as in land.shoot
    c = np.maximum(c * land.EXPOSURE, 0)
    c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
    c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
    c = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
    if ONLY:
        for strip in range(strips):
            if strip + 1 not in ONLY:
                c[h * strip // strips:h * (strip + 1) // strips] = before[h * strip // strips:h * (strip + 1) // strips]
    with open(os.path.join(OUT, f"{name}.ppm"), "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        f.write(c.tobytes())
    for part in parts:
        if os.path.exists(part):
            os.remove(part)
    land.log(f"picture {name}")


def raw(width, samples):
    """One picture as numbers, first the top row."""
    scene = bpy.context.scene
    path = os.path.join(OUT, "_raw.exr")
    keep = scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising, scene.render.filepath
    scene.render.use_border = scene.render.use_crop_to_border = False
    scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising, scene.render.filepath = width, width // 2, samples, False, path
    bpy.ops.render.render(write_still=True)
    shot = bpy.data.images.load(path)
    data = np.empty(width * width // 2 * shot.channels, np.float32)
    shot.pixels.foreach_get(data)
    bpy.data.images.remove(shot)
    os.remove(path)
    scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising, scene.render.filepath = keep
    return data.reshape(width // 2, width, -1)[::-1, :, :3].copy()


def facing_sun():
    """White, and as if everything looks straight at the Sun. So only a shadow makes a difference."""
    made = bpy.data.materials.new("Lit")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    skin, way = n.add("ShaderNodeBsdfDiffuse"), n.add("ShaderNodeCombineXYZ")
    skin.inputs["Color"].default_value = (1, 1, 1, 1)
    n.put(skin.inputs["Normal"], way.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], skin.outputs[0])
    return made, way


def when_lit(lamp, width):
    """For every point: how high the Sun is when it starts to shine there. And how much of the light it then gets already: nothing on flat
    ground, and everything on a side that looks at the Sun."""
    scene, layer = bpy.context.scene, bpy.context.view_layer
    lit, way = facing_sun()
    keep = lamp.data.energy, lamp.data.angle, scene.cycles.max_bounces, tuple(lamp.data.color)
    lamp.data.energy, lamp.data.color, scene.cycles.max_bounces = math.pi, (1, 1, 1), 0
    lamp.data.angle = math.radians(1.2)
    layer.material_override = lit
    seen = []
    for high in HEIGHTS:
        aim(lamp, world.SUNRISE_YAW, high)
        for i, v in enumerate(land.direction(world.SUNRISE_YAW, high)):
            way.inputs[i].default_value = float(v)
        seen.append(np.clip(raw(width, 12)[..., 0], 0, 1))
    land.log("where the Sun shines")
    when = np.full(seen[0].shape, HEIGHTS[0], np.float32)
    for k in range(1, len(HEIGHTS)):
        when += (1 - (seen[k] + seen[k - 1]) / 2) * (HEIGHTS[k] - HEIGHTS[k - 1])
    never = seen[-1] < .5
    layer.material_override = None
    # Which way everything looks, down to every grain: from the light that it gets without any shadow
    lamp.data.use_shadow = False
    flat = []
    for high in (.05, world.SUNRISE_HIGH):
        aim(lamp, world.SUNRISE_YAW, high)
        flat.append(raw(width, 16).mean(-1))
    share = np.clip(flat[0] / np.maximum(flat[1], 1e-4), 0, 1)
    lamp.data.use_shadow = True
    lamp.data.energy, lamp.data.angle, scene.cycles.max_bounces = keep[:3]
    lamp.data.color = keep[3]
    aim(lamp, world.SUNRISE_YAW, world.SUNRISE_HIGH)
    # The light in a shadow comes from the land around it, so it comes when that is lit
    near_by = when.copy()
    near_by[never] = 0
    weight = (~never).astype(np.float32)
    for axis in (0, 1):
        for _ in range(2):
            near_by, weight = blur(near_by, width // 90, axis), blur(weight, width // 90, axis)
    when = np.where(never, np.clip(near_by / np.maximum(weight, .02) + 1.2, .5, 6), when)
    return when, np.where(never, 0, share)


def blur(a, reach, axis):
    size = 2 * reach + 1
    wide = np.concatenate([np.take(a, range(-reach - 1, 0), axis, mode="wrap"), a, np.take(a, range(reach), axis, mode="wrap")], axis) if axis == 1 else np.concatenate([np.repeat(a[:1], reach + 1, 0), a, np.repeat(a[-1:], reach, 0)], 0)
    total = np.cumsum(wide, axis, dtype=np.float64)
    return ((np.take(total, range(size, total.shape[axis]), axis) - np.take(total, range(0, total.shape[axis] - size), axis)) / size).astype(np.float32)


def morning(name, lamp):
    """What the game needs to let the Sun come up, next to the painting with the Sun as high as it gets: OUT/NAME_morning.png, with in red how
    high the Sun is when it starts to shine there, in green how much of its light is there at once, and in blue how light it is at night."""
    path = os.path.join(OUT, name + "_morning.npz")
    if os.path.exists(path):
        return
    width = min(4096, WIDTH)
    sky = bpy.context.scene.render
    sky.film_transparent, sky.image_settings.color_mode = True, "RGBA"
    keep = sky.filepath
    when, share = when_lit(lamp, width)
    # Where there is sky
    layer = bpy.context.view_layer
    glow = bpy.data.materials.new("Glow")
    glow.use_nodes = True
    n = land.Nodes(glow.node_tree)
    shine = n.add("ShaderNodeEmission")
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shine.outputs[0])
    layer.material_override = glow
    solid = raw(width, 8)[..., 0]
    layer.material_override = None
    sky.film_transparent, sky.image_settings.color_mode = False, "RGB"
    # The night
    old = lamp.data.energy, lamp.data.angle, tuple(lamp.data.color)
    lamp.data.energy, lamp.data.angle, lamp.data.color = .34, math.radians(14), (1, 1, 1)
    aim(lamp, *NIGHT_LAMP)
    black_sky(.012)
    bpy.context.scene.cycles.use_denoising = True
    fine, wide = land.FINE, land.WIDTH
    land.WIDTH, land.FINE = width, width >= 4096
    sky.resolution_x, sky.resolution_y = width, width // 2
    before = land.EXPOSURE
    land.EXPOSURE = 1.
    land.shoot(name + "_night")
    land.WIDTH, land.FINE, land.EXPOSURE = wide, fine, before
    sky.resolution_x, sky.resolution_y = wide, wide // 2
    lamp.data.energy, lamp.data.angle, lamp.data.color = old
    aim(lamp, world.SUNRISE_YAW, world.SUNRISE_HIGH)
    black_sky(.0004)
    np.savez_compressed(path, when=when.astype(np.float16), share=share.astype(np.float16), solid=solid.astype(np.float16))
    land.log("morning " + name)


def paint():
    names = {"near": f"{SPOT}_near", "far": f"{SPOT}_far"}
    lamp = next(made for made in bpy.context.scene.objects if made.type == "LIGHT")
    if SPOT == "Sunrise":
        black_sky(.0004)
    for made in land.NEAR:
        made.visible_camera = False
    for kind in ("far", "near"):
        if kind == "near":
            for made in land.NEAR:
                made.visible_camera = True
        done = os.path.join(OUT, f"_{names[kind]}.redone")
        if not os.path.exists(done if ONLY else os.path.join(OUT, names[kind] + ".ppm")):
            (shoot if land.FINE else land.shoot)(names[kind])
            if ONLY:
                open(done, "w").close()
        if SPOT == "Sunrise":
            morning(names[kind], lamp)


def main():
    if "paint" in ARGS:
        bpy.ops.wm.open_mainfile(filepath=LAND)
        land.NEAR[:] = [made for made in bpy.context.scene.objects if made.get("near")]
        less_memory.reserve()
        land.camera()
        bpy.context.scene.cycles.use_auto_tile = False
        paint()
        return
    build()
    if QUICK or CROP:
        less_memory.reserve()
    land.camera()
    if QUICK or CROP:
        if CROP:
            frame = bpy.context.scene.render
            frame.use_border = frame.use_crop_to_border = True
            frame.border_min_x, frame.border_max_x, frame.border_min_y, frame.border_max_y = CROP
        if SPOT == "Sunrise" and "morning" in ARGS:
            for end in ("_far.ppm", "_near.ppm", "_far_morning.npz", "_near_morning.npz"):
                if os.path.exists(os.path.join(OUT, SPOT + end)):
                    os.remove(os.path.join(OUT, SPOT + end))
            paint()
            return
        land.shoot(f"{SPOT}_near")
        return
    land.export()
    own_mesh_for_tables()
    for end in (".fbx", ".glb", "_distance.npz"):
        os.replace(os.path.join(OUT, "mercury" + end), os.path.join(OUT, SPOT + end))
    if SAMPLES == 0:  # Only the shapes
        return
    for low in ("GroundLow", "Rim", "Near", "Tables"):
        if low in bpy.data.objects:
            bpy.data.objects[low].hide_render = True
    for made in land.NEAR:
        made["near"] = True
    bpy.data.objects.remove(bpy.context.scene.camera)
    bpy.ops.wm.save_as_mainfile(filepath=LAND, compress=True)
    land.log("the land is ready to paint")


LAND = os.path.join(OUT, f"_land_{SPOT}.blend")
main()
