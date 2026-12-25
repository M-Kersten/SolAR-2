"""Shared tools for the Blender scripts of the Mars trip. Nodes is the same small helper as in Docs/Planets/source/build_land.py."""
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np

SOURCE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(SOURCE)
sys.dont_write_bytecode = True
import gale  # noqa: E402

START = time.time()


def log(text):
    print(f"[{time.time() - START:5.1f}s] {text}", flush=True)


def rgb(code):
    values = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]


def bumps(p, size, octaves=4, gain=.5, ridged=False, seed=0):
    """Hills on hills on a 3D shape, from three flat noises."""
    x, y, z = p.T
    total, out = 0., np.zeros(len(p))
    for i in range(octaves):
        s, shift = size / 2.07 ** i, i * 5.3 + seed * 2.7
        layer = (gale.grad(x / s + shift, y / s + 3.1, seed) + gale.grad(y / s + 7.7, z / s - shift, seed + 3) + gale.grad(z / s + shift, x / s + 1.9, seed + 6)) * .62
        out += gain ** i * (1 - 2 * np.abs(layer) if ridged else layer)
        total += gain ** i
    return out / total


def ball(detail):
    shape = bmesh.new()
    bmesh.ops.create_icosphere(shape, subdivisions=detail, radius=1)
    points = np.array([v.co for v in shape.verts])
    faces = np.array([[v.index for v in f.verts] for f in shape.faces])
    shape.free()
    return points, faces


def make(name, points, faces, numbers=None, smooth=True):
    """A Blender object from numpy arrays. numbers: a value for every point that the material can use."""
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set("co", np.asarray(points, np.float32).ravel())
    corners = faces.shape[1]
    mesh.loops.add(faces.size)
    mesh.loops.foreach_set("vertex_index", np.asarray(faces, np.int32).ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", (np.arange(len(faces)) * corners).astype(np.int32))
    mesh.polygons.foreach_set("use_smooth", np.full(len(faces), smooth))
    mesh.update()
    for label, values in (numbers or {}).items():
        mesh.attributes.new(label, "FLOAT", "POINT").data.foreach_set("value", np.asarray(values, np.float32).ravel())
    made = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(made)
    return made


class Nodes:
    def __init__(self, tree):
        self.tree = tree
        tree.nodes.clear()

    def add(self, kind, **settings):
        node = self.tree.nodes.new(kind)
        for key, value in settings.items():
            setattr(node, key, value)
        return node

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        elif hasattr(value, "__len__") and len(value) == 3 and socket.type == "RGBA":
            socket.default_value = (*value, 1)
        else:
            socket.default_value = value

    def math(self, how, a, b=0., clamp=False):
        node = self.add("ShaderNodeMath", operation=how, use_clamp=clamp)
        self.put(node.inputs[0], a)
        self.put(node.inputs[1], b)
        return node.outputs[0]

    def place(self):
        return self.add("ShaderNodeNewGeometry").outputs["Position"]

    def local(self):
        return self.add("ShaderNodeTexCoord").outputs["Object"]

    def noise(self, where, scale, detail=5, rough=.55, stretch=None):
        if stretch:
            wide = self.add("ShaderNodeVectorMath", operation="MULTIPLY")
            self.put(wide.inputs[0], where)
            wide.inputs[1].default_value = stretch
            where = wide.outputs[0]
        node = self.add("ShaderNodeTexNoise")
        self.put(node.inputs["Vector"], where)
        for key, value in (("Scale", scale), ("Detail", detail), ("Roughness", rough)):
            node.inputs[key].default_value = value
        return node.outputs["Fac"]

    def step(self, value, low, high):
        node = self.add("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(node.inputs["Value"], value)
        node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = low, high
        return node.outputs["Result"]

    def mix(self, amount, a, b):
        node = self.add("ShaderNodeMix", data_type="RGBA")
        for socket, value in zip((node.inputs[0], node.inputs[6], node.inputs[7]), (amount, a, b)):
            self.put(socket, value)
        return node.outputs[2]

    def number(self, name):
        return self.add("ShaderNodeAttribute", attribute_name=name).outputs["Fac"]

    def upward(self):
        split = self.add("ShaderNodeSeparateXYZ")
        self.put(split.inputs[0], self.add("ShaderNodeNewGeometry").outputs["Normal"])
        return split.outputs["Z"]

    def bump(self, height, distance, below=None):
        node = self.add("ShaderNodeBump")
        node.inputs["Distance"].default_value = distance
        self.put(node.inputs["Height"], height)
        if below:
            self.put(node.inputs["Normal"], below)
        return node.outputs[0]

    def finish(self, colour, rough, normal=None):
        skin = self.add("ShaderNodeBsdfPrincipled")
        self.put(skin.inputs["Base Color"], colour)
        self.put(skin.inputs["Roughness"], rough)
        skin.inputs["Specular IOR Level"].default_value = .08
        if normal:
            self.put(skin.inputs["Normal"], normal)
        self.put(self.add("ShaderNodeOutputMaterial").inputs[0], skin.outputs[0])


def material(name):
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    return made, Nodes(made.node_tree)


def cycles(samples, bounces=2):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "METAL"
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = .03
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces, scene.cycles.diffuse_bounces = bounces + 1, bounces


def pixels(image):
    w, h = image.size
    data = np.empty(w * h * image.channels, np.float32)
    image.pixels.foreach_get(data)
    return data.reshape(h, w, -1)[::-1, :, :3]


def save(path, c, linear=True):
    """Picture from numbers. Pillow (in the normal python) turns it into jpg later."""
    if linear:
        c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055)
    h, w = c.shape[:2]
    with open(path, "wb") as f:
        f.write(f"P6\n{w} {h}\n255\n".encode())
        f.write((np.clip(c, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    log(f"picture {os.path.basename(path)}")


def simple(source, faces, voxel, name, floor=None, relax=0):
    """A light shape around a heavy one."""
    copy = source.copy()
    copy.data = source.data.copy()
    copy.name = name
    bpy.context.scene.collection.objects.link(copy)
    for kind, settings in (("REMESH", {"mode": "VOXEL", "voxel_size": voxel}), ("SMOOTH", {"factor": .5, "iterations": relax})) if voxel else ():
        if kind == "SMOOTH" and not relax:
            continue
        step = copy.modifiers.new(kind, kind)
        for key, value in settings.items():
            setattr(step, key, value)
    graph = bpy.context.evaluated_depsgraph_get()
    count = len(copy.evaluated_get(graph).data.loop_triangles) or sum(len(p.vertices) - 2 for p in copy.evaluated_get(graph).data.polygons)
    cut = copy.modifiers.new("Less", "DECIMATE")
    cut.ratio = min(1, faces / max(1, count))
    cut.use_collapse_triangulate = True
    mesh = bpy.data.meshes.new_from_object(copy.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    copy.modifiers.clear()
    copy.data = mesh
    if floor is not None:
        shape = bmesh.new()
        shape.from_mesh(mesh)
        bmesh.ops.delete(shape, geom=[f for f in shape.faces if all(v.co.z < floor for v in f.verts)], context="FACES")
        shape.to_mesh(mesh)
        shape.free()
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    mesh.materials.clear()
    return copy


def only(*objects):
    for other in bpy.context.scene.objects:
        other.select_set(False)
    for one in objects:
        one.select_set(True)
    bpy.context.view_layer.objects.active = objects[-1]


def unwrap(made, cell, cells, angle=66, gap=.012):
    """Lay the skin flat, and put it in its own square of the picture."""
    only(made)
    while made.data.uv_layers:
        made.data.uv_layers.remove(made.data.uv_layers[0])
    made.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=gap, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    layer = made.data.uv_layers[0].data
    uv = np.empty(len(layer) * 2, np.float32)
    layer.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    uv = (uv - uv.min(0)) / (uv.max(0) - uv.min(0)).max()
    uv = (np.array([cell % cells, cells - 1 - cell // cells]) + .012 + uv * .976) / cells
    layer.foreach_set("uv", uv.astype(np.float32).ravel())


def bake(pairs, size, reach, samples=24):
    """What the heavy shapes look like, on the skin of the light ones: colour with the dark of the corners, and the small bumps."""
    scene = bpy.context.scene
    cycles(samples, 1)
    scene.cycles.use_denoising = False
    made, n = material("Bake")
    out = {}
    aim = n.add("ShaderNodeTexImage")
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], n.add("ShaderNodeBsdfDiffuse").outputs[0])
    n.tree.nodes.active = aim
    for _, light in pairs:
        light.data.materials.clear()
        light.data.materials.append(made)
    for kind, count in (("DIFFUSE", 4), ("NORMAL", 4), ("AO", samples)):
        picture = bpy.data.images.new(kind, size, size, alpha=False, float_buffer=True)
        picture.colorspace_settings.name = "Non-Color" if kind != "DIFFUSE" else "Linear Rec.709"
        picture.generated_color = (.5, .5, 1, 1) if kind == "NORMAL" else (.5, .5, .5, 1)
        aim.image = picture
        scene.cycles.samples = count
        for heavy, light in pairs:
            for other in scene.objects:
                other.hide_render = other not in (heavy, light)
            only(heavy, light)
            settings = {"pass_filter": {"COLOR"}} if kind == "DIFFUSE" else {}
            bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=reach, max_ray_distance=reach * 2.6, use_clear=False, margin=max(4, size // 256), **settings)
        out[kind] = pixels(picture).copy()
        log(f"baked {kind}")
    return out["DIFFUSE"], out["NORMAL"], out["AO"]


def export(path, objects, tangents=True):
    """tangents: the directions in which a normal map was made. Without them, bumps on a simple shape get light from the wrong side."""
    for one in objects:
        one.data.materials.clear()
    only(*objects)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_yup=True, export_materials="NONE", export_apply=False, export_normals=True, export_tangents=tangents, export_animations=False)
