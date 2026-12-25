"""The parachute of Curiosity, that lies over a few rocks and moves in the wind. Blender lets the cloth fall, and then lets the wind lift it.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_parachute.py -- WORK
WORK has rocks.glb. It writes WORK/parachute.npz: the cloth at rest and in the wind, the rocks under it, and the lines.
Metres, from the middle: x = right, y = ahead, z = up, turned the same way as the land. The wind blows to the north."""
import math
import os
import sys

import bpy
import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from studio import gale, log, make  # noqa: E402

WORK = sys.argv[sys.argv.index("--") + 1]
RADIUS, TURNS, GORES = 7.75, 96, 24  # 15.5 metres wide, like the real one
RINGS = np.concatenate([[.55], np.linspace(.9, 5.5, 18), np.linspace(6.15, RADIUS, 6)])
GAP = 18            # Between these rings the cloth is open, and only the lines go on
# Shape, x, y, z, turn, and how large it is to the right, ahead and up
BOULDERS = [("sharp_1", -.6, -2.6, .5, .4, 2.0, 1.7, 3.5), ("sharp_3", 1.6, -.2, .2, 1.9, 1.7, 1.9, 2.3), ("sharp_0", -1.5, 1.7, .1, 2.8, 1.5, 1.4, 1.5)]
WIND = math.radians(12)  # Blows to here, 0 = ahead
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.gravity = (0, 0, -3.71)


def boulders():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{WORK}/rocks.glb")
    shapes = {o.name.split(".")[0]: o for o in set(bpy.data.objects) - before if o.type == "MESH"}
    out = []
    for name, x, y, z, turn, a, b, c in BOULDERS:
        mesh = shapes[name].data.copy()
        mesh.transform(shapes[name].matrix_world)
        mesh.calc_loop_triangles()
        p = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", p)
        p = p.reshape(-1, 3)
        p = p / np.abs(p).max(0) * [a, b, c]
        p = np.stack([p[:, 0] * math.cos(turn) - p[:, 1] * math.sin(turn) + x, p[:, 0] * math.sin(turn) + p[:, 1] * math.cos(turn) + y, p[:, 2] + z], -1)
        faces = np.array([t.vertices[:] for t in mesh.loop_triangles])
        corners = np.array([t.loops[:] for t in mesh.loop_triangles]).ravel()
        uv = np.empty(len(mesh.loops) * 2, np.float32)
        mesh.uv_layers[0].data.foreach_get("uv", uv)
        out.append((p, faces, uv.reshape(-1, 2)[corners]))
    for o in shapes.values():
        bpy.data.objects.remove(o)
    return out


def ground():
    n = 100
    x, y = np.meshgrid(np.linspace(-16, 16, n), np.linspace(-16, 16, n))
    z = gale.height(gale.PARACHUTE[0] + x, gale.PARACHUTE[1] + y, False)[0] - gale.at(*gale.PARACHUTE)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij")
    return np.stack([x, y, z], -1).reshape(-1, 3), np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4)


def canopy():
    a = np.arange(TURNS) / TURNS * 2 * np.pi
    p = np.stack([np.outer(RINGS, np.sin(a)), np.outer(RINGS, np.cos(a)), np.outer(-.045 * RINGS ** 2, 1 + 0 * a)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(RINGS) - 1), np.arange(TURNS), indexing="ij")
    keep = (i != GAP) | (j % (TURNS // GORES) == 0)
    i, j = i[keep], j[keep]
    k = (j + 1) % TURNS
    quads = np.stack([i * TURNS + j, i * TURNS + k, (i + 1) * TURNS + k, (i + 1) * TURNS + j], -1)
    return p, quads


def solid(made):
    hit = made.modifiers.new("Hit", "COLLISION")
    made.collision.thickness_outer, made.collision.cloth_friction, made.collision.damping = .05, 35, .8
    return hit


def wind(strength, up, rough, seed):
    for old in [o for o in bpy.data.objects if o.type == "EMPTY"]:
        bpy.data.objects.remove(old)
    for kind, power in (("WIND", strength), ("TURBULENCE", rough)):
        bpy.ops.object.effector_add(type=kind, location=(0, 0, 0))
        made = bpy.context.object
        made.field.strength, made.field.flow = power, .2 if kind == "WIND" else 0
        made.field.seed = seed
        if kind == "WIND":
            way = np.array([math.sin(WIND) * math.cos(up), math.cos(WIND) * math.cos(up), math.sin(up)])
            from mathutils import Vector
            made.rotation_euler = Vector(way).to_track_quat("Z", "Y").to_euler()
        else:
            made.field.size, made.field.noise = 3.5, 1


def fall(name, points, quads, frames, pins=None):
    made = make(name, points, quads)
    if pins is not None:
        group = made.vertex_groups.new(name="Pin")
        for i in np.nonzero(pins > 0)[0]:
            group.add([int(i)], float(pins[i]), "REPLACE")
    cloth = made.modifiers.new("Cloth", "CLOTH")
    s = cloth.settings
    s.quality, s.mass, s.air_damping, s.time_scale = 7, .30, 1., 1.
    s.tension_stiffness = s.compression_stiffness = 18
    s.shear_stiffness, s.bending_stiffness = 6, .1
    s.tension_damping = s.compression_damping = s.shear_damping = 5
    if pins is not None:
        s.vertex_group_mass, s.pin_stiffness = "Pin", 1.
    cloth.collision_settings.distance_min, cloth.collision_settings.collision_quality = .05, 3
    cloth.point_cache.frame_end = frames
    scene.frame_end = frames
    for f in range(1, frames + 1):
        scene.frame_set(f)
        if f == frames or f % 20 == 0:
            mesh = made.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            p = np.empty(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", p)
            p = p.reshape(-1, 3)
            log(f"{name} {f}: from {p.min(0).round(1)} to {p.max(0).round(1)}")
    bpy.data.objects.remove(made)
    return p


rocks = boulders()
solid(make("Ground", *ground()))
for i, (p, f, _) in enumerate(rocks):
    solid(make(f"Boulder{i}", p, f))
flat, quads = canopy()
wind(.2, 0, .4, 1)
rest = fall("Falls", flat + [.2, 2.6, 5.2], quads, 130)
top = rocks[0][0][rocks[0][0][:, 2].argmax()]
caught = np.linalg.norm(rest - top, axis=1)
pins = np.clip(1.5 - caught / 1.5, 0, 1)
log(f"top of the rock {top.round(2)}, {int((pins > 0).sum())} points are caught")
wind(120, math.radians(32), 7, 3)
blown = fall("Blows", rest, quads, 60, pins)
loose = np.clip((np.linalg.norm(rest - top, axis=1) - 1.4) / 7, 0, 1)
np.savez(f"{WORK}/parachute.npz", rest=rest, blown=blown, quads=quads, loose=loose, rings=RINGS, turns=TURNS,
         **{f"rock{i}_{k}": v for i, r in enumerate(rocks) for k, v in zip("pfu", r)})
log("done")
