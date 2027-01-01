"""Builds the screen that the guide rolls out for a lesson, and bakes its materials into three pictures. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_lesson.py -- [size] [samples]
It writes Models/Lesson.fbx and Textures/Lesson_{Color,Surface,Normal}.png. Surface: red = occlusion, green = roughness, blue = metal.
It is the poster of a planet, but wide, and with three keys. Sizes are in metres, the front is -Y.
   LessonRod    what the guide holds. Origin: the middle
   LessonRoll   the sheet that is still rolled up. Origin: the middle of the rod
   LessonBar    keeps the sheet straight. Origin: the middle, where the sheet ends
   LessonRail   the box of the keys, which hangs on the bar. Origin: the middle of the keys
   LessonSheet  a flat grid, from 0 at the rod to -1 at the bar. PropSlide.shader hangs and bends it"""
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import prop_kit as kit
from prop_kit import Shape, rounded

OUT = os.path.join(HERE, "..", "Models")
TEXTURES = os.path.join(HERE, "..", "Textures")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 2048
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32

SHEET = 1.0
COLUMNS, ROWS = 40, 30
KEYS = (-.239, 0, .239)
RAIL = .731


def rod():
    end = SHEET / 2 + .020
    k = Shape()
    k.lathe([(-end, .0100), (-.31, .0108), (0, .0104), (.27, .0109), (end, .0100)], "woodX")
    for s in (-1, 1):
        cap = [(-.0125, .0106), (-.0112, .0130), (-.0048, .0130), (-.0024, .0118), (.0024, .0118), (.0048, .0130), (.0100, .0130), (.0112, .0108)]
        k.lathe([(a * s, r) for a, r in cap][::s], "brass", (s * (end + .0045), 0, 0))
        k.ball((s * (end + .034), 0, 0), .0215, "paintCoral")
    return k.finish("LessonRod")


def roll():
    half = SHEET / 2 + .001
    k = Shape()
    k.lathe([(-half, .019), (-half + .0005, .0250), (0, .0262), (half - .0005, .0250), (half, .019)], "roll", sides=28)
    return k.finish("LessonRoll")


def bar():
    k = Shape()
    k.slab(rounded(SHEET + .026, .028, .007), .007, -.009, "woodX", .004)
    for x in (-.46, -.155, .155, .46):
        k.screw(x, 0, -.009, .0040)
    for x in (-.29, .29):
        k.loop((x, 0, -.0190), .0060, .0060, .0015, "brass")
        k.loop((x, 0, -.0310), .0056, .0095, .0013, "brass", "YZ")
    return k.finish("LessonBar")


def rail():
    k = Shape()
    k.slab(rounded(RAIL, .114, .010), .036, 0, "woodDark", .0055, 4)
    for x in KEYS:
        k.frame(rounded(.231, .088, .018, x), rounded(.2175, .0745, .0135, x), .002, -.0055, "brass", .0016)
        k.slab(rounded(.2175, .0745, .0135, x), .001, -.0004, "hole", .0001, 1, False)
    for x in (-1, 1):
        for z in (-.0495, .0495):
            k.screw(x * (RAIL / 2 - .0065), z, 0, .0038)
        k.loop((x * .29, .016, .062), .0055, .0055, .0014, "brass")
    return k.finish("LessonRail")


def sheet():
    corner = lambda column, row: row * (COLUMNS + 1) + column
    mesh = bpy.data.meshes.new("LessonSheet")
    mesh.from_pydata([(SHEET * (c / COLUMNS - .5), 0, -r / ROWS) for r in range(ROWS + 1) for c in range(COLUMNS + 1)], [],
                     [(corner(c, r), corner(c, r + 1), corner(c + 1, r + 1), corner(c + 1, r)) for r in range(ROWS) for c in range(COLUMNS)])
    thing = bpy.data.objects.new("LessonSheet", mesh)
    bpy.context.scene.collection.objects.link(thing)
    return thing


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
random.seed(17)
things = [rod(), roll(), bar(), rail()]
kit.unwrap(things)
kit.bake(things, "Lesson", TEXTURES, SIZE, SAMPLES)
kit.one_material(things, "Lesson")
kit.export([*things, sheet()], "Lesson", OUT)
