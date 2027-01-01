"""Tools for the far trips from Earth (the Moon, the sea floor and the northern lights): large real things close to the deck, made with a
dense mesh for the painting and a light one for the game, and plants that know how much they sway.
A thing near the player may have these marks (Blender's own properties):
   thing["faces"]  how many triangles its shape gets in the game. 0: none, it is only painted on the thing that it grows on
   thing["hull"]   the name of a simple shape that goes into the game in its place. It is a bit larger than what is painted, so that every
                   needle or leaf lies on it, and it is never painted itself
   thing["alone"]  the name of a shape of its own in the game, for something that moves or lights up. Things with the same name become one
   thing["sway"]   it sways: from this many metres above its root it goes along completely
Import this module in a place, and call install()."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import build_stops as b
from build_stops import land

WAVING = ()   # Names of plants that are only painted, and that sway as a part of the ground


def install(waving=()):
    global WAVING
    WAVING = tuple(waving)
    land.export = export


# --- Stones -----------------------------------------------------------------------------------------------------------
def boulder(name, seed, size, detail=6, cuts=(), rough=1., slices=13):
    """A broken stone of size (wide, deep, high) in metres, that stands on z = 0. cuts = flat broken sides: (normal, how far from the middle),
    so two halves of the same seed fit together."""
    r = b.random.Random(seed * 131 + 7)
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=detail, radius=1)
    flat = [(Vector([r.gauss(0, 1) for _ in "xyz"]).normalized(), r.uniform(.62, .95)) for _ in range(slices)]
    shift = Vector((seed * 3.1, seed * 1.7, seed * .9))
    broken = [(Vector(n).normalized(), reach) for n, reach in cuts]
    points = np.empty((len(shape.verts), 3))
    for i, v in enumerate(shape.verts):
        p = v.co.copy()
        for normal, reach in flat:
            over = p.dot(normal) - reach
            if over > 0:
                p -= normal * (over * .92)
        p *= 1 + rough * (.09 * noise.fractal(p * 1.6 + shift, .9, 2.1, 4) + .035 * noise.fractal(p * 6 + shift, .7, 2.1, 5) + .010 * noise.fractal(p * 26 + shift, .6, 2.1, 3))
        for normal, reach in broken:
            over = p.dot(normal) - reach
            if over > 0:
                p += normal * (-over + .035 * noise.fractal(p * 2.3 + shift, .8, 2.1, 6))
        points[i] = p
    whole = np.array([max(1e-3, np.ptp(points[:, k])) for k in range(3)])
    if broken:  # The halves keep the size that they have together
        whole = np.array([1.75, 1.75, 1.75])
    points *= np.array(size) / whole
    points[:, 2] -= points[:, 2].min()
    for v, p in zip(shape.verts, points):
        v.co = p
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    return b.rounded(mesh)


def stand(name, mesh, x, y, turn=0., sink=.08, faces=1200, tip=(0., 0.), near=True):
    """Puts a stone on the ground, a little sunk into it."""
    made = b.put(name, mesh, (x, y, float(b.level(x, y)[0]) - sink), (tip[0], tip[1], turn), 1., None, near)
    made["faces"] = faces
    return made


# --- What goes into the game ----------------------------------------------------------------------------------------------
def light_mesh(made):
    """The shape of a thing for the game: its hull, or itself with fewer triangles."""
    if made.get("hull"):
        mesh = bpy.data.objects[made["hull"]].data.copy()
        goal = made.get("faces", 9000)
    else:
        mesh = made.data
        away = math.hypot(made.location.x, made.location.y)
        goal = made.get("faces") or (next(count for reach, count in land.FACES if away < reach) if made.name.startswith(("Rock", "Lump")) else 9000)
    share = goal / max(1, sum(len(p.vertices) - 2 for p in mesh.polygons))
    if share >= 1:  # Nothing to take away. With tens of thousands of plants in the scene, every modifier takes half a second
        return mesh.copy() if mesh == made.data else mesh
    helper = bpy.data.objects.new("Helper", mesh)
    bpy.context.scene.collection.objects.link(helper)
    less = helper.modifiers.new("Less", "DECIMATE")
    less.ratio = share
    out = bpy.data.meshes.new_from_object(helper.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(helper)
    return out


def export(true=True, loose=(), plants=None):
    """As land.export, and the alpha of every corner says how much it sways."""
    import relief
    scene = bpy.context.scene
    light = land.sheet("GroundLow", 160, 84, 160, False)
    light, rim = relief.over(light, b.PLACE, b.OUT, land.NEAR, loose, plants=plants or 0)
    points = relief.corners(light) - np.array(scene.camera.matrix_world.translation)
    tips = np.zeros(len(points), np.float32)
    if WAVING:
        flat = np.hypot(points[:, 0], points[:, 1])
        level = land.ground(points[None, :, 0].astype(float), points[None, :, 1].astype(float))[0][0] - land.EYE
        high = points[:, 2] - level  # Higher than the longest leaf is a rock
        tips = b.smooth(.08, .55, high) * b.smooth(.95, .80, high) * b.smooth(26, 9, flat) * b.smooth(1.7, 2.3, flat)
        land.log(f"{(tips > .05).mean():.0%} of the points of the ground sway")
    colour(light.data, tips)
    total, sways, alone = bmesh.new(), [], {}
    for made in land.NEAR:
        if made.get("faces") == 0:
            continue
        part = light_mesh(made)
        z = np.empty(len(part.vertices) * 3, np.float32)
        part.vertices.foreach_get("co", z)
        z = z.reshape(-1, 3)[:, 2]
        sways.append(np.clip(z / made["sway"], 0, 1) ** 1.4 if made.get("sway") else np.zeros(len(z), np.float32))
        while part.color_attributes:
            part.color_attributes.remove(part.color_attributes[0])
        part.transform(made.matrix_world if made.matrix_world.translation.length > 0 else made.matrix_basis)
        if made.get("alone"):
            sways.pop()
            alone.setdefault(made["alone"], bmesh.new()).from_mesh(part)
            bpy.data.meshes.remove(part)
            continue
        total.from_mesh(part)
        bpy.data.meshes.remove(part)
    near = bpy.data.meshes.new("Near")
    total.to_mesh(near)
    total.free()
    near.materials.clear()
    near.polygons.foreach_set("material_index", np.zeros(len(near.polygons), np.int32))
    colour(near, np.concatenate(sways))
    things = bpy.data.objects.new("Near", near)
    scene.collection.objects.link(things)
    own = []
    for name, shape in alone.items():
        mesh = bpy.data.meshes.new(name)
        shape.to_mesh(mesh)
        shape.free()
        mesh.materials.clear()
        mesh.polygons.foreach_set("material_index", np.zeros(len(mesh.polygons), np.int32))
        own.append(bpy.data.objects.new(name, mesh))
        own[-1].hide_render = True
        scene.collection.objects.link(own[-1])
    for other in scene.objects:
        other.select_set(False)
    for made in filter(None, (light, rim, things, *own)):
        made.data.transform(Matrix.Translation((0, 0, -land.EYE)))  # Measured from the eyes, like the picture
        made.select_set(True)
        while made.data.uv_layers:  # The picture is found by direction, so no UV map is needed
            made.data.uv_layers.remove(made.data.uv_layers[0])
    count = lambda mesh: sum(len(p.vertices) - 2 for p in mesh.polygons)
    land.log(f"shapes: near {count(near):,} triangles, ground {count(light.data):,}, on their own {[(made.name, count(made.data)) for made in own]}")
    import os
    where = os.path.join(b.OUT, b.PLACE)
    bpy.ops.export_scene.fbx(filepath=where + ".fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y", colors_type="LINEAR")
    open(where + ".glb", "w").close()  # build_stops.py moves it. Nobody uses it here
    for made in land.NEAR:
        if made.get("hull"):
            bpy.data.objects[made["hull"]].hide_render = True


def colour(mesh, alpha):
    """White, and how much every point sways in the alpha."""
    while mesh.color_attributes:
        mesh.color_attributes.remove(mesh.color_attributes[0])
    if alpha.max() <= 0:
        return
    data = np.ones((len(mesh.vertices), 4), np.float32)
    data[:, 3] = alpha
    mesh.color_attributes.new("Sway", "BYTE_COLOR", "POINT").data.foreach_set("color", data.ravel())


def hull(name, mesh):
    """A shape that is only for the game."""
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    made.hide_render = True
    return made.name


def both_lights(shoot):
    """Moving light, painted twice: for the ground, without the things close by (or they would leave a hole in the shape of themselves, that
    shows when the player leans), and for those things. shoot() gives the layers. Gives back those of the ground; the others go to
    OUT/STOP_glownear.ppm, just as bright."""
    import os
    for thing in land.NEAR:
        thing.visible_camera = False
    ground = shoot()
    for thing in land.NEAR:
        thing.visible_camera = True
    near = shoot()
    code = [np.sqrt(np.clip(c / max(1e-6, np.percentile(g, 99.8)), 0, 1)) for c, g in zip(near, ground)]
    code += [np.zeros_like(code[0])] * (3 - len(code))
    with open(os.path.join(b.OUT, f"{b.STOP}_glownear.ppm"), "wb") as f:
        f.write(f"P6\n{code[0].shape[1]} {code[0].shape[0]}\n255\n".encode() + (np.stack(code[:3], -1) * 255 + .5).astype(np.uint8).tobytes())
    return ground


# --- Marks in snow or dust -------------------------------------------------------------------------------------------------
class Marks:
    """Holes that somebody left in the ground, as a picture of `size` by `size` metres around the player. 1 is the deepest."""

    def __init__(self, size=24., pixels=2400):
        self.size, self.n = size, pixels
        self.deep = np.zeros((pixels, pixels), np.float32)

    def stamp(self, x, y, turn, reach, shape):
        """shape(u, v) says how deep it is, u to the side and v along the way of whoever made it."""
        n, size = self.n, self.size
        i, j, k = int((y / size + .5) * n), int((x / size + .5) * n), int(reach / size * n) + 2
        if min(i, j) - k < 0 or max(i, j) + k >= n:
            return
        v, u = np.mgrid[i - k:i + k, j - k:j + k]
        px, py = (u + .5) / n * size - size / 2 - x, (v + .5) / n * size - size / 2 - y
        c, s = math.cos(turn), math.sin(turn)
        part = self.deep[i - k:i + k, j - k:j + k]
        np.maximum(part, shape(px * c - py * s, px * s + py * c), out=part)

    def at(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        i, j = (y / self.size + .5) * self.n - .5, (x / self.size + .5) * self.n - .5
        inside = (i > 1) & (i < self.n - 2) & (j > 1) & (j < self.n - 2)
        i, j = np.where(inside, i, 1), np.where(inside, j, 1)
        a, c = np.floor(i).astype(int), np.floor(j).astype(int)
        u, v, d = i - a, j - c, self.deep
        return ((d[a, c] * (1 - u) + d[a + 1, c] * u) * (1 - v) + (d[a, c + 1] * (1 - u) + d[a + 1, c + 1] * u) * v) * inside


def along(points, step, first=0.):
    """Places on a bent line through the points, one every `step` metres, with the way that it goes there."""
    points = [Vector(p) for p in points]
    points = [points[0] * 2 - points[1], *points, points[-1] * 2 - points[-2]]
    line = [(q * 2 + (s - p) * u + (p * 2 - q * 5 + s * 4 - t) * u ** 2 + (q * 3 - p - s * 3 + t) * u ** 3) * .5
            for p, q, s, t in zip(points, points[1:], points[2:], points[3:]) for u in np.arange(0, 1, .05)]
    out, left = [], first
    for p, q in zip(line, line[1:]):
        part = q - p
        while left < part.length:
            out.append((p + part * (left / part.length), math.atan2(part.x, part.y)))
            left += step
        left -= part.length
    return out


# --- A spruce close by, full of snow -------------------------------------------------------------------------------------------
def spread(u):
    """Half of the width of a branch, for a branch of one metre: narrow at the trunk, widest before the middle."""
    return .035 + .235 * math.sin(math.pi * min(1, u * 1.02) ** .72) ** .9 * (1 - .35 * u)


def droop(u, v, hang):
    return .10 * u - hang * u ** 1.7 - .55 * v * v


TWIGS = {}  # Where the twigs of a branch are, for the snow on them: (root, tip), by the name of its mesh


def branch(seed, hang, below=False):
    """One branch of a metre long, along x, with twigs to both sides and needles all around. below = small twigs that hang down too, which stay
    green under thick snow."""
    r = b.random.Random(seed)
    points, faces, twigs = [], [], []

    def needles(p, q, long, step):
        way = q - p
        count = max(2, int(way.length / step))
        way.normalize()
        side = way.orthogonal().normalized()
        up = way.cross(side)
        for k in range(count):
            a, root = r.uniform(0, 6.283), p.lerp(q, (k + r.random()) / count)
            out = side * math.cos(a) + up * math.sin(a)
            tip = root + (out * .80 + way * .75).normalized() * long * r.uniform(.75, 1.15)
            wide = way.cross(out) * .0011
            start = len(points)
            points.extend((root - wide, root + wide, tip))
            faces.append((start, start + 1, start + 2))

    def twig(p, q, wide):
        start, way = len(points), (q - p).normalized()
        side = way.orthogonal().normalized()
        up = way.cross(side)
        for c, w in ((p, wide), (q, wide * .5)):
            points.extend(c + (side * math.cos(a) + up * math.sin(a)) * w for a in (0, 2.1, 4.2))
        faces.extend((start + k, start + (k + 1) % 3, start + 3 + (k + 1) % 3, start + 3 + k) for k in range(3))

    stem = lambda u: Vector((u, 0, droop(u, 0, hang)))
    for k in range(12):
        p, q = stem(k / 12), stem((k + 1) / 12)
        twig(p, q, .011 * (1.05 - k / 12))
        needles(p, q, .021, .0022)
    for s in (-1, 1):
        for k in range(17):
            u = .07 + .91 * (k + r.uniform(-.3, .3)) / 17
            root, w = stem(u), spread(u) * r.uniform(.8, 1.12)
            tip = Vector((u + w * .72, s * w, droop(u + w * .5, s * w, hang) + r.gauss(0, .012)))
            twig(root, tip, .0042)
            needles(root, tip, .019, .0022)
            twigs.append((root, tip))
            for m in range(int(w / .035)):
                t = (m + 1.) / (w / .035 + 1)
                spot, turn = root.lerp(tip, t), r.choice((-1, 1)) if m % 3 == 2 else (1 if m % 2 else -1)
                way = (tip - root).normalized()
                small = spot + (way * .72 + Vector((-s * way.y, s * way.x, -.12)) * turn * .7).normalized() * w * .38 * (1.1 - t)
                needles(spot, small, .017, .0024)
    if below:
        for root, tip in twigs:
            for t in (.45, .72, .97):
                spot = root.lerp(tip, t + r.uniform(-.1, .03))
                needles(spot, spot + Vector((r.gauss(.012, .012), r.gauss(0, .012), -r.uniform(.03, .065))), .017, .0019)
    mesh = bpy.data.meshes.new(f"Branch{seed}")
    mesh.from_pydata([tuple(p) for p in points], [], faces)
    TWIGS[mesh.name] = twigs
    return mesh


def cushion(seed, hang, thick=.085):
    """The snow on that branch: loose lumps that lie on the twigs. Between them and around them the needles stay dark, or a branch looks like a
    petal."""
    r, rows, columns = b.random.Random(seed), 120, 52
    lift = np.empty((rows + 1, columns + 1))
    u, v = np.meshgrid(np.linspace(.04, 1.02, rows + 1), np.linspace(-1, 1, columns + 1), indexing="ij")
    wide = np.array([[spread(min(1, a)) for a in row] for row in u]) * (1.02 - .45 * b.smooth(.85, 1.03, u))
    # Along the twigs, that go forward from the stem
    across = np.abs(v) * wide
    along = u - across * .72
    lumps = land.fbm((along * 1.3 + 1) * 20, v * wide * 20, .13 * 20, 3, .5, seed=seed)  # 20: its bumps of a few cm are left out far from the middle
    small = land.fbm((u + 1) * 20, v * wide * 20, .030 * 20, 3, .5, seed=seed + 5)
    twigs = .5 + .5 * np.cos((along - .07) * 17 / .91 * 2 * np.pi)  # 1 on a twig, 0 between two of them
    edge = .50 + .26 * twigs + 2.4 * lumps  # How far the snow reaches to the side
    between = b.smooth(.02, .10, across) * (1 - twigs) * .55
    round_ = np.sqrt(np.clip(1 - np.abs(v) ** 2.6, 0, 1)) * np.sqrt(np.clip(1 - np.clip((u - .72) / .30, 0, 1) ** 2.4, 0, 1)) * b.smooth(.02, .16, u)
    lift = thick * round_ * np.sqrt(np.clip((edge - np.abs(v)) / .30, 0, 1)) * np.clip(.58 + 3.4 * lumps + .8 * small - between, 0, 1.35)
    shut = lift < .008
    y = v * wide
    low = .10 * u - hang * u ** 1.7 - .55 * y * y
    top, under = np.where(shut, low - .03, low + lift), np.where(shut, low - .032, low - .012 * round_)
    points = np.concatenate([np.stack([u, y, top], -1).reshape(-1, 3), np.stack([u, y, under], -1).reshape(-1, 3)])
    k = lambda i, j, s=0: s * (rows + 1) * (columns + 1) + i * (columns + 1) + j
    there = [(i, j) for i in range(rows) for j in range(columns) if not shut[i:i + 2, j:j + 2].all()]
    faces = [(k(i, j), k(i + 1, j), k(i + 1, j + 1), k(i, j + 1)) for i, j in there]
    faces += [(k(i, j, 1), k(i, j + 1, 1), k(i + 1, j + 1, 1), k(i + 1, j, 1)) for i, j in there]
    mesh = bpy.data.meshes.new(f"Cushion{seed}")
    mesh.from_pydata([tuple(p) for p in points], [], faces)
    return b.rounded(mesh)


def branch_hull(name, hang, thick=.085):
    """What the game draws for a branch: a thin bent leaf around the twigs and the snow. The painting on it has all the needles."""
    points, faces = [], []
    us, vs = (0, .16, .36, .60, .84, 1.06), (-1, -.5, 0, .5, 1)
    for up in (1, 0):
        for u in us:
            w = (spread(min(u, 1)) + .03) * (.5 if u > 1 else 1) * (.55 if u == 0 else 1)
            for v in vs:
                y = v * w
                points.append((u, y, droop(u, y, hang) + (thick * 1.05 * (1 - abs(v) ** 2.4) * (0 if u > 1 else 1) + .012 if up else -.022)))
    k = lambda i, j, s: s * 30 + i * 5 + j
    for i in range(5):
        for j in range(4):
            faces += [(k(i, j, 0), k(i + 1, j, 0), k(i + 1, j + 1, 0), k(i, j + 1, 0)), (k(i, j, 1), k(i, j + 1, 1), k(i + 1, j + 1, 1), k(i + 1, j, 1))]
        for j, turn in ((0, 1), (4, -1)):
            faces.append((k(i, j, 0), k(i, j, 1), k(i + 1, j, 1), k(i + 1, j, 0))[::turn])
    for j in range(4):
        faces.append((k(5, j, 0), k(5, j, 1), k(5, j + 1, 1), k(5, j + 1, 0)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    return hull(name, mesh)


def pillow(name, seed, hang, twigs, cell=.0075):
    """Thick soft snow on that branch: round lumps on its stem and on its twigs, that have grown together. Here and there the snow has fallen
    off a few twigs, and the tips stick out of it."""
    r = b.random.Random(seed + 40)
    shape = bmesh.new()

    def lump(at, long, wide, tall, turn=0.):
        bmesh.ops.create_icosphere(shape, subdivisions=3, radius=1, matrix=Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((long, wide, tall, 1)))
    u = .10
    while u < .96:
        big = r.uniform(.78, 1.2) * (1 - .38 * u)
        lump((u, r.gauss(0, .012), droop(u, 0, hang) + .034 * big), .080 * big, .088 * big, .076 * big)
        u += .075 * big
    for side in (-1, 1):
        own = [p for p in twigs if (p[1].y > p[0].y) == (side > 0)]
        k = 0.
        while k < len(own) - 1:  # A lump rests on one, two or three twigs, so that no two are alike
            many = r.choice((1, 1.6, 2.2, 3))
            root, tip = own[min(len(own) - 1, round(k + many / 2))]
            way, reach = tip - root, r.choice((.45, .68, .84, .95))
            turn = math.atan2(way.y, way.x)
            for t in np.arange(.22, reach, .17):
                big = (.62 + .20 * many) * (1.10 - .38 * t) * r.uniform(.85, 1.15) * min(1, .5 + way.length * 2.8)
                at = root.lerp(tip, float(t))
                lump((at.x + r.gauss(0, .010), at.y, at.z + .018 * big), .050 * big, .040 * big, .046 * big, turn)
            k += many * r.uniform(1.0, 1.5)
    rough = bpy.data.meshes.new("Lumps")
    shape.to_mesh(rough)
    shape.free()
    helper = bpy.data.objects.new("Helper", rough)
    bpy.context.scene.collection.objects.link(helper)
    whole = helper.modifiers.new("Whole", "REMESH")
    whole.mode, whole.voxel_size = "VOXEL", cell
    soft = helper.modifiers.new("Soft", "SMOOTH")
    soft.factor, soft.iterations = .5, 7
    mesh = bpy.data.meshes.new_from_object(helper.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mesh.name = name
    bpy.data.objects.remove(helper)
    p = corners(mesh)
    low = .10 * p[:, 0] - hang * np.maximum(p[:, 0], 0) ** 1.7 - .55 * p[:, 1] ** 2
    high = p[:, 2] - low
    p[:, 2] = low + np.where(high > 0, high, high * .3)  # It lies on the twigs, so it is flat below
    mesh.vertices.foreach_set("co", p.astype(np.float32).ravel())
    mesh.update()
    return b.rounded(mesh)


def corners(mesh):
    p = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", p)
    return p.reshape(-1, 3)


def close_hull(name, green, white, us, vs):
    """As branch_hull, but it fits tightly around the snow, with a corner at every length us and every part vs of the width. What lies between
    the snow and the hull is painted sky or ground that comes along with the branch, without the northern lights, so that has to be narrow.
    The last tips of the needles fall outside it, and the game does not show those."""
    leaf, snow = corners(green), corners(white)
    end = float(np.percentile(snow[:, 0], 99.8)) + .004
    us, points, rows = [*us, end], [], []
    for i, u in enumerate(us):
        room = .3 * min(abs(u - other) for other in us if other != u)
        last = i == len(us) - 1
        here = [m[np.abs(m[:, 0] - u) < room * (.5 if last else 1)] for m in (leaf, snow)]
        wide = max(float(np.percentile(np.abs(m[:, 1]), cut)) if len(m) > 9 else .03 for m, cut in zip(here, (86, 97)))
        rows.append((u, here, wide * (.72 if last else 1) + .003))
    for side in (1, 0):
        for u, here, wide in rows:
            for v in vs:
                part = [m[np.abs(np.abs(m[:, 1]) / wide - abs(v)) < .22] for m in here]
                z = [float(np.percentile(m[:, 2], cut)) for m, cut in zip(part, (90, 96) if side else (22, 5)) if len(m) > 9]
                middle = .10 * u - .4 * u ** 1.7
                points.append((u, v * wide, (max(z) + .003 if side else min(z) - .003) if z else middle + (.012 if side else -.012)))
    n, m = len(us), len(vs)
    k, faces = lambda i, j, s: s * n * m + i * m + j, []
    for i in range(n - 1):
        for j in range(m - 1):
            faces += [(k(i, j, 0), k(i + 1, j, 0), k(i + 1, j + 1, 0), k(i, j + 1, 0)), (k(i, j, 1), k(i, j + 1, 1), k(i + 1, j + 1, 1), k(i + 1, j, 1))]
        for j, turn in ((0, 1), (m - 1, -1)):
            faces.append((k(i, j, 0), k(i, j, 1), k(i + 1, j, 1), k(i + 1, j, 0))[::turn])
    for j in range(m - 1):
        faces.append((k(n - 1, j, 0), k(n - 1, j, 1), k(n - 1, j + 1, 1), k(n - 1, j + 1, 0)))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    return hull(name, mesh)


BRANCHES, LADEN = [], []


def laden():
    """The branches for a large spruce that carries a whole winter of snow."""
    if not LADEN:
        for i, hang in enumerate((.32, .44, .56, .38, .50)):
            green = branch(i + 11, hang, True)
            white = pillow(f"Pillow{i}", i, hang, TWIGS[green.name])
            LADEN.append((green, white, close_hull(f"LadenHull{i}", green, white, (0, .16, .38, .62, .84), (-1, -.5, 0, .5, 1)),
                          close_hull(f"SmallHull{i}", green, white, (0, .24, .52, .80), (-1, 0, 1))))
    return LADEN


def forest_spruce(name, seed, needles, snow, layers=46):
    """A spruce of one metre high for the edge of the forest, with branches that hang, twigs that hang from those, and snow on most of them.
    It is only for the painting. From 15 metres a needle is thinner than a pixel, so tufts of needles do here."""
    rand, r = np.random.default_rng(seed), b.random.Random(seed)
    greens, whites = [], []
    for kind in range(3):
        hang, tufts = (.30, .42, .54)[kind], []
        stem = lambda u: np.stack([u, 0 * u, .10 * u - hang * u ** 1.7 + .16 * u ** 6], -1)

        def tuft(root, way, long, wide):
            side = np.cross(way, rand.normal(size=way.shape))
            side *= (wide / np.maximum(1e-6, np.linalg.norm(side, axis=1)))[:, None]
            tufts.append(np.stack([root - side, root + side, root + way * long[:, None]], 1))
        u = rand.uniform(.05, 1, 110)
        tuft(stem(u), np.array([.7, 0, 0]) + rand.normal(0, .5, (110, 3)), rand.uniform(.05, .08, 110), .010)
        for s in (-1, 1):
            for k in range(15):
                at = .08 + .90 * (k + rand.uniform(-.3, .3)) / 15
                root, wide = stem(np.array([at]))[0], spread(at) * rand.uniform(.8, 1.15)
                tip = root + np.array([wide * .75, s * wide, -.45 * wide])
                t = rand.uniform(.05, 1, 16)[:, None]
                spots = root + (tip - root) * t - np.array([0, 0, .12]) * wide * t * t
                tuft(spots, (tip - root) / np.linalg.norm(tip - root) + rand.normal(0, .42, (16, 3)), rand.uniform(.04, .07, 16), .008)
                tuft(spots[:9], np.array([.15, 0, -1.]) + rand.normal(0, .22, (9, 3)), rand.uniform(.05, .13, 9), .009)
        greens.append(np.concatenate(tufts))
        source = laden()[kind][1]
        helper = bpy.data.objects.new("Helper", source)
        bpy.context.scene.collection.objects.link(helper)
        less = helper.modifiers.new("Less", "DECIMATE")
        less.ratio = 420 / (2 * len(source.polygons))
        light = bpy.data.meshes.new_from_object(helper.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(helper)
        light.calc_loop_triangles()
        faces = np.empty(len(light.loop_triangles) * 3, np.int32)
        light.loop_triangles.foreach_get("vertices", faces)
        whites.append((corners(light), faces.reshape(-1, 3)))
        bpy.data.meshes.remove(light)
    points, faces, kinds, start = [], [], [], 0

    def add(p, f, kind):
        nonlocal start
        points.append(p)
        faces.append(f + start)
        kinds.append(np.full(len(f), kind, np.int32))
        start += len(p)
    trunk = np.array([(w * math.cos(a), w * math.sin(a), z) for z, w in ((-.02, .013), (.97, .002)) for a in (0, 1.57, 3.14, 4.71)])
    add(trunk, np.array([f for k in range(4) for f in ((k, (k + 1) % 4, k + 4), ((k + 1) % 4, (k + 1) % 4 + 4, k + 4))]), 0)
    fat = r.uniform(.17, .20)
    for i in range(layers):
        t = (i + r.uniform(-.3, .3)) / (layers - 1)
        t = min(1, max(0, t))
        count = r.randint(5, 7)
        for k in range(count):
            a, long = i * 2.4 + (k + r.uniform(-.3, .3)) / count * 6.283, (fat * (1 - t) ** .80 + .012) * r.uniform(.72, 1.18)
            lean, kind = .22 - .62 * t + r.gauss(0, .07), r.randrange(3)
            turn = np.array(Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(lean, 3, "Y")).T * long
            root = np.array([0, 0, .035 + .94 * t ** .97])
            p = greens[kind].reshape(-1, 3)
            add(p @ turn + root, np.arange(len(p)).reshape(-1, 3), 0)
            if r.random() < .72:
                p, f = whites[kind]
                add((p * (.97, r.uniform(.70, .95), r.uniform(.8, 1.05)) + (0, 0, .004)) @ turn + root, f, 1)
    points, faces, kinds = np.concatenate(points).astype(np.float32), np.concatenate(faces), np.concatenate(kinds)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", points.ravel())
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3, dtype=np.int32))
    mesh.materials.append(needles)
    mesh.materials.append(snow)
    mesh.polygons.foreach_set("material_index", kinds)
    mesh.update(calc_edges=True)
    land.log(f"{name}: {len(faces):,} triangles")
    return b.rounded(mesh)


def spruce(x, y, high, needles, snow, bark, seed, reach=.25, low=.09, heavy=None):
    """A spruce close to the player. Every branch is a thing of its own, so it moves in front of the others when the player leans.
    heavy = the material of thick soft snow. Without it the branches carry a thin crust of loose lumps, which is right for a small tree."""
    if heavy:
        for green, white, *_ in laden():
            if not green.materials:
                green.materials.append(needles)
                white.materials.append(heavy)
    elif not BRANCHES:
        for i, hang in enumerate((.22, .34, .46, .30, .40)):
            pair = (branch(i + 1, hang), cushion(i + 1, hang), branch_hull(f"BranchHull{i}", hang))
            pair[0].materials.append(needles)
            pair[1].materials.append(snow)
            BRANCHES.append(pair)
    r = b.random.Random(seed)
    z = float(b.level(x, y)[0]) - .1
    trunk = b.put("Trunk", b.rounded(b.meadow.shapes("Trunk", [b.lathe([(.020 * high * (1 - t) ** .9 + .006, t * high * .98) for t in np.linspace(0, 1, 9)], 12)], bark)), (x, y, z), 0, 1., None, True)
    trunk["faces"] = 160
    up, turn, count = low * high, r.uniform(0, 6.283), 0
    while up < high * .985:
        t = up / high
        long = high * reach * (1 - t) ** .82 + .10
        for k in range(6 if t < .75 else 5):
            a = turn + k / (6 if t < .75 else 5) * 6.283 + r.gauss(0, .12)
            s, rise = long * r.uniform(.80, 1.12), -.10 + .55 * t ** 2 + r.gauss(0, .05)
            i, kinds = r.randrange(5), LADEN if heavy else BRANCHES
            tall = s * .75 + .25 if heavy else s * .55 + .45 * min(1, high / 3)
            for kind, mesh in enumerate(kinds[i][:2]):
                made = b.put("Needles" if kind == 0 else "Snowy", mesh, (x, y, z + up), (0, -rise, a), (s, s, s if kind == 0 and not heavy else tall), None, True)
                if kind == 0:
                    made["hull"], made["faces"] = kinds[i][3 if heavy and s <= .5 else 2], 124 if s > .5 else 60
                else:
                    made["faces"] = 0  # The hull has room for both
            count += 1
        turn += 2.4
        up += high * (.052 - .022 * t) * r.uniform(.85, 1.15)
    return count
