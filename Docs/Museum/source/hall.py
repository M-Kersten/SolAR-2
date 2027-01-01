"""The parts for scenes.py, which draws the ways to play in a museum, with the real kiosk, deck and characters of the game. Run with Blender:

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scenes.py -- <folder> [scene ...]

PART=.4 SAMPLES=32 gives a quick look. Metres, Z up, the camera stands at -Y and everything shows its front to -Y."""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Shop", "source"))
import cast  # noqa: E402  Wubbo and the spacecraft, posed and lit as in the game

ROOT = cast.ROOT
ART = os.path.join(ROOT, "Assets", "Art")
DOCS = os.path.join(ROOT, "Docs")
SETS = dict(Kiosk="Props/Textures/Kiosk", KioskThings="Props/Textures/KioskThings", Deck="Places/Textures/Deck", Suitcase="Minigames/Suitcase/Textures/Suitcase",
            Horn="Minigames/Shout/Textures/Horn", Record="Minigames/Shout/Textures/Record", LaunchBox="Minigames/Launch/Textures/LaunchBox",
            Lantern="Places/Textures/Deck")
TEAL, DEEP, SAND, CORAL, OAK, BRASS, INK = "12454a", "0d3539", "ebd3a6", "f08a5d", "b07f4c", "c39a4a", "14282a"
SKIN = ["f0c6a4", "8a5a3c", "d9a47c", "5d3b28", "e8b892"]
cache = {}


def rgb(code):
    return (*cast.linear([int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]), 1)


def plain(code, rough=.55, metal=0., glow=0.):
    key = (code, rough, metal, glow)
    if key not in cache:
        mat = bpy.data.materials.new("Plain " + code)
        mat.use_nodes = True
        skin = mat.node_tree.nodes["Principled BSDF"]
        skin.inputs["Base Color"].default_value = rgb(code)
        skin.inputs["Roughness"].default_value, skin.inputs["Metallic"].default_value = rough, metal
        if glow:
            skin.inputs["Emission Color"].default_value, skin.inputs["Emission Strength"].default_value = rgb(code), glow
        cache[key] = mat
    return cache[key]


def baked(name):
    """The colour, surface (shade, rough, metal) and normal pictures of a set of props."""
    if name in cache:
        return cache[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree, link = mat.node_tree, mat.node_tree.links.new
    skin = tree.nodes["Principled BSDF"]
    if name == "KioskPrints":
        colour = cast.picture(tree, os.path.join(ART, "Props/Textures/KioskPrints.png"))
        link(colour.outputs[0], skin.inputs["Base Color"])
        skin.inputs["Roughness"].default_value = .7
        cache[name] = mat
        return mat
    base = os.path.join(ART, SETS[name])
    colour, surface, normal = cast.picture(tree, base + "_Color.png"), cast.picture(tree, base + "_Surface.png", True), cast.picture(tree, base + "_Normal.png", True)
    link(colour.outputs[0], skin.inputs["Base Color"])
    split, bump = tree.nodes.new("ShaderNodeSeparateColor"), tree.nodes.new("ShaderNodeNormalMap")
    link(surface.outputs[0], split.inputs[0])
    link(split.outputs["Green"], skin.inputs["Roughness"])
    link(split.outputs["Blue"], skin.inputs["Metallic"])
    link(normal.outputs[0], bump.inputs["Color"])
    link(bump.outputs[0], skin.inputs["Normal"])
    cache[name] = mat
    return mat


def model(path, at=(0, 0, 0), turn=0, scale=1., leave=(), only=None, rename=None, mirror=False):
    """A model of the game. `leave` are parts that stay out."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ART, path), use_anim=False)
    holder = bpy.data.objects.new(os.path.basename(path), None)
    bpy.context.collection.objects.link(holder)
    for part in [o for o in bpy.data.objects if o not in before and o is not holder]:
        if part.type == "MESH":
            if any(part.name.startswith(x) for x in leave) or (only and not any(part.name.startswith(x) for x in only)):
                bpy.data.objects.remove(part)
                continue
            names = [m.name.split(".")[0] if m else "" for m in part.data.materials]
            for i, name in enumerate(names):
                name = (rename or {}).get(name, name)
                part.data.materials[i] = baked(name) if name in SETS or name == "KioskPrints" else part.data.materials[i]
        if part.parent is None:
            part.parent = holder
    sizes = scale if isinstance(scale, tuple) else (scale, scale, scale)
    holder.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Diagonal((*sizes, 1))
    bpy.context.view_layer.update()
    return holder


def solid(mesh, mat, smooth=True, parent=None):
    data = bpy.data.meshes.new("Part")
    mesh.to_mesh(data)
    mesh.free()
    data.materials.append(mat)
    for polygon in data.polygons:
        polygon.use_smooth = smooth
    thing = bpy.data.objects.new("Part", data)
    bpy.context.collection.objects.link(thing)
    thing.parent = parent
    return thing


def tube(a, b, ra, rb, mat, parent=None, flat=1., caps=True, sides=28):
    """A round bar from a to b, thicker or thinner on the way, with round ends."""
    a, b = Vector(a), Vector(b)
    along = b - a
    long = max(along.length, 1e-5)
    rings = []
    if caps:
        rings += [(-math.cos(t * math.pi / 12) * ra, math.sin(t * math.pi / 12) * ra) for t in range(7)]
        rings += [(long + math.sin(t * math.pi / 12) * rb, math.cos(t * math.pi / 12) * rb) for t in range(7)]
    else:
        rings = [(0, 0), (0, ra), (long, rb), (long, 0)]
    mesh = bmesh.new()
    turn = along.to_track_quat("Z", "Y").to_matrix() if along.length > 1e-5 else Matrix.Identity(3)
    loops = []
    for up, radius in rings:
        loops.append([mesh.verts.new(turn @ Vector((math.cos(s * math.tau / sides) * max(radius, 1e-5), math.sin(s * math.tau / sides) * max(radius, 1e-5) * flat, up)) + a)
                      for s in range(sides)])
    for one, two in zip(loops, loops[1:]):
        for s in range(sides):
            mesh.faces.new((one[s], one[(s + 1) % sides], two[(s + 1) % sides], two[s]))
    thing = solid(mesh, mat, caps, parent)
    if not caps:
        for p in thing.data.polygons:
            p.use_smooth = abs(p.normal.dot(along.normalized())) < .5
    return thing


def ball(at, radius, mat, parent=None, stretch=(1, 1, 1)):
    mesh = bmesh.new()
    bmesh.ops.create_uvsphere(mesh, u_segments=32, v_segments=20, radius=radius)
    for v in mesh.verts:
        v.co = Vector((v.co.x * stretch[0], v.co.y * stretch[1], v.co.z * stretch[2])) + Vector(at)
    return solid(mesh, mat, True, parent)


def box(low, high, mat, parent=None, soft=.01, turn=None):
    mesh = bmesh.new()
    bmesh.ops.create_cube(mesh, size=1)
    low, high = Vector(low), Vector(high)
    for v in mesh.verts:
        v.co = Vector((v.co[i] * (high[i] - low[i]) for i in range(3))) + (low + high) / 2
    thing = solid(mesh, mat, False, parent)
    if soft:
        edge = thing.modifiers.new("Soft", "BEVEL")
        edge.width, edge.segments = soft, 4
        for p in thing.data.polygons:
            p.use_smooth = True
        thing.modifiers.new("Flat", "WEIGHTED_NORMAL")
    if turn:
        thing.matrix_local = turn
    return thing


def group(at=(0, 0, 0), turn=0, scale=1., tilt=0):
    holder = bpy.data.objects.new("Group", None)
    bpy.context.collection.objects.link(holder)
    holder.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Scale(scale, 4)
    return holder


def screen(path, wide, high, parent=None, at=(0, 0, 0), light=1., crop=(0, 0, 1, 1), tilt=0):
    """A picture that gives light, upright, seen from -Y. `crop` is left, bottom, right, top."""
    mesh = bmesh.new()
    layer = mesh.loops.layers.uv.new("UVMap")
    corners = [(-wide / 2, 0, -high / 2), (wide / 2, 0, -high / 2), (wide / 2, 0, high / 2), (-wide / 2, 0, high / 2)]
    face = mesh.faces.new([mesh.verts.new(c) for c in corners])
    for loop, uv in zip(face.loops, ((crop[0], crop[1]), (crop[2], crop[1]), (crop[2], crop[3]), (crop[0], crop[3]))):
        loop[layer].uv = uv
    mat = bpy.data.materials.new("Screen")
    mat.use_nodes = True
    tree = mat.node_tree
    skin = tree.nodes["Principled BSDF"]
    art = cast.picture(tree, path if os.path.isabs(path) else os.path.join(ROOT, path))
    tree.links.new(art.outputs[0], skin.inputs["Emission Color"])
    skin.inputs["Base Color"].default_value, skin.inputs["Roughness"].default_value = (.01, .01, .01, 1), .35
    skin.inputs["Emission Strength"].default_value = light
    if not light:
        tree.links.new(art.outputs[0], skin.inputs["Base Color"])
        skin.inputs["Roughness"].default_value = .75
    thing = solid(mesh, mat, False, parent)
    thing.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.radians(tilt), 4, "X")
    return thing


def person(at, turn=0, tall=1.7, shirt="f08a5d", legs="2b4a5e", skin=0, hair="3a2a20", left=None, right=None, lean=0, headset=False, look=(0, 0),
           sit=False, long_hair=False, vest=None, shoes="f3e6cc", wheels=False):
    """A clay visitor who looks to -Y. Hands are given in the size of the body: side (+ is the own left), front, up, all 0 to 1 of the length.
    `look` is down and to the own left, in degrees. `lean` bends the body forward."""
    h = tall
    top = group((at[0], at[1], at[2] if len(at) > 2 else 0), turn)
    flesh, cloth, trousers, sole = plain(SKIN[skin], .5), plain(shirt, .8), plain(legs, .8), plain(shoes, .6)
    child = h < 1.5
    thick = 1.12 if child else 1.
    hip = .47 if not sit else .30
    seat = Vector((0, 0, hip * h))
    bend = Matrix.Rotation(math.radians(lean), 3, "X")
    up = lambda x, y, z: seat + bend @ Vector((x * h, y * h, (z - .47) * h))
    for side in (-1, 1):
        a = seat + Vector((side * .052 * h, 0, 0))
        if sit:
            knee = a + Vector((side * .01 * h, -.24 * h, .01 * h))
            foot = Vector((knee.x, knee.y - .03 * h, .10 * h if wheels else .045 * h))
        else:
            knee = Vector((side * .058 * h, -.012 * h, .26 * h))
            foot = Vector((side * .062 * h, .012 * h, .045 * h))
        tube(a, knee, .055 * h * thick, .042 * h * thick, trousers, top)
        tube(knee, foot, .042 * h * thick, .034 * h * thick, trousers, top)
        tube(foot + Vector((0, .008 * h, -.018 * h)), foot + Vector((side * .008 * h, -.075 * h, -.022 * h)), .026 * h, .024 * h, sole, top)
    # The body: hips, belly, chest, each a flat round shape
    chest = plain(vest, .75) if vest else cloth
    tube(up(0, 0, .47), up(0, 0, .56), .088 * h * thick, .088 * h * thick, trousers, top, .72)
    body = tube(up(0, 0, .55), up(0, .004, .755), .092 * h * thick, .098 * h * thick, chest, top, .72)
    tube(up(-.075, 0, .775), up(.075, 0, .775), .047 * h, .047 * h, chest, top)
    tube(up(0, 0, .79), up(0, -.005, .87), .032 * h, .032 * h, flesh, top)
    size = (.082 if child else .068) * h
    head = group((0, 0, 0))
    head.parent = top
    head.matrix_local = Matrix.Translation(up(0, -.012, .895 + (.012 if child else 0))) @ Matrix.Rotation(math.radians(look[1]), 4, "Z") @ Matrix.Rotation(math.radians(lean * .4 + look[0]), 4, "X")
    ball((0, 0, 0), size, flesh, head, (.92, 1., 1.12))
    wig = plain(hair, .85)
    ball((0, size * .14, size * .16), size * 1.05, wig, head, (.95, .98, 1.06))
    if long_hair:
        tube((0, size * .55, 0), (0, size * .75, -size * 1.5), size * .68, size * .42, wig, head, .6)
    for side in (-1, 1):
        ball((side * size * .92, -size * .05, -size * .05), size * .2, flesh, head, (.5, .8, 1))
        if not headset:
            ball((side * size * .34, -size * .93, size * .02), size * .085, plain(INK, .3), head)
    if headset:
        wide = max(size * 1.02, .078)
        box((-wide, -size * 1.0 - .062, -size * .34), (wide, -size * .55, size * .46), plain("f2f0ea", .35), head, .028)
        box((-wide * .86, -size * 1.0 - .066, -size * .22), (wide * .86, -size * 1.0 - .05, size * .34), plain("20262a", .15), head, .008)
        strap = plain("34383b", .8)
        for side in (-1, 1):
            tube((side * size * .93, -size * .6, size * .06), (side * size * 1.0, size * .3, size * .12), .012, .012, strap, head)
            tube((side * size * 1.0, size * .3, size * .12), (0, size * 1.24, size * .1), .012, .012, strap, head)
        tube((0, -size * .8, size * .5), (0, size * .1, size * 1.26), .010, .010, strap, head)
        tube((0, size * .1, size * 1.26), (0, size * 1.22, size * .12), .010, .010, strap, head)
    for side, hand in ((1, left), (-1, right)):
        shoulder = up(side * .098, 0, .775)
        if hand is None:
            goal = up(side * .135, -.03, .44)
        else:
            goal = Vector((hand[0] * h, -hand[1] * h, hand[2] * h))
        reach, part = goal - shoulder, .175 * h
        if reach.length > part * 1.98:
            goal, reach = shoulder + reach.normalized() * part * 1.98, reach.normalized() * part * 1.98
        out = math.sqrt(max(part ** 2 - (reach.length / 2) ** 2, 0))
        hint = Vector((side * .55, .35, -1))
        hint = (hint - reach.normalized() * hint.dot(reach.normalized())).normalized()
        elbow = shoulder + reach / 2 + hint * out
        tube(shoulder, elbow, .036 * h * thick, .030 * h * thick, cloth, top)
        tube(elbow, elbow + (goal - elbow) * .45, .030 * h * thick, .027 * h * thick, cloth, top)
        tube(elbow + (goal - elbow) * .4, goal, .022 * h * thick, .019 * h * thick, flesh, top)
        ahead = (goal - elbow).normalized()
        ball(goal + ahead * .02 * h, .027 * h, flesh, top)
        tube(goal + ahead * .02 * h, goal + ahead * .052 * h, .017 * h, .013 * h, flesh, top)
    if wheels:
        rubber, steel = plain("26292b", .7), plain("b9bdbf", .3, .9)
        for side in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=.29, minor_radius=.017, major_segments=48, location=(0, 0, 0), rotation=(0, math.radians(90), 0))
            ring = bpy.context.object
            ring.data.materials.append(rubber)
            ring.parent = top
            ring.location = (side * .27, .06, .307)
            for k in range(8):
                t = k * math.pi / 8
                tube((side * .27, .06 + math.cos(t) * .28, .307 + math.sin(t) * .28), (side * .27, .06 - math.cos(t) * .28, .307 - math.sin(t) * .28), .003, .003, steel, top)
            tube((side * .2, -.42, .06), (side * .2, -.36, .06), .055, .055, rubber, top)
            tube((side * .21, .16, .4), (side * .21, .2, .92), .012, .012, steel, top)
        box((-.22, -.2, seat.z - .1 * h - .02), (.22, .2, seat.z - .055 * h), plain(TEAL, .7), top, .02)
        box((-.21, .15, seat.z - .02), (.21, .185, seat.z + .42), plain(TEAL, .7), top, .015)
    return top


def world(path, eye, ahead=0, picture=0, radius=3., wide=80, soft=22, light=1., low=-40, high=70, parent=None):
    """What a player with a headset sees around them, as a piece of a globe around the eyes. `ahead` is where its middle is (0 is +Y, away from
    the camera, + is to the left), `picture` which part of the painting is there, `wide` half of its angle."""
    mesh = bmesh.new()
    bmesh.ops.create_uvsphere(mesh, u_segments=96, v_segments=64, radius=radius)
    for v in mesh.verts:
        v.co += Vector(eye)
    mat = bpy.data.materials.new("World")
    mat.use_nodes = True
    tree, link = mat.node_tree, mat.node_tree.links.new
    new = tree.nodes.new
    place, away, turn, art = new("ShaderNodeNewGeometry"), new("ShaderNodeVectorMath"), new("ShaderNodeVectorRotate"), new("ShaderNodeTexEnvironment")
    away.operation, away.inputs[1].default_value = "SUBTRACT", eye
    link(place.outputs["Position"], away.inputs[0])
    turn.rotation_type = "Z_AXIS"
    turn.inputs["Angle"].default_value = math.radians(-90 - ahead - picture)
    link(away.outputs[0], turn.inputs["Vector"])
    art.image = bpy.data.images.load(os.path.join(ROOT, path), check_existing=True)
    link(turn.outputs[0], art.inputs[0])
    far = new("ShaderNodeVectorMath")
    far.operation = "NORMALIZE"
    link(away.outputs[0], far.inputs[0])

    def number(how, a, b, c=None):
        node = new("ShaderNodeMath")
        node.operation = how
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                node.inputs[i].default_value = x
            else:
                link(x, node.inputs[i])
        return node.outputs[0]

    def fade(value, start, end):
        node = new("ShaderNodeMapRange")
        node.interpolation_type = "SMOOTHSTEP"
        link(value, node.inputs[0])
        node.inputs[1].default_value, node.inputs[2].default_value = start, end
        return node.outputs[0]
    split = new("ShaderNodeSeparateXYZ")
    spin = new("ShaderNodeVectorRotate")
    spin.rotation_type = "Z_AXIS"
    spin.inputs["Angle"].default_value = math.radians(-ahead)
    link(far.outputs[0], spin.inputs["Vector"])
    link(spin.outputs[0], split.inputs[0])
    side = number("DEGREES", number("ABSOLUTE", number("ARCTAN2", split.outputs[0], split.outputs[1]), 0), 0)
    tall = number("DEGREES", number("ARCSINE", split.outputs[2], 0), 0)
    grain = new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value, grain.inputs["Detail"].default_value = 3.2, 6
    link(far.outputs[0], grain.inputs["Vector"])
    rough = number("MULTIPLY", number("SUBTRACT", grain.outputs[0], .5), soft * 1.6)
    seen = number("MULTIPLY", fade(number("ADD", side, rough), wide, wide - soft), fade(number("ADD", tall, rough), low, low + soft * .7))
    seen = number("MULTIPLY", seen, fade(number("ADD", tall, rough), high, high - soft))
    glow, clear, mix = new("ShaderNodeEmission"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
    link(art.outputs[0], glow.inputs[0])
    glow.inputs[1].default_value = light
    link(seen, mix.inputs[0])
    link(clear.outputs[0], mix.inputs[1])
    link(glow.outputs[0], mix.inputs[2])
    link(mix.outputs[0], tree.nodes["Material Output"].inputs[0])
    thing = solid(mesh, mat, True, parent)
    thing.visible_shadow = False
    return thing


def hall(wall=4.2, side=None, floor="33403f", paint=TEAL):
    """The museum: a dark floor that shines a little, and one long wall in the colour of the agency."""
    ground = plain(floor, .32)
    box((-14, -12, -.1), (14, wall, 0), ground, soft=0)
    box((-14, wall, 0), (14, wall + .2, 6), plain(paint, .8), soft=0)
    box((-14, wall - .03, 0), (14, wall, .16), plain(OAK, .5), soft=.005)
    box((-14, wall - .025, 1.12), (14, wall, 1.17), plain(OAK, .5), soft=.004)
    if side is not None:
        box((side - .1 if side < 0 else side, -12, 0), (side if side < 0 else side + .1, wall, 6), plain(paint, .8), soft=0)


def spot(at, to, power, size=.5, colour=(1, .88, .72), cone=None):
    if cone:
        data = bpy.data.lights.new("Spot", "SPOT")
        data.spot_size, data.spot_blend, data.shadow_soft_size = math.radians(cone), .6, size / 2
        data.color, data.energy = colour, power
        thing = bpy.data.objects.new("Spot", data)
        bpy.context.collection.objects.link(thing)
        thing.location = at
        thing.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
        thing.visible_camera = False
        return
    cast.lamp(dict(at=at, to=to, power=power, size=size, colour=colour))


def rug(at, radius, code=CORAL, ring=SAND):
    """The round spot on the floor that says: here you travel."""
    tube((at[0], at[1], .0), (at[0], at[1], .008), radius, radius, plain(ring, .7), caps=False, sides=96)
    tube((at[0], at[1], .001), (at[0], at[1], .011), radius * .94, radius * .94, plain(code, .8), caps=False, sides=96)
    tube((at[0], at[1], .002), (at[0], at[1], .013), radius * .86, radius * .86, plain(ring, .7), caps=False, sides=96)
    tube((at[0], at[1], .003), (at[0], at[1], .015), radius * .845, radius * .845, plain(code, .8), caps=False, sides=96)


def kiosk(at, turn=0, size=1., counter=.9, extras=True, picture=None, crop=(0, 0, 1, 1), bell=True):
    """The travel kiosk on legs that reach the floor. With a picture there is a screen where the back wall is."""
    feet = counter / size
    base = (at[0], at[1], counter)
    out = ["KioskFeet", "KioskLegs"]
    body = model("Props/Models/Kiosk.fbx", base, turn, size, leave=out)
    things = ["KioskExtras", "KioskPrints"] if extras else ["KioskPrints"]
    stuff = model("Props/Models/KioskThings.fbx", base, turn, size, only=things)
    legs = model("Props/Models/Kiosk.fbx", base, turn, (size, size, size * (feet - .02) / .6), only=["KioskLegs"])
    model("Props/Models/Kiosk.fbx", (at[0], at[1], 0), turn, size, only=["KioskFeet"])
    here = group(base, turn, size)
    if bell:
        ring = model("Props/Models/Bell.fbx", (0, 0, 0))
        ring.parent = here
        ring.location = (0, -.06, 0)
    words("WUBBO'S TOURS", (0, -.0245, .815), .062, here, "Righteous/Righteous-Regular.ttf")
    words("TO EVERY PLANET, AND BACK", (0, -.0245, .776), .0215, here, "Poppins/Poppins-Bold.ttf")
    if picture:
        box((-.455, .16, .035), (.455, .2, .555), plain("0b0d0e", .3), here, .004)
        screen(picture, .885, .498, here, (0, .158, .295), 1.15, crop)
    return here


def words(text, at, size, parent, font, code=SAND):
    curve = bpy.data.curves.new("Words", "FONT")
    curve.body, curve.size, curve.align_x = text, size, "CENTER"
    curve.font = bpy.data.fonts.load(os.path.join(ART, "Fonts", font), check_existing=True)
    curve.extrude = .0006
    curve.materials.append(plain(code, .7))
    thing = bpy.data.objects.new("Words", curve)
    bpy.context.collection.objects.link(thing)
    thing.parent = parent
    thing.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.radians(90), 4, "X")
    return thing


def behind(at, turn, far):
    """Where somebody stands who looks through a viewer or a telescope that is turned."""
    t = math.radians(turn)
    return at[0] + math.sin(t) * far, at[1] - math.cos(t) * far


def telescope(at, turn=0, high=1.02, tilt=-6):
    """The control for a flat screen: a brass telescope on a post that turns."""
    here = group((at[0], at[1], 0), turn)
    brass, oak, teal = plain(BRASS, .28, .9), plain(OAK, .5), plain(TEAL, .5)
    tube((0, 0, 0), (0, 0, .03), .19, .18, teal, here, caps=False, sides=48)
    tube((0, 0, .03), (0, 0, high - .12), .045, .038, oak, here, caps=False)
    tube((0, 0, .03), (0, 0, .09), .07, .055, brass, here, caps=False)
    tube((0, 0, high - .14), (0, 0, high - .08), .055, .055, brass, here, caps=False)
    for side in (-1, 1):
        tube((0, 0, high - .09), (side * .075, 0, high - .05), .012, .012, brass, here)
        tube((side * .075, 0, high - .05), (side * .075, 0, high + .01), .012, .012, brass, here)
    aim = group((0, 0, 0))
    aim.parent = here
    aim.matrix_local = Matrix.Translation((0, 0, high)) @ Matrix.Rotation(math.radians(tilt), 4, "X")
    tube((0, -.24, 0), (0, .18, 0), .05, .056, teal, aim, caps=False)
    tube((0, .16, 0), (0, .36, 0), .064, .07, brass, aim, caps=False)
    tube((0, -.36, 0), (0, -.22, 0), .036, .04, brass, aim, caps=False)
    tube((0, -.40, 0), (0, -.35, 0), .05, .036, plain(INK, .5), aim, caps=False)
    tube((-.085, 0, 0), (.085, 0, 0), .014, .014, brass, aim)
    for side in (-1, 1):
        tube((side * .05, -.1, -.03), (side * .15, -.16, -.05), .010, .010, brass, aim)
        tube((side * .15, -.16, -.05), (side * .155, -.27, -.06), .019, .017, oak, aim)
    return here


def viewer(at, turn=0, high=1.35, tilt=-4):
    """VR without straps: the headset is built into a viewer on a post, as on a lookout tower."""
    here = group((at[0], at[1], 0), turn)
    brass, oak, teal, ink = plain(BRASS, .28, .9), plain(OAK, .5), plain(TEAL, .45), plain(INK, .6)
    tube((0, 0, 0), (0, 0, .035), .23, .22, teal, here, caps=False, sides=48)
    tube((0, 0, .035), (0, 0, high - .2), .06, .05, oak, here, caps=False)
    tube((0, 0, .035), (0, 0, .11), .09, .07, brass, here, caps=False)
    tube((0, 0, high - .24), (0, 0, high - .17), .065, .065, brass, here, caps=False)
    for side in (-1, 1):
        tube((0, 0, high - .18), (side * .17, 0, high - .12), .015, .015, brass, here)
        tube((side * .17, 0, high - .12), (side * .17, 0, high + .01), .015, .015, brass, here)
    aim = group((0, 0, 0))
    aim.parent = here
    aim.matrix_local = Matrix.Translation((0, 0, high)) @ Matrix.Rotation(math.radians(tilt), 4, "X")
    box((-.15, -.10, -.085), (.15, .16, .085), teal, aim, .045)
    box((-.155, -.02, -.09), (.155, .0, .09), brass, aim, .008)
    for side in (-1, 1):
        tube((side * .068, .14, 0), (side * .068, .22, 0), .062, .066, brass, aim, caps=False)
        tube((side * .068, .221, 0), (side * .068, .224, 0), .055, .055, plain("9fd8e6", .08, 0, .5), aim, caps=False)
        tube((side * .15, .02, -.03), (side * .20, -.06, -.07), .012, .012, brass, aim)
        tube((side * .20, -.06, -.07), (side * .205, -.17, -.09), .021, .019, oak, aim)
    box((-.105, -.165, -.06), (.105, -.09, .06), ink, aim, .03)
    tube((0, 0, .08), (0, 0, .11), .02, .016, plain(CORAL, .4), aim)
    return here


def deck(at=(0, 0, 0), turn=0, size=1., high=.12):
    """The lookout deck, low enough for a ramp."""
    here = model("Places/Models/Deck.fbx", (at[0], at[1], high), turn, size)
    tube((at[0], at[1], 0), (at[0], at[1], high - .04), 1.5 * size, 1.5 * size, plain(DEEP, .6), caps=False, sides=96)
    return here


def wubbo(at, turn=0, scale=.42, face="happy", mood="", also="", lean=(0, 0), look=(0, 0)):
    return cast.somebody(dict(who="Wubbo", at=at, turn=turn, scale=scale, face=face, mood=mood, also=also, lean=lean, look=look), None)


def start(name, size=(1600, 1000), samples=128, around=(.035, .055, .062)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cache.clear()
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = True
    s.cycles.device = "GPU"
    s.cycles.samples, s.cycles.use_denoising = int(os.environ.get("SAMPLES", samples)), True
    s.cycles.sample_clamp_indirect = 4
    s.cycles.transparent_max_bounces = 16
    part = float(os.environ.get("PART", 1))
    s.render.resolution_x, s.render.resolution_y = (round(x * part) for x in size)
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 92
    cast.sky(dict(around=around))
    return s


def finish(name, folder, eye, to, fov=45, shift=(0, 0)):
    s = bpy.context.scene
    camera = bpy.data.cameras.new("Camera")
    camera.sensor_fit, camera.angle = "HORIZONTAL", math.radians(fov)
    camera.shift_x, camera.shift_y = shift
    thing = bpy.data.objects.new("Camera", camera)
    bpy.context.collection.objects.link(thing)
    thing.location = eye
    thing.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.camera = thing
    s.render.filepath = os.path.join(folder, name + ".jpg")
    bpy.ops.render.render(write_still=True)
    print("WROTE", s.render.filepath)
