"""Paints the extra places on Earth where the deck can sail to, each from the eyes of the player, and makes the simple shapes to lay the
paintings over.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_stops.py -- STOP WIDTH SAMPLES OUT [quick] [crop=.4,.6,.2,.4]
STOP is Moon, Lights, Sea or Dish. It writes OUT/STOP_far.ppm, OUT/STOP_near.ppm and OUT/STOP.fbx, like build_land.py of the planets, whose
tools it uses. Also OUT/STOP_glow.ppm, the light that moves in the game (as a square root, which leaves more steps for faint light):
   Lights  red = the northern lights ahead, green = the northern lights overhead
   Sea     red, green and blue = the sunlight on the bottom at three moments, that fade into each other
and OUT/STOP_open.ppm for Lights and Dish: white where you see the sky, so that the stars set behind the hills.
The deck stands on the ground, so the ground is BELOW metres lower than its floor. It is only in the picture as a shadow."""
import importlib
import math
import os
import random
import sys
import types

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:]
STOP, WIDTH, SAMPLES, OUT = ARGS[0], int(ARGS[1]), int(ARGS[2]), ARGS[3]
QUICK = "quick" in ARGS
CROP = next(([float(v) for v in a[5:].split(",")] for a in ARGS if a.startswith("crop=")), None)  # Left, right, bottom and top, from 0 to 1
PLACE = "mercury" if STOP == "Moon" else "mars"  # Whose tools: only Mercury has craters and no air
sys.argv = [*sys.argv[:sys.argv.index("--") + 1], PLACE, str(WIDTH), str(SAMPLES), OUT]
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.environ.get("SOLAR_PLANETS", os.path.join(HERE, "..", "..", "..", "Planets", "source"))]
import build_land as land  # noqa: E402
import build_meadow as meadow  # noqa: E402

rgb, smooth, fbm, Nodes = land.rgb, land.smooth, land.fbm, land.Nodes
BELOW, EYE = meadow.BELOW, land.EYE
FINE = land.FINE
r = random.Random(17)
rng = np.random.default_rng(23)
MADE = {}  # What the ground is made of, for the last sheet


# --- Tools ---------------------------------------------------------------------------------------------------------
def paint(name, make):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    make(Nodes(made.node_tree))
    return made


def skin(code, other=None, rough=.85, scale=6., metal=0., bump=0., shine=.25):
    """A plain material with two colours in clouds."""
    def make(n):
        cloud = n.noise(n.local(), scale, 6, .62)
        p = n.add("ShaderNodeBsdfPrincipled")
        n.put(p.inputs["Base Color"], n.mix(n.step(cloud, .3, .7), rgb(code), rgb(other or code)))
        p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value, p.inputs["Specular IOR Level"].default_value = rough, metal, shine
        if bump:
            n.put(p.inputs["Normal"], n.bump(n.noise(n.local(), scale * 5, 5, .6), bump))
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, p.outputs[0]))
    return make


def glowing(code, power):
    def make(n):
        lit = n.add("ShaderNodeEmission")
        n.put(lit.inputs[0], rgb(code))
        lit.inputs[1].default_value = power
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, lit.outputs[0]))
    return make


def group(name):
    made = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(made)
    return made


def put(name, mesh, at=(0, 0, 0), turn=0., size=1., into=None, near=False):
    made = bpy.data.objects.new(name, mesh)
    made.location, made.scale = at, (size,) * 3 if np.isscalar(size) else size
    made.rotation_euler = turn if hasattr(turn, "__len__") else (0, 0, turn)
    (into or bpy.context.scene.collection).objects.link(made)
    if near:
        land.NEAR.append(made)
    return made


def level(x, y):
    return land.ground(np.atleast_2d(np.asarray(x, float)), np.atleast_2d(np.asarray(y, float)))[0][0]


def at(yaw, away, up=0.):
    x, y = away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))
    return Vector((x, y, float(level(x, y)[0]) + up))


def tube(points, wide, n=8, close=False):
    """A pipe along a row of points. wide = one radius, or one for every point."""
    points = [Vector(p) for p in points]
    rings, last = [], None
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        along = (b - a).normalized()
        side = (last - along * last.dot(along)) if last else along.orthogonal()
        last = side.normalized()
        w = wide if np.isscalar(wide) else wide[i]
        up = along.cross(last)
        rings.append([p + (last * math.cos(k / n * 6.2832) + up * math.sin(k / n * 6.2832)) * w for k in range(n)])
    quads = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(points) - 1) for k in range(n)]
    if close:
        quads += [tuple(range(n))[::-1], tuple((len(points) - 1) * n + k for k in range(n))]
    return [p for ring in rings for p in ring], quads


def lathe(rows, n=32, middle=(0, 0, 0)):
    """A round shape: rows of (radius, height)."""
    points = [(middle[0] + w * math.cos(k / n * 6.2832), middle[1] + w * math.sin(k / n * 6.2832), middle[2] + z) for w, z in rows for k in range(n)]
    return points, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)]


def ring(radius, thick, z, n=40, m=6):
    return tube([(radius * math.cos(k / n * 6.2832), radius * math.sin(k / n * 6.2832), z) for k in range(n + 1)], thick, m)


def rounded(mesh):
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    return mesh


def lamp(name, where, power, tint, size):
    light = bpy.data.lights.new(name, "POINT")
    light.energy, light.color, light.shadow_soft_size = power, tint, size
    made = bpy.data.objects.new(name, light)
    made.location, made.visible_camera = where, False
    bpy.context.scene.collection.objects.link(made)


def deck(lanterns=0.):
    """Only its shadow, and the light of its four lanterns."""
    parts = [lathe([(.01, -.36), (.62, -.30), (1.24, -.205), (1.56, -.06), (1.56, 0), (.01, 0)], 48), ring(1.49, .022, .84)]  # Below the lanterns, or it keeps their light inside
    parts += [tube([(1.49 * math.sin(a), 1.49 * math.cos(a), z) for z in (0, .9)], .018, 6) for a in (math.radians(22.5 + 45 * k) for k in range(8))]
    made = put("Deck", meadow.shapes("DeckShape", parts, paint("DeckSkin", skin("4a5a58"))))
    made.visible_camera = False
    if lanterns:
        for a in (45, 135, 225, 315):
            lamp("Lantern", (1.49 * math.sin(math.radians(a)), 1.49 * math.cos(math.radians(a)), .905), lanterns, (1, .60, .25), .035)


def sky_picture(colour, glow=1., sun=None, grey=0.):
    """colour(d, up, yaw) gives the colour in every direction. glow = how much more light the sky throws on things than it seems to, and
    grey = how much of its colour that light loses: at night your eyes hardly see colours.
    sun = (yaw, height, width in degrees, power, colour)."""
    w, h = (4096, 2048) if FINE else (2048, 1024)
    yaw, pitch = np.meshgrid(((np.arange(w) + .5) / w - .5) * 2 * np.pi, (.5 - (np.arange(h) + .5) / h) * np.pi)
    d = np.stack([np.sin(yaw) * np.cos(pitch), np.cos(yaw) * np.cos(pitch), np.sin(pitch)], -1)
    out = np.ones((h, w, 4), np.float32)
    out[..., :3] = np.roll(np.maximum(colour(d, np.degrees(pitch), np.degrees(yaw)), 0)[::-1], -w // 4, 1)  # Blender puts "right" in the middle of the sky
    picture = bpy.data.images.new("Sky", w, h, alpha=False, float_buffer=True)
    picture.colorspace_settings.name = "Linear Rec.709"
    picture.pixels.foreach_set(out.ravel())
    picture.pack()
    land.SKY = picture
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    n = Nodes(world.node_tree)
    env, back = n.add("ShaderNodeTexEnvironment", image=picture), n.add("ShaderNodeBackground")
    seen, plain = n.add("ShaderNodeLightPath").outputs["Is Camera Ray"], n.add("ShaderNodeHueSaturation")
    n.put(plain.inputs["Color"], env.outputs[0])
    plain.inputs["Saturation"].default_value = 1 - grey
    n.put(back.inputs[0], n.mix(seen, plain.outputs[0], env.outputs[0]))
    n.put(back.inputs[1], n.math("SUBTRACT", glow, n.math("MULTIPLY", seen, glow - 1)))
    n.put(n.add("ShaderNodeOutputWorld").inputs[0], back.outputs[0])
    if sun:
        light = bpy.data.lights.new("Sun", "SUN")
        light.energy, light.color, light.angle = sun[3], sun[4], math.radians(sun[2])
        made = bpy.data.objects.new("Sun", light)
        made.rotation_euler = Vector(-land.direction(*sun[:2])).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(made)


def blend(a, b, t):
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * np.clip(t, 0, 1)[..., None]


def spots(count, low, high):
    """Random places, close together near the player and far apart further away."""
    away, angle = np.exp(rng.uniform(math.log(low), math.log(high), count)), rng.uniform(-np.pi, np.pi, count)
    return away * np.sin(angle), away * np.cos(angle), away, np.degrees(angle)


plain_sheet = land.sheet


def sheet(name, turns, count, reach=None, extra=True):
    made = plain_sheet(name, turns, count, reach, extra)
    if extra:
        for label, values in MADE.items():
            made.data.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", np.append(values.ravel(), values[0].mean()).astype(np.float32))
    return made


land.sheet = sheet

def ground(x, y, rings=None):
    z, made = place.ground(x, y, rings)
    if np.ndim(x) == 2 and np.shape(x)[0] > 1:
        MADE.clear()
        MADE.update(made)
    return z, np.zeros(np.shape(z), np.float32), np.zeros(np.shape(z), np.float32)


land.ground = ground


def shoot_open():
    """Where the sky is."""
    scene = bpy.context.scene
    scene.render.film_transparent, scene.render.image_settings.color_mode = True, "RGBA"
    scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising = 4096, 2048, 24, False
    data = read_back(4)
    sky = np.clip(1 - data[..., 3], 0, 1)
    with open(os.path.join(OUT, f"{STOP}_open.ppm"), "wb") as f:
        f.write(b"P6\n4096 2048\n255\n" + np.repeat((sky * 255 + .5).astype(np.uint8)[..., None], 3, 2).tobytes())
    land.log("open sky")


def read_back(channels=3):
    scene = bpy.context.scene
    path = os.path.join(OUT, f"_{STOP}_layer.exr")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    shot = bpy.data.images.load(path)
    w, h = shot.size
    data = np.empty(w * h * shot.channels, np.float32)
    shot.pixels.foreach_get(data)
    data = data.reshape(h, w, -1)[::-1, :, :channels].copy()
    bpy.data.images.remove(shot)
    os.remove(path)
    return data


def write_glow(layers):
    """Layers of light, each as the square root of a part of its brightest spot."""
    code = [np.sqrt(np.clip(c / max(1e-6, np.percentile(c, 99.8)), 0, 1)) for c in layers]
    code += [np.zeros_like(code[0])] * (3 - len(code))
    for c in layers:
        land.log(f"light: at most {c.max():.3f}, 99.8% below {np.percentile(c, 99.8):.3f}")
    with open(os.path.join(OUT, f"{STOP}_glow.ppm"), "wb") as f:
        f.write(f"P6\n{code[0].shape[1]} {code[0].shape[0]}\n255\n".encode() + (np.stack(code, -1) * 255 + .5).astype(np.uint8).tobytes())


def shoot_strips(name, strips=8, edge=96):
    """The same as land.shoot, but in strips next to each other, because the whole picture at once needs a few GB of memory more.
    They overlap, since the noise filter knows less at the edge of a strip."""
    scene = bpy.context.scene
    take = scene.render
    w, h = take.resolution_x, take.resolution_y
    picture = np.empty((h, w, 3), np.uint8)
    take.use_border = take.use_crop_to_border = True
    take.border_min_y, take.border_max_y = 0, 1
    for i in range(strips):
        start, end = w * i // strips, w * (i + 1) // strips
        left, right = max(0, start - edge), min(w, end + edge)
        take.border_min_x, take.border_max_x = left / w, right / w
        c = np.maximum(read_back() * land.EXPOSURE, 0)
        assert c.shape == (h, right - left, 3), (c.shape, left, right)
        c = c[:, start - left:end - left]
        c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
        c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
        picture[:, start:end] = (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
    take.use_border = take.use_crop_to_border = False
    with open(os.path.join(OUT, f"{name}.ppm"), "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode() + picture.tobytes())
    land.log(f"picture {name}")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    place.sky()
    land.log("sky")
    made = sheet("Ground", *((1950, 1220) if FINE else (1500, 900)))
    made.data.materials.append(paint("Ground", place.soil))
    MADE.clear()
    land.log("ground")
    place.build()
    land.log(f"{len(bpy.context.scene.objects)} things, {len(land.NEAR)} near")
    land.camera()
    scene = bpy.context.scene
    scene.render.use_persistent_data = False
    if CROP:
        take = scene.render
        take.use_border = take.use_crop_to_border = True
        take.border_min_x, take.border_max_x, take.border_min_y, take.border_max_y = CROP
    if "glow" in ARGS:
        scene.render.resolution_x, scene.render.resolution_y = min(WIDTH, 4096), min(WIDTH, 4096) // 2
        write_glow(place.glow())
        return
    if QUICK or CROP:
        land.shoot(STOP + "_near")
        return
    land.export()
    for end in (".fbx", ".glb"):
        os.replace(os.path.join(OUT, PLACE + end), os.path.join(OUT, STOP + end))
    for low in ("GroundLow", "Near"):
        bpy.data.objects[low].hide_render = True
    if SAMPLES == 0:
        return
    for thing in land.NEAR:
        thing.visible_camera = False
    shoot_strips(STOP + "_far")
    for thing in land.NEAR:
        thing.visible_camera = True
    shoot_strips(STOP + "_near")
    if hasattr(place, "glow"):
        scene.render.resolution_x, scene.render.resolution_y = min(WIDTH, 4096), min(WIDTH, 4096) // 2
        write_glow(place.glow())
    if STOP in ("Lights", "Dish"):
        shoot_open()


tools = types.ModuleType("build_stops")  # The places use these tools too
tools.__dict__.update(globals())
sys.modules["build_stops"] = tools
place = importlib.import_module("stop_" + STOP.lower())
main()
