"""Builds what the player, the robot and Cassini need in the game "Ring rain": an umbrella that has only a handle and a pole,
pieces of ice from the rings, and the snow that they leave in the dish. Run it from this folder:
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_rain.py -- [size] [samples]
It writes ../models/Umbrella.fbx and Ice.fbx, each with its {Color,Surface,Normal}.png.
Surface: red = occlusion, green = roughness, blue = metal. Metres, but the one as big as a house is ten times too small here.
The pole of the umbrella goes up, and the snow lies in the dish as it does when that looks up."""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("SOLAR_KIT", os.path.join(HERE, "..", "..", "..", "UI", "kiosk")))
sys.dont_write_bytecode = True
import prop_kit as kit  # noqa: E402
from prop_kit import Shape, rgb  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = int(ARGS[0]) if ARGS else 1024
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 32
TAU = 2 * math.pi

# The four parts of the pole, each one inside the one before it
POLE_LONG = .345
POLE_THICK = (.0086, .0071, .0057, .0044)
# Of the dish of Cassini, see Docs/Characters/Cassini
DISH, DISH_DEEP = .500, .118


# --- Materials ------------------------------------------------------------------------------------------------------
def ice(n, size, dusty):
    """White on its edges, blue where it is deep, with old cracks and dust: the rings are not quite white either."""
    clouds = n.noise(2.4 / size, 5)
    colour = n.mix(n.step(clouds, .30, .72), rgb("f6f5ee"), rgb("b9d2de"))
    crack = n.step(n.math("ABSOLUTE", n.math("SUBTRACT", n.noise(2.6 / size, 4, twist=1.1), .5)), .016, .0)
    colour = n.mix(n.math("MULTIPLY", crack, .62), colour, rgb("6d9ab5"))
    deep = n.math("SUBTRACT", 1., n.step(n.open(.5 * size), .45, .97))
    colour = n.mix(n.math("MULTIPLY", deep, .85), colour, rgb("5d86a3"))
    dust = n.step(n.noise(4.2 / size, 6, rough=.62), .53, .72)
    colour = n.mix(n.math("MULTIPLY", dust, dusty), colour, rgb("cbb48a"))
    colour = n.mix(n.math("MULTIPLY", n.edge(.06 * size), .9), colour, rgb("fffdf6"))
    height = n.math("SUBTRACT", n.math("ADD", clouds, n.math("MULTIPLY", n.noise(14 / size, 5), .22)), n.math("MULTIPLY", crack, .35))
    return colour, n.number(n.noise(7 / size, 4), .38, .74), 0., height, .16 * size


def snow(n):
    lumps = n.noise(34, 5)
    colour = n.mix(n.step(lumps, .32, .7), rgb("e4edf3"), rgb("fdfcf8"))
    colour = n.mix(n.math("SUBTRACT", 1., n.step(n.open(.06), .4, .95)), colour, rgb("bcd1df"))
    return colour, .93, 0., n.math("ADD", lumps, n.math("MULTIPLY", n.noise(210, 3), .25)), .0035


kit.KINDS["woodGrip"] = lambda n: kit.wood(n, "Z", "a5672f", "4e2b14", rough=(.22, .36))
kit.KINDS["steel"] = lambda n: kit.metal(n, "c9c6bd", "77716a", .24)
kit.KINDS["iceLump"] = lambda n: ice(n, .10, .30)
kit.KINDS["iceHouse"] = lambda n: ice(n, .30, .42)
kit.KINDS["snow"] = snow


# --- The umbrella ---------------------------------------------------------------------------------------------------
def bent(k, points, radius, kind, sides):
    """A rod that bends in one plane only, from the front to the back. So it never twists, and the grain of the wood goes on."""
    rings = []
    for i, p in enumerate(points):
        before, after = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        along = kit.unit([b - a for a, b in zip(before, after)])
        up = kit.cross((1, 0, 0), along)
        turns = [TAU * j / sides for j in range(sides)]
        rings.append([tuple(p[a] + radius * (math.cos(t) * (1, 0, 0)[a] + math.sin(t) * up[a]) for a in range(3)) for t in turns])
    k.rings(rings, kind)


def handle():
    """The hand is around zero. Once it was the umbrella of somebody, but the cloth is gone."""
    k = Shape()
    curl = [(0, -.034 + .034 * math.cos(a), -.062 - .034 * math.sin(a)) for a in (math.pi * i / 16 for i in range(17))]
    line = [(0, 0, .046 - .108 * i / 6) for i in range(6)] + curl + [(0, -.0685, -.046), (0, -.0700, -.034)]
    bent(k, line, .0112, "woodGrip", 18)
    k.lathe([(.0400, .0108), (.0404, .0128), (.0470, .0131), (.0476, .0120), (.0540, .0117), (.0546, .0130), (.0580, .0130), (.0588, .0112), (.0590, .0085)], "brass", (0, 0, 0), "Z", 24)
    k.lathe([(.0250, .0112), (.0254, .0123), (.0306, .0123), (.0310, .0112)], "keyCoral", (0, 0, 0), "Z", 24)
    k.lathe([(-.0390, .0110), (-.0386, .0126), (-.0300, .0124), (-.0262, .0100), (-.0246, .0050), (-.0242, .0006)], "brass", (0, -.0697, 0), "Z", 20)
    # What is left of the strap that kept the cloth together
    strap = [(.0150 * math.cos(TAU * i / 22) * .62, .0122 * math.sin(TAU * i / 22) * 1.15, .0160 + .0010 * math.sin(TAU * i / 11)) for i in range(22)]
    k.wire([(x * 1.45, y, z) for x, y, z in strap], .0017, "leather", 6, True)
    k.wire([(.0128, 0, .016), (.0150, -.006, .008), (.0152, -.012, -.006), (.0138, -.015, -.020)], .0016, "leather", 6)
    return k.finish("UmbrellaHandle")


def pole(number):
    """Its lower end is at zero. The last one has the plug that fits between the engines of Cassini."""
    k, r = Shape(), POLE_THICK[number]
    k.lathe([(0, r * .8), (.0008, r), (POLE_LONG - .0008, r), (POLE_LONG, r * .8)], "steel", (0, 0, 0), "Z", 16)
    k.lathe([(POLE_LONG - .0160, r), (POLE_LONG - .0156, r + .0013), (POLE_LONG - .0010, r + .0013), (POLE_LONG, r)], "brass", (0, 0, 0), "Z", 18)
    if number == len(POLE_THICK) - 1:
        top = POLE_LONG
        k.lathe([(top - .004, r), (top - .002, .0125), (top + .004, .0145), (top + .006, .0145), (top + .008, .0128)], "brass", (0, 0, 0), "Z", 22)
        k.lathe([(top + .0070, .0150), (top + .0080, .0172), (top + .0200, .0168), (top + .0212, .0140)], "keyCoral", (0, 0, 0), "Z", 22)
        k.lathe([(top + .0200, .0120), (top + .0205, .0142), (top + .0300, .0118), (top + .0330, .0060), (top + .0336, .0006)], "brass", (0, 0, 0), "Z", 22)
    return k.finish(f"UmbrellaPole{number + 1}")


# --- Ice ------------------------------------------------------------------------------------------------------------
def piece(name, kind, radius, form, seed, cuts, detail, rough, bites=0, soft=False):
    """A ball with flat sides cut off, because ice breaks. `rough` is how much it still bulges in between."""
    rnd = random.Random(seed)
    k = Shape()
    bmesh.ops.create_icosphere(k.mesh, subdivisions=detail, radius=1)
    planes = [(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(), rnd.uniform(.66, .93)) for _ in range(cuts)]
    holes = [(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(), rnd.uniform(.16, .42)) for _ in range(bites)]
    shift = Vector((seed * 7.3, seed * 1.9, seed * 4.1))
    for v in k.mesh.verts:
        way = v.co.normalized()
        far = 1 + rough * noise.noise(way * 1.3 + shift)
        for side, deep in planes:
            along = way.dot(side)
            if along > .05:
                cut = deep / along
                near = max(0, .07 - abs(far - cut)) / .07  # Worn edges
                far = min(far, cut) - near * near * .0175
        far += rough * .34 * noise.noise(way * 3.7 + shift) + rough * .13 * noise.noise(way * 9 + shift)
        for middle, wide in holes:
            gap = (way - middle).length / wide
            far += -.20 * wide * math.exp(-(gap * 1.5) ** 4) + .05 * wide * math.exp(-((gap - 1) / .24) ** 2)
        v.co = Vector((way.x * form[0], way.y * form[1], way.z * form[2])) * (radius * far)
    k.dress(k.mesh.faces, kind)
    made = k.finish(name)
    if soft:
        for edge in made.data.edges:
            edge.use_edge_sharp = False
    return made


def snow_in_dish():
    """A full dish, heaped up, with a lump where every piece of ice fell. Underneath it is round, because it keeps the shape
    of the dish when it falls out. Zero is the edge of the dish. With less snow it is smaller, and lies deeper."""
    rnd = random.Random(4)
    lumps = [(rnd.uniform(0, TAU), .16 + .56 * math.sqrt(rnd.random()), rnd.uniform(.13, .24), rnd.uniform(.026, .054)) for _ in range(10)]
    k, columns, wide = Shape(), 56, DISH * .985

    def top(x, y):
        far = math.hypot(x, y)
        high = .044 * (1 - far ** 2.6) + .020 * noise.noise(Vector((x * 3.1, y * 3.1, 2.7))) + .008 * noise.noise(Vector((x * 9, y * 9, 5.2)))
        for a, out, size, up in lumps:
            high += up * math.exp(-1.6 * (math.hypot(x - out * math.cos(a), y - out * math.sin(a)) / size) ** 2)
        return max(high, .018) * math.sqrt(max(0, 1 - max(0, 1 - (1 - far) / .17) ** 2))  # Round at its edge

    def ring(far, height):
        return [k.mesh.verts.new((x * wide, y * wide, height(x, y))) for x, y in ((far * math.cos(TAU * j / columns), far * math.sin(TAU * j / columns)) for j in range(columns))]

    above = [ring(far, top) for far in (.07, .15, .24, .33, .42, .51, .60, .69, .77, .84, .90, .945, .975, .993)]
    below = [ring(far, lambda x, y: -.070 * (1 - x * x - y * y)) for far in (1, .88, .70, .46, .2)]
    grid = above + below
    ends = [k.mesh.verts.new((0, 0, top(0, 0))), k.mesh.verts.new((0, 0, -.070))]
    faces = [k.mesh.faces.new((end, some[j], some[(j + 1) % columns])) for end, some in zip(ends, (grid[0], grid[-1])) for j in range(columns)]
    faces += [k.mesh.faces.new((a[j], b[j], b[(j + 1) % columns], a[(j + 1) % columns])) for a, b in zip(grid, grid[1:]) for j in range(columns)]
    k.dress(faces, "snow")
    made = k.finish("DishSnow")
    for edge in made.data.edges:
        edge.use_edge_sharp = False
    return made


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.world = bpy.data.worlds.new("World")
os.makedirs(OUT, exist_ok=True)
random.seed(11)
umbrella = [handle()] + [pole(i) for i in range(len(POLE_THICK))]
kit.unwrap(umbrella, [(umbrella[:1], 2.1), (umbrella[-1:], 1.3)])
kit.bake(umbrella, "Umbrella", OUT, SIZE // 2, SAMPLES)
kit.one_material(umbrella, "Umbrella")
kit.export(umbrella, "Umbrella", OUT)
for thing in umbrella:
    thing.hide_render = True

kit.OUTPUTS.clear()
frozen = [piece("IceLump1", "iceLump", .090, (1.22, .92, .86), 1, 13, 3, .22),
          piece("IceLump2", "iceLump", .084, (.94, 1.18, .90), 2, 11, 3, .30),
          piece("IceLump3", "iceLump", .096, (1.05, .86, 1.16), 3, 15, 3, .18),
          piece("SnowClump", "snow", .150, (1.18, 1.05, .74), 5, 0, 3, .42, soft=True),
          snow_in_dish(),
          piece("IceHouse", "iceHouse", .350, (1.34, .92, .80), 4, 26, 5, .20, bites=9)]
kit.unwrap(frozen, [(frozen[-1:], 1.15), (frozen[4:5], .6)])
kit.bake(frozen, "Ice", OUT, SIZE * 2, SAMPLES)
kit.one_material(frozen, "Ice")
kit.export(frozen, "Ice", OUT)
