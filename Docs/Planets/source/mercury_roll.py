"""What moves on Mercury: three stones that come loose from the edge of the crater, and a small meteorite far away. There is no air, so
everything flies in a clean arc and falls back, with the gravity of Mercury. It is worked out here once, and the game only shows it.
   python3 mercury_roll.py OUT.txt
The stones follow the real slope of mercury_land.py. Everything is written for Unity (x = right, y = up, z = ahead, metres), measured from
the eyes of the player at the edge of the crater. An editor script in Unity made meshes of it."""
import math
import sys
import types

import numpy as np

sys.dont_write_bytecode = True
for name in ("bpy", "bmesh", "mathutils"):  # Only the numbers of the land, without Blender
    sys.modules[name] = types.ModuleType(name)
sys.modules["mathutils"].Matrix = sys.modules["mathutils"].Vector = sys.modules["mathutils"].noise = None
OUT = sys.argv[1]
sys.argv = ["x", "--", "mercury", "8192", "1", ".", "crater"]
import build_land as land  # noqa: E402
import mercury_land  # noqa: E402

GRAVITY = 3.7
SHOWN, STEP = .04, .004  # Seconds between two places that the game knows, and between two steps of the sum
# Where on the edge (degrees), how far out, radius, which one, and how much the dust holds it
STONES = ((77, .985, .22, 71, 1.15), (81, .985, .17, 73, .8), (74.6, .985, .28, 74, 1.55))
CELL, LEFT, NEAR = .03, -1., 4.
_x, _y = LEFT + np.arange(340) * CELL, NEAR + np.arange(300) * CELL
_heights = land.ground(*np.meshgrid(_x, _y))[0]


def height(x, y):
    i, j = (x - LEFT) / CELL, (y - NEAR) / CELL
    a, b = min(max(int(i), 0), 338), min(max(int(j), 0), 298)
    u, v = i - a, j - b
    return float((_heights[b, a] * (1 - u) + _heights[b, a + 1] * u) * (1 - v) + (_heights[b + 1, a] * (1 - u) + _heights[b + 1, a + 1] * u) * v)


def upward(x, y, e=.06):
    n = np.array([(height(x - e, y) - height(x + e, y)) / (2 * e), (height(x, y - e) - height(x, y + e)) / (2 * e), 1.])
    return n / np.linalg.norm(n)


def roll(turn, start, radius, seed, soft, bounce=.38):
    """Loose dust takes the speed out of it. Returns the places, how deep it is in the dust at each of
    them (0 = in the air), and where and how hard it hit the ground."""
    a, r = math.radians(turn), np.random.default_rng(seed)
    x, y = math.sin(a) * mercury_land.SIZE * start, 9.2 - math.cos(a) * mercury_land.SIZE * start
    place, speed = np.array([x, y, height(x, y) + radius]), np.array([-math.sin(a) * .5, math.cos(a) * .5, 0.])
    places, dents, hits, time = [place], [0], [], 0
    while time < 9:
        speed[2] -= GRAVITY * STEP
        place, time = place + speed * STEP, time + STEP
        n = upward(place[0], place[1])
        dent = 0
        gap = (place[2] - height(place[0], place[1])) * n[2] - radius * .9
        if gap < 0:
            place, into = place - n * gap, speed @ n
            along = speed - into * n
            dent = .55
            if into < -.25:
                dent = min(1.3, .7 + .25 * -into)
                hits.append((time, place - n * radius, n, -into, along.copy()))
                along = along * (1 - .17 * min(1, -into)) + np.cross(n, along) * r.uniform(-.12, .12)
                speed = along - n * into * bounce
            else:
                fast = np.linalg.norm(along)
                speed = along * max(0, 1 - soft * STEP / max(fast, .05))
                if fast < .06 and n[2] > .91:
                    break
        places.append(place)
        dents.append(dent)
    every = int(round(SHOWN / STEP))
    deep = [max(dents[max(i - every, 0):i + 1]) for i in range(0, len(places), every)] + [dents[-1]]
    return np.array(places[::every] + [places[-1]]), deep, hits


def fall_time(up, high=0.):
    return (up + math.sqrt(max(up * up + 2 * GRAVITY * high, 0))) / GRAVITY


def splash(hits, seed):
    """Dust that jumps up where the stone hits. Of each bit: start, speed, when, how long, how large, how thick"""
    r, bits = np.random.default_rng(seed), []
    for time, place, n, hard, along in hits:
        for _ in range(int(min(60, 8 + 20 * hard))):
            angle = r.uniform(0, 2 * math.pi)
            out = np.array([math.cos(angle), math.sin(angle), 0]) * r.uniform(.15, .62) + n * r.uniform(.25, .95)
            speed = out * hard * r.uniform(.35, .95) + along * r.uniform(.05, .45)
            speed[2] = max(speed[2], .15)
            bits.append((place + n * .02, speed, time + r.uniform(0, .05), min(1.6, fall_time(speed[2], .15) + .1), r.uniform(.05, .15), r.uniform(.4, 1)))
    return bits


def fan(seed, count=4200):
    """What a meteorite of a few centimetres throws up: a curtain that opens like a flower, and falls back. Many small bits, because a few
    large ones look like a cloud, and there is no air to make a cloud in."""
    r, bits = np.random.default_rng(seed), []
    for i in range(count):
        angle, fast = r.uniform(0, 2 * math.pi), 3.2 + 6.8 * r.random() ** .8
        rise = math.radians(r.normal(56, 3.5))
        fast *= 1 + .16 * math.sin(angle * 5 + seed) + .10 * math.sin(angle * 11)  # In rays
        fast = min(fast, 10.2 / math.sin(rise))  # Down again within 5.7 seconds: so long the game shows it
        speed = np.array([math.cos(angle) * math.cos(rise), math.sin(angle) * math.cos(rise), math.sin(rise)]) * fast
        bits.append((np.array([0, 0, .1]), speed, r.uniform(0, .12), fall_time(speed[2]), r.uniform(.08, .20), r.uniform(.15, .55)))
    return bits


def ball(detail):
    """The directions of the points of a ball, and its triangles."""
    g = (1 + 5 ** .5) / 2
    points = [np.array(p) / math.hypot(1, g) for p in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    faces = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(detail):
        middle, finer = {}, []

        def half(a, b):
            key = (min(a, b), max(a, b))
            if key not in middle:
                p = points[a] + points[b]
                points.append(p / np.linalg.norm(p))
                middle[key] = len(points) - 1
            return middle[key]
        for a, b, c in faces:
            ab, bc, ca = half(a, b), half(b, c), half(c, a)
            finer += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        faces = finer
    return np.array(points, np.float32), faces


def main():
    unity = lambda p: f"{p[0]:.4f} {p[2]:.4f} {p[1]:.4f}"
    lines = []

    def write(bits):
        for place, speed, time, life, size, thick in bits:
            lines.append(f"bit {unity(place)} {unity(speed)} {time:.3f} {life:.3f} {size:.3f} {thick:.2f}")
    way, faces = ball(3)
    for i, (turn, start, radius, seed, soft) in enumerate(STONES):
        places, dents, hits = roll(turn, start, radius, seed, soft)
        r = np.random.default_rng(seed)
        points = mercury_land.break_off(way, seed, *(radius * 2 * v for v in (r.uniform(.98, 1.12), r.uniform(.92, 1.0), r.uniform(.8, .95))))
        shade = .5 + .5 * mercury_land.noise3(points, radius * .5, 4, .6, seed)
        lines.append(f"stone {radius}")
        lines += [f"p {unity(p)} {s:.3f}" for p, s in zip(points, np.clip(shade, 0, 1))]
        lines += [f"f {a} {c} {b}" for a, b, c in faces]
        lines += [f"w {unity(p - np.array([0, 0, land.EYE]))}" for p in places]
        # The track lies on the ground, and a bit closer to the eyes, so the simple shape of the ground never hides a part of it
        for p, dent in zip(places, dents):
            low = np.array([p[0], p[1], height(p[0], p[1]) + .02 - land.EYE])
            lines.append(f"t {unity(low * .95)} {dent * radius * .8:.3f} {min(1, dent * 1.3):.2f}")
        write([(p - np.array([0, 0, land.EYE]), *rest) for p, *rest in splash(hits, seed)])
        yaw = lambda p: math.degrees(math.atan2(p[0], p[1]))
        print(f"stone {i}: {len(places) * SHOWN:.1f} s, from {np.round(places[0], 2)} (yaw {yaw(places[0]):.0f}) to {np.round(places[-1], 2)} (yaw {yaw(places[-1]):.0f}), hits at",
              [(round(h[0], 1), round(float(h[3]), 1)) for h in hits])
    lines.append("fan")
    write(fan(3))
    open(OUT, "w").write("\n".join(lines))


main()
