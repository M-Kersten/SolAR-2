"""The station around the big dish near Madrid, and the field in front of it: everything here is in the painting, except what somebody left
behind close to the deck (left_behind). stop_dish.py uses this.

What is typical for this place: granite, holm oaks and stone pines, black cattle of the Avila breed, and storks that nest on poles.
Metres. x = right, y = ahead, z = up. The yard of the station lies at FLOOR, 9 metres below the eyes of the player."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import build_stops as b
import close_by
from build_stops import land, lathe, level, meadow, paint, put, rgb, rng, rounded, skin, smooth, fbm, tube

block = meadow.block
# The neighbours, 34 metres wide: yaw, distance, where they look (yaw and height)
NEIGHBOURS = ((-32, 300, 60, 34), (29.5, 285, 205, 48), (37.5, 470, 60, 40), (-16.5, 560, 60, 38))
SMALLER = 34 / 70
VILLAGE = (33.5, 1750.)
WALLS = (((-4.6, 13.2), (-8., 14.4), (-13., 15.0), (-19., 17.6), (-27., 19.5)), ((8.6, 13.6), (12.4, 15.6), (17.5, 16.8), (24., 20.5), (33., 23.)))
POLES = ((38., 6.), (17.6, 26.5), (31., 58.), (52., 92.))   # Of the power line. The storks live on the second one
COWS = ((7.0, 20.4, .5, 1), (9.9, 22.6, 3.6, 1), (12.7, 20.2, 2.6, 0), (4.6, 23.0, 1.2, 1))  # x, y, turned, and 1 when it eats


def flat(yaw, away):
    return away * math.sin(math.radians(yaw)), away * math.cos(math.radians(yaw))


def free(x, y, away, angle):
    """Where an oak may stand: not in front of a neighbour, on a wall, a pole or a cow, and not on the track."""
    ok = np.ones(np.shape(x), bool)
    for yaw, far, *_ in NEIGHBOURS:
        ok &= ~((np.abs(angle - yaw) < 4.2 * 300 / far) & (away > far * .62) & (away < far + 30))
    for px, py in (*POLES, *(c[:2] for c in COWS)):
        ok &= np.hypot(x - px, y - py) > 7
    ok &= ~((np.abs(angle - 33) < 15) & (away < 60)) & ~((np.abs(angle + 30) < 18) & (away < 58))
    return ok


class Heap:
    """Many small parts with the same paint, that become one thing."""
    def __init__(self):
        self.parts = {}

    def add(self, paint_, *parts, frame=None):
        self.parts.setdefault(paint_, []).extend(([frame @ Vector(p) for p in points], faces) if frame else (points, faces) for points, faces in parts)

    def put(self, paints, name, soft=()):
        for key, parts in self.parts.items():
            mesh = meadow.shapes(name + key, parts, paints[key])
            put(name + key, rounded(mesh) if key in soft else mesh)


def stand(x, y, turn=0.):
    return Matrix.Translation((x, y, float(level(x, y)[0]))) @ Matrix.Rotation(turn, 4, "Z")


# --- Paint ---------------------------------------------------------------------------------------------------------------------
def plaster(light, dark, dirt="8d7f69"):
    """A white wall that rain ran down along, darker at its foot."""
    def make(n):
        p = n.local()
        split = n.add("ShaderNodeSeparateXYZ")
        n.put(split.inputs[0], p)
        spots, runs = n.noise(p, .8, 7, .62), n.noise(p, 1.6, 5, .6, (1, 1, .07))
        c = n.mix(n.step(spots, .3, .7), rgb(dark), rgb(light))
        c = n.mix(n.math("MULTIPLY", n.step(runs, .52, .74), .45), c, rgb(dirt))
        c = n.mix(n.math("MULTIPLY", n.step(split.outputs[2], .9, .0), .5), c, rgb(dirt))
        land.finish(n, c, .9)
    return make


def tiles(n):
    """Old roof tiles in rows."""
    p = n.local()
    split = n.add("ShaderNodeSeparateXYZ")
    n.put(split.inputs[0], p)
    row = n.math("PINGPONG", split.outputs[0], .14)
    c = n.mix(n.step(n.noise(p, 1.9, 7, .7), .3, .7), rgb("8f5a3c"), rgb("bf8259"))
    c = n.mix(n.step(row, .05, .0), c, rgb("5e3a28"))
    land.finish(n, c, .92)


def needles(n):
    own = n.add("ShaderNodeObjectInfo").outputs["Random"]
    land.finish(n, n.mix(own, rgb("2c3a22"), rgb("43512c")), .9)


def cistus(n):
    own = n.add("ShaderNodeObjectInfo").outputs["Random"]
    land.finish(n, n.mix(own, rgb("48502f"), rgb("7a7c50")), .9)


def picture_of_the_dish(n):
    """The same picture as the big dish has in the game: colour with shade, and light of its own in alpha."""
    shot = n.add("ShaderNodeTexImage", image=bpy.data.images.load(os.path.join(b.OUT, "EarthDish_Color.png")))
    shot.image.alpha_mode = "CHANNEL_PACKED"
    p = n.add("ShaderNodeBsdfPrincipled")
    n.put(p.inputs["Base Color"], shot.outputs[0])
    p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = .8, .1
    n.put(p.inputs["Emission Color"], n.mix(1., (0, 0, 0), shot.outputs[0]))
    n.put(p.inputs["Emission Strength"], n.math("MULTIPLY", shot.outputs[1], .75))
    n.put(n.add("ShaderNodeOutputMaterial").inputs[0], land.through_air(n, p.outputs[0]))


# --- The station ---------------------------------------------------------------------------------------------------------------
def windows(heap, frame, wide, front, rows, count, seed, pane=(1.25, 1.35), dark=.45):
    """Rows of windows in a front wall: a frame, a sill, glass, and light behind some of them."""
    r = b.random.Random(seed)
    w, h = pane
    for z in rows:
        for k in range(count):
            x = (k - (count - 1) / 2) * wide / count
            heap.add("Steel", block(x - w / 2 - .09, x + w / 2 + .09, front - .05, front, z - .09, z + h + .09), frame=frame)
            heap.add("Pale", block(x - w / 2 - .18, x + w / 2 + .18, front - .20, front, z - .20, z - .08), frame=frame)
            glass = "Glass" if r.random() < dark else r.choice(("Lit", "Lit", "LitCool"))
            for s in (-1, 1):  # Two halves with a bar in between
                heap.add(glass, ([(x + s * w / 4 - w / 4 + .05, front - .07, z), (x + s * w / 4 + w / 4 - .05, front - .07, z), (x + s * w / 4 + w / 4 - .05, front - .07, z + h), (x + s * w / 4 - w / 4 + .05, front - .07, z + h)], [(0, 1, 2, 3)]), frame=frame)
            if glass != "Glass" and r.random() < .5:  # A blind that is half down
                low = z + h * r.uniform(.35, .75)
                heap.add("Pale", ([(x - w / 2 + .05, front - .075, low), (x + w / 2 - .05, front - .075, low), (x + w / 2 - .05, front - .075, z + h), (x - w / 2 + .05, front - .075, z + h)], [(0, 1, 2, 3)]), frame=frame)


def cooler(heap, frame, x, y, z, w=1.):
    heap.add("Steel", block(x - w, x + w, y - w * .7, y + w * .7, z + .2, z + .2 + w * 1.1), frame=frame)
    heap.add("Dark", lathe([(w * .55, z + .2 + w * 1.1), (w * .55, z + .34 + w * 1.1), (.01, z + .34 + w * 1.1)], 14, (x, y, 0)), frame=frame)
    heap.add("Dark", *[block(x - w * .85, x + w * .85, y - w * .72, y - w * .7, z + .35 + k * w * .16, z + .42 + k * w * .16) for k in range(5)], frame=frame)


def little_dish(heap, frame, x, y, z, size, face, up):
    """On a roof."""
    turn = frame @ Matrix.Translation((x, y, z + size * .8)) @ Matrix.Rotation(face, 4, "Z") @ Matrix.Rotation(math.radians(90 - up), 4, "X")
    heap.add("Pale", lathe([(size * k / 6, size * .28 * (k / 6) ** 2) for k in range(1, 7)], 20), frame=turn)
    heap.add("Steel", *[tube([(size * .8 * math.cos(a), size * .8 * math.sin(a), size * .18), (0, 0, size * .8)], .03, 4) for a in (.5, 2.6, 4.7)], frame=turn)
    heap.add("Steel", tube([(x, y, z), (x, y, z + size * .8)], .09, 6), frame=frame)


def office(heap):
    """Two floors of people who listen day and night."""
    frame = stand(YARD[0] - 33, YARD[1] + 7, .13)
    w, d = 27., 11.
    heap.add("Plaster", block(-w / 2, w / 2, -d / 2, d / 2, -2, 7.3), frame=frame)
    heap.add("Pale", block(-w / 2 - .25, w / 2 + .25, -d / 2 - .25, d / 2 + .25, 7.3, 7.65), block(-w / 2 - .12, w / 2 + .12, -d / 2 - .12, d / 2 + .12, 3.55, 3.75), frame=frame)
    heap.add("Terracotta", block(-w / 2 - .30, w / 2 + .30, -d / 2 - .30, d / 2 + .30, 7.65, 7.80), frame=frame)
    windows(heap, frame @ Matrix.Translation((0, 0, 0)), w - 1, -d / 2, (4.6,), 11, 3, dark=.35)
    windows(heap, frame @ Matrix.Translation((-7.8, 0, 0)), 10.5, -d / 2, (1.1,), 5, 4, dark=.3)
    windows(heap, frame @ Matrix.Translation((8.2, 0, 0)), 9.5, -d / 2, (1.1,), 4, 5, dark=.3)
    windows(heap, frame @ Matrix.Rotation(math.pi / 2, 4, "Z"), d - 1, -w / 2, (1.1, 4.6), 4, 6, dark=.5)
    # The door, with a roof over it and light inside
    heap.add("Lit", ([(-.9, -d / 2 - .06, 0), (2.1, -d / 2 - .06, 0), (2.1, -d / 2 - .06, 2.6), (-.9, -d / 2 - .06, 2.6)], [(0, 1, 2, 3)]), frame=frame)
    heap.add("Dark", *[block(x - .05, x + .05, -d / 2 - .12, -d / 2, 0, 2.7) for x in (-.95, .1, 1.1, 2.15)], frame=frame)
    heap.add("Pale", block(-2., 3.2, -d / 2 - 2.6, -d / 2, 2.95, 3.2), frame=frame)
    heap.add("Steel", *[tube([(x, -d / 2 - 2.4, 0), (x, -d / 2 - 2.4, 2.95)], .08, 6) for x in (-1.8, 3.)], frame=frame)
    b.lamp("DoorLamp", frame @ Vector((.6, -d / 2 - 1.6, 2.6)), 260, (1, .78, .5), .2)
    for x, y, s in ((-9, 1, 1.1), (-6, 1.6, 1.1), (-2.6, .4, .8), (7.4, 1.4, 1.2), (10.2, .4, .9)):
        cooler(heap, frame, x, y, 7.8, s)
    heap.add("Plaster", block(1.2, 5.2, .5, 4.4, 7.8, 10.2), frame=frame)
    heap.add("Terracotta", block(1., 5.4, .3, 4.6, 10.2, 10.35), frame=frame)
    little_dish(heap, frame, -11.4, -1.8, 7.8, 1.3, .5, 40)
    little_dish(heap, frame, 12., -2.2, 7.8, 1.0, -.6, 35)
    heap.add("Steel", tube([(-4.4, 3., 7.8), (-4.4, 3., 15.6)], .10, 6), *[tube([(-4.4, 3, 14.4), (-4.4 + 2.2 * math.cos(a), 3 + 2.2 * math.sin(a), 7.8)], .025, 4) for a in (.4, 2.5, 4.6)], *[tube([(-5.2, 3, z), (-3.6, 3, z)], .04, 4) for z in (12.6, 13.6, 14.6)], frame=frame)
    heap.add("Red", lathe([(.01, 15.6), (.16, 15.7), (.16, 15.95), (.01, 16.1)], 8, (-4.4, 3, 0)), frame=frame)
    return frame


def hall(heap):
    """Where the machines for the power are, with a large door that is open."""
    frame = stand(YARD[0] + 34.5, YARD[1] - 5, -.30)
    w, d, h = 18., 10., 5.6
    heap.add("Sheet", block(-w / 2, w / 2, -d / 2, d / 2, -2, h), frame=frame)
    heap.add("Pale", *[block(x - .05, x + .05, -d / 2 - .06, -d / 2, .5, h) for x in np.arange(-w / 2 + .3, w / 2, .6)], frame=frame)
    heap.add("Terracotta", *meadow.roof(-w / 2, w / 2, -d / 2, d / 2, h, h + 1.7, .5), frame=frame)
    heap.add("Lit", ([(-6.6, -d / 2 - .09, 0), (-2.6, -d / 2 - .09, 0), (-2.6, -d / 2 - .09, 3.7), (-6.6, -d / 2 - .09, 3.7)], [(0, 1, 2, 3)]), frame=frame)
    heap.add("Dark", block(-6.9, -2.3, -d / 2 - .14, -d / 2, 3.7, 4.1), block(-6.9, -6.6, -d / 2 - .14, -d / 2, 0, 3.7), block(-2.6, -2.3, -d / 2 - .14, -d / 2, 0, 3.7), block(-5.9, -4.6, -d / 2 - .12, -d / 2 - .1, 0, 1.7), block(-4.3, -3.5, -d / 2 - .12, -d / 2 - .1, 0, 2.3), frame=frame)
    for x in (1., 4., 7.):
        heap.add("Dark", block(x - 1., x + 1., -d / 2 - .12, -d / 2, 1.6, 3.2), frame=frame)
        heap.add("Steel", *[block(x - 1., x + 1., -d / 2 - .18, -d / 2 - .1, 1.65 + k * .22, 1.76 + k * .22) for k in range(7)], frame=frame)
    b.lamp("HallLamp", frame @ Vector((-4.6, -d / 2 - 1.4, 2.4)), 320, (1, .76, .46), .3)
    heap.add("Steel", *[tube([(x, 2, h + .6), (x, 2, h + 4.2)], .22, 10) for x in (4.6, 6.2)], frame=frame)
    for k in range(2):  # Tanks for the diesel, on their side
        lying = frame @ Matrix.Translation((-15.2, -3.4 + k * 3.4, 1.9)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        heap.add("Tank", lathe([(.01, -2.9), (.8, -2.8), (1.2, -2.4), (1.2, 2.4), (.8, 2.8), (.01, 2.9)], 22), frame=lying)
        heap.add("Steel", *[block(-15.2 + x - .15, -15.2 + x + .15, -4.4 + k * 3.4, -2.4 + k * 3.4, 0, .9) for x in (-1.7, 1.7)], frame=frame)
    return frame


def workshop(heap):
    """An older building with a roof of tiles, behind the dish."""
    frame = stand(YARD[0] + 27, YARD[1] + 34, -.1)
    heap.add("Plaster", block(-11, 11, -4.5, 4.5, -2, 4.2), frame=frame)
    heap.add("Tiles", *meadow.roof(-11, 11, -4.5, 4.5, 4.2, 6.6, .6), frame=frame)
    windows(heap, frame, 20, -4.5, (1.3,), 8, 9)
    heap.add("Plaster", block(5.5, 6.7, 1, 2.2, 5.2, 8.2), frame=frame)
    heap.add("Terracotta", block(5.35, 6.85, .85, 2.35, 8.2, 8.4), frame=frame)


def water_tower(heap):
    x, y = YARD[0] + 45, YARD[1] + 24
    frame = stand(x, y)
    heap.add("Tank", lathe([(.01, 10.8), (2.4, 11.1), (3.1, 11.8), (3.1, 15.4), (3.3, 15.5), (.01, 17.)], 26), frame=frame)
    legs = [(2.9 * math.cos(a), 2.9 * math.sin(a)) for a in (.78, 2.36, 3.93, 5.50)]
    heap.add("Steel", *[tube([(px * 1.35, py * 1.35, -1), (px, py, 12.)], .16, 6) for px, py in legs], tube([(0, 0, 0), (0, 0, 11)], .28, 8), frame=frame)
    for z in (3.6, 7.4):
        s = 1.35 - .35 * z / 12
        for (ax, ay), (bx, by) in zip(legs, legs[1:] + legs[:1]):
            heap.add("Steel", tube([(ax * s, ay * s, z), (bx * s, by * s, z)], .07, 5), tube([(ax * s, ay * s, z), (bx * (s - .1), by * (s - .1), z + 3.5)], .04, 4), frame=frame)
    heap.add("Steel", b.ring(3.7, .05, 12.9, 26, 4), b.ring(3.7, .05, 12.3, 26, 4), frame=frame)


def power_yard(heap):
    """The dish needs a lot of power. Here the line from the village comes in."""
    frame = stand(YARD[0] - 47, YARD[1] - 13, .2)
    for x in (-3.6, 0, 3.6):
        heap.add("Tank", block(x - 1.1, x + 1.1, -.8, .8, .4, 2.5), frame=frame)
        heap.add("Steel", *[block(x - 1.3 + k * .28, x - 1.22 + k * .28, -1.15, -.8, .6, 2.2) for k in range(10)], frame=frame)
        heap.add("Dark", *[lathe([(.10 if j % 2 else .17, 2.5 + j * .11) for j in range(9)], 8, (x + s, 0, 0)) for s in (-.6, 0, .6)], frame=frame)
    heap.add("Steel", *[tube([(x, 2.2, 0), (x, 2.2, 7.2)], .13, 6) for x in (-5.4, 0, 5.4)], tube([(-5.8, 2.2, 7.), (5.8, 2.2, 7.)], .13, 6), *[tube([(x, 2.2, 7), (x, .2, 3.5)], .025, 4) for x in (-4.2, -3.6, -3., -.6, 0, .6, 3., 3.6, 4.2)], frame=frame)
    heap.add("Post", *[tube([(px, py, 0), (px, py, 2.1)], .05, 5) for px in np.arange(-7, 7.1, 1.75) for py in (-3.2, 4.4)], *[tube([(-7, py, z), (7, py, z)], .03, 4) for py in (-3.2, 4.4) for z in (.8, 1.5, 2.1)], frame=frame)


def car(heap, x, y, turn, colour, van=False):
    """Small and square, like the ones that people drive to work there."""
    frame = stand(x, y, turn)
    long, wide = (2.5, .95) if van else (2.05, .84)
    side = [(-long, .35), (-long, .95), (-long + .15, 2.1), (long * .42, 2.12), (long * .72, 1.18), (long, .98), (long, .35)] if van else \
        [(-long, .38), (-long, .92), (-long + .30, .98), (-long * .62, 1.42), (long * .10, 1.46), (long * .46, .98), (long * .96, .82), (long, .38)]
    n = len(side)
    points = [(px, s * wide * (1 if z < 1.05 else .90), z) for s in (-1, 1) for px, z in side]
    heap.add(colour, (points, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]), frame=frame)
    glass = [(-long * .52, 1.02), (-long * .50, 1.36), (long * .08, 1.40), (long * .36, 1.02)] if not van else [(long * .15, 1.25), (long * .15, 1.92), (long * .42, 1.92), (long * .60, 1.25)]
    for s in (-1, 1):
        heap.add("Glass", ([(px, s * (wide * .97 + .02), z) for px, z in glass], [(0, 1, 2, 3)]), frame=frame)
        for px in (-long * .62, long * .62):
            heap.add("Dark", lathe([(.01, -.12), (.32, -.12), (.32, .12), (.01, .12)], 14), frame=frame @ Matrix.Translation((px, s * wide * .92, .32)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
        heap.add("Red", block(-long - .03, -long, s * wide * .62 - .13, s * wide * .62 + .13, .66, .80), frame=frame)
    heap.add("Glass", ([(-long * .97 if van else -long * .85, -wide * .75, 1.05), (-long * .97 if van else -long * .85, wide * .75, 1.05), (-long * .95 if van else -long * .65, wide * .7, 1.9 if van else 1.38), (-long * .95 if van else -long * .65, -wide * .7, 1.9 if van else 1.38)], [(0, 1, 2, 3)]), frame=frame)


def yard(heap):
    cx, cy = YARD
    # A row of cars in front of the office, between white lines
    colours = ["CarWhite", "CarRed", "CarBlue", "CarWhite", "CarGreen", "CarSand"]
    for k in range(8):
        x, y = cx - 44 + k * 2.9, cy - 10.5 + k * .38
        heap.add("Line", block(x - 1.52, x - 1.40, y - 2.6, y + 2.6, .015, .02), frame=Matrix.Translation((0, 0, FLOOR - b.BELOW)))
        if k not in (2, 6):
            car(heap, x, y, math.pi / 2 * (1 if k % 3 else -1) + .13, colours[k % 6])
    car(heap, cx + 21.5, cy - 14, 2.5, "CarWhite", True)
    car(heap, cx - 17.5, cy - 15.5, .6, "CarWhite", True)
    heap.add("Line", *[([(cx + r_ * math.cos(a), cy + r_ * math.sin(a), FLOOR - b.BELOW + .02) for r_ in (20.2, 20.5) for a in (k / 60 * 6.2832, (k + .62) / 60 * 6.2832)], [(0, 1, 3, 2)]) for k in range(60)])
    # People who go home, and two who look up
    folk = [(cx - 15.6, cy - 17.5, 1.75, 0), (cx + 18.6, cy - 16.5, 1.7, 0), (cx + 19.6, cy - 17.1, 1.8, 1.1), (cx - 31, cy - 3.5, 1.7, 0), (cx - 30.2, cy - 3.7, 1.65, 0)]
    for k, (x, y, tall, up) in enumerate(folk):
        heap.add(("Coat", "Vest")[k % 2], *meadow.person(0, 0, tall, up), frame=stand(x, y))
    # Lamps along the edge, that shine on the ground
    for k in range(13):
        a = k / 13 * 6.283 + .22
        x, y = cx + 43 * math.cos(a), cy + 41 * math.sin(a)
        frame = Matrix.Translation((x, y, FLOOR - b.BELOW)) @ Matrix.Rotation(a + math.pi, 4, "Z")
        heap.add("Post", tube([(0, 0, 0), (0, 0, 6.2), (.25, 0, 6.7), (1.5, 0, 6.9)], (.10, .06, .05, .04), 6), frame=frame)
        heap.add("Bulb", block(1.1, 1.9, -.16, .16, 6.72, 6.82), frame=frame)
        b.lamp("YardLamp", frame @ Vector((1.5, 0, 6.5)), 520, (1, .74, .44), .2)
    for k in range(8):  # And lamps that shine on the foot of the dish: they are in the model, but their light falls on the ground too
        a = k / 8 * 6.2832
        b.lamp("FootLamp", (cx + 15.6 * math.cos(a), cy + 15.6 * math.sin(a), FLOOR - b.BELOW + 1.1), 170, (1, .70, .40), .2)
    # The fence, with a gate and a hut for the guard
    on = lambda a, r_=50.: (cx + r_ * math.cos(a), cy + r_ * .96 * math.sin(a))
    gate = -math.pi / 2 - .02
    ring = [a for a in np.arange(120) / 120 * 6.2832 if abs((a - gate + math.pi) % 6.2832 - math.pi) > .085]
    for a, c in zip(ring, ring[1:]):
        if c - a < .07:
            heap.add("Post", *[tube([(*on(a), FLOOR - b.BELOW + z), (*on(c), FLOOR - b.BELOW + z)], .022, 4) for z in (.15, .8, 1.5, 2.2, 2.42)])
        heap.add("Post", tube([(*on(a), FLOOR - b.BELOW), (*on(a), FLOOR - b.BELOW + 2.25), (*on(a, 50.35), FLOOR - b.BELOW + 2.6)], .055, 5))
    gx, gy = on(gate)
    for s in (-1, 1):
        heap.add("Plaster", block(gx + s * 4.4 - .35, gx + s * 4.4 + .35, gy - .35, gy + .35, FLOOR - 1, FLOOR - b.BELOW + 2.7))
    hut = Matrix.Translation((gx + 7.6, gy + 2.2, FLOOR - b.BELOW))
    heap.add("Plaster", block(-1.7, 1.7, -1.5, 1.5, 0, 2.8), frame=hut)
    heap.add("Terracotta", block(-2.1, 2.1, -1.9, 1.9, 2.8, 3.05), frame=hut)
    heap.add("Lit", ([(-1.2, -1.54, 1.1), (1.2, -1.54, 1.1), (1.2, -1.54, 2.2), (-1.2, -1.54, 2.2)], [(0, 1, 2, 3)]), frame=hut)
    heap.add("Pale", *[tube([(gx + 4, gy, FLOOR - b.BELOW + 1.), (gx - 1.6, gy, FLOOR - b.BELOW + 5.2)], .07, 6)])
    # Three flags in the evening wind
    for k, colours_ in enumerate((("CarRed", "CarYellow", "CarRed"), ("CarBlue",) * 3, ("CarRed",) * 3)):
        x, y = cx - 24.5 + k * 2.2, cy - 3 + k * .3
        heap.add("Pale", tube([(x, y, FLOOR - 1), (x, y, FLOOR + 9)], .06, 6))
        wave = lambda t: .22 * math.sin(t * 5 + k) * t
        for i, colour in enumerate(colours_):
            z0, z1 = FLOOR + 8.8 - (i + 1) * .5, FLOOR + 8.8 - i * .5
            points = [(x + t * 2.3, y + wave(t), z - .35 * t * t) for t in np.linspace(0, 1, 9) for z in (z0, z1)]
            heap.add(colour, (points, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(8)]))


def dishes():
    """The big one is only there for its shadow. The neighbours have the same shapes, half as large."""
    data = np.load(os.path.join(b.OUT, "dish.npz"))
    dressed = paint("DishPicture", picture_of_the_dish)
    meshes = {}
    for name in ("DishFoot", "DishFrame", "DishBowl"):
        mesh = bpy.data.meshes.new(name)
        faces = data[name + "_faces"]
        mesh.from_pydata(data[name + "_points"].tolist(), [], faces.tolist())
        layer = mesh.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv", data[name + "_places"][faces.ravel()].astype(np.float32).ravel())
        mesh.materials.append(dressed)
        meshes[name] = mesh

    def dish(x, y, z, size, face, up, seen):
        foot = Matrix.Translation((x, y, z)) @ Matrix.Scale(size, 4)
        turned = foot @ Matrix.Rotation(-math.radians(face), 4, "Z")
        tipped = turned @ Matrix.Translation((0, 0, 38)) @ Matrix.Rotation(-math.radians(90 - up), 4, "X")
        for name, where in (("DishFoot", foot), ("DishFrame", turned), ("DishBowl", tipped)):
            made = put(name, meshes[name])
            made.matrix_world = where
            made.visible_camera = seen
            if not seen:
                made.visible_diffuse = True
    dish(*YARD, FLOOR - b.BELOW, 1., 48, 40, False)
    for yaw, away, face, up in NEIGHBOURS:
        x, y = flat(yaw, away)
        z = float(level(x, y)[0])
        dish(x, y, z, SMALLER, face, up, True)
        frame = Matrix.Translation((x, y, z))
        put("Hut", meadow.shapes("Hut", [block(-14, -6, -18, -13, -3, 3.4), block(8, 13, -17, -12.5, -3, 2.9)], PAINTS["Plaster"])).matrix_world = frame
        put("HutLight", meadow.shapes("HutLight", [([(px, -18.05, 1.1), (px + 1.2, -18.05, 1.1), (px + 1.2, -18.05, 2.3), (px, -18.05, 2.3)], [(0, 1, 2, 3)]) for px in (-12.6, -9.6)], PAINTS["Lit"])).matrix_world = frame
        for a in (.6, 2.7, 4.7):
            b.lamp("NeighbourLamp", (x + 9 * math.cos(a), y + 9 * math.sin(a), z + 1.2), 900, (1, .72, .42), .4)


# --- The field ------------------------------------------------------------------------------------------------------------------
def stone_walls(stones):
    """Walls of loose granite between the fields, that nobody repairs any more."""
    group, r = b.group("Walls"), b.random.Random(11)
    for path in WALLS:
        for (ax, ay), (cx, cy) in zip(path, path[1:]):
            long = math.hypot(cx - ax, cy - ay)
            along = math.atan2(cy - ay, cx - ax)
            for layer in range(4):
                t = r.uniform(0, .3)
                while t < long:
                    size = r.uniform(.12, .31) * (1 - .06 * layer)
                    x, y = ax + (cx - ax) * t / long, ay + (cy - ay) * t / long
                    fallen = fbm(np.array([x]), np.array([y]), 5., 3, seed=61)[0]
                    if layer < 3.1 + 3.4 * fallen:
                        for side in (-.15, .15):
                            px, py = x - math.sin(along) * side + r.gauss(0, .05), y + math.cos(along) * side + r.gauss(0, .05)
                            put("WallStone", stones[r.randrange(6)], (px, py, float(level(px, py)[0]) + .09 + layer * .21 + r.gauss(0, .035)), (r.gauss(0, .30), r.gauss(0, .25), along + r.gauss(0, .5) + r.choice((0, math.pi))), (size * r.uniform(.95, 1.25), size * .9, size * r.uniform(.62, .90)), group)
                    elif layer < 2 and r.random() < .5:  # It lies beside the wall
                        px, py = x + r.gauss(0, .7), y + r.gauss(0, .7)
                        put("WallStone", stones[r.randrange(6)], (px, py, float(level(px, py)[0]) + size * .2), (r.uniform(0, 6), r.uniform(0, 6), 0), (size, size * .9, size * .7), group)
                    t += size * 1.6


def seen(x, y, away, angle):
    """Nothing high in front of the cattle, or of the row of cars at the office."""
    ok = ~((np.abs(angle + 10.5) < 9) & (away > 15) & (away < 60))
    for cx, cy, *_ in COWS:
        ok &= ~((np.abs(angle - math.degrees(math.atan2(cx, cy))) < 5.5) & (away < math.hypot(cx, cy) + 2))
    return ok


def wild(stones):
    """Shrubs, loose stones and flowers, where the field was only grass."""
    r = b.random.Random(21)
    group = b.group("Wild")
    bush = [meadow.shapes(f"Bush{i}", [part for part in meadow.leafy(i + 90)[1:]], PAINTS["Cistus"]) for i in range(4)]
    count = 5200 if b.FINE else 2600
    x, y, away, angle = b.spots(count, 7.5, 900)
    thick = fbm(x, y, 22., 4, seed=71)
    z = level(x, y)
    ok = (np.hypot(x - YARD[0], y - YARD[1]) > 58) & (np.abs(x - STOP.track(y)) > 2.2) & (thick > .02) & seen(x, y, away, angle) & ~((np.abs(angle) < 24) & (away < 13))
    for i in np.nonzero(ok)[0]:
        h = r.uniform(.45, 1.15) * (1 if away[i] < 60 else 1.6)
        put("Bush", bush[r.randrange(4)], (x[i], y[i], z[i] - h * .30), r.uniform(0, 6), (h * 1.5, h * 1.5, h * 1.15), group)
    x, y, away, angle = b.spots(700, 5.5, 160)
    z = level(x, y)
    for i in np.nonzero((np.hypot(x - YARD[0], y - YARD[1]) > 56) & (np.abs(x - STOP.track(y)) > 1.6) & (fbm(x, y, 13., 3, seed=72) > .0))[0]:
        s = r.uniform(.10, .34) * (1 + away[i] / 45) * (1 if r.random() < .85 else 2.2)
        put("FieldStone", stones[r.randrange(6)], (x[i], y[i], z[i] + s * .12), (r.gauss(0, .3), r.gauss(0, .3), r.uniform(0, 6)), (s, s * r.uniform(.7, 1.1), s * r.uniform(.5, .8)), group)
    # Yellow everlasting, that keeps its colour when it is dry
    flowers = []
    for k in range(4):
        parts, heads = [], []
        for _ in range(16):
            a, out, h = r.uniform(0, 6.283), .16 * math.sqrt(r.random()), r.uniform(.16, .30)
            top = (out * 1.5 * math.cos(a), out * 1.5 * math.sin(a), h)
            parts.append(tube([(out * math.cos(a), out * math.sin(a), -.02), top], .0035, 3))
            heads.append(lathe([(.001, h - .006), (.019, h + .004), (.013, h + .016), (.001, h + .019)], 6, (top[0], top[1], 0)))
        flowers.append((meadow.shapes(f"Stem{k}", parts, PAINTS["Straw"]), meadow.shapes(f"Head{k}", heads, PAINTS["Yellow"])))
    x, y, away, angle = b.spots(2600, 2.4, 34)
    z = level(x, y)
    for i in np.nonzero((fbm(x, y, 4.2, 4, seed=74) > .16) & (np.abs(x - STOP.track(y)) > 1.2))[0]:
        k, s, turn = r.randrange(4), max(1., away[i] / 9) * r.uniform(.8, 1.3), r.uniform(0, 6)
        for part in flowers[k]:
            put("Flower", part, (x[i], y[i], z[i]), turn, s, group)
    # Stone pines: a bare trunk and a flat, dark crown
    crowns = []
    for k in range(3):
        q = b.random.Random(k + 40)
        parts = []
        for _ in range(26):
            a, out = q.uniform(0, 6.283), .46 * math.sqrt(q.random())
            middle, size = Vector((out * math.cos(a), out * math.sin(a), .80 + .13 * (1 - (out / .46) ** 2) + q.gauss(0, .012))), q.uniform(.075, .12)
            for _ in range(170):
                d = Vector([q.gauss(0, 1) for _ in "xyz"]).normalized()
                p, e, f = middle + Vector((d.x * size, d.y * size, d.z * size * .6)), Vector([q.gauss(0, 1) for _ in "xyz"]).normalized() * .017, Vector([q.gauss(0, 1) for _ in "xyz"]).normalized() * .006
                parts.append(([p - e, p + f, p + e, p - f], [(0, 1, 2, 3)]))
        limbs = [tube([(0, 0, -.05), (.012, .008, .3), (0, .02, .6)], (.024, .018, .014), 7)]
        limbs += [tube([(0, .02, .52 + q.uniform(0, .08)), (.16 * math.cos(a), .16 * math.sin(a), .70), (.32 * math.cos(a), .32 * math.sin(a), .80)], (.012, .009, .004), 5) for a in (.3, 1.6, 2.8, 4.1, 5.2)]
        crowns.append((meadow.shapes(f"Crown{k}", parts, PAINTS["Pine"]), meadow.shapes(f"Trunk{k}", limbs, PAINTS["Bark"])))
    for k, (yaw, far, h) in enumerate(((-27, 118, 11), (-24.6, 131, 13), (-36, 92, 10), (-40, 104, 12), (-21, 168, 12), (-12.4, 178, 13), (-9.6, 186, 11), (-1.5, 172, 12), (17, 176, 12), (20, 190, 14), (33.5, 128, 12), (36, 118, 10), (42, 96, 11), (46, 104, 13), (26.5, 205, 12), (-45, 150, 12), (52, 88, 10))):
        px, py = flat(yaw, far)
        for part in crowns[k % 3]:
            put("StonePine", part, (px, py, float(level(px, py)[0])), k * 1.7, (h * 1.05, h * 1.05, h), group)


def cow(heap, x, y, turn, eats):
    frame = stand(x, y, turn)
    slim = frame @ Matrix.Diagonal((1, .80, 1, 1))  # Deeper than it is wide
    parts = [tube([(-1.02, 0, 1.04), (-.96, 0, 1.03), (-.82, 0, 1.01), (-.45, 0, .97), (0, 0, .92), (.42, 0, .95), (.72, 0, 1.01), (.90, 0, 1.06)], (.10, .27, .37, .41, .45, .43, .36, .22), 16, True)]
    neck = [(.66, 0, 1.12), (.98, 0, .92), (1.20, 0, .66)] if eats else [(.66, 0, 1.14), (.96, 0, 1.26), (1.16, 0, 1.33)]
    head = [(1.12, 0, .74), (1.24, 0, .56), (1.38, 0, .34), (1.45, 0, .22)] if eats else [(1.08, 0, 1.40), (1.26, 0, 1.33), (1.46, 0, 1.17), (1.56, 0, 1.08)]
    parts += [tube(neck, (.36, .27, .19), 12, True), tube(head, (.15, .17, .12, .115), 12, True)]
    heap.add("Cow", *parts, frame=slim)
    parts = [tube([(-.98, 0, 1.30), (-1.10, .02, 1.05), (-1.09, .05, .50)], (.035, .022, .045), 6, True)]
    for lx, s, bend in ((-.80, 1, .08), (-.70, -1, -.04), (.60, 1, -.03), (.70, -1, .05)):
        parts.append(tube([(lx, s * .19, .90), (lx + bend, s * .19, .50), (lx + bend * .4, s * .18, .10), (lx + bend * .4 + .02, s * .18, .0)], (.17, .078, .058, .075), 9, True))
    top = Vector(head[0])
    parts += [tube([top + Vector((-.02, s * .11, .02)), top + Vector((-.05, s * .24, .01)), top + Vector((-.06, s * .33, -.05))], (.035, .06, .012), 7) for s in (-1, 1)]
    heap.add("Cow", *parts, frame=frame)
    heap.add("Horn", *[tube([top + Vector((.0, s * .08, .10)), top + Vector((.02, s * .26, .15)), top + Vector((.09, s * .34, .30)), top + Vector((.08, s * .33, .40))], (.034, .027, .015, .003), 7) for s in (-1, 1)], frame=frame)
    nose = Vector(head[-1])
    heap.add("Muzzle", tube([nose - (nose - Vector(head[-2])) * .25, nose + (nose - Vector(head[-2])).normalized() * .025], (.104, .088), 10, True), frame=frame)


def stork(heap, at, turn, sits=False):
    """White with black wings, on red legs."""
    frame = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")
    low = .12 if sits else .55
    heap.add("Feathers", tube([(-.34, 0, low + .10), (-.18, 0, low + .14), (.05, 0, low + .18), (.20, 0, low + .24)], (.05, .125, .14, .08), 9), tube([(.17, 0, low + .24), (.27, 0, low + .40), (.23, 0, low + .56), (.29, 0, low + .64)], (.075, .042, .036, .052), 8, True), frame=frame)
    heap.add("Dark", *[tube([(-.02, s * .11, low + .20), (-.26, s * .09, low + .13), (-.50, s * .03, low + .07)], (.05, .075, .012), 6) for s in (-1, 1)], frame=frame)
    heap.add("Bill", tube([(.32, 0, low + .64), (.56, 0, low + .57)], (.020, .004), 5), frame=frame)
    if not sits:
        heap.add("Bill", *[tube([(-.02, s * .05, low + .06), (-.05, s * .05, low * .5), (0, s * .05, 0)], .012, 5) for s in (-1, 1)], frame=frame)


def power_line(heap):
    """Wooden poles, the wires between them, and the nest of a pair of storks."""
    r = b.random.Random(31)
    tops = []
    for k, (x, y) in enumerate(POLES):
        z = float(level(x, y)[0])
        nx, ny = POLES[min(k + 1, len(POLES) - 1)]
        px, py = POLES[max(k - 1, 0)]
        across = Vector((-(ny - py), nx - px, 0)).normalized()
        top = Vector((x, y, z + 8.4))
        heap.add("Pole", tube([(x, y, z - .5), (x + .03, y, z + 4), (x, y, z + 8.9 - (.45 if k == 1 else 0))], (.155, .135, .11), 9))
        heap.add("Pole", tube([top - across * .95, top + across * .95], .065, 4))
        heap.add("Steel", *[tube([top + across * s, top + Vector((0, 0, -.75))], .02, 4) for s in (-.7, .7)])
        heap.add("Insulator", *[lathe([(.02, .05), (.06, .08), (.05, .13), (.065, .16), (.03, .24)], 8, top + across * s) for s in (-.85, 0 if k != 1 else .4, .85)])
        tops.append([top + across * s + Vector((0, 0, .2)) for s in (-.85, .4 if k == 1 else 0, .85)])
    for one, two in zip(tops, tops[1:]):
        for p, q in zip(one, two):
            sag = (q - p).length ** 2 * .00055
            heap.add("Wire", tube([p.lerp(q, t) - Vector((0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 26)], .014, 4))
    # The nest: a heap of branches that they make larger every year
    x, y = POLES[1]
    base = Vector((x, y, float(level(x, y)[0]) + 8.5))
    twigs = []
    for _ in range(420):
        a, h = r.uniform(0, 6.283), r.uniform(0, .62)
        out = (.42 + .38 * h / .62) * r.uniform(.72, 1.06)
        p = base + Vector((out * math.cos(a), out * math.sin(a), h))
        way = Vector((-math.sin(a) + r.gauss(0, .45), math.cos(a) + r.gauss(0, .45), r.gauss(0, .22))).normalized() * r.uniform(.18, .42)
        twigs.append(tube([p - way, p + way], r.uniform(.009, .017), 4))
    heap.add("Twigs", *twigs, lathe([(.30, 0), (.72, .45), (.70, .58), (.01, .50)], 16, base))
    stork(heap, base + Vector((-.12, -.10, .52)), 2.75)
    stork(heap, base + Vector((.24, .12, .50)), .4, True)


def village(heap):
    """The lights of a village against the hills, with its church."""
    r = b.random.Random(41)
    yaw0, far0 = VILLAGE
    for k in range(95):
        yaw, far = r.gauss(yaw0, 1.7), far0 + abs(r.gauss(0, 120))
        x, y = flat(yaw, far)
        w, d, h = r.uniform(7, 13), r.uniform(7, 10), r.uniform(5, 9)
        frame = stand(x, y, r.gauss(-math.radians(yaw0), .5))
        heap.add("Plaster", block(-w / 2, w / 2, -d / 2, d / 2, -8, h), frame=frame)
        heap.add("Tiles", *meadow.roof(-w / 2, w / 2, -d / 2, d / 2, h, h + 2.2, .5), frame=frame)
        if r.random() < .7:
            px = r.uniform(-w / 3, w / 3)
            heap.add("FarLit", ([(px - .9, -d / 2 - .1, 1.4), (px + .9, -d / 2 - .1, 1.4), (px + .9, -d / 2 - .1, 3.2), (px - .9, -d / 2 - .1, 3.2)], [(0, 1, 2, 3)]), frame=frame)
        if r.random() < .4:
            heap.add("FarLit", lathe([(.01, 6.2), (.7, 6.7), (.01, 7.2)], 6, (w * .7, -d, 0)), frame=frame)
    frame = stand(*flat(yaw0 - .3, far0 + 60), .3)
    heap.add("Plaster", block(-4, 4, -4, 4, -8, 27), block(4, 30, -7, 7, -8, 14), frame=frame)
    heap.add("Tiles", lathe([(6., 27), (.05, 36)], 4), *meadow.roof(4, 30, -7, 7, 14, 19, .5), frame=frame)
    heap.add("FarLit", ([(-1.2, -4.2, 20), (1.2, -4.2, 20), (1.2, -4.2, 24), (-1.2, -4.2, 24)], [(0, 1, 2, 3)]), frame=frame)


def left_behind(heap, floor, r):
    """Close to the deck, so these have a shape of their own: a panel of the big dish, a crate with tools and a coil of cable."""
    colour = close_by.rgb
    # The panel leans against the boulders on the right, so the player sees how large just one of them is
    base, wide, tall, n, m = Vector((2.98, 2.30, floor(2.98, 2.30) - .05)), 1.12, 1.46, 20, 26
    across, up = Vector((.42, -.90, 0)).normalized(), Vector((.27, .13, .95)).normalized()
    out = across.cross(up)
    if out.y > 0:
        out = -out
    white, dirt, rust = colour("a9a598"), colour("6f6450"), colour("7c4a2f")
    runs = [r.random() for _ in range(n + 1)]  # Where rain ran down


    def sheet(back):
        points, colours = [], []
        for j in range(m + 1):
            for i in range(n + 1):
                s, t = i / n - .5, j / m
                w = wide * (.90 + .10 * t)  # A bit wider on the side of the rim
                bend = .05 * (4 * s * s) + .10 * max(0, s * 2 - .55) * max(0, t - .7) / .3
                p = base + across * (s * w) + up * (t * tall) + out * (bend - (.035 if back else 0))
                points.append(p)
                edge = min(abs(abs(s) - .5) * w, t * tall, (1 - t) * tall)
                c = white + (dirt - white) * min(1, max(0, .8 - t * 2.4) + .16 * r.random() + .55 * max(0, runs[i] - .45) * (.4 + .6 * t) + (.35 if edge < .05 else 0))
                if edge < .10 and r.random() < .22:
                    c = c + (rust - c) * r.uniform(.3, .8)
                colours.append(c * (.55 if back else 1))
        heap.add(points, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], colours)
    sheet(False)
    sheet(True)
    for s in (-.36, 0, .36):  # Stiff strips on its back
        points, faces = close_by.pipe([base + across * (s * wide) + up * (t * tall) - out * .07 for t in (.03, .35, .65, .97)], .034, 4)
        heap.add(points, faces, colour("8e9092"))
    for t in (.06, .5, .94):
        for k in range(8):
            p = base + across * ((k / 7 - .5) * wide * .92) + up * (t * tall) + out * .012
            points, faces = close_by.pipe([p, p + out * .012, p + out * .013], [.013, .013, .001], 6)
            heap.add(points, faces, colour("77716a"))
    # Seams and folded edges as thin strips: they stay sharp from nearby
    def strip(one, two, thick, tint, high=.004, bits=10):
        """From one place on the panel to another. Places go from -.5 to .5, and from 0 to 1."""
        way = Vector((two[0] - one[0], 0, two[1] - one[1]))
        points = []
        for k in range(bits + 1):
            s, t = one[0] + (two[0] - one[0]) * k / bits, one[1] + (two[1] - one[1]) * k / bits
            bend = .05 * (4 * s * s) + .10 * max(0, s * 2 - .55) * max(0, t - .7) / .3
            side = (across * -way.z * tall + up * way.x * wide).normalized() * thick / 2
            middle = base + across * (s * wide * (.90 + .10 * t)) + up * (t * tall) + out * (bend + high)
            points += [middle - side, middle + side]
        looks = (points[1] - points[0]).cross(points[2] - points[0]).dot(out)  # To the front, or the light comes from behind
        heap.add(points, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)[::1 if looks > 0 else -1] for k in range(bits)], [tint * r.uniform(.85, 1.1) for _ in points])
    dark_, bright = colour("3a3833"), colour("c9c6bc")
    for one, two in (((-.5, .5), (.5, .5)), ((0, 0), (0, 1))):
        strip(one, two, .009, dark_)
        for shift in (-.012, .012):
            strip((one[0] + shift * (one[0] == two[0]), one[1] + shift * (one[1] == two[1])), (two[0] + shift * (one[0] == two[0]), two[1] + shift * (one[1] == two[1])), .010, bright, .0035)
    for one, two in (((-.49, 0), (-.49, 1)), ((.49, 0), (.49, 1)), ((-.5, .992), (.5, .992)), ((-.5, .008), (.5, .008))):
        strip(one, two, .024, bright, .006)
    # Its number, painted with a stencil: 7-24
    strokes = {"7": "abc", "2": "abged", "4": "fgbc", "-": "g"}
    lines = {"a": ((0, 2), (1, 2)), "b": ((1, 2), (1, 1)), "c": ((1, 1), (1, 0)), "d": ((0, 0), (1, 0)), "e": ((0, 1), (0, 0)), "f": ((0, 2), (0, 1)), "g": ((0, 1), (1, 1))}
    facing = 1 if across.cross(up).dot(out) > 0 else -1  # Seen from the front, to which side the text runs
    for k, sign in enumerate("7-24"):
        for name in strokes[sign]:
            (x0, y0), (x1, y1) = lines[name]
            gap = .10
            x0, x1, y0, y1 = x0 + gap * (x1 > x0), x1 - gap * (x1 > x0), y0 - gap * (y0 > y1), y1 + gap * (y0 > y1)
            place = lambda x, y: (facing * (-.40 + k * .085 + x * .055), .80 + y * .034)
            strip(place(x0, y0), place(x1, y1), .013, colour("8e2f22"), .005, 2)
    # A steel crate with tools, open, on the left
    at = Vector((-2.02, 3.28, floor(-2.02, 3.28)))
    turn = Matrix.Translation(at) @ Matrix.Rotation(.5, 4, "Z")
    red, dark = colour("a33a28"), colour("4d2018")

    def plate(corner, one, two, tint, steps=(7, 3)):
        points = [turn @ (Vector(corner) + Vector(one) * (i / steps[0]) + Vector(two) * (j / steps[1])) for j in range(steps[1] + 1) for i in range(steps[0] + 1)]
        colours = [tint * r.uniform(.8, 1.12) if r.random() > .06 else colour("7d6a5c") for _ in points]
        k = steps[0] + 1
        heap.add(points, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(steps[1]) for i in range(steps[0])], colours)
    w, d, h = .56, .27, .22
    for y, shade in ((-d / 2, red), (d / 2, red), (-d / 2 + .008, dark), (d / 2 - .008, dark)):
        plate((-w / 2, y, .01), (w, 0, 0), (0, 0, h), shade)
    for x, shade in ((-w / 2, red), (w / 2, red), (-w / 2 + .008, dark), (w / 2 - .008, dark)):
        plate((x, -d / 2, .01), (0, d, 0), (0, 0, h), shade, (4, 3))
    plate((-w / 2, -d / 2, .10), (w, 0, 0), (0, d, 0), dark, (7, 4))
    plate((-w / 2, d / 2, h), (w, 0, 0), (0, .10, .24), red)
    plate((-w / 2, d / 2 + .008, h - .004), (w, 0, 0), (0, .10, .24), dark)
    metal = colour("8f9294")
    for x in (-w * .32, w * .32):  # Two locks, and a handle
        plate((x - .022, -d / 2 - .006, h - .085), (.044, 0, 0), (0, 0, .07), metal, (2, 2))
    points, faces = close_by.pipe([turn @ Vector(p) for p in ((-.09, -d / 2 - .002, .12), (-.085, -d / 2 - .035, .125), (.085, -d / 2 - .035, .125), (.09, -d / 2 - .002, .12))], .008, 6)
    heap.add(points, faces, metal)
    steel = colour("a9adb0")
    for x0, y0, x1, y1, thick, tint in ((-.22, -.06, .16, .02, .012, steel), (-.18, .05, .20, .07, .014, steel), (-.05, -.09, .22, -.03, .010, steel), (.02, .0, .20, .09, .019, colour("c9a13a"))):
        points, faces = close_by.pipe([turn @ Vector((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .15 + .02 * t)) for t in (0, .01, .33, .66, .99, 1)], [.001, thick * 1.5, thick, thick, thick * 1.6, .001], 7)
        heap.add(points, faces, tint)
    # A coil of cable beside it
    middle = Vector((-1.58, 3.72, floor(-1.58, 3.72)))
    points, faces = close_by.pipe([middle + Vector(((.21 + .018 * math.sin(k * .9)) * math.cos(k / 16 * 6.2832), (.21 + .018 * math.sin(k * .9)) * math.sin(k / 16 * 6.2832), .02 + k * .0011)) for k in range(16 * 6 + 1)] + [middle + Vector((.40, .10, .02)), middle + Vector((.72, -.12, .015)), middle + Vector((1.0, .06, .012))], .013, 5)
    heap.add(points, faces, colour("23262a"))
    # Small stones
    for k in range(30):
        yaw, far = math.radians(r.uniform(-52, 58)), r.uniform(2.1, 6.5)
        x, y = far * math.sin(yaw), far * math.cos(yaw)
        close_by.stone(heap, (x, y, floor(x, y)), r, r.uniform(.025, .085), r.choice(("8d8372", "9b917f", "7d7566")), 2)


PAINTS = {}
STOP = YARD = FLOOR = None


def build(stop, stones):
    """stop = stop_dish.py, that knows where the yard and the track are."""
    global STOP, YARD, FLOOR
    STOP, YARD, FLOOR = stop, stop.YARD, stop.FLOOR
    plain = {"Steel": ("8f9394", "aab0b1", .6), "Dark": ("2c2e31", "3a3d40", .7), "Pale": ("d2cdc1", "e6e2d6", .8), "Post": ("8c8880", "a5a199", .7), "Tank": ("c9cac5", "e2e2dc", .5),
             "Terracotta": ("8d5b41", "b27a59", .9), "Line": ("cfcabc", "e6e2d6", .9), "CarWhite": ("c9c9c6", "dededa", .35), "CarRed": ("8e2f26", "a03a2e", .35), "CarBlue": ("2f4a6d", "3a5a80", .35),
             "CarGreen": ("4b5c49", "586b55", .35), "CarSand": ("9a8b70", "ab9b7e", .35), "CarYellow": ("d9a52c", "e6b43a", .5), "Coat": ("35506e", "43607f", .9), "Vest": ("d8792c", "e68a3a", .9), "Cow": ("15120f", "28211c", .75),
             "Horn": ("b9ae98", "d8cfba", .5), "Muzzle": ("8d8378", "a59a8d", .7), "Feathers": ("dcd9d1", "f0eee8", .8), "Bill": ("b8402a", "c94e34", .6), "Pole": ("5d4a37", "7d664c", .9), "Insulator": ("5d3a2a", "7a4c36", .3),
             "Wire": ("26272a", "303235", .6), "Twigs": ("5a4732", "84694a", .95), "Straw": ("a88a50", "c9ad6c", .9), "Yellow": ("d6a21c", "edc544", .8), "Bark": ("6a4a36", "8d6549", .95), "Sheet": ("aeb4ae", "c6cbc4", .7)}
    for name, (one, two, rough) in plain.items():
        PAINTS[name] = paint(name, skin(one, two, rough, 3.))
    PAINTS.update(Plaster=paint("Plaster", plaster("e9e2d3", "d6ccb9")), Tiles=paint("Tiles", tiles), Pine=paint("Pine", needles), Cistus=paint("Cistus", cistus), Glass=paint("Glass", skin("2b3646", "44506a", .12, 1., shine=.8)),
                  Lit=paint("Lit", b.glowing("ffc070", 3.0)), LitCool=paint("LitCool", b.glowing("ffe2b8", 2.6)), FarLit=paint("FarLit", b.glowing("ffbe6c", 5.)), Red=paint("Red", b.glowing("ff3a22", 5.)), Bulb=paint("Bulb", b.glowing("ffd9a0", 16.)))
    heap = Heap()
    office(heap), hall(heap), workshop(heap), water_tower(heap), power_yard(heap), yard(heap), power_line(heap), village(heap)
    for one in COWS:
        cow(heap, *one)
    heap.put(PAINTS, "Station", ("Tank", "Cow", "Horn", "Feathers", "Pole", "Wire", "Bill"))
    dishes()
    stone_walls(stones)
    wild(stones)
