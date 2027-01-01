"""Builds the rocket of Sputnik (the 8K71PS), with the four arms that hold it and the mast with its cables.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_rocket.py -- [look OUT]
It writes ../models/Rocket.fbx. Its colours come from paint_rocket.py. What makes it look real is the light, which is worked out here once for
every corner: red = the floodlights, green = the flame below it, blue = the moon and the sky, all as a square root.
Also Steel, everything else of steel around it, and Beams, the light of the floodlights that hangs in the dust. The places where those stand on
the ground come from the painting (Launch_feet.json, next to this file).
Things: Core and Side0..3 (zero is where a side rocket hangs on to the middle one), Arm0..3 and Mast (zero is where they turn, and +Z of
an arm points away from the rocket). Metres, x = right, y = ahead, z = up. How the real one was: 29.167 metres tall, the middle rocket 2.15 metres
wide at its tail and 2.95 at its widest, and the ones at its side 2.68. The picture of the frost and the colour are our own idea: the
photos of that night are black and white."""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from launch_site import ARM_FOOT, ARM_FOOT_HEIGHT, ARMS, FAR, HOLE, LEVEL, MASTS, NEAR, PAD, PATCHES, POSTS, SIDE, SLAB, SPLIT, TAIL, TALL, TOWERS, WAIST, WALL  # noqa: E402

OUT = os.path.join(HERE, "..", "models")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAU = 2 * math.pi
SIDES = (0., 90., 180., 270.)  # Where the four rockets at the side are, seen from above
FOOT, TOP, HANG = 2.45, 1.60, 19.0  # How far they are from the middle at their tail and at their top, and how high that is
random = np.random.default_rng(12)


class Thing:
    """Points that each have a direction, a place in the picture and a place in the world."""

    def __init__(self, name, zero):
        self.name, self.zero = name, Matrix(zero)
        self.points, self.normals, self.uvs, self.faces = [], [], [], []
        self.is_far, self.lit = False, {}  # Not next to the rocket. And the light of points that is already known

    def add(self, points, normals, uvs, faces, frame=Matrix()):
        start, turn = len(self.points), frame.to_3x3().inverted().transposed()
        self.points += [frame @ Vector(p) for p in points]
        self.normals += [(turn @ Vector(n)).normalized() for n in normals]
        self.uvs += uvs
        self.faces += [tuple(start + k for k in face) for face in faces]

    def round(self, rows, n, frame=Matrix(), skin=None, patch="steel", close=False, inside=False):
        """A turned shape: rows of (height, radius). skin = (left, right, bottom, top, tallest) of the painted skin in the picture."""
        points, normals, uvs, faces = [], [], [], []
        for i, (z, w) in enumerate(rows):
            before, after = rows[max(0, i - 1)], rows[min(len(rows) - 1, i + 1)]
            dz, dw = after[0] - before[0], after[1] - before[1]
            size = math.hypot(dz, dw) or 1
            for k in range(n + 1):
                a = TAU * k / n
                c, s = math.cos(a), math.sin(a)
                points.append((w * c, w * s, z))
                sign = -1 if inside else 1
                normals.append((sign * c * dz / size, sign * s * dz / size, -sign * dw / size))
                if skin:
                    left, right, low, high, tall = skin
                    uvs.append((left + (right - left) * k / n, low + (high - low) * z / tall))
                else:
                    uvs.append(spot(patch, k / n, .15 * z))
        for i in range(len(rows) - 1):
            for k in range(n):
                q = (i * (n + 1) + k, i * (n + 1) + k + 1, (i + 1) * (n + 1) + k + 1, (i + 1) * (n + 1) + k)
                faces.append(q[::-1] if inside else q)
        self.add(points, normals, uvs, faces, frame)
        if close:
            for z, w, up in ((*rows[0], -1), (*rows[-1], 1)):
                if w > .001:
                    ring = [(w * math.cos(TAU * k / n), w * math.sin(TAU * k / n), z) for k in range(n)]
                    self.add(ring, [(0, 0, up)] * n, [spot(patch, .5 + .4 * p[0] / w, .3 + .1 * p[1] / w) for p in ring], [tuple(range(n))[::up]], frame)

    def beam(self, a, b, wide, patch="arm", deep=None, up=None):
        """A straight bar with four flat sides."""
        a, b = Vector(a), Vector(b)
        along = (b - a).normalized()
        side = along.cross(Vector(up) if up else (Vector((0, 0, 1)) if abs(along.z) < .95 else Vector((0, 1, 0)))).normalized()
        high = side.cross(along)
        w, h, long = wide / 2, (deep or wide) / 2, (b - a).length
        v = float(random.random())
        for n, m, p, q in ((side, high, w, h), (high, side, h, w), (-side, high, w, h), (-high, side, h, w)):
            corners = [a + n * p + m * q, b + n * p + m * q, b + n * p - m * q, a + n * p - m * q]
            face = (0, 1, 2, 3) if (corners[1] - corners[0]).cross(corners[2] - corners[1]).dot(n) > 0 else (3, 2, 1, 0)
            self.add(corners, [n] * 4, [spot(patch, .3, v), spot(patch, .3, v + .05 * long), spot(patch, .6, v + .05 * long), spot(patch, .6, v)], [face])

    def box(self, middle, size, patch, frame=Matrix()):
        x, y, z = (s / 2 for s in size)
        v = float(random.random())
        for axis in range(3):
            for sign in (-1, 1):
                n = Vector([sign if k == axis else 0 for k in range(3)])
                u, w = [Vector([1 if k == (axis + j) % 3 else 0 for k in range(3)]) for j in (1, 2)]
                scale = lambda q: Vector((q.x * x, q.y * y, q.z * z)) + Vector(middle)
                corners = [scale(n + i * u + j * w) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                self.add(corners, [n] * 4, [spot(patch, .2 + .6 * i, v + .1 * j) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 2, 3)[::sign]], frame)

    def lattice(self, low, high, bays, thick, patch="arm"):
        """Four posts between two rectangles (each four points), with crosses between them. The posts are in pieces, for the light."""
        low, high = [Vector(p) for p in low], [Vector(p) for p in high]
        at = lambda k, t: low[k % 4].lerp(high[k % 4], t)
        for k in range(4):
            for i in range(0, bays, 2):
                self.beam(at(k, i / bays), at(k, min(1, (i + 2) / bays)), thick, patch)
            for i in range(bays):
                t, u = i / bays, (i + 1) / bays
                self.beam(at(k, u), at(k + 1, u), thick * .62, patch)
                self.beam(*((at(k, t), at(k + 1, u)) if (i + k) % 2 else (at(k + 1, t), at(k, u))), thick * .55, patch)


def spot(patch, across, along):
    """A place in the picture where everything has this colour."""
    k = PATCHES[patch]
    return .5 + .5 * (k + .15 + .7 * (across % 1)) / len(PATCHES), SPLIT + (1 - SPLIT) * (.06 + .88 * (along % 1))


def fine(rows, step=.7):
    """More rows, because the light is only known at the corners."""
    out = [rows[0]]
    for a, b in zip(rows, rows[1:]):
        count = max(1, int(math.ceil(abs(b[0] - a[0]) / step)))
        out += [(a[0] + (b[0] - a[0]) * i / count, a[1] + (b[1] - a[1]) * i / count) for i in range(1, count + 1)]
    return out


def nozzle(thing, x, y, wide, long, frame, tilt=0.):
    here = frame @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(tilt, 4, "X")
    rows = [(0, wide), (long * .30, wide * .90), (long * .62, wide * .66), (long * .86, wide * .40), (long, wide * .36)]
    thing.round(rows, 12, here, patch="copper")
    thing.round([(z, w * .955) for z, w in rows[:-1]] + [(long * .87, .01)], 12, here, patch="soot", inside=True)


CORE = (0., .5, 0., 1., TALL)
FLANK = (.5, 1., 0., SPLIT, SIDE)


def core():
    t = Thing("Core", Matrix.Translation((*PAD, TAIL)))
    here = t.zero
    rows = [(.95, 1.03), (1.6, 1.03), (11.4, 1.03), (19.3, 1.455), (19.32, 1.475), (20.2, 1.475), (20.22, 1.455), (22.4, 1.335), (24.6, 1.075), (26.6, .775), (27.6, .60)]
    rows = fine(rows) + [(27.62, .575), (28.0, .50), (28.4, .400), (28.75, .275), (29.0, .150), (29.13, .055), (29.167, .002)]
    t.round(rows, 36, here, CORE)
    t.round([(.95, 1.03), (.96, .0)][::-1], 24, here, patch="dark")
    for x in (-.46, .46):
        for y in (-.46, .46):
            nozzle(t, x, y, .36, 1.05, here)
    for k in range(4):
        a = TAU * (k + .5) / 4
        nozzle(t, .93 * math.cos(a), .93 * math.sin(a), .13, .8, here @ Matrix.Translation((0, 0, .1)))
    for turn in (.62, .62 + math.pi):  # The cables on the outside, that have no place in the tanks
        c, s = math.cos(turn), math.sin(turn)
        path = [here @ Vector(((w + .05) * c, (w + .05) * s, z)) for z, w in fine([(2, 1.03), (11.4, 1.03), (19.3, 1.455), (20.2, 1.475), (22.4, 1.335), (24.6, 1.075), (26.6, .775)], 2.)]
        for a, b in zip(path, path[1:]):
            t.beam(a, b, .16, "plate", .10, (c, s, 0))
    return t


def side(number):
    turn = math.radians(SIDES[number])
    # z runs along this rocket, which leans against the middle one. x points away from that
    lean = math.atan2(FOOT - TOP, HANG)
    base = Matrix.Translation((*PAD, TAIL)) @ Matrix.Rotation(turn, 4, "Z")
    here = base @ Matrix.Translation((FOOT, 0, 0)) @ Matrix.Rotation(-lean, 4, "Y")
    long = math.hypot(HANG, FOOT - TOP)
    t = Thing(f"Side{number}", here @ Matrix.Translation((0, 0, long)))
    rows = fine([(.9, 1.26), (1.0, 1.34), (4.4, 1.34), (18.4, .215)]) + [(18.9, .150), (19.1, .06), (19.13, .002)]
    t.round(rows, 28, here, FLANK)
    t.round([(.9, 0), (.9, 1.26)], 20, here, patch="dark")
    for x in (-.52, .52):
        for y in (-.52, .52):
            nozzle(t, x, y, .36, 1.05, here)
    for y in (-.75, .75):  # The small ones that steer
        nozzle(t, .86, y, .13, .8, here @ Matrix.Translation((0, 0, .1)))
    # The fin, and the pipe along the outside
    for sign in (-1, 1):
        fin = [here @ Vector(p) for p in ((1.30, sign * .045, 1.0), (2.22, sign * .02, 1.0), (2.22, sign * .02, 1.75), (1.30, sign * .045, 3.1))]
        n = (here.to_3x3() @ Vector((0, sign, 0)))
        t.add(fin, [n] * 4, [spot("plate", *p) for p in ((.2, .1), (.8, .1), (.8, .16), (.2, .3))], [(0, 1, 2, 3)[::-sign]])
    for y in (-.8, .8):  # The bars that keep it in its place, low down. At the top it pushes the middle rocket up
        for z in (2.0, 3.6):
            t.beam(here @ Vector((-1.05, y, z)), base @ Vector((.98, y * .35, z + .5)), .15, "steel")
    t.round([(18.55, .24), (18.95, .27), (19.2, .20)], 12, here, patch="steel")
    path = [here @ Vector((w + .04, 0, z)) for z, w in fine([(3.3, 1.34), (4.4, 1.34), (17.6, .28)], 2.2)]
    for a, b in zip(path, path[1:]):
        t.beam(a, b, .13, "plate", .09, here.to_3x3() @ Vector((1, 0, 0)))
    return t


def arm(number):
    turn = math.radians(ARMS[number])
    # Here x points away from the rocket, and zero is the axle
    here = Matrix.Translation((*PAD, LEVEL + ARM_FOOT_HEIGHT)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((ARM_FOOT, 0, 0))
    t = Thing(f"Arm{number}", here @ Matrix.Rotation(math.radians(90), 4, "Z"))  # +Y of the thing is away from the rocket: +Z in Unity
    high = TAIL + WAIST - LEVEL - ARM_FOOT_HEIGHT
    reach = 2.72 - ARM_FOOT
    w = lambda x, y, z: here @ Vector((x, y, z))
    t.lattice([w(-.75, -1.45, 0), w(-.75, 1.45, 0), w(.75, 1.45, .1), w(.75, -1.45, .1)], [w(reach + .10, -.55, high - .9), w(reach + .10, .55, high - .9), w(reach + .95, .55, high - .55), w(reach + .95, -.55, high - .55)], 6, .20)
    # The head: a piece of a ring that fits around the waist of the rocket
    middle, count = Vector((-ARM_FOOT, 0, high)), 8
    ring = [[here @ (middle + Vector((r * math.cos(a), r * math.sin(a), z))) for r, z in ((2.52, -.28), (2.52, .28), (2.92, .28), (2.92, -.28))] for a in np.radians(np.linspace(-37, 37, count + 1))]
    for i in range(count):
        for k in range(4):
            q = [ring[i][k], ring[i][(k + 1) % 4], ring[i + 1][(k + 1) % 4], ring[i + 1][k]]
            n = (q[1] - q[0]).cross(q[2] - q[1]).normalized()
            out = sum(q, Vector()) / 4 - sum((p for p in ring[i] + ring[i + 1]), Vector()) / 8
            t.add(q, [n if n.dot(out) > 0 else -n] * 4, [spot("steel", .2, .1 * i), spot("steel", .7, .1 * i), spot("steel", .7, .1 * i + .1), spot("steel", .2, .1 * i + .1)], [(0, 1, 2, 3) if n.dot(out) > 0 else (3, 2, 1, 0)])
    for y in (-.5, .5):
        t.beam(w(reach + .5, y, high - .75), w(reach + .06, y * 1.7, high - .2), .20, "steel")
    # The axle and the weight behind it, that pulls the arm open
    t.beam(w(0, -1.9, .05), w(0, 1.9, .05), .42, "dark")
    for y in (-1.15, 1.15):
        t.beam(w(.6, y, .1), w(2.55, y, .75), .24)
        t.beam(w(-.1, y, 1.9), w(2.5, y, 1.0), .16)
    t.box((2.75, 0, .95), (1.15, 3.1, 1.25), "weight", here)
    return t


def mast():
    """Stands on the solid ground on the right, and brings the last fuel and power to the top."""
    foot = Vector((PAD[0] + 9.6, PAD[1] + 1.4, LEVEL + .5))
    here = Matrix.Translation(foot)
    t = Thing("Mast", here @ Matrix.Rotation(math.radians(-90), 4, "Z"))  # +Y of the thing is away from the rocket
    high = TAIL + 25.6 - foot.z
    w = lambda x, y, z: here @ Vector((x, y, z))
    square = lambda r, z, x=0.: [w(x - r, -r, z), w(x + r, -r, z), w(x + r, r, z), w(x - r, r, z)]
    t.lattice(square(.95, 0), square(.42, high), 15, .15)
    t.beam(w(0, -1.4, 0), w(0, 1.4, 0), .34, "dark")
    for z in (high * .42, high * .72, high):  # Places to stand, with a rail
        r = 1.35
        t.box((0, 0, z), (2 * r, 2 * r, .09), "dark", here)
        for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
            t.beam(w(*a, z + 1.0), w(*b, z + 1.0), .05, "steel")
            for k in range(3):
                x, y = (a[i] + (b[i] - a[i]) * k / 2 for i in (0, 1))
                t.beam(w(x, y, z), w(x, y, z + 1.0), .05, "steel")
    # A boom to the rocket, with the cables under it
    reach = -(foot.x - PAD[0]) + 1.02
    t.lattice([w(-.3, -.32, high - 1.3), w(-.3, .32, high - 1.3), w(-.3, .32, high - .7), w(-.3, -.32, high - .7)], [w(reach + .7, -.16, high - 1.15), w(reach + .7, .16, high - 1.15), w(reach + .7, .16, high - .85), w(reach + .7, -.16, high - .85)], 7, .10)
    for y, end, sag in ((-.22, high - 1.5, 1.5), (0, high - 1.0, 1.1), (.22, high - 1.9, 1.8)):
        path = [Vector((-.2 + (reach + .06 + .2) * k / 14, y + (foot.y - PAD[1]) * -1. * k / 14, high - 1.3 + (end - high + 1.3) * k / 14 - sag * math.sin(math.pi * k / 14) ** 1.3)) for k in range(15)]
        for a, b in zip(path, path[1:]):
            t.beam(here @ a, here @ b, .11, "hose")
        t.beam(here @ path[-1], here @ (path[-1] + Vector((-.10, 0, 0))), .30, "copper")
    for k, y in enumerate((-.16, .10)):  # The cables run down along the mast
        t.beam(w(-.62, y, .3), w(-.42, y, high - 1.3), .12, "hose")
    return t


def aim(x, y, high):
    """Where the lamps of a floodlight hang, and which way they shine."""
    top = Vector((x, y, LEVEL + high))
    return top, (Vector((PAD[0], PAD[1], 1.)) - top).normalized()


def bars(t, points, high=1.1, gap=2.4, patch="steel", thick=.065):
    """A railing."""
    for a, b in zip(points, points[1:]):
        a, b = Vector(a), Vector(b)
        count = max(1, round((b - a).length / gap))
        at = lambda k, z: a.lerp(b, k / count) + Vector((0, 0, z))
        for k in range(count):
            t.beam(at(k, high), at(k + 1, high), thick, patch)
            t.beam(at(k, high * .5), at(k + 1, high * .5), thick * .75, patch)
            t.beam(at(k, 0), at(k, high), thick, patch)
        t.beam(b, b + Vector((0, 0, high)), thick, patch)


def ladder(t, foot, top, side, patch="steel"):
    foot, top, side = Vector(foot), Vector(top), Vector(side) * .24
    count = max(2, round((top - foot).length / .42))
    for s in (-1, 1):
        for k in range(4):
            t.beam(foot.lerp(top, k / 4) + side * s, foot.lerp(top, (k + 1) / 4) + side * s, .07, patch)
    for k in range(1, count):
        t.beam(foot.lerp(top, k / count) - side, foot.lerp(top, k / count) + side, .05, patch)


def steel():
    """Everything of steel around the rocket: floodlights, the service towers that lie flat now, railings and lamps. All of it stands so close
    that it has to move along with the head of the player. And what everybody knows the size of, like a ladder, shows how large a rocket is."""
    with open(os.path.join(HERE, "Launch_feet.json")) as f:
        feet = json.load(f)
    t = Thing("Steel", Matrix.Translation((PAD[0], PAD[1], LEVEL)))
    t.is_far = True
    square = lambda x, y, z, w: [(x - w, y - w, z), (x + w, y - w, z), (x + w, y + w, z), (x - w, y + w, z)]
    for (x, y, high), foot in zip(MASTS, feet["masts"]):
        top, way = aim(x, y, high)
        t.lattice(square(x, y, foot, .95), square(x, y, top.z, .55), 14, .15, "dark")
        ladder(t, (x + .95, y - .3, foot), (x + .6, y - .3, top.z), (0, 1, 0))
        t.box((x, y, top.z), (4.9, 2.2, .12), "dark")
        bars(t, [(x - 2.4, y - 1.1, top.z), (x + 2.4, y - 1.1, top.z), (x + 2.4, y + 1.1, top.z), (x - 2.4, y + 1.1, top.z), (x - 2.4, y - 1.1, top.z)], 1., 1.6, "dark")
        side = way.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(way)
        turn = Matrix((side, up, -way)).transposed().to_4x4()
        for i in range(8):  # Two rows of four lamps
            here = Matrix.Translation(top + side * ((i % 4 - 1.5) * 1.15) + up * (.9 + 1.05 * (i // 4))) @ turn
            t.round([(-.05, .50), (.14, .46), (.36, .26), (.42, .01)], 14, here, patch="dark")
            start = len(t.points)
            t.round([(-.02, .44), (-.10, .24), (-.12, .001)][::-1], 14, here, patch="lamp")
            t.lit.update({k: (1., .55, 0.) for k in range(start, len(t.points))})
        for i in range(2):
            t.beam(top + side * -2.3 + up * (.9 + 1.05 * i), top + side * 2.3 + up * (.9 + 1.05 * i), .11, "dark")
        for s in (-1.9, 0, 1.9):
            t.beam(top + side * s, top + side * s + up * 2.3, .11, "dark")
    left, right, front, back, thick = SLAB
    for y in TOWERS:  # The service towers: fifteen minutes before the launch they fold down
        a, b = (12.5, LEVEL + 2.4), (37., LEVEL + 1.9)
        ring = lambda x, z, w, h: [(x, y - w, z - h), (x, y + w, z - h), (x, y + w, z + h), (x, y - w, z + h)]
        t.lattice(ring(*a, 1.5, 1.5), ring(*b, 1.1, 1.1), 13, .19, "arm")
        for k in range(7):  # The floors of that tower stand upright now
            x = 14.2 + k * 3.3
            t.box((x, y, LEVEL + 2.4), (.09, 3.7, 3.5), "arm" if k % 2 else "steel")
            t.box((x, y, LEVEL + .35), (.5, 2.4, .7), "weight")
        ladder(t, (12.9, y - 1.6, LEVEL + 3.7), (36.6, y - 1.2, LEVEL + 3.05), (0, 1, 0))
        t.beam((12.2, y - 2.2, LEVEL + .8), (12.2, y + 2.2, LEVEL + .8), .5, "dark")
        for s in (-1.7, 1.7):
            t.beam((12.2, y + s, LEVEL), (12.2, y + s, LEVEL + 1.5), .34, "arm")
    edge = [(right + 1, front + .2, LEVEL), (left + .2, front + .2, LEVEL), (left + .2, back - .2, LEVEL), (right + 1, back - .2, LEVEL)]
    bars(t, edge), bars(t, [(WALL + .4, NEAR - .3, LEVEL), (WALL + .4, front, LEVEL)]), bars(t, [(WALL + .4, back, LEVEL), (WALL + .4, FAR + .5, LEVEL)])
    bars(t, [p for p in feet["hill"] if p[0] > -62], 1.05, 3., "steel", .055)
    bars(t, [(x, FAR + .9, LEVEL) for x in np.linspace(-70, WALL, 7)], 1.05, 3.6)
    for x, y in POSTS:  # Small lamps on a post
        t.beam((x, y, LEVEL), (x, y, LEVEL + 3.35), .09, "dark")
        t.round([(0, .20), (.10, .17), (.17, .02)], 10, Matrix.Translation((x, y, LEVEL + 3.6)), patch="dark")
        start = len(t.points)
        t.round([(-.24, .01), (-.18, .13), (0, .15)], 10, Matrix.Translation((x, y, LEVEL + 3.6)), patch="lamp")
        t.lit.update({k: (.9, .35, 0.) for k in range(start, len(t.points))})
    # What people left behind on the platform
    for x, y, turn in ((-5.6, 29.0, .2), (12.6, 32.0, -.3)):  # Bottles of gas, in a rack
        here = Matrix.Translation((x, y, LEVEL)) @ Matrix.Rotation(turn, 4, "Z")
        for k in range(5):
            t.round([(.05, .11), (1.25, .11), (1.42, .05), (1.55, .04)], 8, here @ Matrix.Translation((k * .27 - .54, 0, 0)), patch="red" if k % 2 else "plate")
        for z in (.45, 1.05):
            t.beam(here @ Vector((-.75, -.17, z)), here @ Vector((.75, -.17, z)), .06, "dark")
    here = Matrix.Translation((-3.4, 28.4, LEVEL)) @ Matrix.Rotation(.35, 4, "Z")  # A stair on wheels
    for k in range(9):
        t.box((0, -1.6 + k * .30, .25 + k * .28), (.95, .30, .05), "steel", here)
    for x in (-.5, .5):
        t.beam(here @ Vector((x, -1.8, .1)), here @ Vector((x, 1.0, 2.6)), .10, "red")
        t.beam(here @ Vector((x, -1.7, 1.1)), here @ Vector((x, 1.0, 3.6)), .06, "red")
        t.beam(here @ Vector((x, 1.0, .1)), here @ Vector((x, 1.0, 3.6)), .08, "red")
        t.beam(here @ Vector((x, -1.7, .1)), here @ Vector((x, 1.0, .1)), .10, "dark")
    for k, (x, y) in enumerate(((10.4, 28.2), (11.3, 28.5), (10.8, 28.3), (-6.2, 43.4), (14.2, 44.6))):  # Boxes
        t.box((x, y, LEVEL + (.95 if k == 2 else .32)), (.85, .62, .62), "arm" if k % 2 else "weight", Matrix.Translation((x, y, 0)) @ Matrix.Rotation(k * .5, 4, "Z") @ Matrix.Translation((-x, -y, 0)))
    for a in np.radians((20, 160, 200, 340)):  # Thick hoses go over the edge of the hole to the tail
        path = [Vector((PAD[0] + d * math.cos(a), PAD[1] + d * math.sin(a), z)) for d, z in ((8.2, LEVEL + .1), (6.6, LEVEL + .16), (5.7, LEVEL + .62), (5.0, LEVEL + .25), (4.55, LEVEL - 1.2), (4.3, LEVEL - 3.))]
        for a_, b_ in zip(path, path[1:]):
            t.beam(a_, b_, .22, "hose")
    return t


def beams():
    """The light of the floodlights in the dust, and a glow around the lamps. The shader needs: red = it is a glow, the picture = how far from the
    lamp (or the corner of the glow), and the direction = of the outside (or where the lamps shine to)."""
    t = Thing("Beams", Matrix.Translation((PAD[0], PAD[1], LEVEL)))
    n, rows, long = 28, 10, 48.
    for x, y, high in MASTS:
        top, way = aim(x, y, high)
        side = way.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(way)
        top = top + up * 1.4
        points, normals, uvs = [], [], []
        for i in range(rows + 1):
            along = i / rows
            for k in range(n + 1):
                out = side * math.cos(TAU * k / n) + up * math.sin(TAU * k / n)
                points.append(top + way * (long * along) + out * (1.7 + 11.5 * along))
                normals.append((out - way * (11.5 / long)).normalized())
                uvs.append((k / n, along))
        t.add(points, normals, uvs, [(i * (n + 1) + k, (i + 1) * (n + 1) + k, (i + 1) * (n + 1) + k + 1, i * (n + 1) + k + 1) for i in range(rows) for k in range(n)])
        start = len(t.points)
        # The shader makes it larger. It can't start as a single point, because Unity leaves out faces without any size
        corners = [(0, 0), (1, 0), (1, 1), (0, 1)]
        t.add([top + way * .3 + side * (.1 * u - .05) + up * (.1 * v - .05) for u, v in corners], [way] * 4, corners, [(0, 1, 2, 3)])
        t.lit.update({start + k: (1., 0., 0.) for k in range(4)})
    return t


# --- The light ----------------------------------------------------------------------------------------------------------
def light(things):
    """How much of each light gets to every point, with everything where it stands before the launch."""
    points = np.array([p for t in things for p in t.points])
    is_far = np.array([t.is_far for t in things for _ in t.points])
    known, start = {}, 0
    for t in things:
        known.update({start + k: value for k, value in t.lit.items()})
        start += len(t.points)
    normals = np.array([n for t in things for n in t.normals])
    corners, faces = [tuple(p) for p in points], []
    start = 0
    for t in things:
        faces += [tuple(start + k for k in f) for f in t.faces]
        start += len(t.points)
    # The platform with its hole, the block next to it, and the ground
    extra = []
    left, right, front, back, thick = SLAB
    n = 40
    for k in range(n):
        a, b = TAU * (k + .5) / n, TAU * (k + 1.5) / n
        far = lambda q: min((right + 30 - PAD[0]) / math.cos(q) if math.cos(q) > 1e-6 else 1e9, (left - PAD[0]) / math.cos(q) if math.cos(q) < -1e-6 else 1e9, (back - PAD[1]) / math.sin(q) if math.sin(q) > 1e-6 else 1e9, (front - PAD[1]) / math.sin(q) if math.sin(q) < -1e-6 else 1e9)
        extra.append([(PAD[0] + r * math.cos(q), PAD[1] + r * math.sin(q), z) for q, r, z in ((a, HOLE, LEVEL), (a, far(a), LEVEL), (b, far(b), LEVEL), (b, HOLE, LEVEL))])
        extra.append([(PAD[0] + HOLE * math.cos(q), PAD[1] + HOLE * math.sin(q), z) for q, z in ((a, LEVEL), (b, LEVEL), (b, LEVEL - thick), (a, LEVEL - thick))])
    extra.append([(WALL, front - 9, LEVEL - 20), (WALL, back + 9, LEVEL - 20), (WALL, back + 9, LEVEL), (WALL, front - 9, LEVEL)])
    for q in extra:
        faces.append(tuple(range(len(corners), len(corners) + 4)))
        corners += q
    tree = BVHTree.FromPolygons(corners, faces)
    free = lambda p, d, far=200.: tree.ray_cast(p, d, far)[0] is None

    lamps = [aim(*m) for m in MASTS]
    flame = [(Vector((PAD[0] + .7 * math.cos(k * 2.4), PAD[1] + .7 * math.sin(k * 2.4), TAIL - 1.2 - 1.7 * k)), .9 ** k) for k in range(9)]
    high_flame = [(Vector((PAD[0] - 3 + 1.1 * k, PAD[1], LEVEL + 2.5 + 3.5 * k)), 1 / 5) for k in range(5)]  # For what stands further away
    moon = Vector((math.sin(math.radians(-171)) * math.cos(math.radians(24.6)), math.cos(math.radians(-171)) * math.cos(math.radians(24.6)), math.sin(math.radians(24.6))))
    k = np.arange(28) + .5  # Rays in all directions of one side, most of them straight out
    r, a = np.sqrt(k / 28), k * 2.39996
    fan = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)], -1)
    out = np.zeros((len(points), 3))
    for i, (p, normal) in enumerate(zip(points, normals)):
        nn = Vector(normal)
        s = nn.orthogonal().normalized()
        u = nn.cross(s)
        p = Vector(p) + nn * .03
        flood = fire = night = 0.
        if i in known:
            out[i] = known[i]
            continue
        for lamp, ahead in lamps:
            way = lamp - p
            far = way.length
            way /= far
            facing = nn.dot(way)
            inside = min(1, max(0, (-way.dot(ahead) - .84) / .09))  # They shine ahead, in a bundle
            if facing > 0 and inside > 0 and free(p, way, far - 1.2):
                flood += facing * inside * (40 / max(far, 24)) ** 2 * .72
        facing = nn.dot(moon)
        if facing > 0 and free(p, moon):
            night += .55 * facing
        for where, power in high_flame if is_far[i] else flame:
            way = where - p
            far = way.length
            way /= far
            facing = nn.dot(way)
            if facing > -.05 and free(p, way, far - .4):
                fire += (max(facing, 0) * .8 + .14) * power * (1.5 / (1 + (far / 30) ** 1.4) if is_far[i] else 24 / (far * far + 22))
        for d in fan:
            way = s * d[0] + u * d[1] + nn * d[2]
            hit, _, _, far = tree.ray_cast(p, way, 60.)
            if hit is None:
                if way.z > 0:
                    night += (.18 + .30 * way.z) / 28
                else:
                    fire += (.25 if is_far[i] else .62) * -way.z / 28  # The cloud of smoke is full of light
                    night += .05 / 28
                    flood += .10 / 28
            elif abs(hit.z - LEVEL) < .05:  # Light that comes back from the concrete
                flood += .50 * math.exp(-far / 16) / 28
            else:
                flood += .10 * math.exp(-far / 5) / 28
        out[i] = flood, fire, night
    print("light: 95%% is below %s" % np.percentile(out, 95, 0).round(2), flush=True)
    return np.sqrt(np.clip(out, 0, 1))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    things = [core(), *(side(k) for k in range(4)), *(arm(k) for k in range(4)), mast(), steel()]
    values = light(things)
    things.append(beams())
    values = np.concatenate([values, [things[-1].lit.get(k, (0, 0, 0)) for k in range(len(things[-1].points))]])
    start, made = 0, []
    skin = bpy.data.materials.new("Rocket")
    for t in things:
        mesh = bpy.data.meshes.new(t.name)
        back = t.zero.inverted()
        mesh.from_pydata([tuple(back @ p) for p in t.points], [], t.faces)
        turn = back.to_3x3()
        around = np.array([v for v in t.uvs], np.float32)
        layer = mesh.uv_layers.new(name="UV")
        which = np.empty(len(mesh.loops), np.int64)
        mesh.loops.foreach_get("vertex_index", which)
        layer.data.foreach_set("uv", around[which].ravel())
        lit = mesh.color_attributes.new("Light", "FLOAT_COLOR", "CORNER")
        colour = np.ones((len(t.points), 4), np.float32)
        colour[:, :3] = values[start:start + len(t.points)]
        lit.data.foreach_set("color", colour[which].ravel())
        mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
        mesh.normals_split_custom_set_from_vertices([(turn @ n).normalized() for n in t.normals])
        mesh.materials.append(skin)
        start += len(t.points)
        thing = bpy.data.objects.new(t.name, mesh)
        thing.matrix_world = t.zero
        bpy.context.scene.collection.objects.link(thing)
        made.append(thing)
        mesh.materials.clear() if t.name == "Beams" else None
        print("THING", t.name, "points", len(t.points), "triangles", sum(len(p.vertices) - 2 for p in mesh.polygons), "zero", [round(v, 3) for v in t.zero.translation])
    if ARGS and ARGS[0] == "look":
        look(skin, ARGS[1])
        return
    os.makedirs(OUT, exist_ok=True)
    for thing in made:
        thing.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Rocket.fbx"), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y",
                             colors_type="LINEAR", mesh_smooth_type="FACE", bake_anim=False)


def look(skin, out):
    """A quick picture from the deck: by the floodlights, and by its own flame."""
    skin.use_nodes = True
    tree = skin.node_tree
    tree.nodes.clear()
    new = tree.nodes.new
    picture, lit, split = new("ShaderNodeTexImage"), new("ShaderNodeVertexColor"), new("ShaderNodeSeparateColor")
    picture.image, lit.layer_name = bpy.data.images.load(os.path.join(OUT, "Rocket_Color.png")), "Light"
    tree.links.new(split.inputs[0], lit.outputs[0])
    total = None
    for k, (tint, shot) in enumerate((((1, .91, .76), (1, .16)), ((1.5, .82, .36), (0, 1))[:2])):
        pass
    powers = []
    for k, tint in enumerate(((1.05, .95, .80), (1.6, .88, .40), (.20, .27, .42))):
        square, scale = new("ShaderNodeMath"), new("ShaderNodeVectorMath")
        square.operation, scale.operation = "MULTIPLY", "SCALE"
        tree.links.new(square.inputs[0], split.outputs[k])
        tree.links.new(square.inputs[1], split.outputs[k])
        power = new("ShaderNodeMath")
        power.operation = "MULTIPLY"
        tree.links.new(power.inputs[0], square.outputs[0])
        powers.append(power)
        scale.inputs[0].default_value = tint
        tree.links.new(scale.inputs["Scale"], power.outputs[0])
        if total:
            plus = new("ShaderNodeVectorMath")
            tree.links.new(plus.inputs[0], total)
            tree.links.new(plus.inputs[1], scale.outputs[0])
            total = plus.outputs[0]
        else:
            total = scale.outputs[0]
    both, shine = new("ShaderNodeVectorMath"), new("ShaderNodeEmission")
    both.operation = "MULTIPLY"
    tree.links.new(both.inputs[0], total)
    tree.links.new(both.inputs[1], picture.outputs[0])
    tree.links.new(shine.inputs[0], both.outputs[0])
    tree.links.new(new("ShaderNodeOutputMaterial").inputs[0], shine.outputs[0])
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (.010, .016, .036, 1)
    scene.world = world
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 900, 900
    eye = bpy.data.objects.new("Eye", bpy.data.cameras.new("Eye"))
    scene.collection.objects.link(eye)
    scene.camera = eye
    for thing in scene.objects:
        thing.hide_render = thing.name == "Beams"
    scene.render.resolution_x = 1400
    for name, spot, goal, wide, power in (("wide", (0, 0, 1.45), (0, 40, 5), 95, (1, 0, 1)), ("widefire", (0, 0, 1.45), (0, 40, 5), 95, (.25, 1, 1)), ("tail", (-9, 22, -3), (PAD[0], PAD[1], -4), 50, (1, .15, 1)), ("pad", (0, 0, 1.45), (PAD[0], PAD[1], 3.5), 34, (1, 0, 1)), ("fire", (0, 0, 1.45), (PAD[0], PAD[1], 3.5), 34, (1, 1, 1)), ("near", (-14, 24, 0), (PAD[0], PAD[1], -1), 46, (1, 0, 1)), ("top", (-7, 34, 16), (PAD[0], PAD[1], 13), 46, (1, 0, 1))):
        eye.location = spot
        eye.rotation_euler = (Vector(goal) - Vector(spot)).to_track_quat("-Z", "Y").to_euler()
        eye.data.angle = math.radians(wide)
        for node, value in zip(powers, power):
            node.inputs[1].default_value = value
        scene.render.filepath = f"{out}/{name}.png"
        bpy.ops.render.render(write_still=True)


main()
