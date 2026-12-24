"""Tools to build a character from code: shapes, relief, wear, a packed texture, baked shadows and an FBX with bones.

A part is a function f(u, v) -> position. The mesh samples it on a coarse grid (us, vs), the textures sample it per pixel.
Units are metres. Positions are (side, up, front), with side + on the character's own left.
"""
from concurrent.futures import ThreadPoolExecutor
import math
import os

import bpy
from mathutils import Vector
import numpy as np

TAU = math.tau
UP = np.array([0, 1., 0])


# ------------------------------------------------------------------------------------------------ numbers

def vec(x, y, z):
    x, y, z = np.broadcast_arrays(x, y, z)
    return np.stack([x, y, z], -1).astype(float)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def spline(points, t):
    """Catmull-Rom through points, t in 0..1."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    s = np.clip(np.asarray(t, float), 0, 1) * (len(p) - 3)
    i = np.minimum(s.astype(int), len(p) - 4)
    f = (s - i)[..., None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


_table = np.random.default_rng(7).random((64, 64, 64))


def noise(p, scale, octaves=4, seed=0):
    """Soft random values from 0 to 1, in spots of about scale metres and smaller."""
    total, weight = 0, 0
    for o in range(octaves):
        q = p / scale * 2 ** o + seed * 7.31 + o * 3.7
        i = np.floor(q).astype(int)
        f = q - i
        f = f * f * (3 - 2 * f)
        value = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    w = np.abs(1 - dx - f[..., 0]) * np.abs(1 - dy - f[..., 1]) * np.abs(1 - dz - f[..., 2])
                    value = value + w * _table[(i[..., 0] + dx) % 64, (i[..., 1] + dy) % 64, (i[..., 2] + dz) % 64]
        total, weight = total + value * .55 ** o, weight + .55 ** o
    return total / weight


# ------------------------------------------------------------------------------------------------ shapes

def frame(up=UP, front=(0, 0, 1)):
    """Three directions for a part that stands askew: side, up, front."""
    up = unit(up)
    side = unit(np.cross(up, np.array(front, float)))
    return np.stack([side, up, np.cross(side, up)])


def tube(path, radius, reference=(0, 1, 0)):
    """A tube along path(v). radius(v) may return a pair (across, along the reference)."""
    def f(u, v):
        e = 1e-3
        c = path(v)
        tangent = unit(path(np.minimum(v + e, 1)) - path(np.maximum(v - e, 0)))
        side = unit(np.cross(tangent, np.broadcast_to(np.array(reference, float), tangent.shape)))
        up = np.cross(side, tangent)
        r = radius(v) if callable(radius) else np.full_like(np.asarray(v, float), radius)
        ra, rb = r if isinstance(r, tuple) else (r, r)
        return c + side * (np.cos(u * TAU) * ra)[..., None] + up * (np.sin(u * TAU) * rb)[..., None]
    if hasattr(path, "rows"):
        f.rows = path.rows
    return f


def along(*points):
    points = [np.array(p, float) for p in points]
    return lambda t: spline(points, t)


def bent(*points, radius=.03, steps=4):
    """A path of straight pieces with bends, like a bent pipe. Rows only where it bends."""
    points = [np.array(p, float) for p in points]
    line, marks = [points[0]], [0]
    for a, b, c in zip(points, points[1:], points[2:]):
        cut = min(radius, np.linalg.norm(b - a) * .45, np.linalg.norm(c - b) * .45)
        p, q = b + unit(a - b) * cut, b + unit(c - b) * cut
        for i in range(steps * 4 + 1):
            t = i / (steps * 4)
            if i % 4 == 0:
                marks.append(len(line))
            line.append((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q)
    marks.append(len(line))
    line = np.array(line + [points[-1]])
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    length /= length[-1]
    path = lambda t: np.stack([np.interp(t, length, line[:, i]) for i in range(3)], -1)
    path.rows = length[marks]
    return path


def lathe(profile, center, axis=UP, front=(0, 0, 1)):
    """Turns a profile [(radius, height)...] around an axis. Straight between the points; double a point for a sharp edge."""
    side, axis, front = frame(axis, front)
    profile = np.array(profile, float)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(profile, axis=0), axis=1))])
    rows = length / length[-1]
    # The corners are rounded a little, for the light
    fine = np.linspace(0, 1, 1601)
    soft = lambda values: np.convolve(np.pad(np.interp(fine, rows, values), 8, mode="edge"), np.ones(17) / 17, "valid")
    radius, height = soft(profile[:, 0]), soft(profile[:, 1])
    radius[0], radius[-1], height[0], height[-1] = profile[0, 0], profile[-1, 0], profile[0, 1], profile[-1, 1]
    def f(u, v):
        r, h = np.interp(v, fine, radius), np.interp(v, fine, height)
        return (np.array(center) + side * (np.cos(u * TAU) * r)[..., None] + front * (np.sin(u * TAU) * r)[..., None]
                + axis * h[..., None])
    f.rows = rows
    f.poles = (profile[0, 0] == 0, profile[-1, 0] == 0)
    return f


def prism(corners, radius, half, bevel, center, axes=np.eye(3), arc=2):
    """An extruded shape with rounded corners and bevelled edges. corners = [(side, front)...], half = half the height."""
    corners = np.array(corners, float)
    n = len(corners)
    if np.sum(corners[:, 0] * np.roll(corners[:, 1], -1) - np.roll(corners[:, 0], -1) * corners[:, 1]) < 0:
        corners = corners[::-1]
    line, normal, columns = [], [], []
    for i in range(n):
        a, b, c = corners[i - 1], corners[i], corners[(i + 1) % n]
        d0, d1 = unit(b - a), unit(c - b)
        n0, n1 = np.array([d0[1], -d0[0]]), np.array([d1[1], -d1[0]])
        half_turn = math.acos(np.clip(d0 @ d1, -1, 1)) / 2
        cut = radius * math.tan(half_turn)
        middle = b - d0 * cut - n0 * radius
        a0 = math.atan2(n0[1], n0[0])
        for k in range(17):
            t = a0 + 2 * half_turn * k / 16
            m = np.array([math.cos(t), math.sin(t)])
            if k % (16 // arc) == 0:
                columns.append(len(line))
            line.append(middle + m * radius)
            normal.append(m)
    line.append(line[0]); normal.append(normal[0])
    line, normal = np.array(line), np.array(normal)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    around = length / length[-1]
    size = np.abs(corners).max(0).min()
    q = np.linspace(0, math.pi / 2, 9)
    inset = np.concatenate([[bevel], bevel * (1 - np.sin(q)), bevel * (1 - np.cos(q)), [bevel]])
    height = np.concatenate([[-half], -half + bevel * (1 - np.cos(q)), half - bevel * (1 - np.sin(q)), [half]])
    scale = np.concatenate([[0], np.ones(18), [0]])
    step = np.hypot(np.diff(inset), np.diff(height)); step[0] = step[-1] = size
    v_at = np.concatenate([[0], np.cumsum(step)]); v_at /= v_at[-1]
    axes = np.array(axes, float)
    def f(u, v):
        w = np.mod(u, 1)
        at = lambda values: np.interp(w, around, values)
        s, d = np.interp(v, v_at, scale), np.interp(v, v_at, inset)
        x, z = (at(line[:, 0]) - at(normal[:, 0]) * d) * s, (at(line[:, 1]) - at(normal[:, 1]) * d) * s
        return np.array(center) + vec(x, np.interp(v, v_at, height), z) @ axes
    f.columns = around[columns]
    f.rows = v_at[[0, 1, 5, 9, 10, 14, 18, 19]]
    f.poles = (True, True)
    return f


def box(center, half, radius=.02, bevel=.012, axes=np.eye(3), arc=2):
    x, y, z = half
    return prism([(-x, -z), (x, -z), (x, z), (-x, z)], radius, y, bevel, center, axes, arc)


def shell(center, radius, across, pitch, thick=.006):
    """A slice of a ball around the side axis, like an eyelid. pitch = (from, to) in degrees, 0 is to the front, 90 is up."""
    def f(u, v):
        # Around the slice: outside, over the edge, and back along the inside
        s = np.interp(v, [0, .46, .5, .54, 1], [0, 1, 1, 1, 0])
        r = radius + thick * np.interp(v, [0, .46, .5, .54, 1], [1, 1, .5, 0, 0])
        a, b = np.radians(across) * (u * 2 - 1), np.radians(pitch[0] + (pitch[1] - pitch[0]) * s)
        return np.array(center) + vec(np.sin(a) * r, np.cos(a) * np.sin(b) * r, np.cos(a) * np.cos(b) * r)
    f.open = True
    return f


def mirrored(f):
    def g(u, v):
        return f(u, v) * np.array([-1, 1, 1])
    for name in ("rows", "columns", "poles", "open"):
        if hasattr(f, name):
            setattr(g, name, getattr(f, name))
    return g


# ------------------------------------------------------------------------------------------------ relief

def groove(distance, width=.004, depth=.003):
    return -depth * np.exp(-(distance / width) ** 2)


def plate(distance, rise, soft=.003):
    """Raised (or sunk, with a negative rise) where the distance is below zero."""
    return rise * smooth(-distance, -soft, soft)


def rect(x, y, w, h, r=.012):
    """Distance to a rectangle with round corners. Below zero is inside."""
    qx, qy = np.abs(x) - w + r, np.abs(y) - h + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def screws(x, y, places, radius=.010):
    """Returns where they are and their relief: a sunk ring around each head and a slot in it."""
    where, relief = np.zeros(np.shape(x), bool), 0
    for i, (a, b) in enumerate(places):
        d = np.hypot(x - a, y - b)
        c, s = math.cos(i * 1.9), math.sin(i * 1.9)
        where |= d < radius
        relief = relief + groove(d - radius - .002, .0025, .003) + groove((x - a) * c + (y - b) * s, .0018, .0022) * (d < radius * .75)
    return where, relief


LETTERS = {"A": "01110 10001 10001 11111 10001 10001 10001", "C": "01110 10001 10000 10000 10000 10001 01110", "E": "11111 10000 10000 11110 10000 10000 11111",
           "G": "01110 10001 10000 10111 10001 10001 01110", "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
           "K": "10001 10010 10100 11000 10100 10010 10001", "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
           "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
           "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100", "U": "10001 10001 10001 10001 10001 10001 01110",
           "V": "10001 10001 10001 10001 01010 01010 00100", "Y": "10001 10001 01010 00100 00100 00100 00100", "0": "01110 10001 10011 10101 11001 10001 01110",
           "1": "00100 01100 00100 00100 00100 00100 01110", "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
           "-": "00000 00000 00000 11111 00000 00000 00000", " ": "00000 00000 00000 00000 00000 00000 00000"}


def text(words, x, y, height):
    dots = np.array([[c == "1" for letter in words for c in LETTERS[letter].split()[row] + "0"] for row in range(7)])
    size = height / 7
    column, row = np.floor(x / size + dots.shape[1] / 2 - .5).astype(int), np.floor(3.5 - y / size).astype(int)
    inside = (column >= 0) & (column < dots.shape[1]) & (row >= 0) & (row < 7)
    return inside & dots[np.clip(row, 0, 6), np.clip(column, 0, dots.shape[1] - 1)]


# ------------------------------------------------------------------------------------------------ parts

class Character:
    def __init__(self, name, folder, size=2048, samples=96):
        self.name, self.folder, self.size, self.samples = name, folder, size, samples
        self.parts, self.bones, self.shapes, self.detail = [], {}, [], {}

    def bone(self, name, head, parent=None):
        self.bones[name] = (np.array(head, float), parent)

    def add(self, name, f, nu, nv, paint, bone, loop=False, plain=False, shapes=None, like=None, inside=None, wear=1.0, detail=None):
        """nu and nv may be None: then the shape gives its own columns and rows. plain = one colour, no place in the texture.
        like = the name of a part with the same shape, whose piece of texture this one shares. inside = a point inside.
        detail = more or less texture than its size asks for; without it the bone decides."""
        us = np.append(f.columns, 1) if nu is None else np.linspace(0, 1, nu + 1)
        vs = f.rows if nv is None else np.linspace(0, 1, nv + 1)
        if us[0] > 0:
            us = np.insert(us, 0, 0)
        is_open = getattr(f, "open", False)
        poles = getattr(f, "poles", (False, False))
        self.parts.append(dict(name=name, f=f, us=us, vs=vs, paint=paint, bone=bone, loop=loop, plain=plain, poles=poles, open=is_open,
                               shapes=shapes or {}, like=like, inside=inside, wear=wear, detail=detail or self.detail.get(bone if isinstance(bone, str) else bone[0], 1)))
        for key in shapes or {}:
            if key not in self.shapes:
                self.shapes.append(key)

    # -------------------------------------------------------------------------------------------- texture places

    def pack(self):
        """Every part gets a piece of the texture as large as its surface, laid out on shelves."""
        own = [p for p in self.parts if not p["plain"] and not p["like"]]
        a = np.linspace(0, 1, 65)
        gu, gv = np.meshgrid(a, a)
        for p in own:
            g = p["f"](gu, gv)
            w = np.linalg.norm(np.diff(g, axis=1), axis=-1).sum(1).max()
            h = np.linalg.norm(np.diff(g, axis=0), axis=-1).sum(0).mean()
            w, h = w * p["detail"], h * p["detail"]
            p["turn"] = h > w
            p["length"] = (h, w) if h > w else (w, h)
        order = sorted(own, key=lambda p: -p["length"][1])
        gap, spots = 8, 40
        def lay(density, keep=False):
            x = y = shelf = 0
            for p in order:
                w, h = (max(int(l * density), 10) + gap for l in p["length"])
                if w > self.size:
                    w = self.size
                if x + w > self.size:
                    x, y, shelf = 0, y + shelf, 0
                if keep:
                    p["px"] = (x, y, w, h)
                x, shelf = x + w, max(shelf, h)
            return y + shelf
        low, high = 20, 8000
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (mid, high) if lay(mid) <= self.size - spots else (low, mid)
        lay(low, True)
        plain = {}
        for p in self.parts:
            if p["plain"]:
                i = plain.setdefault(p["paint"], len(plain))
                p["px"], p["turn"] = (i * 24, self.size - 32, 24, 24), False
        for p in self.parts:
            if p["like"]:
                other = next(q for q in self.parts if q["name"] == p["like"])
                p["px"], p["turn"] = other["px"], other["turn"]
        print(f"KIT one pixel is {1000 / low:.2f} mm, {len(own)} pieces")

    def uv_rect(self, p):
        x, y, w, h = p["px"]
        m = 10 if p["plain"] else 4
        return (x + m) / self.size, (y + m) / self.size, (w - 2 * m) / self.size, (h - 2 * m) / self.size

    # -------------------------------------------------------------------------------------------- mesh

    @staticmethod
    def to_blender(p):
        return np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)

    @staticmethod
    def normals(f, u, v):
        e = 2e-3
        v = np.clip(v, 2 * e, 1 - 2 * e)
        n = np.cross(f(u + e, v) - f(u - e, v), f(u, v + e) - f(u, v - e))
        return unit(n)

    def sign(self, p):
        """1 when the normals of the function point outwards."""
        a = np.linspace(0, 1, 25)[:-1] + .02
        gu, gv = np.meshgrid(a, a)
        g = p["f"](gu, gv)
        du, dv = p["f"](gu + 1e-3, gv) - g, p["f"](gu, gv + 1e-3) - g
        middle = g.reshape(-1, 3).mean(0) if p["inside"] is None else np.array(p["inside"], float)
        return 1 if (np.cross(du, dv) * (g - middle)).sum() > 0 else -1

    def mesh(self, parts, name):
        verts, normals, faces, uvs, weights, moved = [], [], [], [], [], {}
        for p in parts:
            us, vs, sign = p["us"], p["vs"], self.sign(p)
            nu, nv = len(us) - 1, len(vs) - 1
            wrap = not p["open"]
            index, su, sv = {}, [], []
            base = len(verts)
            for j in range(nv if p["loop"] else nv + 1):
                pole = (j == 0 and p["poles"][0]) or (j == nv and p["poles"][1])
                for i in range(1 if pole else nu if wrap else nu + 1):
                    index[i, j] = base + len(su)
                    su.append(us[i]); sv.append(vs[j])
                for i in range(1 if pole else nu, nu + 1):
                    index.setdefault((i, j), index[0, j])
            su, sv = np.array(su), np.array(sv)
            points = p["f"](su, sv)
            assert np.isfinite(points).all(), p["name"]
            n = self.normals(p["f"], su, sv) * sign
            for k, v in enumerate(sv):
                if (v == 0 and p["poles"][0]) or (v == 1 and p["poles"][1]):
                    n[k] = unit(self.normals(p["f"], np.linspace(0, 1, 16, endpoint=False), np.full(16, v)).mean(0)) * sign
            verts.extend(points); normals.extend(n)
            for key, f in p["shapes"].items():
                moved.setdefault(key, []).append((base, f(su, sv)))
            bone = p["bone"] if isinstance(p["bone"], tuple) else (p["bone"], p["bone"], np.zeros_like)
            share = bone[2](sv)
            weights.extend(zip([bone[0]] * len(su), 1 - share, [bone[1]] * len(su), share))
            x0, y0, w, h = self.uv_rect(p)
            place = (lambda a, b: (x0 + w * b, y0 + h * a)) if p["turn"] else (lambda a, b: (x0 + w * a, y0 + h * b))
            for j in range(nv):
                for i in range(nu):
                    ring = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    ids = [index[a, b % nv if p["loop"] else b] for a, b in ring]
                    at = [place(us[a], vs[b]) for a, b in ring]
                    if ids[0] == ids[1]:
                        pieces = [(ids[1:], [place((us[i] + us[i + 1]) / 2, vs[j])] + at[2:])]
                    elif ids[2] == ids[3]:
                        pieces = [(ids[:3], at[:2] + [place((us[i] + us[i + 1]) / 2, vs[j + 1])])]
                    else:
                        # Cut in triangles here and not in Unity, because the painter has to know which way
                        pieces = [([ids[a] for a in cut], [at[a] for a in cut]) for cut in ((0, 1, 2), (0, 2, 3))]
                    for corner, spot in pieces:
                        faces.append(corner if sign > 0 else corner[::-1])
                        uvs.extend(spot if sign > 0 else spot[::-1])
        positions = self.to_blender(np.array(verts))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(positions.tolist(), [], faces)
        mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uvs).ravel())
        # The shader of the mascot draws LEDs where the second coordinates are above -500
        mesh.uv_layers.new(name="Screen").data.foreach_set("uv", np.full(len(uvs) * 2, -1000.))
        mesh.shade_smooth()
        # The exact normals of the shapes, so that flat faces look flat next to a bevel
        mesh.normals_split_custom_set_from_vertices(self.to_blender(np.array(normals)).tolist())
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        groups = {}
        for i, (a, of_a, b, of_b) in enumerate(weights):
            for bone, weight in ((a, of_a), (b, of_b)):
                if weight > 0:
                    if bone not in groups:
                        groups[bone] = obj.vertex_groups.new(name=bone)
                    groups[bone].add([i], float(weight), "ADD")
        if moved:
            obj.shape_key_add(name="Basis")
            for key in self.shapes:
                shape = positions.copy()
                for start, points in moved.get(key, []):
                    shape[start:start + len(points)] = self.to_blender(points)
                obj.shape_key_add(name=key).data.foreach_set("co", shape.ravel())
        return obj

    # -------------------------------------------------------------------------------------------- textures

    def bake(self, groups):
        """Soft contact shadows. Parts that move are baked apart, or their shadow would stay behind."""
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.samples = self.samples
        cycles = bpy.context.preferences.addons["cycles"].preferences
        try:
            cycles.compute_device_type = "METAL"
            cycles.get_devices()
            for device in cycles.devices:
                device.use = True
            scene.cycles.device = "GPU"
        except TypeError:
            pass                                                                    # no Mac: the processor does it
        scene.world = bpy.data.worlds.new("World")
        scene.world.light_settings.distance = .30
        scene.render.bake.margin = 6
        size, times = 1024, self.size // 1024
        result = np.ones((size, size))
        for i, group in enumerate(groups):
            obj = self.mesh([dict(p, shapes={}) for p in group], f"ao{i}")
            obj.data.uv_layers.active_index = 0
            image = bpy.data.images.new(f"ao{i}", size, size, float_buffer=True)
            image.generated_color = (1, 1, 1, 1)
            material = bpy.data.materials.new(f"ao{i}")
            material.use_nodes = True
            node = material.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            material.node_tree.nodes.active = node
            obj.data.materials.append(material)
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            scene.render.bake.use_clear = False
            bpy.ops.object.bake(type="AO")
            pixels = np.empty(size * size * 4, np.float32)
            image.pixels.foreach_get(pixels)
            result = np.minimum(result, pixels.reshape(size, size, 4)[..., 0])
            bpy.data.objects.remove(obj)
        for p in self.parts:
            if p["plain"]:
                x, y, w, h = (q // times for q in p["px"])
                result[y:y + h, x:x + w] = 1
        soft = lambda a: (np.roll(a, 1, 0) + a * 2 + np.roll(a, -1, 0)) / 4
        result = soft(soft(result.T).T)
        for axis in (0, 1):
            result = np.repeat(result, times, axis)
            result = sum(np.roll(result, i - times // 2, axis) for i in range(times)) / times
        return np.clip(result, 0, 1)

    def facets(self, p, u, v):
        """The position on the triangles of the mesh, as the graphics card sees them, so that painted lines stay straight."""
        us, vs = p["us"], p["vs"]
        grid = p["f"](*np.meshgrid(us, vs))
        i, j = np.clip(np.searchsorted(us, u, "right") - 1, 0, len(us) - 2), np.clip(np.searchsorted(vs, v, "right") - 1, 0, len(vs) - 2)
        a, b = ((u - us[i]) / (us[i + 1] - us[i]))[..., None], ((v - vs[j]) / (vs[j + 1] - vs[j]))[..., None]
        g00, g10, g01, g11 = grid[j, i], grid[j, i + 1], grid[j + 1, i], grid[j + 1, i + 1]
        at = np.where(a > b, g00 + (g10 - g00) * a + (g11 - g10) * b, g00 + (g01 - g00) * b + (g11 - g01) * a)
        if p["poles"][0]:
            at = np.where((j == 0)[..., None], g00 * (1 - b) + g01 * b + (g11 - g01) * (a - .5 + .5 * b), at)
        if p["poles"][1]:
            at = np.where((j == len(vs) - 2)[..., None], g01 * b + g00 * (1 - b) + (g10 - g00) * (a - .5 * b), at)
        return at

    def grid(self, p, k):
        x, y, w, h = p["px"]
        x0, y0, uw, uh = self.uv_rect(p)
        px = np.clip(((np.arange(w * k) + .5) / k / self.size + x / self.size - x0) / uw, 0, 1)
        py = np.clip(((np.arange(h * k) + .5) / k / self.size + y / self.size - y0) / uh, 0, 1)
        if p["turn"]:
            v, u = np.meshgrid(px, py)
        else:
            u, v = np.meshgrid(px, py)
        return (slice(y, y + h), slice(x, x + w)), u, v, lambda a: a.reshape(h, k, w, k, -1).mean((1, 3))

    def paint(self, occlusion, weather=None):
        """Colour, a mask (occlusion, smoothness, glow, metal) and a normal map from the relief of every part."""
        n = self.size
        color, mask, normal = np.zeros((n, n, 3)), np.zeros((n, n, 4)), np.zeros((n, n, 3))
        normal[..., 2] = 1
        color[:] = .5
        def draw(p):
            place, u, v, shrink = self.grid(p, 1 if p["plain"] else 3 if n < 4096 else 2)
            surface = None if p["plain"] else self.facets(p, u, v)
            layers, relief = ([(np.ones(u.shape), p["paint"])], 0) if p["plain"] else p["paint"](surface, u, v)
            c, m = np.zeros((*u.shape, 3)), np.zeros((*u.shape, 3))
            for where, (rgb, *finish) in layers:
                where = np.asarray(where, bool)
                c[where], m[where] = rgb, finish
            c, m = shrink(c), shrink(m)
            if not p["plain"]:
                if np.ndim(relief):
                    # The texture runs askew over most triangles, and the relief counts at right angles
                    right, over = np.gradient(surface, axis=1), np.gradient(surface, axis=0)
                    step = np.maximum(np.linalg.norm(right, axis=-1), 1e-4)
                    askew = (over * right).sum(-1) / step
                    across = np.gradient(relief, axis=1) / step
                    upwards = (np.gradient(relief, axis=0) - askew * across) / np.sqrt(np.maximum((over * over).sum(-1) - askew ** 2, 1e-8))
                    normal[place] = unit(shrink(unit(np.stack([-np.clip(across, -1.6, 1.6), -np.clip(upwards, -1.6, 1.6), np.ones_like(relief)], -1))))
                if weather and p["wear"]:
                    _, u1, v1, _ = self.grid(p, 1)
                    at = p["f"](u1, v1)
                    out = self.normals(p["f"], u1, v1) * self.sign(p)
                    bend = 0
                    for axis in (0, 1):
                        dp = np.gradient(at, axis=axis)
                        bend = np.maximum(bend, (np.gradient(out, axis=axis) * dp).sum(-1) / np.maximum((dp * dp).sum(-1), 1e-9))
                    # The shapes bend in small steps, and wear must not show those as stripes
                    for axis in (0, 1):
                        reach = min(4 * n // 2048, (bend.shape[axis] - 1) // 2)
                        bend = sum(np.roll(bend, i, axis) for i in range(-reach, reach + 1)) / (2 * reach + 1)
                    low = shrink(np.broadcast_to(np.asarray(relief, float), u.shape))[..., 0]
                    weather(c, m, at, out, bend, occlusion[place], low, p["wear"])
            color[place], mask[(*place, slice(1, 4))] = c, m

        with ThreadPoolExecutor(6) as pool:
            list(pool.map(draw, (p for p in self.parts if not p["like"])))
        mask[..., 0] = occlusion
        self.save("BaseColor", color)
        self.save("Mask", mask)
        self.save("Normal", normal * .5 + .5)

    def save(self, name, rgb):
        image = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0], alpha=rgb.shape[2] == 4)
        image.colorspace_settings.name = "Non-Color"
        rgba = np.ones((*rgb.shape[:2], 4), np.float32)
        rgba[..., :rgb.shape[2]] = rgb
        image.pixels.foreach_set(rgba.ravel())
        image.filepath_raw = os.path.join(self.folder, "Textures", f"{self.name}_{name}.png")
        image.file_format = "PNG"
        image.save()

    # -------------------------------------------------------------------------------------------- all together

    def build(self, apart, weather=None):
        """apart = groups of bones whose parts are baked on their own."""
        for d in ("Models", "Textures"):
            os.makedirs(os.path.join(self.folder, d), exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.pack()
        first = lambda p: p["bone"][0] if isinstance(p["bone"], tuple) else p["bone"]
        own = [p for p in self.parts if not p["like"]]
        groups = [[p for p in own if first(p) in bones] for bones in apart]
        groups.append([p for p in own if not any(first(p) in bones for bones in apart)])
        self.paint(self.bake([g for g in groups if g]), weather)

        armature = bpy.data.objects.new("Armature", bpy.data.armatures.new("Armature"))
        bpy.context.scene.collection.objects.link(armature)
        bpy.context.view_layer.objects.active = armature
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (head, parent) in self.bones.items():
            bone = armature.data.edit_bones.new(name)
            bone.head = Vector(self.to_blender(head))
            bone.tail = bone.head + Vector((0, 0, .1))
            if parent:
                bone.parent = armature.data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        obj = self.mesh(self.parts, self.name)
        obj.data.materials.append(bpy.data.materials.new(self.name))
        obj.parent = armature
        obj.modifiers.new("Armature", "ARMATURE").object = armature
        print("KIT vertices", len(obj.data.vertices), "triangles", sum(len(p.vertices) - 2 for p in obj.data.polygons))
        lo, hi = np.array([v.co for v in obj.data.vertices]).min(0), np.array([v.co for v in obj.data.vertices]).max(0)
        print("KIT width, length, height", (hi - lo).round(2), "lowest", lo[2].round(3))
        bpy.ops.object.select_all(action="DESELECT")
        for o in (armature, obj):
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=os.path.join(self.folder, "Models", self.name + ".fbx"), use_selection=True, bake_anim=False,
                                 mesh_smooth_type="OFF", add_leaf_bones=False)
