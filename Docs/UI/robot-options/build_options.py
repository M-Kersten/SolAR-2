"""Pictures of three ways for the robot to tell and ask things, instead of the sign on a stick.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_options.py -- screen images/screen.png 1600 96

The first word is screen, case or light, or closed or half for the screen on its way out. Sizes count in robots: the robot is about 1.2 high here and 21 cm in the game.
draw_words.py must run first: it draws the words in LEDs and the background.
"""
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "..")
TEMP = os.environ.get("TEMP_PICTURES", os.path.join(HERE, "temp"))
KIND, OUT, WIDTH, SAMPLES = (sys.argv[sys.argv.index("--") + 1:] + ["screen", "out.png", "800", "32"][len(sys.argv[sys.argv.index("--") + 1:]):])[:4]
WIDTH, SAMPLES = int(WIDTH), int(SAMPLES)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# --- Materials ----------------------------------------------------------------------------------------------------
def linear(hexa):
    parts = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return (*[c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in parts], 1)


def picture(path, colour=True):
    image = bpy.data.images.load(os.path.abspath(path), check_existing=True)
    if not colour:
        image.colorspace_settings.name = "Non-Color"
    return image


def paint(name, colour, rough=.45, metal=0., wear=.25, glow=0., bump=.0, scale=18):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = nodes["Principled BSDF"]
    surface.inputs["Metallic"].default_value = metal
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6
    where = nodes.new("ShaderNodeTexCoord")
    links.new(where.outputs["Object"], noise.inputs["Vector"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    c = linear(colour)
    mix.inputs[6].default_value = c
    mix.inputs[7].default_value = (*[x * (1 - wear) for x in c[:3]], 1)
    ramp = nodes.new("ShaderNodeMapRange")
    ramp.inputs[1].default_value, ramp.inputs[2].default_value = .42, .68
    links.new(noise.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs[0], mix.inputs[0])
    links.new(mix.outputs[2], surface.inputs["Base Color"])
    gloss = nodes.new("ShaderNodeMapRange")
    gloss.inputs[3].default_value, gloss.inputs[4].default_value = max(rough - .08, .03), min(rough + .16, 1)
    links.new(noise.outputs["Fac"], gloss.inputs[0])
    links.new(gloss.outputs[0], surface.inputs["Roughness"])
    if glow:
        surface.inputs["Emission Color"].default_value = c
        surface.inputs["Emission Strength"].default_value = glow
    if bump:
        relief = nodes.new("ShaderNodeBump")
        relief.inputs["Strength"].default_value = bump
        relief.inputs["Distance"].default_value = .01
        links.new(noise.outputs["Fac"], relief.inputs["Height"])
        links.new(relief.outputs[0], surface.inputs["Normal"])
    return material


def light(name, colour, strength, alpha=1.0):
    """Light that hangs in the air: it adds to what is behind it."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    out, add = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeAddShader")
    shine, clear = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent")
    shine.inputs[0].default_value = linear(colour)
    shine.inputs[1].default_value = strength
    clear.inputs[0].default_value = (alpha, alpha, alpha, 1)
    links.new(shine.outputs[0], add.inputs[0])
    links.new(clear.outputs[0], add.inputs[1])
    links.new(add.outputs[0], out.inputs[0])
    return material


def textured(name, colour, normal=None, mask=None, order="unity", glow=None, strength=0.):
    """order: unity = the mask of the mascot (corners, gloss, glow, metal), props = (corners, roughness, metal)."""
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = nodes["Principled BSDF"]
    base = nodes.new("ShaderNodeTexImage")
    base.image = picture(colour)
    links.new(base.outputs[0], surface.inputs["Base Color"])
    if normal:
        image, turn = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeNormalMap")
        image.image = picture(normal, False)
        links.new(image.outputs[0], turn.inputs["Color"])
        links.new(turn.outputs[0], surface.inputs["Normal"])
    if mask:
        image, split = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeSeparateColor")
        image.image = picture(mask, False)
        image.image.alpha_mode = "CHANNEL_PACKED"
        links.new(image.outputs[0], split.inputs[0])
        if order == "unity":
            turn = nodes.new("ShaderNodeInvert")
            links.new(split.outputs[1], turn.inputs["Color"])
            links.new(turn.outputs[0], surface.inputs["Roughness"])
            links.new(image.outputs["Alpha"], surface.inputs["Metallic"])
            surface["glow"] = 1
            material["split"] = split.name
        else:
            links.new(split.outputs[1], surface.inputs["Roughness"])
            links.new(split.outputs[2], surface.inputs["Metallic"])
    if glow:
        image = nodes.new("ShaderNodeTexImage")
        image.image = picture(glow)
        links.new(image.outputs[0], surface.inputs["Emission Color"])
        surface.inputs["Emission Strength"].default_value = strength
    return material


BRASS = paint("Brass", "#c9964a", .30, 1, .45)
CREAM = paint("Cream", "#f1e8d6", .38, 0, .10)
CORAL = paint("Coral", "#f0713f", .42, 0, .18)
TEAL = paint("Teal", "#12454a", .42, 0, .30)
DEEP = paint("Deep", "#0d3539", .62, 0, .35, bump=.35, scale=60)
INSIDE = paint("Inside", "#0a2326", .60, 0, .2)
FLAP = paint("Flap", "#14282a", .50, 0, .25)
STEEL = paint("Steel", "#9aa0ab", .34, 1, .25)
RUBBER = paint("Rubber", "#1d212c", .7)
WOOD = paint("Wood", "#7a4a26", .45, 0, .45, scale=9)
SAND_INK = paint("SandInk", "#f6ddb0", .55, 0, .10, glow=.22)
INK = paint("Ink", "#14282a", .6, 0, 0)


# --- Shapes -------------------------------------------------------------------------------------------------------
def thing(name, mesh, material, at=(0, 0, 0), turn=(0, 0, 0), parent=None):
    item = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(item)
    item.location, item.rotation_euler, item.parent = at, turn, parent
    if material:
        item.data.materials.append(material)
    return item


def box(size, material, at=(0, 0, 0), turn=(0, 0, 0), parent=None, round_=.01, segments=3):
    x, y, z = (s / 2 for s in size)
    mesh = bpy.data.meshes.new("Box")
    corners = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    mesh.from_pydata(corners, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    item = thing("Box", mesh, material, at, turn, parent)
    if round_:
        bevel = item.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments = min(round_, min(size) * .49), segments
        for face in mesh.polygons:
            face.use_smooth = True
        item.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return item


def rod(a, b, radius, material, parent=None, sides=24, end=None):
    a, b = Vector(a), Vector(b)
    mesh = bpy.data.meshes.new("Rod")
    way = (b - a).normalized()
    across = way.orthogonal().normalized()
    other = way.cross(across)
    points = [p + (across * math.cos(i * math.tau / sides) + other * math.sin(i * math.tau / sides)) * r
              for p, r in ((a, radius), (b, end if end is not None else radius)) for i in range(sides)]
    faces = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)] + [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))]
    mesh.from_pydata(points, [], faces)
    for face in mesh.polygons[:sides]:
        face.use_smooth = True
    return thing("Rod", mesh, material, parent=parent)


def ball(at, radius, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=radius)
    item = bpy.context.object
    item.location, item.parent = at, parent
    for face in item.data.polygons:
        face.use_smooth = True
    item.data.materials.append(material)
    return item


def words(text, height, material, at, turn=(math.pi / 2, 0, 0), font="Poppins/Poppins-Bold.ttf", parent=None, align="CENTER", depth=.002):
    curve = bpy.data.curves.new("Words", "FONT")
    curve.body, curve.size, curve.extrude = text, height, depth
    curve.font = bpy.data.fonts.load(os.path.abspath(os.path.join(ROOT, "Assets/Art/Fonts", font)), check_existing=True)
    curve.align_x, curve.align_y = align, "CENTER"
    item = bpy.data.objects.new("Words", curve)
    scene.collection.objects.link(item)
    item.data.materials.append(material)
    item.location, item.rotation_euler, item.parent = at, turn, parent
    return item


def empty(at, turn=(0, 0, 0), size=1.0):
    item = bpy.data.objects.new("Place", None)
    scene.collection.objects.link(item)
    item.location, item.rotation_euler, item.scale = at, turn, (size,) * 3
    return item


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.abspath(os.path.join(ROOT, path)))
    return {item.name.split(".")[0]: item for item in set(bpy.data.objects) - before}


# --- The robot ----------------------------------------------------------------------------------------------------
def robot(left, right, lean=0):
    """left and right are the directions of his arms. He stands with his nozzle at zero, looking at -Y."""
    art = os.path.join(ROOT, "Assets/Art/Mascot")
    parts = load("Assets/Art/Mascot/Models/Mascot.fbx")
    body, skeleton = parts["Mascot"], parts["Armature"]
    material = textured("Mascot", f"{art}/Textures/Mascot_BaseColor.png", f"{art}/Textures/Mascot_Normal.png", f"{art}/Textures/Mascot_Mask.png")
    nodes, links = material.node_tree.nodes, material.node_tree.links
    surface = nodes["Principled BSDF"]
    place, scale, face = nodes.new("ShaderNodeUVMap"), nodes.new("ShaderNodeMapping"), nodes.new("ShaderNodeTexImage")
    place.uv_map = "Screen"
    scale.inputs["Location"].default_value = (.5, .5, 0)
    scale.inputs["Scale"].default_value = (1 / 64, 1 / 48, 1)
    face.image, face.extension = picture(f"{TEMP}/face.png"), "CLIP"
    links.new(place.outputs[0], scale.inputs[0])
    links.new(scale.outputs[0], face.inputs[0])
    own = nodes.new("ShaderNodeMix")
    own.data_type, own.blend_type = "RGBA", "ADD"
    own.inputs[0].default_value = 1
    ring = nodes.new("ShaderNodeMix")
    ring.data_type = "RGBA"
    ring.inputs[6].default_value, ring.inputs[7].default_value = (0, 0, 0, 1), (*linear("#58d9ff")[:3], 1)
    links.new(nodes[material["split"]].outputs[2], ring.inputs[0])
    links.new(face.outputs[0], own.inputs[6])
    links.new(ring.outputs[2], own.inputs[7])
    links.new(own.outputs[2], surface.inputs["Emission Color"])
    surface.inputs["Emission Strength"].default_value = 1.6
    body.data.materials.clear()
    body.data.materials.append(material)

    for bone, way in (("Arm_L", left), ("Arm_R", right)):
        pose = skeleton.pose.bones[bone]
        rest = pose.bone.matrix_local
        turn = (rest.to_3x3() @ Vector((0, 1, 0))).rotation_difference(Vector(way).normalized())
        pose.matrix = Matrix.Translation(rest.translation) @ (turn.to_matrix() @ rest.to_3x3()).to_4x4()
    bpy.context.view_layer.update()
    head = skeleton.pose.bones["Head"]
    head.matrix = Matrix.Translation(head.matrix.translation) @ Euler((0, math.radians(lean), 0)).to_matrix().to_4x4() @ head.matrix.to_3x3().to_4x4()
    bpy.context.view_layer.update()

    shape = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = [body.matrix_world @ v.co for v in shape.data.vertices]
    low = min(p.z for p in points)
    root = empty((.02, .255, -low))
    skeleton.parent = root
    icon = load("Assets/Art/Mascot/Models/Mascot_Icon.fbx")
    sign = next(item for item in icon.values() if item.type == "MESH")
    glass = light("Icon", "#d8f6ff", 0)
    nodes, links = glass.node_tree.nodes, glass.node_tree.links
    image, power = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeMath")
    image.image = picture(f"{art}/Textures/Mascot_Icon_Next.png")
    power.operation, power.inputs[1].default_value = "MULTIPLY", 1.5
    links.new(image.outputs["Alpha"], power.inputs[0])
    links.new(power.outputs[0], next(n for n in nodes if n.type == "EMISSION").inputs[1])
    sign.data.materials.clear()
    sign.data.materials.append(glass)
    print("ROBOT", low, max(p.z for p in points), "ICON", sign.matrix_world.translation, sign.dimensions, sign.parent)
    for item in icon.values():
        if item.parent is None:
            item.location = (0, 0, .327)                                            # its middle is the middle of his belly
    # The light of his engine
    for i in range(5):
        rod((0, 0, .02 - i * .012), (0, 0, -.10 - i * .055), .075 - i * .010, light(f"Jet{i}", "#7fd0ff", .10), end=.012)
    return root


def keys(at, turn=(0, 0, 0), size=4.0, rail=True, parent=None):
    """The machine keys of the game."""
    models = os.path.join(ROOT, "Docs/UI/mars-trip/models")
    wood = bpy.data.materials.get("Props") or textured("Props", f"{models}/Props_Color.png", f"{models}/Props_Normal.png", f"{models}/Props_Surface.png", "props")
    place = empty(at, turn, size)
    place.parent = parent
    for name, item in load("Docs/UI/mars-trip/models/Keys.fbx").items():
        item.data.materials.clear()
        item.data.materials.append(wood)
        item.parent = place
        if name == "KeyLand":
            item.location.x -= .1195
        if name == "KeyBack":
            item.location.x += .1195
        if name == "KeyRail" and not rail:
            item.hide_render = True
    words("Let's go!", .034, INK, (-.1195, -.0212, 0), parent=place, depth=.0002)
    words("Not now", .034, INK, (.1195, -.0212, 0), parent=place, depth=.0002)
    return place


# --- 1. A screen that rolls out of his backpack -------------------------------------------------------------------
def screen(open_=1.0):
    """open_ = how far it is rolled out. Closed, the drum hangs on his back like a tube for posters."""
    closed = open_ == 0
    robot((.5, -.2, -1) if closed else (1, -.25, .10), (-.5, -.2, -1) if closed else (-1, -.35, .70), lean=0 if closed else -5)
    x0, x1, z0, z1 = .50, 2.36, .40, 1.21
    middle = (z0 + z1) / 2
    y0 = .10
    root = empty((x0, y0, 0), (0, 0, math.radians(-7)))
    if closed:
        tilt = math.radians(28)
        root.location, root.rotation_euler = (-math.sin(tilt) * middle, .33, .52 - math.cos(tilt) * middle), (0, tilt, 0)
    width = .05 + (x1 - x0 - .05) * max(open_, .02)

    # The drum that the screen comes out of, on an arm from the pack
    for a, b, r, m in ((z0 - .10, z1 + .10, .058, CREAM), (z0 - .135, z0 - .06, .066, BRASS), (z1 + .06, z1 + .135, .066, BRASS), (middle - .055, middle + .055, .0605, CORAL)):
        rod((0, 0, a), (0, 0, b), r, m, root, 40)
    rod((.05, 0, z0 - .02), (.05, 0, z1 + .02), .018, RUBBER, root)
    if not closed:
        rod((.08, .22, middle - .15), (.30, .26, middle - .15), .030, STEEL)
        rod((.30, .26, middle - .15), (x0, y0 + .02, middle), .026, STEEL)
        ball((.30, .26, middle - .15), .044, BRASS)
        ball((x0 - .02, y0 + .04, middle), .040, BRASS)

    # The sheet: thin, a little bent, with words in the same LEDs as his eyes
    columns, sag = 48, .055 * open_
    mesh = bpy.data.meshes.new("Sheet")
    points, faces, places = [], [], []
    for i in range(columns + 1):
        t = i / columns
        x, y = .05 + (width - .05) * t, -sag * math.sin(t * math.pi) * 1.0
        points += [(x, y, z0), (x, y, z1)]
        places += [(1 - (1 - t) * max(open_, .02), 0), (1 - (1 - t) * max(open_, .02), 1)]
    for i in range(columns):
        faces.append((i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1))
    mesh.from_pydata(points, [], faces)
    layer = mesh.uv_layers.new()
    for face in mesh.polygons:
        face.use_smooth = True
        for corner, vertex in zip(face.loop_indices, face.vertices):
            layer.data[corner].uv = places[vertex]
    glass = textured("Leds", f"{TEMP}/leds_color.png", glow=f"{TEMP}/leds_glow.png", strength=1.55)
    glass.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .22
    thing("Sheet", mesh, glass, parent=root)

    # Two thin booms that push it open, and the bar at the end
    for z in (z0 - .022, z1 + .022):
        for i in range(columns):
            a, b = i / columns, (i + 1) / columns
            rod(*[(.05 + (width - .05) * t, -sag * math.sin(t * math.pi) + .012, z) for t in (a, b)], .0125, BRASS, root, 12)
    rod((width, 0, z0 - .06), (width, 0, z1 + .06), .030, CREAM, root, 32)
    for z in (z0 - .075, z1 + .075):
        ball((width, 0, z), .035, CORAL, root)

    # The keys hang under the lower boom, and come when there is something to answer
    if open_ < 1:
        return
    drop = z0 - .175 - .069 * 3.4
    keys((width * .52, -sag - .005, drop + .06), size=3.5, parent=root)
    for x in (-.55, .55):
        rod((width * .52 + x, -sag * .75, z0 - .02), (width * .52 + x, -sag - .02, z0 - .13), .010, BRASS, root, 12)


# --- 2. A travel case with a departure board ----------------------------------------------------------------------
def case():
    robot((1, -.10, .28), (-1, -.35, .70), lean=-5)
    root = empty((1.46, .10, .33), (0, 0, math.radians(-7)))
    w, h, d = 2.02, .98, .17
    lid = empty((0, .10, 0), (math.radians(-9), 0, 0))
    lid.parent = root
    back = box((w, .05, h), DEEP, (0, d / 2, h / 2), parent=lid, round_=.05)
    for x in (-1, 1):
        box((.045, d, h), DEEP, (x * (w / 2 - .022), 0, h / 2), parent=lid, round_=.02)
        for z in (.055, h - .055):
            box((.13, d + .012, .13), BRASS, (x * (w / 2 - .058), .006, z), parent=lid, round_=.03)
    for z in (.022, h - .022):
        box((w, d, .045), DEEP, (0, 0, z), parent=lid, round_=.02)
    box((w - .10, .03, h - .10), INSIDE, (0, .03, h / 2), parent=lid, round_=.02)

    # The board: every letter is a pair of flaps
    rows = ["SHALL WE VISIT", "THE ROVER", "CURIOSITY?"]
    count, step, high = 16, .1155, .235
    flying = {(1, 11): 62, (1, 12): 24, (2, 12): 50, (2, 13): 75}
    for r, line in enumerate(rows):
        z = h - .215 - r * (high + .045)
        for i in range(count):
            x = (i - (count - 1) / 2) * step
            for side in (-1, 1):
                box((step - .012, .012, high / 2 - .003), FLAP, (x, 0, z + side * high / 4), parent=lid, round_=.006, segments=2)
            for side in (-1, 1):
                rod((x + side * (step / 2 - .008), -.008, z - .012), (x + side * (step / 2 - .008), -.008, z + .012), .006, BRASS, lid, 10)
            if (r, i) in flying:
                angle = math.radians(flying[r, i])
                half = high / 4
                box((step - .014, .008, high / 2 - .004), FLAP, (x, -.012 - math.sin(angle) * half, z + math.cos(angle) * half), (angle, 0, 0), lid, .004, 2)
            elif i < len(line) + 1 and i >= 1 and line[i - 1] != " ":
                words(line[i - 1], .195, SAND_INK, (x, -.0075, z), parent=lid, depth=.0008)
                box((step - .012, .004, .0045), INSIDE, (x, -.0095, z), parent=lid, round_=0)

    # The lower half with the keys, on its folding legs
    slope = empty((0, -.02, -.015), (math.radians(-38), 0, 0))
    slope.parent = root
    tall = .50
    box((w, .15, tall), DEEP, (0, .075, -tall / 2), parent=slope, round_=.045)
    box((w - .10, .02, tall - .09), WOOD, (0, -.002, -tall / 2), parent=slope, round_=.01)
    for x in (-1, 1):
        for z in (-.055, -tall + .055):
            box((.13, .165, .13), BRASS, (x * (w / 2 - .058), .072, z), parent=slope, round_=.03)
        box((.10, .03, .16), BRASS, (x * .80, -.012, 0), parent=slope, round_=.012)
    keys((0, -.028, -tall / 2 - .012), size=3.3, parent=slope)
    for x in (-.80, .80):
        for y, foot in ((-.16, -.42), (.12, .40)):
            rod((x, y, -.27), (x * 1.12, foot, -2.2), .024, WOOD, root)
            rod((x * 1.02, y + (foot - y) * .18, -.62), (x * 1.035, y + (foot - y) * .22, -.70), .029, BRASS, root)
    # A leather grip on top, where his hand rests
    for x in (-.80, -.52):
        rod((x, 0, h - .01), (x, 0, h + .055), .018, BRASS, lid)
    box((.34, .05, .045), CORAL, (-.66, 0, h + .065), parent=lid, round_=.02)


# --- 3. A picture of light ----------------------------------------------------------------------------------------
def lantern():
    robot((.92, -.50, .12), (-1, -.35, .70), lean=-5)
    # A little brass lantern in his hand
    hand = Vector((.47, -.27, .56))
    root = empty(hand)
    rod((0, 0, -.075), (0, 0, -.02), .070, BRASS, root, 40, end=.095)
    rod((0, 0, -.02), (0, 0, .015), .100, CREAM, root, 40)
    rod((0, 0, .015), (0, 0, .032), .092, BRASS, root, 40, end=.070)
    ball((0, 0, .022), .058, light("Lens", "#ffe2a8", 5), root)

    warm, cold = "#ffd48a", "#8fe6ff"
    screen_ = empty((1.52, .05, .78), (0, 0, math.radians(-7)))
    # The beam, from the lens to the edge of the picture
    corners = [Vector((-.96, 0, -.42)), Vector((.96, 0, -.42)), Vector((.96, 0, .44)), Vector((-.96, 0, .44))]
    bpy.context.view_layer.update()
    corners = [screen_.matrix_world @ c for c in corners]
    mesh = bpy.data.meshes.new("Beam")
    mesh.from_pydata([hand + Vector((0, 0, .03))] + corners, [], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)])
    thing("Beam", mesh, light("BeamLight", warm, .055))
    mesh = bpy.data.meshes.new("Field")
    mesh.from_pydata([(-.96, .01, -.42), (.96, .01, -.42), (.96, .01, .44), (-.96, .01, .44)], [], [(0, 1, 2, 3)])
    thing("Field", mesh, light("FieldLight", warm, .05, .62), parent=screen_)
    for z in (-.42, .44):
        rod((-.96, 0, z), (.96, 0, z), .0045, light("Edge", warm, 1.4), screen_, 8)
    for i in range(43):
        z = -.42 + i * .02
        rod((-.96, .008, z), (.96, .008, z), .0012, light(f"Line{i}", warm, .10), screen_, 4)
    bright = light("Bright", "#fff0cf", 1.9, .2)
    text = words("Shall we visit\nthe rover\nCuriosity?", .225, bright, (-.88, -.01, .02), parent=screen_, align="LEFT")
    text.data.space_line = .82

    # The place itself, small and made of light
    rover = load("Assets/Art/Planets/Curiosity/Models/Curiosity.fbx")
    ghost = bpy.data.materials.new("Ghost")
    ghost.use_nodes = True
    nodes, links = ghost.node_tree.nodes, ghost.node_tree.links
    nodes.clear()
    out, add = nodes.new("ShaderNodeOutputMaterial"), nodes.new("ShaderNodeAddShader")
    shine, clear, edge = nodes.new("ShaderNodeEmission"), nodes.new("ShaderNodeBsdfTransparent"), nodes.new("ShaderNodeLayerWeight")
    image, mix, power = nodes.new("ShaderNodeTexImage"), nodes.new("ShaderNodeMix"), nodes.new("ShaderNodeMapRange")
    image.image = picture(os.path.join(ROOT, "Assets/Art/Planets/Curiosity/Textures/Curiosity_BaseColor.png"))
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    mix.inputs[7].default_value = linear(cold)
    links.new(image.outputs[0], mix.inputs[6])
    links.new(mix.outputs[2], shine.inputs[0])
    edge.inputs[0].default_value = .35
    power.inputs[3].default_value, power.inputs[4].default_value = .30, 1.5
    links.new(edge.outputs["Facing"], power.inputs[0])
    links.new(power.outputs[0], shine.inputs[1])
    clear.inputs[0].default_value = (.62, .62, .62, 1)
    links.new(shine.outputs[0], add.inputs[0])
    links.new(clear.outputs[0], add.inputs[1])
    links.new(add.outputs[0], out.inputs[0])
    place = empty((.58, -.12, -.36), (0, 0, math.radians(28)))
    place.parent = screen_
    meshes = [item for item in rover.values() if item.type == "MESH"]
    size = max(max(item.dimensions) for item in meshes)
    place.scale = (.56 / size,) * 3
    for item in rover.values():
        if item.parent is None:
            item.parent = place
    for item in meshes:
        item.data.materials.clear()
        item.data.materials.append(ghost)

    # Keys of light
    for x, colour, text in ((-.47, "#ff9a6a", "Let's go!"), (.47, warm, "Not now")):
        frame = [(x - .40, -.62), (x + .40, -.62), (x + .40, -.86), (x - .40, -.86)]
        for a, b in zip(frame, frame[1:] + frame[:1]):
            rod((a[0], 0, a[1]), (b[0], 0, b[1]), .008, light("KeyEdge", colour, 2.0), screen_, 8)
        mesh = bpy.data.meshes.new("KeyField")
        mesh.from_pydata([(a, .01, b) for a, b in frame[::-1]], [], [(0, 1, 2, 3)])
        thing("KeyField", mesh, light("KeyLight", colour, .16, .55), parent=screen_)
        words(text, .125, bright, (x, -.01, -.74), parent=screen_)


# --- Light, camera ------------------------------------------------------------------------------------------------
def stage():
    world = bpy.data.worlds.new("Mars")
    scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    where, turn, sky = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping"), nodes.new("ShaderNodeTexEnvironment")
    turn.inputs["Rotation"].default_value = (0, 0, math.radians(-130.5))
    sky.image = picture(f"{TEMP}/mars.jpg")
    links.new(where.outputs["Generated"], turn.inputs[0])
    links.new(turn.outputs[0], sky.inputs[0])
    links.new(sky.outputs[0], nodes["Background"].inputs[0])
    nodes["Background"].inputs[1].default_value = 1.25

    # The rover that he points at, 16 metres away. The eyes are 1.6 metres above the ground
    far, wide = 92, 16.8
    art = os.path.join(ROOT, "Assets/Art/Planets/Curiosity/Textures/Curiosity")
    skin = textured("Rover", f"{art}_BaseColor.png", f"{art}_Normal.png", f"{art}_Mask.png")
    spot = empty((.86 - .385 * 1.155 * far, far - 3.55, .66 - 9.2), (0, 0, math.radians(35)))
    parts = load("Assets/Art/Planets/Curiosity/Models/Curiosity.fbx")
    shapes = [item for item in parts.values() if item.type == "MESH"]
    spot.scale = (wide / max(max(item.dimensions) for item in shapes),) * 3
    for item in parts.values():
        if item.parent is None:
            item.parent = spot
    for item in shapes:
        item.data.materials.clear()
        item.data.materials.append(skin)

    def lamp(at, to, size, power, colour):
        data = bpy.data.lights.new("Lamp", "AREA")
        data.shape, data.size, data.energy, data.color = "DISK", size, power, colour
        item = bpy.data.objects.new("Lamp", data)
        scene.collection.objects.link(item)
        item.location = at
        item.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        item.visible_camera = False
    lamp((-1.5, -3.6, 3.4), (.6, 0, .6), 2.2, 120, (1, .94, .86))
    lamp((-4.5, 1.6, 1.2), (.4, 0, .7), 1.2, 170, (.80, .92, 1))
    lamp((-60, 40, 40), (-40, 88, -5), 20, 90000, (1, .92, .82))
    lamp((4.2, -2.0, 1.6), (.8, 0, .5), 2.0, 45, (1, .78, .58))

    data = bpy.data.cameras.new("Eyes")
    data.sensor_width, data.angle = 36, math.radians(60)
    camera = bpy.data.objects.new("Eyes", data)
    scene.collection.objects.link(camera)
    camera.location, camera.rotation_euler = (.86, -3.55, .66), (math.pi / 2, 0, 0)
    scene.camera = camera


{"screen": screen, "closed": lambda: screen(0), "half": lambda: screen(.45), "case": case, "light": lantern}[KIND]()
stage()
scene.render.engine = "CYCLES"
settings = bpy.context.preferences.addons["cycles"].preferences
settings.compute_device_type = "METAL"
settings.get_devices()
for device in settings.devices:
    device.use = True
scene.cycles.device = "GPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 64
scene.render.resolution_x, scene.render.resolution_y = WIDTH, WIDTH * 5 // 8
scene.view_settings.view_transform = "Standard"
scene.use_nodes = True
tree = scene.node_tree
tree.nodes.clear()
layers, glare, out = tree.nodes.new("CompositorNodeRLayers"), tree.nodes.new("CompositorNodeGlare"), tree.nodes.new("CompositorNodeComposite")
glare.glare_type = "BLOOM"
glare.quality = "HIGH"
try:
    glare.inputs["Threshold"].default_value, glare.inputs["Strength"].default_value = 1.0, .35
except (KeyError, AttributeError):
    glare.threshold, glare.mix = 1.0, -.6
tree.links.new(layers.outputs[0], glare.inputs[0])
tree.links.new(glare.outputs[0], out.inputs[0])
scene.render.filepath = os.path.abspath(OUT)
bpy.ops.render.render(write_still=True)
