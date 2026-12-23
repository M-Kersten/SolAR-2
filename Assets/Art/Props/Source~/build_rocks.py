"""Builds the old rocks on Mars: layers of stone that sand in the wind has carved. The sand flies low, so most of the stone
is gone just above the ground, and what is left are rocks on a thin foot and a few spires, like Curiosity has seen.
Run it from this folder, after build_props.py:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_rocks.py -- [size] [samples]
It writes Models/Rocks.fbx and Textures/Rocks_{Color,Normal}.png. The front is -Y. Every rock is a thing of its own, because
the ground on Mars is not flat: its origin is on the ground, and it goes on for a while below that."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = ["blender", "--", *(ARGS or ["2048", "32"])]

# Everything of build_props.py up to where it makes its own props
tools = open(os.path.join(HERE, "build_props.py")).read().split("\nparts = {")[0].replace('"Props_"', '"Rocks_"')
tools = tools.replace('for name in ("Color", "Surface", "Normal"):', 'for name in ("Color", "Normal"):')  # Stone is dull everywhere
exec(compile(tools, "build_props.py", "exec"))

from mathutils import Vector, noise

BELOW = .7  # How deep the rocks go into the ground
SAND = "b98453"


def layers(z):
    """How far a layer of stone sticks out: hard layers do, soft ones are worn away. The same for all rocks, as they were once one."""
    place = z * 3.1 + .35 * math.sin(z * 2.3)
    low = math.floor(place)
    hard = [noise.cell(Vector((k * 1.37 + .5, 4.2, 7.7))) for k in (low, low + 1)]
    part = place - low
    blend = min(1, max(0, (part - .80) / .20))
    # Every layer is a bit rounded, with a groove below it
    return (hard[0] * (1 - blend) + hard[1] * blend) - .55 * math.exp(-(min(part, 1 - part) / .07) ** 2)


def stone(n):
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], n.place)
    facing = n.add("ShaderNodeSeparateXYZ")
    n.put(facing.inputs[0], n.add("ShaderNodeNewGeometry").outputs["Normal"])
    # The layers wave a little, and every one has its own colour
    height = n.math("ADD", split.outputs["Z"], n.math("MULTIPLY", n.noise(.55, 3), .45))
    bands = n.add("ShaderNodeCombineXYZ")
    n.put(bands.inputs["Z"], height)
    band = n.add("ShaderNodeTexNoise")
    n.put(band.inputs["Vector"], bands.outputs[0])
    band.inputs["Scale"].default_value, band.inputs["Detail"].default_value, band.inputs["Roughness"].default_value = 3.2, 6, .72
    colour = n.mix(n.step(band.outputs["Fac"], .34, .66), rgb("6b412b"), rgb("b27a50"))
    colour = n.mix(n.math("MULTIPLY", n.step(n.noise(1.6, 6), .52, .72), .55), colour, rgb("8f5636"))
    lines = n.noise(1., 5, (1.4, 1.4, 34.), .62)
    colour = n.mix(n.math("MULTIPLY", n.step(lines, .50, .72), .50), colour, rgb("4c2d20"))
    grains = n.noise(55, 4)
    colour = n.mix(n.math("MULTIPLY", n.step(grains, .54, .70), .35), colour, rgb("d3a478"))
    # A few cracks from top to bottom, not everywhere
    spread = n.add("ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    n.put(spread.inputs[0], n.place)
    spread.inputs[1].default_value = (1.5, 1.5, .42)
    wobble = n.math("MULTIPLY", n.noise(3.5, 5), .5)
    n.put(spread.inputs[2], wobble)
    cell = n.add("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    n.put(cell.inputs["Vector"], spread.outputs[0])
    gap = n.math("SUBTRACT", 1., n.step(cell.outputs["Distance"], .004, .030))
    cracks = n.math("SUBTRACT", 1., n.math("MULTIPLY", gap, n.step(n.noise(1.1, 3), .50, .62)))
    colour = n.mix(n.math("MULTIPLY", n.math("SUBTRACT", 1., cracks), .8), colour, rgb("3a2118"))
    colour = n.mix(n.math("MULTIPLY", n.edge(.05), .55), colour, rgb("cf9c6c"))
    colour = n.mix(n.step(n.open(.45), .15, .9), rgb("3c2318"), colour)
    # Sand lies on everything that is flat, and is blown up against the foot
    flat = n.step(n.math("ADD", facing.outputs["Z"], n.math("MULTIPLY", n.math("SUBTRACT", n.noise(5, 5), .5), .9)), .62, .92)
    foot = n.step(n.math("SUBTRACT", split.outputs["Z"], n.math("MULTIPLY", n.noise(2.2, 5), .75)), .10, -.32)
    sand = n.math("MAXIMUM", n.math("MULTIPLY", flat, .85), foot)
    colour = n.mix(sand, colour, n.mix(n.noise(120, 3), rgb("a06c40"), rgb(SAND)))
    bumps = n.math("ADD", n.math("MULTIPLY", lines, .9), n.math("ADD", n.math("MULTIPLY", grains, .35), n.math("MULTIPLY", cracks, .8)))
    bumps = n.math("MULTIPLY", bumps, n.number(sand, 1., .25))
    return colour, .95, 0., bumps, .035


KINDS["stone"] = stone


def rock(name, at, profile, seed, wide=(1, 1), turn=0., lean=(0, 0), rough=.20, layered=.12, sides=72, step=.055, below=BELOW):
    """A turned form that the wind has had its way with. The profile is a list of (height, radius)."""
    shape, top = Shape(), profile[-1][0]
    steps = round((top + below) / step)
    heights = [-below + (top + below) * i / steps for i in range(steps + 1)]
    seat = Vector((seed * 3.7, seed * 1.9, seed * 5.3))

    def radius(z):
        for (z0, r0), (z1, r1) in zip(profile, profile[1:]):
            if z <= z1:
                t = max(0, (z - z0) / (z1 - z0))
                t = t * t * (3 - 2 * t)
                return r0 + (r1 - r0) * t
        return profile[-1][1]

    def point(z, a, inside=1.):
        r = radius(z) * inside
        flat = Vector((math.cos(a), math.sin(a), 0))
        spot = Vector((flat.x * 1.1, flat.y * 1.1, z * .55)) + seat
        big = noise.noise(spot * .9) * 1.25 + noise.noise(spot * 2.1) * .55
        # Broken faces: the nearest of a few planes decides, not a round form
        broken = noise.voronoi(spot * 1.5)[0]
        big += .55 - min(.75, broken[1] - broken[0])
        small = noise.fractal(Vector((flat.x * r, flat.y * r, z * 1.6)) * 2.6 + seat, .8, 2.1, 4)
        edge = layers(z + .10 * noise.noise(Vector((flat.x * 1.3, flat.y * 1.3, seed)))) - .4
        r = max(.03, r * (1 + rough * big) + layered * edge * min(1, r / .5) * inside + .035 * small)
        high = max(0, z) / top
        x, y = flat.x * r * wide[0], flat.y * r * wide[1]
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        rise = .06 * noise.noise(Vector((x * 1.4, y * 1.4, z)) + seat) * (1 if z > .3 else 0)
        return (x * c - y * s + lean[0] * high ** 1.4, x * s + y * c + lean[1] * high ** 1.4, z + rise)

    rings = [[point(z, 2 * math.pi * i / sides) for i in range(sides)] for z in heights]
    # The top is almost flat, and closes in a few rings
    for inside in (.82, .60, .36, .14):
        rings.append([tuple(v if k < 2 else v + .10 * profile[-1][1] * (1 - inside) for k, v in enumerate(point(top, 2 * math.pi * i / sides, inside))) for i in range(sides)])
    shape.rings(rings, "stone")
    thing = shape.finish(name)
    thing.location = (*at, 0)
    return thing


def boulder(name, at, size, seed):
    return rock(name, at, [(-size, size * .9), (0, size), (size * .30, size * .96), (size * .55, size * .74), (size * .72, size * .42)], seed,
                (1.25, .9), seed * 47, rough=.42, layered=.02, sides=18, step=size * .17, below=size)


things = [
    rock("Foot", (.25, .55), [(-BELOW, 1.75), (0, 1.50), (.35, 1.12), (.85, .74), (1.35, .86), (1.85, 1.42), (2.35, 1.72), (2.95, 1.66), (3.35, 1.30), (3.62, .86)], 1, (1.12, .92), 12, (.34, .10), sides=76, step=.062),
    rock("Wall", (2.75, .15), [(-BELOW, 1.35), (0, 1.16), (.40, .86), (.80, .74), (1.25, .98), (1.70, 1.02), (2.05, .80), (2.25, .50)], 2, (.78, 1.35), -24, (.22, .05), .24, .11, 56, .066),
    rock("Mushroom", (-2.35, -.35), [(-BELOW, .86), (0, .70), (.28, .42), (.62, .30), (.95, .50), (1.22, .74), (1.48, .66), (1.62, .38)], 3, (1.15, .95), 40, (.12, .06), .20, .08, 44, .06),
    rock("SpireHigh", (-1.45, -1.25), [(-BELOW, .40), (0, .30), (.25, .17), (.60, .14), (1.00, .17), (1.35, .12), (1.70, .13), (1.98, .05)], 4, (1, .85), 0, (.16, -.05), .34, .05, 18, .065),
    rock("SpireLow", (-1.05, -1.52), [(-BELOW, .32), (0, .25), (.22, .13), (.55, .12), (.85, .14), (1.08, .05)], 5, (.9, 1.1), 30, (.10, .02), .34, .045, 16, .065),
    *(boulder(f"Stone{i}", at, size, 6 + i) for i, (at, size) in enumerate([((1.15, -1.35), .42), ((1.72, -1.62), .22), ((-.35, -1.05), .20), ((-3.25, -1.05), .27), ((3.55, -1.35), .30), ((.45, -1.85), .13)])),
]
choose(things)
unwrap(things)
bake(things)
one = bpy.data.materials.new("Rocks")
for thing in things:
    thing.data.materials.clear()
    thing.data.materials.append(one)
export(things, "Rocks")
