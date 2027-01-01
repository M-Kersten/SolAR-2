"""What hides in the dark crater on Mercury, in the light of a mirror. For the game "Light in the dark".
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_dark.py -- look SAMPLES OUT
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_dark.py -- paint SAMPLES OUT
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_dark.py -- photos SAMPLES OUT
look    one quick picture from the eyes of the player, with all of the light at once
paint   OUT/dark_light.ppm and OUT/dark_ice.ppm: the part of the painting with the crater in it, exactly as large as in the big
        painting of 8192 wide. The first is lit from the place of the player, and the second is white where the ice is
photos  OUT/photo_NAME.ppm: what Mariner 10 takes with its telescopes, in black and white
The landscape and its rocks are the same as in the big painting, because they come from the same script: see
../../../Planets/source/build_land.py. Metres. x = right, y = ahead, z = up, and the player stands on (0, 0, 0)."""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

WHAT, SAMPLES, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
SAMPLES = int(SAMPLES)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.environ.get("PLANETS", os.path.join(HERE, "..", "..", "..", "Planets", "source")))
sys.argv = ["blender", "--", "mercury", "8192", "1", OUT, "crater"]
import build_land as land  # noqa: E402
import mercury_land  # noqa: E402

# The part of the big painting that gets a second version: left, top, width and height in pixels of 8192 x 4096
WINDOW = (2848, 1936, 2048, 1024)
# Next to the eyes, so the player sees almost no shadows, and a bit higher, or the edge of the crater would be in the way
LAMP = (.75, -.1, 1.95)
POWER = 52

# All of it lies where the Sun never comes. The first one is the only one that shines by itself, like a star
FLAKE = (-5.0, 10.3)
ROCK, ROCK_SIZE = (-.45, 11.5), .66
ICE, ICE_WIDE, ICE_LONG = (-2.3, 8.5), 2.0, 1.45
# From the edge of the crater to where the rock lies now
TRACK = [(-3.4, 16.3), (-3.1, 15.3), (-2.45, 14.2), (-1.7, 13.2), (-1.0, 12.3), ROCK]

plain_ground = land.ground


def to_track(x, y):
    """How far a point is from the track, and how far along it."""
    nearest, along, passed = np.full(x.shape, 1e9), np.zeros(x.shape), 0
    for (ax, ay), (bx, by) in zip(TRACK, TRACK[1:]):
        long = math.hypot(bx - ax, by - ay)
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / long ** 2, 0, 1)
        away = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
        along = np.where(away < nearest, passed + t * long, along)
        nearest, passed = np.minimum(nearest, away), passed + long
    return nearest, along


def ground(x, y, rings=None):
    """The same land, with the track that the rock made. It bounced: deep and shallow take turns."""
    z, one, two = plain_ground(x, y, rings)
    away, along = to_track(x, y)
    bounce = .80 + .20 * np.sin(along * 4.1 + .8 * np.sin(along * 1.7))
    z = z - .21 * bounce * np.exp(-(away / .30) ** 4) + .07 * bounce * np.exp(-((away - .47) / .12) ** 2)
    # What comes up from below has not been in the sunlight for long, so it is lighter
    return z, np.maximum(one, (1.25 * np.exp(-(away / .50) ** 4)).astype(np.float32)), two


land.ground = ground
land.BANDS["mercury"] = ((.3, 30000, 1), (2300, 4600, 4), (5, 18, 7))  # More points in the crater, or the track gets no shape


def height(x, y):
    return float(ground(np.array([[x]]), np.array([[y]]))[0][0, 0])


def ice_amount(n):
    """1 where the ice lies. Thin and in patches at its edge."""
    p = n.place()
    less, wide, long = (n.add("ShaderNodeVectorMath", operation=how) for how in ("SUBTRACT", "MULTIPLY", "LENGTH"))
    n.put(less.inputs[0], p)
    less.inputs[1].default_value = (*ICE, 0)
    n.put(wide.inputs[0], less.outputs[0])
    wide.inputs[1].default_value = (1 / ICE_WIDE, 1 / ICE_LONG, 0)
    n.put(long.inputs[0], wide.outputs[0])
    inside = n.math("SUBTRACT", 1., long.outputs["Value"])
    rough = n.math("MULTIPLY", n.math("SUBTRACT", n.noise(p, 1.5, 9, .66), .5), 2.3)
    return n.step(n.math("ADD", n.math("MULTIPLY", inside, 1.25), rough), .02, .26)


def soil_with_ice(only_mask=False):
    made = land.soil() if not only_mask else bpy.data.materials.new("IceMask")
    made.use_nodes = True
    n = land.Nodes.__new__(land.Nodes)
    n.tree = made.node_tree
    if only_mask:
        n.tree.nodes.clear()
        shine = n.add("ShaderNodeEmission")
        n.put(shine.inputs[0], ice_amount(n))
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], shine.outputs[0])
        return made

    last = next(node for node in n.tree.nodes if node.type == "OUTPUT_MATERIAL")
    soil = last.inputs[0].links[0].from_socket
    p = n.place()
    crystals, lumps = n.noise(p, 34, 6, .7), n.noise(p, 4.2, 6, .6)
    bend = n.add("ShaderNodeVectorMath", operation="ADD")  # A crack in ice is never quite straight
    n.put(bend.inputs[0], p)
    twist = n.add("ShaderNodeCombineXYZ")
    n.put(twist.inputs[0], n.math("MULTIPLY", n.noise(p, 2.6, 5, .6), .34))
    n.put(twist.inputs[1], n.math("MULTIPLY", n.noise(p, 3.1, 5, .6), .34))
    n.put(bend.inputs[1], twist.outputs[0])
    plates = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    n.put(plates.inputs["Vector"], bend.outputs[0])
    plates.inputs["Scale"].default_value = 1.75
    crack = n.step(n.math("ADD", plates.outputs["Distance"], n.math("MULTIPLY", n.noise(p, 1.1, 4, .6), .030)), .018, .046)  # Not equally wide everywhere
    ice = n.add("ShaderNodeBsdfPrincipled")
    frost = n.mix(n.step(lumps, .35, .7), land.rgb("a9cbe4"), land.rgb("f6fcff"))
    n.put(ice.inputs["Base Color"], n.mix(crack, land.rgb("4d85b0"), frost))
    ice.inputs["Roughness"].default_value = .28
    ice.inputs["Specular IOR Level"].default_value = .7
    n.put(ice.inputs["Normal"], n.bump(crystals, .008, n.bump(lumps, .05, n.bump(crack, .07))))
    blend = n.add("ShaderNodeMixShader")
    n.put(blend.inputs[0], ice_amount(n))
    n.put(blend.inputs[1], soil)
    n.put(blend.inputs[2], ice.outputs[0])
    n.put(last.inputs[0], blend.outputs[0])
    return made


def number_ten(size=256):
    """The number of Mariner 10, as it was painted on: 1 where the black paint is."""
    u, v = np.meshgrid((np.arange(size) + .5) / size * 2 - 1, (np.arange(size) + .5) / size * 2 - 1)
    one = (np.abs(u + .37) < .10) & (np.abs(v) < .46) | (np.abs(v - .46 + (u + .47) * -.9) < .10) & (u > -.62) & (u < -.27)
    ring = ((u - .20) / .30) ** 2 + (v / .46) ** 2
    zero = (ring < 1) & (((u - .20) / .13) ** 2 + (v / .28) ** 2 > 1)
    picture = bpy.data.images.new("Ten", size, size, alpha=False)
    picture.colorspace_settings.name = "Non-Color"
    out = np.ones((size, size, 4), np.float32)
    out[..., :3] = (one | zero)[..., None]
    picture.pixels.foreach_set(out.ravel())
    picture.pack()
    return picture


def flake(size=.36):
    """A flake of white paint that has come loose: curled up, with a torn edge and the primer still on its back."""
    r = random.Random(4)
    edge = [1 + .16 * math.sin(3 * a / 40 * 2 * math.pi + 1) + .10 * math.sin(7 * a / 40 * 2 * math.pi) + r.uniform(-.09, .09) for a in range(40)]
    shape, rows = bmesh.new(), []
    middle = shape.verts.new((0, 0, 0))
    for k in range(1, 13):
        row = []
        for a in range(40):
            q, turn = k / 12, a / 40 * 2 * math.pi
            x, y = q * edge[a] * math.cos(turn) * .62, q * edge[a] * math.sin(turn)
            curl = .40 * max(0, x) ** 2.2 + .55 * max(0, -x) ** 1.9 + .30 * max(0, y - .45) ** 1.6
            row.append(shape.verts.new((x, y, curl + .02 * noise.noise(Vector((x * 4, y * 4, 3))))))
        rows.append(row)
    for a in range(40):
        shape.faces.new((middle, rows[0][a], rows[0][(a + 1) % 40]))
        for low, high in zip(rows, rows[1:]):
            shape.faces.new((low[a], high[a], high[(a + 1) % 40], low[(a + 1) % 40]))
    mesh = bpy.data.meshes.new("Flake")
    shape.to_mesh(mesh)
    shape.free()
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    made = bpy.data.materials.new("Paint")
    made.use_nodes = True
    n = land.Nodes(made.node_tree)
    p = n.local()
    cracks = n.noise(p, 7, 8, .7)
    where = n.add("ShaderNodeMapping")
    n.put(where.inputs[0], p)
    where.inputs[1].default_value, where.inputs[3].default_value = (.47, .5, 0), (.62, .62, 1)
    ten = n.add("ShaderNodeTexImage", image=number_ten(), extension="CLIP")
    n.put(ten.inputs[0], where.outputs[0])
    worn = n.math("MULTIPLY", ten.outputs[0], n.math("SUBTRACT", 1., n.step(cracks, .56, .60)))
    paint = n.mix(worn, land.rgb("f7f4ea"), land.rgb("23242a"))
    paint = n.mix(n.step(cracks, .60, .66), paint, land.rgb("b9ad97"))
    back = n.mix(n.noise(p, 11, 6, .6), land.rgb("b4793a"), land.rgb("8a5526"))
    c = n.mix(n.add("ShaderNodeNewGeometry").outputs["Backfacing"], paint, back)
    land.finish(n, c, .32, n.bump(cracks, .02))
    mesh.materials.append(made)
    made = bpy.data.objects.new("Flake", mesh)
    thick = made.modifiers.new("Thick", "SOLIDIFY")
    thick.thickness, thick.offset = .012, 0
    made.scale = (size, size, size)
    made.location = (*FLAKE, height(*FLAKE) + .05)
    # The white side to the player, so the light comes back to them
    made.rotation_euler = (math.radians(38), math.radians(8), math.radians(-24))
    bpy.context.scene.collection.objects.link(made)
    return made


def rolled_rock():
    mesh = land.rock(41, 6)
    mesh.materials.append(land.stone("stone"))
    made = bpy.data.objects.new("RolledRock", mesh)
    made.location = (*ROCK, height(*ROCK) + ROCK_SIZE * .62)
    made.rotation_euler, made.scale = (.3, -.2, 1.1), (ROCK_SIZE, ROCK_SIZE, ROCK_SIZE)
    bpy.context.scene.collection.objects.link(made)
    return made


def lamp(place, power, size=.05):
    """The same light at every distance, like sunlight from a mirror."""
    light = bpy.data.lights.new("Mirror", "POINT")
    light.energy, light.shadow_soft_size = 1, size
    light.use_nodes = True
    n = land.Nodes(light.node_tree)
    shine, fall = n.add("ShaderNodeEmission"), n.add("ShaderNodeLightFalloff")
    fall.inputs["Strength"].default_value = power
    n.put(shine.inputs[0], (1, .965, .91))
    n.put(shine.inputs[1], fall.outputs["Constant"])
    n.put(n.add("ShaderNodeOutputLight").inputs[0], shine.outputs[0])
    made = bpy.data.objects.new("Mirror", light)
    made.location = place
    bpy.context.scene.collection.objects.link(made)
    return made


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[1].default_value = 0
    made = land.sheet("Ground", *((2600, 1700) if WHAT != "look" else (1300, 1000)))
    made.data.materials.append(soil_with_ice())
    # The rocks of the big painting, in the same order, so all of them are in the same place
    stones, room = mercury_land.chips(10), [(0, 1.1, .75), (1.9, 2.6, 1.1)]
    keep = lambda x, y, s: np.all([np.hypot(x - cx, y - cy) > cr + s for cx, cy, cr in room], 0)
    land.scatter(stones, land.stone("stone"), 900, .035, 1.5, 700, 11, keep=keep)
    mercury_land.fill(land, land.AT, stones, [])
    for other in list(bpy.data.objects):  # What lies on the ice or on the track would hide them
        if other.name.startswith(("Rock", "Gravel")):
            x, y = other.location.x, other.location.y
            away = float(to_track(np.array([x]), np.array([y]))[0][0])
            on_ice = math.hypot((x - ICE[0]) / ICE_WIDE, (y - ICE[1]) / ICE_LONG) < 1.05
            beside_rock = math.hypot(x - ROCK[0], y - ROCK[1]) < 2.4
            if away < .5 + max(other.scale) or on_ice or beside_rock or math.hypot(x - FLAKE[0], y - FLAKE[1]) < .8:
                bpy.data.objects.remove(other)
    flake()
    rolled_rock()
    for name, (x, y) in (("flake", FLAKE), ("rock", ROCK), ("ice", ICE)):
        z = height(x, y)
        flat = math.hypot(x, y)
        land.log(f"{name}: ({x:.2f}, {z:.2f}, {y:.2f}) for Unity, yaw {math.degrees(math.atan2(x, y)):.1f}, pitch {math.degrees(math.atan2(z - land.EYE, flat)):.1f}, {math.hypot(flat, z - land.EYE):.1f} m")
    return made


def shoot(name, exposure, samples):
    scene = bpy.context.scene
    scene.cycles.samples = samples
    path = os.path.join(OUT, f"_{name}.exr")
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    shot = bpy.data.images.load(path)
    w, h = shot.size
    data = np.empty(w * h * shot.channels, np.float32)
    shot.pixels.foreach_get(data)
    c = data.reshape(h, w, -1)[::-1, :, :3] * exposure
    os.remove(path)
    bpy.data.images.remove(shot)
    return c


def save(name, c):
    h, w = c.shape[:2]
    with open(os.path.join(OUT, f"{name}.ppm"), "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        f.write((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    land.log(f"picture {name}: {w} x {h}, mean {c.mean():.3f}")


def coded(c):
    """Soft at the top, like the big painting."""
    c = np.maximum(c, 0)
    c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)


def only_window():
    left, top, wide, high = WINDOW
    render = bpy.context.scene.render
    render.resolution_x, render.resolution_y = 8192, 4096
    render.use_border = render.use_crop_to_border = True
    render.border_min_x, render.border_max_x = left / 8192, (left + wide) / 8192
    render.border_min_y, render.border_max_y = 1 - (top + high) / 4096, 1 - top / 4096


def eye(place, goal, angle, size):
    lens = bpy.data.cameras.new("Lens")
    lens.angle = math.radians(angle)
    lens.clip_start = .02
    made = bpy.data.objects.new("Lens", lens)
    made.location = place
    made.rotation_euler = (Vector(goal) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
    scene = bpy.context.scene
    scene.collection.objects.link(made)
    scene.camera = made
    scene.render.use_border = False
    scene.render.resolution_x, scene.render.resolution_y = size
    return made


def main():
    made = build()
    land.camera()
    if WHAT == "look":
        lamp(LAMP, POWER)
        eye((0, 0, land.EYE), (-1.6, 9, -1.6), 62, (1400, 900))
        save("look", coded(shoot("look", 1.35, SAMPLES)))
    elif WHAT == "paint":
        lamp(LAMP, POWER)
        only_window()
        save("dark_light", coded(shoot("dark_light", 1.35, SAMPLES)))
        mask, black = soil_with_ice(True), bpy.data.materials.new("Black")
        black.use_nodes = True
        n = land.Nodes(black.node_tree)
        n.put(n.add("ShaderNodeOutputMaterial").inputs[0], n.add("ShaderNodeHoldout").outputs[0])
        for other in bpy.data.objects:
            if other.type == "MESH":
                other.data.materials.clear()
                other.data.materials.append(mask if other == made else black)
        save("dark_ice", shoot("dark_ice", 1, 32))
    else:
        shots = {  # Where the telescopes are, what is in the middle, how wide they see, and how strong the light is
            "flake": ((-3.3, 7.6, height(*FLAKE) + 1.5), (*FLAKE, height(*FLAKE) + .12), 15, .95),
            "rock": ((-3.4, 5.2, 1.3), (-1.15, 12.2, height(*ROCK) + .55), 36, 1.0),
            "ice": ((.4, 4.6, .7), (ICE[0] - .1, ICE[1], height(*ICE)), 38, .9)}
        for name, (place, goal, angle, exposure) in shots.items():
            light = lamp((place[0] + 1.6, place[1] - .2, place[2] + .5), POWER)
            eye(place, goal, angle, (768, 576))
            c = shoot(name, exposure, SAMPLES)
            save(f"photo_{name}", coded(np.repeat((c @ np.array([.30, .59, .11]))[..., None], 3, 2)))
            bpy.data.objects.remove(light)


main()
