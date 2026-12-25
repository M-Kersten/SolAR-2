"""Paints Gale crater for the Mars trip. The shape of the land comes from gale.py, the rocks and stones from build_stones.py.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_gale.py -- JOB SIZE SAMPLES WORK
JOB   base, stream, downstream, lake   14 x 14 m around a stop, seen from straight above
      parachute, iron, devil, lookout  the same around the places on the side
      map, far                         160 x 160 m and 2 x 2 km, seen from straight above
      sky, evening                     everything further away than a kilometre, all around (evening = the low blue Sun at the end)
      buttes                           the skins and the light shapes of the table mountains
      tower                            the same for the one that the player can stand on, and it is much sharper
WORK must have rocks.glb, stones.glb, parachute.npz and sights.npz. The real rocks and stones cast shadows here, but the page draws them itself."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import Nodes, bumps, cycles, gale, log, make, material, only, pixels, rgb, save  # noqa: E402,F401

JOB, SIZE, SAMPLES, WORK = sys.argv[sys.argv.index("--") + 1:][:4]
SIZE, SAMPLES = int(SIZE), int(SAMPLES)
EVENING = JOB == "evening"
SUN = (-62, 5.2, .35) if EVENING else gale.SUN
HAZE, EXPOSURE = 12000., 1.7
smooth, fbm, grad, fbm_near = gale.smooth, gale.fbm, gale.grad, gale.fbm_near
BUTTES = (  # x, y, half width, half length, height, turn, seed. The first four stand in the old lake
    (-128, 176, 17, 12, 17, .3, 1), (-214, 236, 15, 21, 19, 1.1, 2), (-66, 262, 24, 15, 20, -.4, 3), (-318, 214, 18, 14, 17, .5, 6), (88, 236, 19, 15, 19, .1, 5), (196, 128, 17, 21, 16, .7, 4))
SKY = None


def direction(yaw, pitch):
    yaw, pitch = math.radians(yaw), math.radians(pitch)
    return np.array([math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)])


def sky_picture():
    """Dust makes the sky brown, and blue around the low Sun. The same as in Docs/Planets/source/build_land.py."""
    global SKY
    w, h = (4096, 2048) if JOB in ("sky", "evening") else (1024, 512)
    yaw, pitch = np.meshgrid(((np.arange(w) + .5) / w - .5) * 2 * np.pi, (.5 - (np.arange(h) + .5) / h) * np.pi)
    d = np.stack([np.sin(yaw) * np.cos(pitch), np.cos(yaw) * np.cos(pitch), np.sin(pitch)], -1)
    up, turn = np.degrees(pitch), np.degrees(np.arccos(np.clip(d @ direction(*SUN[:2]), -1, 1)))
    mix = lambda a, b, t: np.asarray(a) + (np.asarray(b) - np.asarray(a)) * np.clip(t, 0, 1)[..., None]
    if EVENING:
        c = mix(rgb("8f6a58"), rgb("5f4a48"), smooth(-1, 24, up))
        c = mix(c, rgb("2b2630"), smooth(14, 85, up)) * .50
    else:
        c = mix(rgb("b98a66"), rgb("8d6448"), smooth(-1, 28, up))
        c = mix(c, rgb("4a3529"), smooth(18, 85, up)) * .62
    away = np.sqrt((turn / 1.0) ** 2 + (np.maximum(0, SUN[1] - up) * .35) ** 2)
    c = mix(c, np.array(rgb("7fb0d6" if EVENING else "8fb4cc")) * 1.05, np.exp(-(away / (36 if EVENING else 23)) ** 1.35) * .9)
    c = mix(c, np.array(rgb("cfe3ee")) * 1.45, np.exp(-(away / 7.5) ** 1.2) * .85)
    c = c + np.array([.9, .97, 1.])[None, None] * (3.0 * np.exp(-turn / .55) + 26 * smooth(SUN[2] / 2 + .05, SUN[2] / 2 - .05, turn))[..., None]
    _far = lambda x, y, *a, **k: fbm(x, y, *a, **k)
    thin = _far(d[..., 0] / (np.abs(d[..., 2]) + .12), d[..., 1] / (np.abs(d[..., 2]) + .12) * 4, 1.4, 6, .6, seed=3)
    c = c * (1 + .10 * thin * smooth(4, 16, up))[..., None]
    light = np.cos(pitch)[..., None] * c * (np.pi / h) * (2 * np.pi / w) * (turn > 1)[..., None]
    log(f"light of the sky on flat ground {(light * np.maximum(0, d[..., 2])[..., None]).sum((0, 1)).round(3)}")
    picture = bpy.data.images.new("Sky", w, h, alpha=False, float_buffer=True)
    picture.colorspace_settings.name = "Linear Rec.709"
    out = np.ones((h, w, 4), np.float32)
    out[..., :3] = np.roll(c[::-1], -w // 4, 1)  # Blender puts "right" in the middle of a picture of the sky, and we put "ahead" there
    picture.pixels.foreach_set(out.ravel())
    picture.pack()
    SKY = picture
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    n = Nodes(world.node_tree)
    env, back = n.add("ShaderNodeTexEnvironment", image=picture), n.add("ShaderNodeBackground")
    n.put(back.inputs[0], env.outputs[0])
    n.put(n.add("ShaderNodeOutputWorld").inputs[0], back.outputs[0])
    lamp = bpy.data.lights.new("Sun", "SUN")
    lamp.energy, lamp.color, lamp.angle = (2.6, (.86, .92, 1.), math.radians(.35)) if EVENING else (4.4, (1, .90, .80), math.radians(SUN[2]))
    made = bpy.data.objects.new("Sun", lamp)
    made.rotation_euler = Vector(-direction(*SUN[:2])).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(made)


def through_air(n, last):
    """Only for the far view: air takes the colour of the sky behind it."""
    ray = n.add("ShaderNodeLightPath")
    amount = n.math("SUBTRACT", 1., n.math("EXPONENT", n.math("DIVIDE", ray.outputs["Ray Length"], -HAZE)))
    amount = n.math("MULTIPLY", amount, ray.outputs["Is Camera Ray"])
    split, join = n.add("ShaderNodeSeparateXYZ"), n.add("ShaderNodeCombineXYZ")
    n.put(split.inputs[0], n.add("ShaderNodeNewGeometry").outputs["Incoming"])
    for i in (0, 1):
        n.put(join.inputs[i], n.math("MULTIPLY", split.outputs[i], -1.))
    n.put(join.inputs[2], n.math("MAXIMUM", n.math("MULTIPLY", split.outputs[2], -1.), .015))
    air = n.add("ShaderNodeTexEnvironment", image=SKY)
    n.put(air.inputs[0], join.outputs[0])
    shine, blend = n.add("ShaderNodeEmission"), n.add("ShaderNodeMixShader")
    n.put(shine.inputs[0], air.outputs[0])
    n.put(blend.inputs[0], amount)
    n.put(blend.inputs[1], last)
    n.put(blend.inputs[2], shine.outputs[0])
    return blend.outputs[0]


def soil(air=False):
    made, n = material("Ground")
    p, gravel, mud, sandy, high = n.place(), n.number("gravel"), n.number("mud"), n.number("sand"), n.number("high")
    grit, dirt, wide = n.noise(p, 70, 8, .68), n.noise(p, 5.5, 8, .6), n.noise(p, .21, 8, .6)
    sand = n.mix(n.step(wide, .3, .7), rgb("8a5236"), rgb("a96a45"))
    rock = n.mix(n.step(n.noise(p, 1.7, 8, .6), .3, .7), rgb("9c7355"), rgb("c39a75"))
    c = n.mix(n.step(n.math("ADD", sandy, n.math("MULTIPLY", n.math("SUBTRACT", dirt, .5), .9)), .3, .7), rock, sand)
    stones = n.mix(n.step(n.noise(p, 38, 5, .7), .35, .65), rgb("62544c"), rgb("9f8f81"))  # The bed: small stones, with red dust blown over them
    stones = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .9, 7, .6), .45, .7), .75), stones, rgb("9a6345"))
    c = n.mix(gravel, c, stones)
    clay = n.mix(n.step(n.noise(p, .8, 8, .6), .3, .7), rgb("a48670"), rgb("cdb8a3"))
    clay = n.mix(n.math("MULTIPLY", n.step(n.noise(p, .23, 7, .6), .48, .68), .6), clay, rgb("a5694a"))
    c = n.mix(mud, c, clay)
    c = n.mix(n.math("MULTIPLY", n.number("track"), .62), c, rgb("5b392a"))  # The wheels pushed the light dust away
    c = n.mix(n.math("MULTIPLY", n.step(grit, .57, .72), .5), c, rgb("5a3322"))
    if air:
        lines = n.noise(p, .012, 7, .62, (.12, .12, 1.))  # The rock of Mount Sharp lies in layers
        c = n.mix(n.step(high, .012, .06), c, n.mix(n.step(lines, .4, .62), rgb("7f5339"), rgb("b98d68")))
    skin = n.add("ShaderNodeBsdfPrincipled")
    n.put(skin.inputs["Base Color"], c)
    skin.inputs["Roughness"].default_value, skin.inputs["Specular IOR Level"].default_value = .93, .08
    n.put(skin.inputs["Normal"], n.bump(n.math("ADD", grit, n.math("MULTIPLY", dirt, .8)), .011))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], through_air(n, skin.outputs[0]) if air else skin.outputs[0])
    return made


def land(x, y, small=True):
    if JOB != "lookout":
        return gale.height(x, y, small)
    detail, sand = gale.cap_detail(x, y)
    return gale.cap(x, y, 0)[0] + detail, 0 * sand, 0 * sand, sand


def plate(name, x0, y0, x1, y1, step, hole=None, small=True):
    xs, ys = np.arange(x0, x1 + step / 2, step), np.arange(y0, y1 + step / 2, step)
    x, y = np.meshgrid(xs, ys)
    parts = [land(x[i:i + 200], y[i:i + 200], small) for i in range(0, len(ys), 200)]
    z, gravel, mud, sand = (np.vstack([p[k] for p in parts]) for k in range(4))
    keep = None
    if hole:
        cx, cy = (x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2
        keep = ~((cx > hole[0]) & (cx < hole[2]) & (cy > hole[1]) & (cy < hole[3]))
    i, j = np.meshgrid(np.arange(len(ys) - 1), np.arange(len(xs) - 1), indexing="ij")
    n = len(xs)
    quads = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1)
    quads = quads[keep] if keep is not None else quads.reshape(-1, 4)
    made = make(name, np.stack([x, y, z], -1).reshape(-1, 3), quads, {"gravel": gravel, "mud": mud, "sand": sand, "high": 0 * z, "track": gale.tracks(x, y) if small and JOB != "lookout" else 0 * z})
    made.data.materials.append(SOIL)
    log(f"{name}: {len(quads)} squares")
    return made


def load(what):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{WORK}/{what}.glb")
    return sorted((o for o in set(bpy.data.objects) - before if o.type == "MESH"), key=lambda o: o.name)


def field():
    """Rocks and stones: their shadows only."""
    grey, n = material("Grey")
    n.finish(rgb("8a6a58"), .9)
    shapes = load("rocks")
    order = [next(o for o in shapes if o.name.startswith(k)) for k in [f"sharp_{i}" for i in range(5)] + [f"round_{i}" for i in range(4)]]
    for one in shapes:
        one.data.materials.clear()
        one.data.materials.append(grey)
        one.hide_render = True
    group = bpy.data.collections.new("Rocks")
    bpy.context.scene.collection.children.link(group)
    for x, y, z, s, turn, tip, shape, _ in gale.rocks():
        made = bpy.data.objects.new("Rock", order[int(shape)].data)
        made.location, made.rotation_euler, made.scale, made.visible_camera = (x, y, z), (0, tip, turn), (s, s, s), False
        group.objects.link(made)
    grey_things(grey)
    for one in load("stones"):
        stop, i = one.name.rsplit("_", 1)[0], int(one.name.rsplit("_", 1)[1][0])
        x, y = gale.spot(stop, *gale.STONES[i])
        one.data.materials.clear()
        one.data.materials.append(grey)
        one.rotation_mode = "XYZ"
        one.location, one.rotation_euler, one.visible_camera = (x, y, gale.at(x, y)), (0, 0, -math.radians(gale.STOPS[stop][2] + gale.STONES[i][0])), False
    return order


def grey_things(grey):
    """The parachute with its rocks, the shell, the iron, and the balanced rock on the lookout. Shadows only, just like the rocks."""
    cloth = bpy.data.materials.new("Cloth")
    cloth.use_nodes = True
    n = Nodes(cloth.node_tree)
    back, front, both = n.add("ShaderNodeBsdfTranslucent"), n.add("ShaderNodeBsdfDiffuse"), n.add("ShaderNodeAddShader")
    n.put(back.inputs[0], [.42, .20, .10])
    n.put(front.inputs[0], [.4, .25, .16])
    n.put(both.inputs[0], back.outputs[0])
    n.put(both.inputs[1], front.outputs[0])
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], both.outputs[0])
    chute, sights = np.load(f"{WORK}/parachute.npz"), np.load(f"{WORK}/sights.npz")
    foot = np.array([*gale.PARACHUTE, gale.at(*gale.PARACHUTE)])
    todo = [("Chute", chute["rest"] + foot, chute["quads"], cloth)] + [(f"Under{i}", chute[f"rock{i}_p"] + foot, chute[f"rock{i}_f"], grey) for i in range(3)]
    todo.append(("Iron", sights["Iron_p"] + [*gale.IRON, gale.at(*gale.IRON) - .08], sights["Iron_f"], grey))
    todo.append(("Shell", gale.leaning(sights["Shell_p"]), sights["Shell_f"], grey))
    for name, points, faces, look in todo:
        made = make(name, points, faces)
        made.data.materials.append(look)
        made.visible_camera = False


def pebbles(order, x0, y0, wide, count):
    """Small stones that are part of the picture."""
    rng = np.random.default_rng(int(abs(x0 * 7 + y0 * 13)) + 3)
    x, y = x0 + rng.random(count) * wide, y0 + rng.random(count) * wide
    z, gravel, mud, sand = land(x[None], y[None])
    skins = []
    for tone in ("6d6056", "8f8073", "7e513c", "a88e78", "57493f"):
        made, n = material(tone)
        n.finish(n.mix(n.step(n.upward(), .5, 1.), rgb(tone), n.mix(.4, rgb(tone), rgb("a4684a"))), .9)
        skins.append(made)
    group = bpy.data.collections.new("Pebbles")
    bpy.context.scene.collection.children.link(group)
    shapes = {}
    for k, one in enumerate(order):
        for t, tone in enumerate(skins):
            shapes[k, t] = one.data.copy()
            shapes[k, t].materials.clear()
            shapes[k, t].materials.append(tone)
    made = 0
    for i in range(count):
        bed = gravel[0, i] > .5
        if not bed and rng.random() > (.03 if mud[0, i] > .5 else .16):
            continue
        s = min(.045, .007 * (1 - rng.random()) ** -.62)
        one = bpy.data.objects.new("Pebble", shapes[int(rng.integers(5, 9)) if bed else int(rng.integers(0, 5)), int(rng.integers(5))])
        one.location, one.rotation_euler, one.scale = (x[i], y[i], z[0, i] + s * .2), (rng.normal(0, .3), rng.normal(0, .3), rng.uniform(0, 6.3)), (s, s, s)
        group.objects.link(one)
        made += 1
    log(f"{made} pebbles")


def butte(x, y, wide, long, high, turn, seed, turns=1200, rows=360, pick=None, levels=(np.linspace(0, .15, 5), np.linspace(.15, .68, 15), np.linspace(.68, 1, 7))):
    """A table mountain: a flat cap, a wall of thin layers and a slope of rubble."""
    flat = lambda *a, **k: fbm_near(*a, **k)
    angle, t = np.arange(turns) / turns * 2 * np.pi, np.linspace(0, 1, rows)
    a, tt = np.meshgrid(angle, t)
    ca, sa = np.cos(a), np.sin(a)
    shape = 1 + .32 * flat(ca * 2 + seed * 9, sa * 2, 1.3, 4, seed=seed) + .10 * flat(ca * 9 + seed, sa * 9, 1.2, 4, seed=seed + 1)
    top, wall, slope = tt < .15, (tt >= .15) & (tt < .68), tt >= .68
    out = np.where(top, tt / .15 * .62, np.where(wall, .62 + (tt - .15) / .53 * .10, .72 + (np.maximum(0, tt - .68) / .32) ** 1.2 * .82))
    z = np.where(top, 1 - .03 * (tt / .15) ** 6, np.where(wall, .97 - (tt - .15) / .53 * .60, .37 * (1 - np.maximum(0, tt - .68) / .32) ** 1.35 - .03))
    zz = z * high
    tilt = zz + .03 * ca * wide + .25 * flat(ca * 5 + seed, sa * 5, 1.0, 3, seed=seed + 3)
    ledge = grad(tilt / 1.7, np.full(tilt.shape, seed * 1.0), 3) * .55 + grad(tilt / .62, np.full(tilt.shape, 7.0 + seed), 5) * .34 + grad(tilt / .24, np.full(tilt.shape, 3.0 + seed), 8) * .15
    gully = flat(ca * 6 + seed * 3 + zz * .012, sa * 6, 1.5, 5, .46, True, seed=seed + 4)
    on = np.where(wall, 1., np.where(top, smooth(.1, .15, tt), smooth(1, .68, tt) * .35))
    push = on * (1.1 * ledge + 2.6 * gully + .8 * flat(ca * 16 + seed, zz * .5 + sa * 16, 1.4, 5, .5, seed=seed + 6))
    metres = out * shape
    px, py = ca * (metres * wide + push), sa * (metres * long + push)
    zz = zz + np.where(slope, .5 * flat(px / 2, py / 2, 1.4, 5, .6, seed=seed + 7), 0) + np.where(top, .28 * flat(px / 2, py / 2, 2.6, 5, .6, seed=seed + 8), 0)
    gx, gy = x + px * math.cos(turn) - py * math.sin(turn), y + px * math.sin(turn) + py * math.cos(turn)
    points = np.stack([gx, gy, zz + gale.at(x, y) - .5], -1)
    rows_, cols = np.arange(rows), np.arange(turns)
    if pick:
        rows_, cols = np.unique((np.concatenate(levels) * (rows - 1)).round().astype(int)), np.arange(0, turns, pick)
        points = points[rows_][:, cols]
    r, c = len(rows_), len(cols)
    i, j = np.meshgrid(np.arange(r - 1), np.arange(c), indexing="ij")
    k = (j + 1) % c
    quads = np.stack([i * c + j, (i + 1) * c + j, (i + 1) * c + k, i * c + k], -1).reshape(-1, 4)
    v, u = 1 - rows_ / (rows - 1), np.append(cols, turns) / turns
    uv = np.stack([np.stack([u[j], v[i]], -1), np.stack([u[j], v[i + 1]], -1), np.stack([u[j + 1], v[i + 1]], -1), np.stack([u[j + 1], v[i]], -1)], 2).reshape(-1, 2)
    made = make(f"Butte{seed}", points.reshape(-1, 3), quads)
    made.data.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel())
    return made


def butte_skin():
    made, n = material("Butte")
    p = n.place()
    grit, dirt = n.noise(p, 4.5, 9, .68), n.noise(p, .4, 8, .62)
    lines = n.noise(p, .5, 6, .7, (.05, .08, 5.5))
    c = n.mix(n.step(lines, .38, .62), rgb("80492f"), rgb("c08c63"))
    c = n.mix(n.math("MULTIPLY", n.step(dirt, .45, .75), .4), c, rgb("5d3424"))
    c = n.mix(n.step(n.math("ADD", n.upward(), n.math("MULTIPLY", dirt, .35)), .78, 1.0), c, rgb("a26543"))
    n.finish(c, .95, n.bump(lines, .2, n.bump(grit, .1)))
    return made


def tone(c):
    """Bright parts bend softly to white. The page does the same with the things that it lights itself."""
    c = np.maximum(c * EXPOSURE, 0)
    return np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))


def shoot(name):
    scene = bpy.context.scene
    scene.render.image_settings.file_format, scene.render.image_settings.color_depth = "OPEN_EXR", "16"
    scene.render.filepath = path = f"{WORK}/_{name}.exr"
    bpy.ops.render.render(write_still=True)
    save(f"{WORK}/{name}.ppm", tone(pixels(bpy.data.images.load(path))))
    os.remove(path)


def from_above(x, y, wide):
    scene = bpy.context.scene
    lens = bpy.data.cameras.new("Above")
    lens.type, lens.ortho_scale, lens.clip_end = "ORTHO", wide, 3000
    made = bpy.data.objects.new("Above", lens)
    made.location = (x, y, 900)
    scene.collection.objects.link(made)
    scene.camera = made
    scene.render.resolution_x = scene.render.resolution_y = SIZE


def distant():
    """Mount Sharp and the wall of the crater, turned so that the mountain stands behind the lake."""
    turns, rows = 2200, 1000
    ring = np.exp(np.linspace(math.log(30), math.log(42000), rows))
    a = np.arange(turns) / turns * 2 * np.pi
    x, y = np.outer(ring, np.sin(a)), 40 + np.outer(ring, np.cos(a))
    parts = [gale.ground(x[i:i + 100], y[i:i + 100], False) for i in range(0, rows, 100)]
    z, gravel, mud, sand = (np.vstack([p[k] for p in parts]) for k in range(4))
    away, t = np.hypot(x, y - 40), math.radians(22)
    u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
    rise = smooth(3500, 24000, v + .25 * u)
    z = z + rise ** 1.15 * 5000 * np.exp(-((u + 1500) / 17000) ** 2) * (1 + .22 * fbm(u, v, 6500, 7, .56, True, seed=10)) + 260 * fbm(u, v, 2300, 7, .56, True, seed=11) * smooth(3500, 9500, away) * (rise > 0)
    z = z + smooth(26000, 38000, away) * smooth(3000, -9000, v) * 1900 * (1 + .3 * fbm(u, v, 7000, 6, .55, True, seed=12)) - away ** 2 / (2 * 3.39e6)
    made = make("Distant", np.stack([x, y, z], -1).reshape(-1, 3), np.stack([(i := np.arange((rows - 1) * turns)), i - i % turns + (i + 1) % turns, i - i % turns + (i + 1) % turns + turns, i + turns], -1),
                {"gravel": gravel, "mud": mud, "sand": sand, "high": np.clip(z / 5000, 0, 1)})
    made.data.materials.append(soil(True))
    log("distant land")
    scene = bpy.context.scene
    lens = bpy.data.cameras.new("Eye")
    lens.type = "PANO"
    lens.panorama_type = "EQUIRECTANGULAR"
    lens.clip_start, lens.clip_end = .02, 100000
    eye = bpy.data.objects.new("Eye", lens)
    eye.location, eye.rotation_euler = (0, 40, 2.6), (math.radians(90), 0, 0)
    scene.collection.objects.link(eye)
    scene.camera = eye
    scene.render.resolution_x, scene.render.resolution_y = SIZE, SIZE // 2


bpy.ops.wm.read_factory_settings(use_empty=True)
sky_picture()
SOIL = soil()
if JOB in gale.PLACES:
    cx, cy = gale.corner(JOB)
    wide = gale.WIDE.get(JOB, gale.PATCH)
    plate("Near", cx - .2, cy - .2, cx + wide + .2, cy + wide + .2, .0095 * wide / gale.PATCH)
    if JOB != "lookout":
        plate("Around", cx - 66, cy - 66, cx + 80, cy + 80, .25, (cx, cy, cx + wide, cy + wide), False)
    pebbles(field(), cx, cy, wide, 15000)
    from_above(cx + wide / 2, cy + wide / 2, wide)
elif JOB == "map":
    (mx, my), half = gale.MIDDLE, gale.HALF
    plate("Map", mx - half - 1, my - half - 1, mx + half + 1, my + half + 1, .08)
    pebbles(field(), mx - half, my - half, 2 * half, 9000)
    butte(*gale.LOOKOUT).data.materials.append(butte_skin())
    from_above(mx, my, 2 * half)
elif JOB == "far":
    mx, my = gale.MIDDLE
    plate("Far", mx - 1000, my - 1000, mx + 1000, my + 1000, 1.25, None, False)
    for spec in (*BUTTES, gale.LOOKOUT):
        one = butte(*spec, 300, 120)
        one.data.materials.append(SOIL)
        one.visible_camera = False
    from_above(mx, my, 2000)
elif JOB in ("sky", "evening"):
    distant()
if JOB == "tower":
    cycles(SAMPLES)
    bpy.context.scene.cycles.use_denoising = False
    mx, my = gale.LOOKOUT[:2]
    plate("Around", mx - 90, my - 70, mx + 60, my + 70, .5, None, False)
    skin = butte_skin()
    picture = bpy.data.images.new("Tower", SIZE, SIZE // 2, alpha=False, float_buffer=True)
    aim = skin.node_tree.nodes.new("ShaderNodeTexImage")
    aim.image = picture
    skin.node_tree.nodes.active = aim
    heavy = butte(*gale.LOOKOUT, 2400, 900)
    heavy.data.materials.append(skin)
    only(heavy)
    bpy.ops.object.bake(type="COMBINED", use_clear=False, margin=8)
    save(f"{WORK}/tower.ppm", tone(pixels(picture)))
    # The top gets the picture from above, and the wall the skin. They have the same points where they meet
    out = {}
    for name, levels in (("wall", (np.linspace(.15, .68, 19), np.linspace(.68, 1, 7))), ("fine", (np.linspace(0, .15, 30),)), ("coarse", (np.linspace(0, .15, 4),))):
        light = butte(*gale.LOOKOUT, 1200, 1201, 8, levels)
        mesh = light.data
        mesh.calc_loop_triangles()
        p, uv = np.empty(len(mesh.vertices) * 3, np.float32), np.empty(len(mesh.loops) * 2, np.float32)
        mesh.vertices.foreach_get("co", p)
        mesh.uv_layers[0].data.foreach_get("uv", uv)
        corners = np.array([t.loops[:] for t in mesh.loop_triangles]).ravel()
        out |= {f"{name}_p": p.reshape(-1, 3), f"{name}_f": np.array([t.vertices[:] for t in mesh.loop_triangles]), f"{name}_u": uv.reshape(-1, 2)[corners]}
        log(f"{name}: {len(mesh.loop_triangles)} triangles, from {p.reshape(-1, 3).min(0).round(1)} to {p.reshape(-1, 3).max(0).round(1)}")
    np.savez(f"{WORK}/tower.npz", **out)
elif JOB == "buttes":
    scene = bpy.context.scene
    cycles(SAMPLES)
    scene.cycles.use_denoising = False
    plate("Far", -420, 60, 320, 380, 2., None, False)
    skin, lights = butte_skin(), []
    picture = bpy.data.images.new("Buttes", SIZE, SIZE // 2, alpha=False, float_buffer=True)
    aim = skin.node_tree.nodes.new("ShaderNodeTexImage")
    aim.image = picture
    skin.node_tree.nodes.active = aim
    for i, spec in enumerate(BUTTES):
        cell = lambda uv: (uv * (.996, .985) + (.002, .0075) + (i % 2, 2 - i // 2)) / (2, 3)
        heavy, light = butte(*spec), butte(*spec, pick=16)
        heavy.data.materials.append(skin)
        for one in (heavy, light):
            layer = one.data.uv_layers[0].data
            uv = np.empty(len(layer) * 2, np.float32)
            layer.foreach_get("uv", uv)
            layer.foreach_set("uv", cell(uv.reshape(-1, 2)).astype(np.float32).ravel())
        light.hide_render = True
        light.name = f"butte_{i}"
        only(heavy)
        bpy.ops.object.bake(type="COMBINED", use_clear=False, margin=8)
        lights.append(light)
        log(f"butte {i}: light {len(light.data.polygons) * 2}")
    save(f"{WORK}/buttes.ppm", tone(pixels(picture)))
    from studio import export
    export(f"{WORK}/buttes.glb", lights, False)
else:
    cycles(SAMPLES)
    bpy.context.scene.cycles.use_auto_tile = SIZE > 3072  # Tiles go through the disk
    shoot(f"ground_{JOB}" if JOB not in ("sky", "evening") else JOB)
log("done")
