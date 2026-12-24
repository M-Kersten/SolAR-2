"""Builds the lookout deck and the spacecraft that came first, and bakes their materials into pictures like the props of the Mars trip.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_craft.py -- SIZE SAMPLES OUT deck
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_craft.py -- SIZE SAMPLES OUT craft
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_craft.py -- SIZE SAMPLES OUT lantern
Wood, brass, enamel and all form tools come from ../../UI/mars-trip/build_props.py, so everything looks like one family.
Metres, true size, except the space station: it is made 25 times smaller, or it would take all of the texture."""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = os.path.join(HERE, "..", "..", "UI", "mars-trip", "build_props.py")


def tools(args):
    """The first part of build_props.py: materials, forms and baking, without its own props."""
    text = open(PROPS).read().split("\nbpy.ops.wm.read_factory_settings(use_empty=True)\nbpy.context.scene.world")[0]
    kept, sys.argv = sys.argv, ["blender", "--", *args]
    space = {"__file__": PROPS, "__name__": "props"}
    exec(compile(text, PROPS, "exec"), space)
    sys.argv = kept
    return space


# --- The deck: five places have no ground, so the travel agency brings its own ------------------------------------------
def deck(t):
    Shape, wide = t["Shape"], 1.55
    floor = Shape()
    boards, gap = 15, .006
    width = 2 * wide / boards
    for i in range(boards):
        low, high = -wide + i * width + gap / 2, -wide + (i + 1) * width - gap / 2
        reach = wide - .035
        low, high = max(low, -reach), min(high, reach)
        side = [(math.sqrt(max(0, reach ** 2 - v * v)) + .002, v) for v in (low + (high - low) * k / 6 for k in range(7))]
        outline = side + [(-x, y) for x, y in reversed(side)]
        lift = random.uniform(-.0015, .0015)
        soft = .004
        layers = [(-.034, 0), (-.004 + lift, 0), (lift, soft)]
        floor.rings([[(x, y, z) for x, y in t["shrink"](outline, inside)] for z, inside in layers], "woodDark" if i % 5 == 2 else "woodX")
        for x in (-side[3][0] * .86, side[3][0] * .86, 0):
            floor.ball((x + random.uniform(-.004, .004), (low + high) / 2, lift - .001), .0075, "brass", "Z", 10, .3)
    points = []  # A brass star in the middle: the sign of the agency
    for i in range(16):
        r = (.30, .075)[i % 2] if i % 4 in (0, 1, 3) else .17
        points.append((r * math.sin(i * math.pi / 8), r * math.cos(i * math.pi / 8)))
    floor.rings([[(x, y, z) for x, y in t["shrink"](points[::-1], inside)] for z, inside in ((0, 0), (.0025, .001), (.003, .003))], "brass")
    body = Shape()
    body.lathe([(-.300, .62), (-.285, .72), (-.205, 1.24), (-.120, 1.48), (-.060, 1.535)], "enamelTeal", axis="Z", sides=72)
    body.lathe([(-.075, 1.52), (-.075, 1.572), (-.066, 1.580), (.006, 1.580), (.014, 1.572), (.014, 1.500), (-.03, 1.500)], "brass", axis="Z", sides=72)
    for i in range(24):
        a = i / 24 * 2 * math.pi
        body.ball((1.581 * math.sin(a), 1.581 * math.cos(a), -.030), .011, "brass", "Z", 10, 1)
    body.lathe([(-.40, .05), (-.385, .20), (-.36, .24), (-.31, .20), (-.29, .62)], "brass", axis="Z", sides=48)
    rail, posts, radius = Shape(), 12, 1.49
    for i in range(posts):
        a = (i + .5) / posts * 2 * math.pi
        x, y = radius * math.sin(a), radius * math.cos(a)
        rail.lathe([(.010, .040), (.022, .040), (.030, .026), (.055, .020), (.075, .030), (.095, .020), (.20, .017), (.36, .025), (.40, .034), (.44, .025), (.60, .017), (.70, .020), (.72, .029), (.74, .020), (.775, .018)], "woodZ", (x, y, 0), "Z", 12)
        rail.lathe([(.775, .024), (.785, .024), (.792, .019)], "brass", (x, y, 0), "Z", 12)
    turn = lambda r, z, n: [(r * math.sin(i / n * 2 * math.pi), r * math.cos(i / n * 2 * math.pi), z) for i in range(n)]
    rail.wire(turn(radius, .802, 96), .021, "woodDark", 10, True)
    rail.wire(turn(radius, .40, 72), .0065, "brass", 6, True)
    for i in range(posts):
        a = (i + .5) / posts * 2 * math.pi
        rail.ball((radius * math.sin(a), radius * math.cos(a), .828), .017, "keyCoral", "Z", 14, 1)
    return [floor.finish("DeckFloor"), body.finish("DeckBody"), rail.finish("DeckRail")]


def lantern(t):
    """A ship's lantern that stands on the rail, over the ball on top of a post. The deck needs four on the night side of a planet."""
    frame, glass = t["Shape"](), t["Shape"]()
    frame.lathe([(-.018, .023), (-.012, .029), (.004, .031), (.014, .044), (.020, .046), (.026, .044), (.031, .034), (.031, 0)], "brass", axis="Z", sides=28)
    frame.lathe([(.118, .034), (.118, .043), (.124, .047), (.130, .045), (.139, .036), (.149, .024), (.152, .019), (.163, .019), (.166, .023), (.170, .021), (.174, .008), (.175, 0)], "brass", axis="Z", sides=28)
    ring = lambda r, z, n: [(r * math.sin(i / n * 2 * math.pi), r * math.cos(i / n * 2 * math.pi), z) for i in range(n)]
    frame.wire(ring(.0425, .076, 28), .0022, "brass", 6, True)
    for i in range(6):  # The cage around the glass
        x, y = .0425 * math.sin((i + .5) / 6 * 2 * math.pi), .0425 * math.cos((i + .5) / 6 * 2 * math.pi)
        frame.wire([(x, y, .020), (x, y, .076), (x, y, .124)], .0022, "brass", 6)
    frame.wire([(.024 * math.cos(a / 10 * math.pi), 0, .172 + .026 * math.sin(a / 10 * math.pi)) for a in range(11)], .0024, "brass", 6)
    glass.lathe([(.028, .024), (.040, .031), (.060, .0355), (.080, .0355), (.100, .031), (.120, .024)], "enamelSand", axis="Z", sides=24)
    return [frame.finish("LanternFrame"), glass.finish("LanternGlass")]


# --- Spacecraft --------------------------------------------------------------------------------------------------------
def space_kinds(t):
    rgb, kinds = t["rgb"], t["KINDS"]

    def foil(n, code, dark):  # Crumpled blanket that keeps the heat in or out
        folds = n.noise(26, 6, rough=.7, twist=.6)
        colour = n.mix(n.step(folds, .3, .7), rgb(dark), rgb(code))
        return colour, n.number(folds, .22, .5), .85, folds, .010

    def painted(n, code, dirt):
        marks = n.step(n.noise(18, 6), .45, .8)
        colour = n.mix(n.math("MULTIPLY", marks, .35), rgb(code), rgb(dirt))
        return n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1., n.open(.05)), .7), colour, rgb("4a453e")), n.number(marks, .45, .7), 0., n.noise(90, 3), .0006

    def cells(n, code, line):
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], n.place)
        lines = [n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", split.outputs[k], 14.)), .5)) for k in ("X", "Z")]
        grid = n.step(n.math("MAXIMUM", *lines), .455, .475)
        tone = n.mix(n.noise(9, 3), rgb(code), rgb("26304e"))
        return n.mix(grid, tone, rgb(line)), .22, .2, n.math("SUBTRACT", 0., grid), .0006
    kinds.update({
        "foilGold": lambda n: foil(n, "d9a13a", "6b4413"), "foilBlack": lambda n: foil(n, "2c2a2c", "0d0c0d"), "foilSilver": lambda n: foil(n, "d6d6d8", "6a6c74"),
        "white": lambda n: painted(n, "ebe8e0", "a89c88"), "grey": lambda n: painted(n, "8d8f92", "55534f"), "solar": lambda n: cells(n, "151c38", "a9a7a0"),
        "solarGold": lambda n: cells(n, "5a3a1c", "c9a05c"), "polished": lambda n: t["metal"](n, "d8dade", "8b8e94", .10), "record": lambda n: t["metal"](n, "e8b23c", "8a5e1c", .16)})


def dish(s, wide, deep, kind, at=(0, 0, 0), sides=40):
    """An aerial that looks to -Y."""
    steps = [i / 9 for i in range(10)]
    front = [(at[1] - deep * q * q, wide / 2 * max(q, .02)) for q in steps]
    back = [(y + .018, r) for y, r in reversed(front)]
    s.lathe([(front[0][0], .005), *front, *back, (back[-1][0], .005)], kind, (at[0], 0, at[2]), "Y", sides)


def bar(s, a, b, radius, kind, sides=6):
    s.wire([a, b], radius, kind, sides)


def lattice(s, a, b, wide, bays, kind="white", radius=.006):
    ax = t_unit([b[i] - a[i] for i in range(3)])
    side = t_unit(t_cross(ax, (0, 0, 1) if abs(ax[2]) < .9 else (0, 1, 0)))
    up = t_cross(side, ax)
    legs = [[tuple(a[k] + (b[k] - a[k]) * j / bays + wide * (math.cos(c) * side[k] + math.sin(c) * up[k]) for k in range(3)) for j in range(bays + 1)] for c in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]
    for leg in legs:
        bar(s, leg[0], leg[-1], radius, kind, 4)
    for j in range(bays):
        bar(s, legs[j % 3][j], legs[(j + 1) % 3][j + 1], radius * .7, kind, 3)
        bar(s, legs[(j + 1) % 3][j], legs[(j + 2) % 3][j + 1], radius * .7, kind, 3)


def t_unit(a):
    size = math.sqrt(sum(v * v for v in a)) or 1
    return [v / size for v in a]


def t_cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def prism(s, sides, wide, low, high, kind, at=(0, 0, 0), axis="Y"):
    s.lathe([(low, wide / 2), (high, wide / 2)], kind, at, axis, sides)


def box(s, centre, size, kind, soft=.004):
    x, y, z = centre
    w, d, h = size
    s.slab(t_box(w, h, x, z), y + d / 2, y - d / 2, kind, min(soft, d / 3, w / 5, h / 5), 1)


def t_box(w, h, x, z):
    return [(x + w / 2, z + h / 2), (x - w / 2, z + h / 2), (x - w / 2, z - h / 2), (x + w / 2, z - h / 2)]


def sputnik(t):
    s = t["Shape"]()
    s.ball((0, 0, 0), .29, "polished", "Y", 40)
    s.lathe([(-.008, .292), (-.008, .306), (.008, .306), (.008, .292)], "polished", axis="Y", sides=40)
    for x, z, size in ((1, 1, 2.4), (-1, 1, 2.4), (1, -1, 2.9), (-1, -1, 2.9)):
        start = [x * .17, -.10, z * .17]
        way = t_unit([x * .42, 1, z * .42])
        s.lathe([(-.03, .032), (.05, .020)], "polished", (start[0], start[1] + .03, start[2]), "Y", 12)
        bar(s, start, [start[k] + way[k] * size for k in range(3)], .006, "polished")
    return [s.finish("Sputnik")]


def pioneer(t):
    s = t["Shape"]()
    dish(s, 2.74, .46, "white")
    prism(s, 6, 1.35, .06, .42, "foilGold")
    prism(s, 6, .75, .42, .62, "foilSilver", (.55, 0, 0))
    for k in range(3):
        a = k * 2 * math.pi / 3 + .5
        bar(s, (.72 * math.cos(a), -.10, .72 * math.sin(a)), (.05 * math.cos(a), -1.12, .05 * math.sin(a)), .012, "white")
    s.lathe([(-1.20, .05), (-1.17, .13), (-1.02, .10), (-.98, .04)], "white", axis="Y", sides=16)
    for a in (2.0, 4.2):
        way = (math.cos(a), 0, math.sin(a))
        for off in (-.10, .10):
            bar(s, (way[0] * .5 - way[2] * off, .25, way[2] * .5 + way[0] * off), (way[0] * 2.7 - way[2] * off, .25, way[2] * 2.7 + way[0] * off), .012, "polished")
        for far in (2.72, 3.10):
            centre = (way[0] * far, .25, way[2] * far)
            s.lathe([(-.15, .09), (.15, .09)], "foilBlack", centre, "Y", 12)
            for f in range(6):
                b = f * math.pi / 3
                s.slab([(centre[0] + math.cos(b) * .24 + math.sin(b) * .004, centre[2] + math.sin(b) * .24 - math.cos(b) * .004), (centre[0] + math.cos(b) * .24 - math.sin(b) * .004, centre[2] + math.sin(b) * .24 + math.cos(b) * .004), (centre[0] - math.sin(b) * .004, centre[2] + math.cos(b) * .004), (centre[0] + math.sin(b) * .004, centre[2] - math.cos(b) * .004)], .37, .13, "grey", .001, 1)
    bar(s, (.5, .3, -.2), (6.4, .3, -1.1), .012, "white")
    s.lathe([(-.12, .05), (.12, .05)], "foilSilver", (6.45, .3, -1.1), "Y", 10)
    return [s.finish("Pioneer")]


def voyager(t):
    s = t["Shape"]()
    dish(s, 3.66, .62, "white")
    s.lathe([(-1.42, .10), (-1.40, .27), (-1.33, .27), (-1.30, .10)], "white", axis="Y", sides=20)
    for k in range(3):
        a = k * 2 * math.pi / 3 + .3
        bar(s, (.95 * math.cos(a), -.18, .95 * math.sin(a)), (.16 * math.cos(a), -1.34, .16 * math.sin(a)), .016, "white")
    prism(s, 10, 1.78, .16, .63, "foilBlack")
    s.lathe([(.58, .38), (.80, .36), (.84, .20)], "foilGold", axis="Y", sides=20)
    s.lathe([(-.012, .16), (.0, .165), (.012, .16)], "record", (.0, .40, -.90), "Z", 28)
    bar(s, (-.8, .4, .1), (-2.0, .4, .1), .03, "white")
    for i in range(3):
        s.lathe([(-.26, .19), (-.24, .20), (.24, .20), (.26, .19)], "foilBlack", (-2.35 - i * .58, .4, .1), "X", 16)
        for f in range(6):
            b = f * math.pi / 3
            box(s, (-2.35 - i * .58, .4 + .22 * math.cos(b), .1 + .22 * math.sin(b)), (.46, .012 + .06 * abs(math.cos(b)), .012 + .06 * abs(math.sin(b))), "grey", .002)
    lattice(s, (.8, .4, .1), (2.75, .4, .35), .10, 6)
    box(s, (2.85, .4, .40), (.42, .40, .50), "foilGold")
    s.lathe([(-.55, .12), (.18, .14)], "foilBlack", (3.12, .4, .62), "Y", 14)
    s.lathe([(-.40, .07), (.18, .09)], "white", (3.12, .4, .28), "Y", 12)
    box(s, (1.6, .4, .42), (.24, .22, .24), "foilSilver")
    lattice(s, (.2, .5, .85), (-1.2, .9, 8.6), .11, 22, "white", .007)
    for x in (-1, 1):
        bar(s, (.15 * x, .5, -.88), (5.4 * x, .9, -6.4), .009, "polished")
    return [s.finish("Voyager")]


def mariner(t):
    s = t["Shape"]()
    prism(s, 8, 1.39, -.23, .23, "foilSilver", (0, 0, 0), "Z")
    s.lathe([(.24, .62), (.26, .80), (.27, .80)], "white", axis="Z", sides=24)
    for x in (-1, 1):
        bar(s, (.62 * x, 0, .05), (1.02 * x, 0, .05), .022, "polished")
        s.slab(t_box(2.69, .97, 2.38 * x, .05), .012, -.012, "solar", .004, 1)
        for i in range(4):
            bar(s, ((1.10 + i * .85) * x, .024, -.42), ((1.10 + i * .85) * x, .024, .52), .010, "polished", 4)
        s.lathe([(-.26, .085), (.20, .085), (.22, .07)], "foilBlack", (.24 * x, -.35, -.42), "Y", 14)
    dish(s, 1.37, .24, "white", (.3, -.75, -.95))
    bar(s, (.2, -.2, -.25), (.3, -.70, -.95), .022, "polished")
    lattice(s, (-.2, .5, .2), (-1.1, 5.8, 1.3), .06, 16, "polished", .005)
    return [s.finish("Mariner")]


def station(t):
    """The International Space Station, 109 m wide, here 25 times smaller."""
    s, m = t["Shape"](), 1 / 25
    v = lambda *p: tuple(q * m for q in p)
    lattice(s, v(-46, 0, 0), v(46, 0, 0), 2.6 * m, 30, "grey", .30 * m)
    box(s, v(0, 0, 0), v(88, 2.2, 2.2), "white", .1 * m)
    for x in (-47.5, -33.5, 33.5, 47.5):
        for z in (-1, 1):
            bar(s, v(x, 0, 0), v(x, 0, 38 * z), .35 * m, "polished")
            for side in (-1, 1):
                s.slab(t_box(5.3 * m, 33 * m, (x + 3.25 * side) * m, 21 * z * m), .06 * m, -.06 * m, "solarGold", .01 * m, 1)
    for x in (-13, 13):
        for k in (-1, 0, 1):
            s.slab(t_box(3.2 * m, 21 * m, (x + 3.5 * k) * m, -13 * m), .10 * m, -.10 * m, "white", .01 * m, 1)
    tube = lambda a, b, r, at, kind="white", axis="Y": s.lathe([(a * m, r * .55 * m), ((a + .8) * m, r * m), ((b - .8) * m, r * m), (b * m, r * .55 * m)], kind, v(*at), axis, 18)
    tube(-20, -11, 2.2, (0, 0, -4))
    tube(-11, -5, 2.2, (0, 0, -4), "foilSilver")
    tube(-5, 4, 2.2, (0, 0, -4))
    tube(4, 17, 2.1, (0, 0, -4), "foilSilver")
    tube(17, 30, 2.1, (0, 0, -4))
    tube(30, 39, 1.6, (0, 0, -4), "grey")
    tube(-12, -1.8, 2.2, (0, -17, -4), "white", "X")
    tube(1.8, 9, 2.2, (0, -17, -4), "white", "X")
    tube(-9, -4.5, 1.7, (0, -9, -4), "white", "Z")
    tube(-8, -2, 2.2, (0, 0, -4), "white", "X")
    tube(-17, -6, 1.6, (0, 20, 0), "grey", "Z")
    for y in (25, 34):
        for x in (-1, 1):
            s.slab(t_box(12 * m, 3.2 * m, 8.5 * x * m, -4 * m), (y + .06) * m, (y - .06) * m, "solar", .01 * m, 1)
    return [s.finish("Station25")]


# --- Things that already stand on the ground (used by build_land.py) -------------------------------------------------------
def visitor(place, ground, finish, Nodes, rgb, through_air):
    import numpy as np
    level = lambda x, y: float(ground(np.array([[x]]), np.array([[y]]))[0][0, 0])
    if place == "mars":  # Curiosity: the model that the game already has
        path = os.path.join(HERE, "..", "..", "..", "Assets", "Art", "Models", "curiousity.blend")
        with bpy.data.libraries.load(path) as (there, here):
            here.objects = ["MSL"]
        rover = here.objects[0]
        bpy.context.scene.collection.objects.link(rover)
        rover.parent = None
        for own in rover.data.materials:
            n = Nodes.__new__(Nodes)
            n.tree = own.node_tree
            end = next(node for node in n.tree.nodes if node.type == "OUTPUT_MATERIAL")
            if end.inputs[0].links:
                n.put(end.inputs[0], through_air(n, end.inputs[0].links[0].from_socket))
        x, y = 3.9, 7.4
        rover.rotation_mode, rover.scale = "XYZ", (1, 1, 1)
        rover.rotation_euler = (math.pi / 2, 0, math.radians(-122))
        rover.location = (x, y, 0)
        bpy.context.view_layer.update()
        lowest = min((rover.matrix_world @ v.co).z for v in rover.data.vertices)
        rover.location.z = level(x, y) - lowest - .02
        bpy.context.view_layer.update()
        return [rover]
    t = tools(["64", "1"])  # Venera 13, 1982

    def material(kind):
        found = bpy.data.materials.get(kind)
        if found:
            return found
        made = bpy.data.materials.new(kind)
        made.use_nodes = True
        n = Nodes(made.node_tree)
        p, code, dirt = n.local(), *{"hull": ("a49a8c", "5f5348"), "ring": ("77706a", "3f3833"), "pale": ("cdbfa8", "7d6a54"), "dark": ("37322e", "1d1a18")}[kind]
        marks = n.noise(p, 7, 7, .65)
        finish(n, n.mix(n.step(marks, .4, .72), rgb(code), rgb(dirt)), .55, n.bump(n.noise(p, 60, 4), .004))
        return made
    t["material"] = material
    s = t["Shape"]()
    s.lathe([(.02, .62), (.00, .70), (.02, .82), (.09, .86), (.16, .82), (.18, .70), (.16, .62), (.09, .59), (.02, .62)], "ring", axis="Z", sides=48)
    for i in range(36):
        a = i / 36 * 2 * math.pi
        s.ball((.86 * math.cos(a), .86 * math.sin(a), .09), .035, "ring", "Z", 8, 1.6)
    s.ball((0, 0, .74), .47, "hull", "Z", 36)
    s.lathe([(.70, .485), (.70, .50), (.78, .50), (.78, .485)], "ring", axis="Z", sides=36)
    for i in range(12):
        a, b = i / 12 * 2 * math.pi, (i + (.5 if i % 2 else -.5)) / 12 * 2 * math.pi
        bar(s, (.70 * math.cos(a), .70 * math.sin(a), .15), (.46 * math.cos(b), .46 * math.sin(b), .62), .020, "ring", 8)
    s.lathe([(1.18, .30), (1.20, .52), (1.24, 1.02), (1.27, 1.03), (1.27, 1.00), (1.25, .52), (1.25, .30)], "pale", axis="Z", sides=48)
    s.lathe([(1.12, .36), (1.27, .40), (1.29, .40), (1.78, .40), (1.82, .36), (1.82, .05)], "hull", axis="Z", sides=36)
    s.wire([(.425 * math.cos(i * .35), .425 * math.sin(i * .35), 1.32 + i * .0060) for i in range(74)], .010, "dark", 5)
    for a in (-1.9, 1.2):
        x, y = .47 * math.cos(a), .47 * math.sin(a)
        s.lathe([(-.10, .07), (.12, .07), (.13, .05)], "pale", (x * 1.08, y * 1.08, .86), "Z", 14)
    bar(s, (.45, -.45, .40), (.86, -.92, .10), .018, "pale")
    box(s, (.92, -.99, .06), (.12, .12, .07), "pale")
    for i in range(6):
        box(s, (-.55 + i * .028, -.86, .17), (.024, .012, .10), "pale" if i % 2 else "dark", .002)
    s.lathe([(.0, .10), (.035, .10), (.05, .08)], "pale", (.35, -1.45, 0), "Z", 20)  # The cover of the camera lies on the ground
    lander = s.finish("Venera")
    lander.location = (-2.4, 6.2, level(-2.4, 6.2) - .015)
    lander.rotation_euler = (math.radians(2), math.radians(-3), math.radians(25))
    bpy.context.view_layer.update()
    return [lander]


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    out, what = os.path.abspath(args[2]), args[3]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = tools(args[:2])
    t["OUT"] = out
    bpy.context.scene.world = bpy.data.worlds.new("World")
    os.makedirs(out, exist_ok=True)
    random.seed(4)
    space_kinds(t)
    parts = {"Deck": deck(t)} if what == "deck" else {"Lantern": lantern(t)} if what == "lantern" else {"Sputnik": sputnik(t), "Pioneer": pioneer(t), "Voyager": voyager(t), "Mariner": mariner(t), "Station25": station(t)}
    everything = [thing for things in parts.values() for thing in things]
    t["unwrap"](everything)
    t["bake"](everything)
    title = {"deck": "Deck", "craft": "Craft", "lantern": "Lantern"}[what]
    for name in ("Color", "Surface", "Normal"):
        os.replace(os.path.join(out, f"Props_{name}.png"), os.path.join(out, f"{title}_{name}.png"))
    one = bpy.data.materials.new(title)
    for thing in everything:
        thing.data.materials.clear()
        thing.data.materials.append(one)
        thing.data.polygons.foreach_set("material_index", [0] * len(thing.data.polygons))
    for name, things in parts.items():
        t["export"](things, name)
    t["choose"](everything)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, what + ".glb"), export_format="GLB", export_yup=True, export_materials="PLACEHOLDER", use_selection=True)


if __name__ == "__main__":
    main()
