"""Real plants and things close to the player, that slide over the painting when the head moves, and that sway in the wind.

They are no part of the painting: the camera of the painter does not see them, only their shadow. light_close.py calculates the light on every
corner of them, from the painted sky and the lanterns. The game shows that light and nothing else (SolAR/Close By), so they always belong to
the picture around them, and cost very little.

   heap = Heap()                       corners with a colour, how much they sway, and a number that is the same for a whole leaf or plant
   grass(heap, ...), birch(heap, ...)  the things
   heap.stand(name)                    puts them in the scene of the painting, invisible for the camera
   write(place, heaps, extras)         writes PLACE_close.npz for light_close.py
Without Blender: close_alone.py makes the same files in a few seconds, and a rough picture.
Metres. x = right, y = ahead, z = up. The floor of the deck is 0 and the eyes are EYE higher."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

EYE = 1.45
TURN = 2 * math.pi


def rgb(code):
    values = [int(code[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values])


def code_of(light):
    """Linear light to sRGB, with the same soft shoulder for what is very bright as the paintings have."""
    c = np.maximum(light, 0)
    c = np.where(c < .6, c, .6 + .4 * (1 - np.exp(-(c - .6) / .4)))
    return np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055), 0, 1)


class Heap:
    def __init__(self):
        self.points, self.faces, self.colours, self.sway, self.leaf = [], [], [], [], []

    def add(self, points, faces, colours, sway=0., leaf=0.):
        """colours and sway: one for all points, or one for each."""
        start, count = len(self.points), len(points)
        self.points += [tuple(p) for p in points]
        self.faces += [tuple(i + start for i in f) for f in faces]
        self.colours += [tuple(colours)] * count if np.ndim(colours) == 1 else [tuple(c) for c in colours]
        self.sway += [float(sway)] * count if np.isscalar(sway) else [float(s) for s in sway]
        self.leaf += [leaf % 1.] * count

    def stand(self, name):
        """Puts it in the scene. The camera does not see it, but it throws its shadow in the painting."""
        self.name = name
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.points, [], self.faces)
        skin = mesh.color_attributes.new("Skin", "FLOAT_COLOR", "POINT")
        skin.data.foreach_set("color", np.c_[np.array(self.colours), np.ones(len(self.points))].astype(np.float32).ravel())
        mesh.materials.append(skin_material())
        made = bpy.data.objects.new(name, mesh)
        made.visible_camera = False
        bpy.context.scene.collection.objects.link(made)
        return self

    def data(self):
        return dict(points=np.array(self.points, np.float32) - np.float32([0, 0, EYE]), faces=triangles(self.faces), colours=np.array(self.colours, np.float32), sway=np.array(self.sway, np.float32), leaf=np.array(self.leaf, np.float32))


def write(place, heaps, extras):
    """OUT/PLACE_close.npz, for light_close.py. Measured from the eyes, like the painting."""
    out = {}
    for name, thing in [(heap.name, heap.data()) for heap in heaps] + list(extras):
        out.update({f"{name}/{key}": value for key, value in thing.items()})
    np.savez_compressed(place + "_close.npz", **out)


def skin_material():
    """Only for the shadow and the light that comes back from it."""
    made = bpy.data.materials.get("CloseBy")
    if made:
        return made
    made = bpy.data.materials.new("CloseBy")
    made.use_nodes = True
    tree = made.node_tree
    tree.nodes.clear()
    colour, front, out = (tree.nodes.new(kind) for kind in ("ShaderNodeAttribute", "ShaderNodeBsdfDiffuse", "ShaderNodeOutputMaterial"))
    colour.attribute_name = "Skin"
    tree.links.new(colour.outputs["Color"], front.inputs["Color"])
    tree.links.new(front.outputs[0], out.inputs[0])
    return made


# --- Shapes ----------------------------------------------------------------------------------------------------------
def pipe(points, wide, n=6):
    points = [Vector(p) for p in points]
    rings, last = [], None
    for i, p in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        along = (b - a).normalized()
        side = (last - along * last.dot(along)) if last else along.orthogonal()
        last = side.normalized()
        up = along.cross(last)
        w = wide if np.isscalar(wide) else wide[i]
        rings += [p + (last * math.cos(k / n * TURN) + up * math.sin(k / n * TURN)) * w for k in range(n)]
    return rings, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(points) - 1) for k in range(n)]


def curve(start, way, length, steps, r, wild=.12, pull=Vector((0, 0, 0))):
    """A branch that grows on from a point. pull = what it bends to, every step."""
    points, way = [Vector(start)], Vector(way).normalized()
    for _ in range(steps):
        way = (way + Vector([r.gauss(0, wild) for _ in "xyz"]) + pull).normalized()
        points.append(points[-1] + way * (length / steps))
    return points


def blade(heap, base, lean, tall, wide, bend, low, high, r, steps=4, sway=1., leaf=.5):
    """One blade of grass, dark at its foot. lean = the direction that it falls over to."""
    a = r.uniform(0, math.pi)
    side = Vector((math.cos(a), math.sin(a), 0))
    points, colours, much = [], [], []
    for i in range(steps):
        t = i / (steps - 1)
        p = Vector(base) + Vector((0, 0, tall * (t - .25 * bend * t * t))) + Vector(lean) * (tall * bend * t ** 1.9)
        w = wide * (1 - .92 * t ** 1.6) * .5
        points += [p - side * w, p + side * w] if i < steps - 1 else [p]
        shade = low + (high - low) * min(1, t * 1.6)
        colours += [shade] * (2 if i < steps - 1 else 1)
        much += [t * t * sway] * (2 if i < steps - 1 else 1)
    heap.add(points, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(steps - 2)] + [(2 * steps - 4, 2 * steps - 3, 2 * steps - 2)], colours, much, leaf)
    return points[-1]


def ear(heap, at, way, long, wide, colour, sway, leaf, r, grains=6):
    """The head of a stalk with seeds: small grains that stand out on all sides."""
    way = Vector(way).normalized()
    side = way.orthogonal().normalized()
    other = way.cross(side)
    for i in range(grains):
        t = (i + .5) / grains
        a = i * 2.4
        out = side * math.cos(a) + other * math.sin(a)
        p = Vector(at) + way * (long * t)
        w = wide * math.sin(math.pi * min(1, t * .8 + .15))
        across = way.cross(out)
        tip = p + out * w * 1.2 + way * long * .24
        heap.add([p - across * w * .5, p + out * w * .55 + way * long * .02, p + across * w * .5, tip], [(0, 1, 3), (1, 2, 3)], colour * r.uniform(.75, 1.2), sway, leaf)


def grass(heap, at, r, blades=9, tall=.8, wide=.008, spread=.09, stalks=2, low="1f2a14", high="6f7a3a", dry="b39a5c", head="8f7648", sway=1.):
    """A tuft of high grass, with a few stalks that carry seeds."""
    low, high, dry, head = rgb(low), rgb(high), rgb(dry), rgb(head)
    leaf = r.uniform(.05, .95)
    for _ in range(blades):
        a, out = r.uniform(0, TURN), spread * math.sqrt(r.random())
        lean = (math.cos(a + r.gauss(0, .8)), math.sin(a + r.gauss(0, .8)), 0)
        blade(heap, Vector(at) + Vector((out * math.cos(a), out * math.sin(a), -.04)), lean, tall * r.uniform(.4, .85), wide * r.uniform(.8, 1.3), r.uniform(.15, .95), low, high + (dry - high) * r.random() ** 1.5, r, 4, sway * .8, leaf)
    for _ in range(stalks):
        a, out = r.uniform(0, TURN), spread * .5 * math.sqrt(r.random())
        lean, h = Vector((math.cos(a), math.sin(a), 0)), tall * r.uniform(.8, 1.25)
        top = blade(heap, Vector(at) + Vector((out * math.cos(a), out * math.sin(a), -.04)), lean, h, wide * .5, r.uniform(.05, .35), low, dry, r, 4, sway, leaf)
        ear(heap, top, lean * .35 + Vector((0, 0, 1)), h * .16, h * .017, head, sway, leaf, r)


def umbel(heap, at, r, tall=1.3, stem="6a5636", seeds="8a6d45", sway=.8, level=0):
    """A dry hogweed: a hollow stem with umbrellas of seeds on top. In October only its brown skeleton is left."""
    leaf, stem, seeds = r.uniform(.05, .95), rgb(stem), rgb(seeds)
    way = Vector((r.gauss(0, .10), r.gauss(0, .10), 1))
    line = curve(Vector(at) - Vector((0, 0, .05)), way, tall, 7, r, .045)
    much = [(i / 7) ** 2 * sway for i in range(8)]
    points, faces = pipe(line, [.011 * tall * (1 - .55 * i / 7) for i in range(8)], 5)
    heap.add(points, faces, [stem * (.55 + .5 * (i // 5) / 7) for i in range(len(points))], [much[i // 5] for i in range(len(points))], leaf)
    tops = [(line[-1], (line[-1] - line[-2]).normalized(), .15 * tall, much[-1])]
    for i in (4, 5):
        side = Vector((math.cos(i * 2.6 + leaf * 9), math.sin(i * 2.6 + leaf * 9), .95)).normalized()
        branch = curve(line[i], side, tall * .26, 3, r, .06, Vector((0, 0, .12)))
        points, faces = pipe(branch, [.005 * tall, .0045 * tall, .004 * tall, .003 * tall], 4)
        heap.add(points, faces, stem * .9, much[i + 1], leaf)
        tops.append((branch[-1], (branch[-1] - branch[-2]).normalized(), .10 * tall, much[i + 1]))
    for top, way, size, much_ in tops:
        side = way.orthogonal().normalized()
        other = way.cross(side)
        for k in range(17):
            out = (side * math.cos(k * 2.4) + other * math.sin(k * 2.4)) * math.sqrt((k + .5) / 17)
            tip = top + way * size * (.62 - .22 * out.length_squared) + out * size * r.uniform(.9, 1.1)
            across = way.cross(out).normalized() * .0016 * tall
            heap.add([top - across, top + across, tip], [(0, 1, 2)], stem, much_, leaf)
            for _ in range(3):  # Flat seeds
                p = tip + Vector([r.gauss(0, 1) for _ in "xyz"]) * size * .085
                a, c = (Vector([r.gauss(0, 1) for _ in "xyz"]).normalized() * size * .06 for _ in "ab")
                heap.add([p - a, p + c * .7, p + a, p - c * .7], [(0, 1, 2, 3)], seeds * r.uniform(.6, 1.25), much_, leaf)


def leaf_(heap, at, way, size, colour, sway, leaf, r):
    """One leaf: folded along the middle, so that it catches light on two sides."""
    way = (Vector(way) + Vector([r.gauss(0, .5) for _ in "xyz"])).normalized()
    side = way.cross(Vector([r.gauss(0, 1) for _ in "xyz"])).normalized()
    up = way.cross(side) * size * .16
    at = Vector(at)
    middle = at + way * size * .45
    heap.add([at, middle + side * size * .36 + up, at + way * size, middle - side * size * .36 + up], [(0, 1, 2), (0, 2, 3)], [colour * .8, colour, colour * 1.1, colour], sway, leaf)


def birch(wood, twigs, at, r, tall=9., wide=.15, limbs=(), more=16, leaves=900, lean=(0, 0), clear=None, falls=None, leaf=.055, low=.30):
    """A silver birch in October: white bark with black scars, and thin twigs that hang down with the last yellow leaves.
    wood, twigs = the heaps for the trunk with its limbs, and for everything that moves
    limbs = where limbs go on purpose: rows of points. clear = tells whether a place has to stay free
    falls = a list that gets the places where a leaf can come loose"""
    white, scar, brown = rgb("cfc8bb"), rgb("1d1a18"), rgb("3a2c26")
    at = Vector(at)
    steps = max(24, int(tall * 9))
    rows = [i / steps for i in range(steps + 1)]
    if tall > 7:  # Close by the scars in the bark have to be sharp
        low_ = 3.4 / tall
        rows = [low_ * i / 110 for i in range(110)] + [low_ + (1 - low_) * i / 30 for i in range(31)]
    trunk = [at + Vector((lean[0] * t ** 1.4 + .05 * math.sin(t * 7), lean[1] * t ** 1.4 + .05 * math.cos(t * 5.3), -.2 + (tall + .2) * t)) for t in rows]
    thick = [wide * ((1 - t) ** .85 * .95 + .03) * (1 + 1.1 * math.exp(-t * tall / .28)) for t in rows]
    n = 22 if tall > 7 else 9
    points, faces = pipe(trunk, thick, n)
    colours = []
    for i, p in enumerate(points):
        ring, k = divmod(i, n)
        h = trunk[ring].z - at.z
        old = max(0, 1 - h / .9)  # The bark at the foot of an old birch is black and deeply torn
        a = k / n * TURN
        band = noise.fractal(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, h * 11 + 3)), 1., 2.1, 4)
        patch = noise.fractal(Vector((math.cos(a) * 1.1, math.sin(a) * 1.1, h * 2.3 + 9)), 1., 2.1, 4)
        dark = max(0, min(1, (band - .16) * 6)) * .9
        dark = max(dark, min(1, max(0, (patch + old * 1.3 - .62) * 4)))
        colours.append((white * (1 + .22 * patch)) * (1 - dark) + scar * dark)
    wood.add(points, faces, colours)

    def limb(line, thin, white_=True):
        count = len(line)
        rows = [thin * (1 - .80 * i / (count - 1)) for i in range(count)]
        points, faces = pipe(line, rows, 7)
        colours = [white * .85 if white_ and rows[i // 7] > .022 and noise.noise(Vector(p) * 7) < .22 else brown for i, p in enumerate(points)]
        wood.add(points, faces, colours)

    lines = []
    for row in limbs:
        row = [Vector(p) for p in row]
        line = []
        for i in range(len(row) - 1):  # A smooth line through the points
            p0, p1, p2, p3 = row[max(0, i - 1)], row[i], row[i + 1], row[min(len(row) - 1, i + 2)]
            line += [.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) + Vector([r.gauss(0, .012) for _ in "xyz"]) for t in (k / 7 for k in range(7))]
        line.append(row[-1])
        limb(line, wide * .36)
        lines.append((line, 3))
    for k in range(more):
        t = low + (.96 - low) * (k + r.random()) / more
        root = trunk[min(range(len(rows)), key=lambda i: abs(rows[i] - t))]
        a = k * 2.4 + r.gauss(0, .3)
        long = tall * (.34 * (1 - t) + .07) * r.uniform(.8, 1.2)
        line = curve(root, (math.cos(a), math.sin(a), r.uniform(.5, 1.1)), long, 7, r, .10, Vector((0, 0, -.05)))
        if clear and any(clear(p) for p in line):
            continue
        limb(line, wide * .22 * (1 - t) + .008)
        lines.append((line, 1))
    # Twigs hang from the outer part of every limb
    spots = [(line, weight) for line, weight in lines for _ in range(weight)]
    count, hung = leaves // 9, 0
    for _ in range(count * 6 if spots else 0):
        if hung >= count:
            break
        line, _ = spots[r.randrange(len(spots))]
        i = r.randrange(len(line) // 3, len(line))
        p = line[i]
        a, long = r.uniform(0, TURN), tall * r.uniform(.06, .15)
        twig = curve(p, (math.cos(a), math.sin(a), .35), long, 6, r, .10, Vector((0, 0, -.42)))
        if clear and any(clear(q) for q in twig):
            continue
        hung += 1
        number = r.uniform(.05, .95)
        much = [.15 + .85 * (j / 6) ** 1.4 for j in range(7)]
        points, faces = pipe(twig, [.0048 * (1 - .75 * j / 6) for j in range(7)], 3)
        twigs.add(points, faces, brown * 1.1, [much[j // 3] for j in range(len(points))], number)
        for j in range(1, 7):
            for _ in range(r.choice((0, 1, 2, 2)) if j < 6 else 2):
                q = twig[j]
                hue = r.random()
                colour = rgb("c9992e") * (1 - hue) + rgb("8c7a2c") * hue if r.random() < .8 else rgb("7a4a20")
                leaf_(twigs, q, (r.gauss(0, .5), r.gauss(0, .5), -.8), leaf * r.uniform(.7, 1.15), colour * r.uniform(.8, 1.25), much[j], (number + r.uniform(0, .1)) % .9 + .05, r)
                if falls is not None:
                    falls.append(q)


def person(heap, x, y, z, tall, coat, trousers, hat, r, up=0., facing=0., scarf=None):
    """Somebody far away: legs, a coat, a head with a hat, and an arm that points at the sky. The upper part sways a little, like people do who stand still."""
    leaf = r.uniform(.05, .95)
    coat, trousers, hat, skin_ = rgb(coat), rgb(trousers), rgb(hat), rgb("b98a6a")
    turn = Matrix.Rotation(facing, 3, "Z")
    place = lambda p: turn @ (Vector(p) * tall) + Vector((x, y, z))

    def part(rows, colour, wide=.72, n=9, at=(0, 0)):
        points = [place((at[0] + w * math.cos(k / n * TURN), at[1] + w * wide * math.sin(k / n * TURN), h)) for h, w in rows for k in range(n)]
        faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rows) - 1) for k in range(n)]
        heap.add(points, faces, colour, [h ** 1.5 for h, _ in rows for _ in range(n)], 0)
    for side in (-1, 1):
        part([(0, .042), (.03, .045), (.25, .046), (.48, .058)], trousers, 1.1, 7, (side * .055, 0))
        part([(0, .001), (0, .05), (.035, .045), (.04, .001)], rgb("1a1512"), 1.7, 7, (side * .055, -.02))
    part([(.36, .125), (.40, .13), (.58, .105), (.70, .115), (.79, .12), (.83, .085), (.86, .04)], coat)
    if scarf:
        part([(.82, .075), (.845, .085), (.87, .06)], rgb(scarf), .9)
    part([(.85, .035), (.88, .058), (.93, .068), (.97, .06), (1., .02)], skin_, 1.)
    part([(.955, .115), (.96, .118), (.965, .07), (1.01, .062), (1.02, .01)], hat, 1.)
    arms = [(-1, (-.16, -.04, .44))] + ([(1, (.15 + .20 * math.cos(up), -.16, .77 + .28 * math.sin(up)))] if up else [(1, (.16, -.05, .44))])
    for side, hand in arms:
        shoulder = (side * .105, 0, .78)
        elbow = [(a + b) / 2 + c for a, b, c in zip(shoulder, hand, (side * .03, .03 if not up else 0, -.02))]
        points, faces = pipe([place(p) for p in (shoulder, elbow, hand)], [.042 * tall, .036 * tall, .028 * tall], 6)
        heap.add(points, faces, [coat] * 12 + [skin_] * 6, [.7] * 6 + [.8] * 6 + [1. if up else .6] * 6, 0)


# --- Meshes for shaders that move them ---------------------------------------------------------------------------------
def simple(points, faces, colours, pairs, more=None):
    """A mesh that a shader moves: a colour (RGBA) for every point, and one or two pairs of numbers."""
    return dict(points=np.array([tuple(p) for p in points], np.float32), faces=triangles(faces), colours=np.asarray(colours, np.float32), pairs=np.asarray(pairs, np.float32),
                more=np.zeros((len(points), 2), np.float32) if more is None else np.asarray(more, np.float32))


def triangles(faces):
    return np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)], np.int32)


def mist(level, walls, r, turns=180):
    """Upright sheets of mist around the player that follow the ground. walls = (distance, height, thickness from 0 to 1, from yaw, to yaw)
    The colour is white, and alpha is how thick it is there. In the UV: metres along the sheet, and from 0 at the ground to 1 at the top."""
    points, faces, colours, pairs = [], [], [], []
    rows = (0, .22, .5, 1)
    thick = (0, 1, .62, 0)
    for distance, high, much, left, right in walls:
        start, count = len(points), max(8, int(turns * (right - left) / 360))
        for i in range(count + 1):
            yaw = math.radians(left + (right - left) * i / count)
            away = distance * (1 + .10 * math.sin(yaw * 3 + distance) + .06 * math.sin(yaw * 7.3 + distance * 2))
            x, y = away * math.sin(yaw), away * math.cos(yaw)
            ends = min(1, 8 * i / count, 8 * (count - i) / count) if right - left < 359 else 1
            foot = float(level([x], [y])[0])
            for v, t in zip(rows, thick):
                points.append((x, y, foot + high * v * (.8 + .35 * math.sin(yaw * 5 + distance)) - EYE))
                colours.append((1, 1, 1, t * much * ends))
                pairs.append((yaw * distance, v))
        m = len(rows)
        faces += [(start + i * m + k, start + (i + 1) * m + k, start + (i + 1) * m + k + 1, start + i * m + k + 1) for i in range(count) for k in range(m - 1)]
    return simple(points, faces, colours, pairs)


def falling(places, level, r, count=36):
    """Leaves that come loose. Every point of a leaf is in the place where it hangs. UV 0 = the corner, UV 1 = the height that it falls, and its number"""
    points, faces, colours, pairs, more = [], [], [], [], []
    for k in range(count):
        p = places[r.randrange(len(places))]
        # The wind takes it along while it falls, so it lands somewhere else
        deep = p.z - float(level([p.x], [p.y])[0])
        colour = code_of(rgb("c9992e") * r.uniform(.6, 1.2) * .16)
        start, number = len(points), (k + r.random()) / count  # The same for all its corners, or it is torn apart
        for corner in ((-1, 0), (0, .7), (1, 0), (0, -.7)):
            points.append(p - Vector((0, 0, EYE)))
            colours.append((*colour, 1))
            pairs.append(corner)
            more.append((deep, number))
        faces.append(tuple(range(start, start + 4)))
    return simple(points, faces, colours, pairs, more)


# --- Plants of a dry land ----------------------------------------------------------------------------------------------
def oak(wood, leaves, at, r, tall, trunk, limbs, crown, count, wide=.24, clear=None, size=.05):
    """An old holm oak: a crooked grey trunk, and lumps of small dark leaves that are lighter underneath.
    trunk = points from the root, limbs = rows of points from the trunk, crown = lumps of leaves: (place, radius)"""
    bark, crack = rgb("7a6f63"), rgb("1a1613")
    at = Vector(at)

    def rough(k, z, around):
        """The bark of an old holm oak is broken into small upright plates. Below 0 is a crack between them, 1 is on top of a plate"""
        turn = k + .5 * noise.noise(Vector((math.cos(k) * 1.5, math.sin(k) * 1.5, z * 2.2)))
        row = z * 7.5 + 1.6 * noise.noise(Vector((math.cos(k) * 3, math.sin(k) * 3, z * 3 + 9)))
        plate = turn / TURN * around + (math.floor(row) % 2) * .5
        up, side = row - math.floor(row), plate - math.floor(plate)
        return min(min(side, 1 - side) * 4.4, min(up, 1 - up) * 7., 1) - .25

    def limb(line, first, last, n, steps=12, roots=0):
        fine = []
        for i in range(len(line) - 1):
            p0, p1, p2, p3 = (Vector(line[k]) for k in (max(0, i - 1), i, i + 1, min(len(line) - 1, i + 2)))
            fine += [.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3) for t in (k / steps for k in range(steps))]
        fine.append(Vector(line[-1]))
        m = len(fine) - 1
        points, faces = pipe([at + p for p in fine], [first + (last - first) * (i / m) ** .8 for i in range(m + 1)], n)
        colours = []
        for i, p in enumerate(points):
            k = i % n / n * TURN
            deep = noise.fractal(Vector((math.cos(k) * 2.6, math.sin(k) * 2.6, p.z * 1.5 + p.x)), .8, 2.1, 5)
            shade = max(0, min(1, .5 + deep * 1.6))
            colours.append(crack * (1 - shade) + bark * shade * 1.25)
            middle = at + fine[i // n]
            grow = 1 + .16 * deep
            if roots:
                plate = rough(k, p.z - at.z, roots)
                grow += .10 * max(-.6, plate)
                shade = max(0, min(1, (plate + .25) * 1.15)) * (.72 + .5 * shade)
                colours[-1] = crack * (1 - shade) + bark * shade * (1 + .3 * noise.noise(Vector((math.cos(k) * 9, math.sin(k) * 9, p.z * 14))))
                # Near the ground it becomes wide, with roots that go away from it like toes
                low = min(1, max(0, 1 - (p.z - at.z) / .62)) ** 2
                toe = max(0, math.cos(k * 2.5 + 1.1 + .5 * math.sin(k)))  ** 1.5
                grow += low * (.25 + 1.0 * toe)
                dark = 1 - .62 * max(0, min(1, 1 - (p.z - at.z + .02) / .22))  # Little light gets there
                colours[-1] = colours[-1] * dark
            points[i] = middle + (p - middle) * grow
        wood.add(points, faces, colours)
        return [at + p for p in fine]
    fine = limb(trunk, wide * 1.35, wide * .8, 55, 18, 11)
    ends = fine[-30:]
    for line in limbs:
        ends += limb(line, wide * .55, wide * .13, 9)[14:]
    for middle, radius in crown:
        middle = at + Vector(middle)
        near = min(ends, key=lambda p: (p - middle).length)
        for _ in range(5):  # Branches into the lump
            goal = middle + Vector([r.gauss(0, .5) for _ in "xyz"]) * radius
            line = curve(near, goal - near, (goal - near).length, 5, r, .12)
            points, faces = pipe(line, [wide * .11 * (1 - .14 * i) for i in range(6)], 4)
            wood.add(points, faces, bark * .7)
    total = sum(radius ** 2 for _, radius in crown)
    for middle, radius in crown:
        middle = at + Vector(middle)
        for _ in range(round(count * radius ** 2 / total / 5)):
            d = Vector([r.gauss(0, 1) for _ in "xyz"]).normalized()
            p = middle + Vector((d.x, d.y, d.z * .72)) * radius * r.uniform(.45, 1.08)
            if clear and clear(p):
                continue
            number, much = r.uniform(.05, .9), r.uniform(.25, .7)
            for _ in range(5):  # A tuft at the end of a twig
                hue = r.random()
                leaf_(leaves, p + Vector([r.gauss(0, 1) for _ in "xyz"]) * size * .8, d + Vector((0, 0, .3)), size * r.uniform(.8, 1.4), (rgb("3a4427") * (1 - hue) + rgb("6d7450") * hue) * r.uniform(.8, 1.2), much, number, r)


def shrub(heap, at, r, tall=.6, stems=60, low="3a3a24", high="7f8560", flower=None, spread=.35, wide=.010, sway=.45):
    """A dry shrub: thin stems that fan out, with small leaves along them. flower = the colour of a dry head on some stems (lavender, thyme)."""
    low, high = rgb(low), rgb(high)
    for _ in range(stems):
        a, lean, number = r.uniform(0, TURN), r.random() ** .7 * .85, r.uniform(.05, .95)
        way = Vector((math.cos(a) * lean, math.sin(a) * lean, 1))
        h = tall * r.uniform(.6, 1.1)
        line = curve(Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * spread * .3 * r.random() - Vector((0, 0, .04)), way, h, 5, r, .10, Vector((0, 0, .05)))
        tint = high * r.uniform(.7, 1.25)
        points, faces = pipe(line, [wide * .38 * (1 - .12 * i) for i in range(6)], 3)
        heap.add(points, faces, [low + (tint - low) * (i // 3) / 5 for i in range(len(points))], [(i // 3 / 5) ** 1.6 * sway for i in range(len(points))], number)
        for j in range(1, 6):
            for _ in range(2):
                leaf_(heap, line[j], (line[j] - line[j - 1]).normalized() + Vector([r.gauss(0, .5) for _ in "xyz"]), wide * r.uniform(2.6, 4.2), low + (tint - low) * (.25 + .15 * j), (j / 5) ** 1.6 * sway, number, r)
        if flower and r.random() < .6:
            top = curve(line[-1], line[-1] - line[-2] + Vector((0, 0, .02)), h * .42, 2, r, .06)
            points, faces = pipe(top, wide * .22, 3)
            heap.add(points, faces, high * .9, [sway, sway, sway, sway * 1.2, sway * 1.2, sway * 1.2, sway * 1.4, sway * 1.4, sway * 1.4], number)
            ear(heap, top[-1], top[-1] - top[-2], h * .17, h * .045, rgb(flower), sway * 1.4, number, r, 8)


def feather(heap, at, r, tall=.75, blades=12, plumes=5, low="4a3d25", high="b59b5e", plume="e6dcc0", sway=1.):
    """Feather grass of the steppe: a dense tuft, and stalks with a long silver plume that the wind takes along."""
    low, high, plume = rgb(low), rgb(high), rgb(plume)
    number = r.uniform(.05, .95)
    for _ in range(blades):
        a, out = r.uniform(0, TURN), .07 * math.sqrt(r.random())
        lean = (math.cos(a + r.gauss(0, .6)), math.sin(a + r.gauss(0, .6)), 0)
        blade(heap, Vector(at) + Vector((out * math.cos(a), out * math.sin(a), -.04)), lean, tall * r.uniform(.4, .75), .006 * r.uniform(.8, 1.3), r.uniform(.25, .95), low, high * r.uniform(.75, 1.15), r, 4, sway * .7, number)
    for _ in range(plumes):
        a, out = r.uniform(0, TURN), .04 * math.sqrt(r.random())
        lean, h = Vector((math.cos(a), math.sin(a), 0)), tall * r.uniform(.8, 1.15)
        top = blade(heap, Vector(at) + Vector((out * math.cos(a), out * math.sin(a), -.04)), lean, h, .0045, r.uniform(.15, .45), low, high, r, 4, sway, number)
        # Fine hairs on both sides of a thread. The wind blows to one side here
        line = curve(top, lean * .5 + Vector((.55, 0, .65)), h * .42, 5, r, .05, Vector((.10, 0, -.13)))
        number_ = number + r.uniform(0, .04)
        for turn_ in (0., 1.):
            points, colours = [], []
            for i, p in enumerate(line):
                w = .0052 * tall / .75 * math.sin(math.pi * min(1, .12 + i / 5 * .88))
                side = Vector((.2, 1 - turn_, turn_)).normalized()
                points += [p - side * w, p + side * w]
                colours += [plume * r.uniform(.65, .95)] * 2
            heap.add(points, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], colours, [min(1., sway * (.8 + .04 * (i // 2))) for i in range(12)], number_)


def stone(heap, at, r, size, colour="8d8372", detail=3):
    """A stone that is too small for the painting."""
    import bmesh
    shape, shift, colour = bmesh.new(), Vector((r.uniform(0, 90), r.uniform(0, 90), 0)), rgb(colour)
    bmesh.ops.create_icosphere(shape, subdivisions=detail, radius=1)
    cuts = [(Vector([r.gauss(0, 1) for _ in "xyz"]).normalized(), r.uniform(.6, .92)) for _ in range(9)]
    turn, points, colours = Matrix.Rotation(r.uniform(0, 6), 3, "Z"), [], []
    for v in shape.verts:
        p = v.co.copy()
        for normal, reach in cuts:
            over = p.dot(normal) - reach
            if over > 0:
                p -= normal * over
        rough = noise.fractal(v.co * 2.2 + shift, .9, 2.1, 5)
        p *= 1 + .10 * rough
        points.append(turn @ Vector((p.x * 1.2, p.y, p.z * .7)) * size + Vector(at) + Vector((0, 0, size * .25)))
        colours.append(colour * (.95 + .7 * rough))
    heap.add(points, [tuple(v.index for v in f.verts) for f in shape.faces], colours)
    shape.free()


def bats(r, count=9):
    """Bats: every point has its place on a bat with wings of 1 wide. UV 0 = how far out on the wing (-1 to 1) and the number of the bat."""
    points, faces, colours, pairs = [], [], [], []
    shape = [(0, .16, .02), (0, -.14, .02), (.17, .10, 0), (.20, -.07, 0), (.36, .07, 0), (.34, -.05, 0), (.5, -.02, 0)]
    half = [(0, 2, 3), (0, 3, 1), (2, 4, 5), (2, 5, 3), (4, 6, 5)]
    for k in range(count):
        for side in (-1, 1):
            start = len(points)
            points += [Vector((x * side, z, y)) for x, y, z in shape]
            pairs += [(x * side * 2, (k + .5) / count) for x, _, _ in shape]
            colours += [(0, 0, 0, 1)] * len(shape)
            faces += [tuple(start + i for i in f) for f in half]
    return simple(points, faces, colours, pairs)
