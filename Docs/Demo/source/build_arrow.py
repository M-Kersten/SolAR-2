"""Builds the arrow that shows the player where to go, and bakes its materials into three pictures. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_arrow.py -- [output folder] [size] [samples]
Sizes are in metres. The front is -Y. The tip is the origin, and the arrow points down, along -Z."""
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("PROP_KIT", os.path.join(HERE, "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit
from prop_kit import Shape, soften

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.join(HERE, "models")
SIZE = int(ARGS[1]) if len(ARGS) > 1 else 512
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 32

HEAD, NECK, LENGTH = .068, .024, .150
SHOULDER = .072


def arrow():
    """An enamel sign like the ones at an old fair: a cream rim around a sunny yellow face."""
    line = [(0, 0), (HEAD, SHOULDER), (NECK, SHOULDER), (NECK, LENGTH), (-NECK, LENGTH), (-NECK, SHOULDER), (-HEAD, SHOULDER)]
    outer = soften(line, .009, 4)
    a = Shape()
    a.slab(outer, .010, -.010, "enamelSand", .0045, 3)
    a.slab(soften(kit.shrink(line, .0085), .006, 4), -.0095, -.0128, "sunny", .0016, 2, False)
    a.slab([(-x, z) for x, z in soften(kit.shrink(line, .0085), .006, 4)][::-1], .0128, .0095, "sunny", .0004, 1)
    for z in (.128, .062):
        a.screw(0, z, -.0128, .0050)
    return a.finish("HelpArrow")


bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(3)
kit.KINDS["sunny"] = lambda n: kit.enamel(n, "f6b52e", .30)
os.makedirs(OUT, exist_ok=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
things = [arrow()]
kit.unwrap(things)
kit.bake(things, "Arrow", OUT, SIZE, SAMPLES)
kit.one_material(things, "Arrow")
kit.export(things, "HelpArrow", OUT)
