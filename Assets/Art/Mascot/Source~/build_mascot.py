"""Builds the mascot: Mascot.fbx, its three textures, and the icons on its belly.

    blender -b --factory-startup -P build_mascot.py

Every part is a function f(u, v) -> position. The mesh samples it on a coarse grid and the textures sample it per
pixel, so colours can be written as a rule about the position ("coral where |x| < 3 cm").

A paint function returns the colours and a relief: a height in metres, which becomes the normal map.

The skeleton comes from Retrobot.fbx, because all animation clips are made for it. Two bones per shoulder are added.
Units are metres. Positions are (side, up, front), with side + on the mascot's own left.
"""
import math
import os

import bpy
from mathutils import Vector
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
SKELETON = os.path.join(ART, "..", "RetroBot", "Models", "Retrobot", "Retrobot.fbx")
SIZE = 2048
AO_SIZE, AO_SAMPLES = 1024, 160

# sRGB colour, smoothness, glow, metal
SHELL = ((0.975, 0.968, 0.950), 0.80, 0, 0)
CREAM = ((0.975, 0.968, 0.950), 0.10, 0, 0)
CORAL = ((1.000, 0.450, 0.235), 0.66, 0, 0)
CLOTH = ((1.000, 0.430, 0.225), 0.10, 0, 0)
SEAM = ((0.300, 0.325, 0.400), 0.30, 0, 0)
DARK = ((0.130, 0.150, 0.205), 0.42, 0, 0)
STEEL = ((0.760, 0.780, 0.830), 0.70, 0, 1)
INK = ((0.050, 0.060, 0.090), 0.80, 0, 0)
BLANKET = ((0.270, 0.325, 0.430), 0.08, 0, 0)
RUBBER = ((0.115, 0.130, 0.180), 0.16, 0, 0)
STITCH = ((0.400, 0.440, 0.540), 0.10, 0, 0)
WEBBING = ((0.150, 0.172, 0.235), 0.20, 0, 0)
GLASS = ((0.012, 0.015, 0.028), 0.97, 0, 0)
GLOW = ((0.000, 0.000, 0.000), 0.30, 1, 0)

SHAPES = ["ScarfSway", "AntennaIn", "AntennaOut", "AntennaDroop"]
TAU = math.tau


def vec(x, y, z):
    x, y, z = np.broadcast_arrays(x, y, z)
    return np.stack([x, y, z], -1).astype(float)


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spline(points, t):
    """Catmull-Rom through points, t in 0..1."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    s = np.clip(np.asarray(t, float), 0, 1) * (len(p) - 3)
    i = np.minimum(s.astype(int), len(p) - 4)
    f = (s - i)[..., None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def tube(path, radius, reference=(0, 0, 1), flat=None, closed=False):
    """A tube along path(v). radius(v) may return a pair (across, along the reference)."""
    def f(u, v):
        e = 1e-3
        c = path(v)
        tangent = unit(path(v + e) - path(v - e)) if closed else unit(path(np.minimum(v + e, 1)) - path(np.maximum(v - e, 0)))
        side = unit(np.cross(tangent, np.broadcast_to(np.array(reference, float), tangent.shape)))
        up = np.cross(side, tangent)
        r = radius(v)
        ra, rb = r if isinstance(r, tuple) else (r, r)
        return c + side * (np.cos(u * TAU) * ra)[..., None] + up * (np.sin(u * TAU) * rb)[..., None]
    return f


def lathe(profile, center, axis=(0, 1, 0), forward=(0, 0, 1), squash=1.0):
    """Turns a profile [(radius, height)...] around an axis."""
    axis, forward = unit(np.array(axis, float)), np.array(forward, float)
    side = unit(np.cross(axis, forward))
    front = np.cross(side, axis)
    def f(u, v):
        rh = spline([(r, h) for r, h in profile], v)
        r, h = np.maximum(rh[..., 0], 0), rh[..., 1]
        return (np.array(center) + side * (np.cos(u * TAU) * r)[..., None]
                + front * (np.sin(u * TAU) * r * squash)[..., None] + axis * h[..., None])
    return f


# ---------------------------------------------------------------------------------------------- shapes

HEAD = np.array([0, .765, 0.])
HW, HH, HD, HN, TAPER = .276, .215, .254, 2.3, .055


def head_width(y):
    """The helmet is a little wider at the top than at the chin."""
    return HW * (1 + TAPER * (y - HEAD[1]) / HH)


def head(u, v):
    """The poles are left and right, below the ears. The stripe over the helmet is then a straight band in the texture."""
    a, b = u * TAU, (v - .5) * math.pi
    def p(c): return np.sign(c) * np.abs(c) ** (2 / HN)
    y = HEAD[1] - HH * p(np.cos(b)) * p(np.cos(a))
    x, z = head_width(y) * p(np.sin(b)), HD * p(np.cos(b)) * p(np.sin(a))
    # Behind the glass the helmet steps back, or a corner of it would stick through
    behind = 1 - np.abs(x / VISOR_W) ** VISOR_N - np.abs((y - FACE_Y) / VISOR_H) ** VISOR_N
    return vec(x, y, z - .014 * smooth(behind, .0, .12) * (z > 0))


def head_front(x, y):
    k = np.clip(1 - np.abs(x / head_width(y)) ** HN - np.abs((y - HEAD[1]) / HH) ** HN, 0, 1)
    return HD * k ** (1 / HN)


FACE_Y, VISOR_W, VISOR_H, VISOR_N = .762, .232, .148, 2.7


def visor_edge(a, grow=0.0):
    n = 2 / VISOR_N
    c, s = np.cos(a), np.sin(a)
    return np.sign(c) * np.abs(c) ** n * (VISOR_W + grow), FACE_Y + np.sign(s) * np.abs(s) ** n * (VISOR_H + grow)


def visor_surface(x, y):
    r = np.clip((np.abs(x) / VISOR_W) ** VISOR_N + (np.abs(y - FACE_Y) / VISOR_H) ** VISOR_N, 0, 1)
    return vec(x, y, head_front(x, y) + .0015 + .006 * (1 - r))


def visor(u, v):
    x, y = visor_edge(u * TAU)
    return visor_surface(x * v, FACE_Y + (y - FACE_Y) * v)


LED = .0096


def along(axis, half):
    """Length over the curved glass, in LEDs. With flat coordinates the LEDs would stretch where the glass turns away."""
    t = np.linspace(-half, half, 2001)
    p = visor_surface(t, np.full_like(t, FACE_Y)) if axis == 0 else visor_surface(np.zeros_like(t), FACE_Y + t)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return t, (length - length[1000]) / LED


_across, _upwards = along(0, VISOR_W), along(1, VISOR_H)


def screen(p):
    return np.stack([np.interp(p[..., 0], *_across), np.interp(p[..., 1] - FACE_Y, *_upwards)], -1)


GASKET = [(-.0050, -.0060), (-.0040, .0010), (.0000, .0040), (.0045, .0040), (.0075, .0010), (.0090, -.0060)]


def gasket(u, v):
    """The thin seal between glass and helmet. (distance from the edge, height)"""
    lip = spline(GASKET, v)
    x, y = visor_edge(u * TAU, lip[..., 0])
    e = 1e-3
    slope = lambda dx, dy: (head_front(x + dx, y + dy) - head_front(x - dx, y - dy)) / (2 * e)
    normal = unit(vec(-slope(e, 0), -slope(0, e), 1))
    return vec(x, y, head_front(x, y)) + normal * lip[..., 1:]


def box(center, half, n=3.2):
    """A block with round edges."""
    def f(u, v):
        a, b = u * TAU, (v - .5) * math.pi
        def p(c): return np.sign(c) * np.abs(c) ** (2 / n)
        return np.array(center) + np.array(half) * vec(p(np.cos(b)) * p(np.sin(a)), p(np.sin(b)), p(np.cos(b)) * p(np.cos(a)))
    return f


EAR_Y, EAR_Z = .765, -.012
EAR = [(.064, -.030), (.074, -.016), (.078, -.002), (.0765, .0075), (.071, .0105), (.065, .0085), (.062, .0040), (.050, .0060), (.026, .0080), (0, .0085)]


def ear(side):
    return lathe(EAR, (side * .273, EAR_Y, EAR_Z), axis=(side, 0, 0), forward=(0, 1, 0))


MAST_FOOT, MAST_TOP = np.array([-.118, .960, -.030]), np.array([-.146, 1.105, -.066])
MAST = unit(MAST_TOP - MAST_FOOT)
RING_TILT = unit(np.array([.30, .92, .26]))


MAST_SIDE = unit(np.array([-1., 0, 0]) + MAST * MAST[0])


def mast_line(bend):
    """The middle of the antenna when it bends sideways, evenly along its length. Returns path(t) and direction(t)."""
    length = np.linalg.norm(MAST_TOP - MAST_FOOT) + .012
    def direction(t):
        a = np.asarray(t, float)[..., None] * bend
        return MAST * np.cos(a) + MAST_SIDE * np.sin(a)
    steps = np.linspace(0, 1, 101)
    points = MAST_FOOT + np.concatenate([[[0, 0, 0]], np.cumsum(direction((steps[1:] + steps[:-1]) / 2), 0)]) * length / 100
    return lambda t: np.stack([np.interp(t, steps, points[:, i]) for i in range(3)], -1), direction


def mast(bend=0.0):
    path, _ = mast_line(bend)
    return tube(lambda t: path(t * .93), lambda t: .0062 - .0018 * t)


def on_mast_top(shape, bend):
    """Moves a shape that is made around the top of the straight antenna along with the bend."""
    def at(b):
        path, direction = mast_line(b)
        d = direction(np.array(1.))
        side = unit(np.cross(d, np.cross(MAST_SIDE, MAST)))
        return path(np.array(1.)), np.stack([d, side, np.cross(d, side)])
    (start, before), (end, after) = at(0.0), at(bend)
    return lambda u, v: end + (shape(u, v) - start) @ before.T @ after


BENDS = {"AntennaIn": -.95, "AntennaOut": .95, "AntennaDroop": 2.2}


def ball(center, r):
    def f(u, v):
        a, b = u * TAU, (v - .5) * math.pi
        return np.array(center) + r * vec(np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a))
    return f


ORBIT = [(.0285, .0), (.0305, .0016), (.0365, .0016), (.0385, .0), (.0365, -.0016), (.0305, -.0016), (.0285, .0)]

BODY = [(0, .034), (.058, .034), (.082, .040), (.106, .064), (.134, .112), (.160, .176), (.177, .246), (.182, .306), (.175, .362),
        (.156, .410), (.124, .446), (.092, .463), (.074, .467), (0, .468)]
BELLY_Y, BELLY_R = .296, .094
_t = np.linspace(0, 1, 2000)
_profile = spline(BODY, _t)


def body_front(x, y):
    r = np.interp(y, _profile[:, 1], _profile[:, 0])
    return np.sqrt(np.maximum(r * r - x * x, 0))


def on_body(degrees, y, lift=0.0):
    """A point on the body: the angle goes from the front to the mascot's left."""
    a, r = np.radians(degrees), np.interp(y, _profile[:, 1], _profile[:, 0])
    return vec(np.sin(a) * r, y, np.cos(a) * r) + vec(np.sin(a), 0, np.cos(a)) * np.asarray(lift)[..., None]


def porthole(u, v):
    x, y = np.cos(u * TAU) * BELLY_R * v, BELLY_Y + np.sin(u * TAU) * BELLY_R * v
    return vec(x, y, body_front(x, y) + .002 + .005 * (1 - v * v))


def belly_ring(radius, thick, lift):
    def path(t):
        x, y = np.cos(t * TAU) * radius, BELLY_Y + np.sin(t * TAU) * radius
        return vec(x, y, body_front(x, y) + lift)
    return tube(path, lambda t: np.full_like(t, thick), closed=True)


NECK = [(.070, .455), (.070, .478), (.063, .483), (.070, .488), (.070, .503), (.063, .508), (.070, .513), (.070, .528), (.060, .536), (.060, .560)]
NOZZLE = [(.052, .050), (.074, .044), (.079, .034), (.074, .027), (.076, .020), (.085, -.008), (.089, -.026), (.086, -.031), (.079, -.028),
          (.070, -.004), (.058, .006), (0, .008)]


def pleat(t, count):
    """Folded cloth: every fold rises slowly and drops fast."""
    s = np.mod(t * count, 1)
    return np.where(s < .78, smooth(s, 0, .78), 1 - smooth(s, .78, 1))


def scarf(radius, height, tilt, half, phase):
    """A band of folded cloth around the neck. It lies flat, and the folds run along with it."""
    def f(u, v):
        # Both edges of the texture lie out of sight: at the back and against the neck
        a, b = v * TAU + math.pi, (u - .5) * TAU
        up, out = np.sin(b), np.cos(b)
        up = np.sign(up) * np.abs(up) ** .85
        folds = pleat(b / math.pi + .5, 3) * smooth(out, -.1, .4) * (1 + .35 * np.sin(2 * a + phase))
        r = radius - up * half * .34 + np.sign(out) * np.abs(out) ** .6 * .0135 + folds * .0080 + .003 * np.sin(2 * a + phase)
        y = height + up * half * (1 + .10 * np.sin(a + phase * 2)) + tilt * np.cos(a - .5)
        return vec(np.sin(a) * r, y, np.cos(a) * r)
    return f


def scarf_tail(points, width, phase, sway):
    """A flat ribbon: gathered in folds at the knot, open at the end."""
    def path(t):
        p = spline(points, t)
        wave = np.sin(t * 5.0 + phase + sway * 2.2) * .022 * smooth(t, .05, .6)
        return p + vec(-wave * .2, wave * .45 + sway * .034 * t * t, wave)
    def f(u, v):
        e = 1e-3
        c = path(v)
        tangent = unit(path(np.minimum(v + e, 1)) - path(np.maximum(v - e, 0)))
        across = unit(np.array([-.25, .95, .20]) - tangent * np.sum(tangent * np.array([-.25, .95, .20]), -1, keepdims=True))
        # The ribbon turns a little around its own length
        twist = (.35 * np.sin(v * 3.4 + phase))[..., None]
        out = np.cross(across, tangent)
        across, out = across * np.cos(twist) + out * np.sin(twist), out * np.cos(twist) - across * np.sin(twist)
        w, d = np.cos(u * TAU), np.sin(u * TAU)
        opened = smooth(v, 0, .7)
        ripple = np.sin(w * 6.5 + phase) * (.0100 - .0065 * opened)
        side = w * width * (.42 + .58 * opened)
        thick = np.sign(d) * np.abs(d) ** .5 * .0034
        return c + across * side[..., None] + out * (ripple + thick)[..., None]
    return f


TAIL_A = [(.035, .478, -.120), (.135, .516, -.190), (.240, .520, -.210), (.372, .566, -.226)]
TAIL_B = [(.030, .466, -.122), (.105, .446, -.215), (.195, .418, -.262), (.300, .420, -.304)]

# Exactly the point where the arm bone turns
SHOULDER = np.array([.2041, .3738, -.001])
ARM = unit(np.array([.215, -.974, .0]))
OUT = np.array([-ARM[1], ARM[0], 0])
ELBOW = SHOULDER + ARM * .054
# Below the elbow the arm bends to the front, or it hangs like that of a doll
FORE = unit(ARM * math.cos(.26) + np.array([0, 0, 1]) * math.sin(.26) - OUT * .06)
FRONT = unit(np.array([0, 0, 1]) - FORE * FORE[2])
PALM = np.cross(FORE, FRONT)
PALM = PALM * np.sign(np.dot(PALM, OUT))


def on_hand(d, front=0.0, out=0.0):
    return ELBOW + FORE * d + FRONT * front + PALM * out


SOCKET_AXIS = unit(np.array([.97, .24, 0]))
SOCKET_MIDDLE = SHOULDER - SOCKET_AXIS * .028
# A collar that stands on the body. The floor of its dark hole lies just above the body, which stays whole
SOCKET = [(.0900, -.0420), (.0840, -.0200), (.0790, -.0040), (.0735, .0050), (.0665, .0095), (.0590, .0100), (.0535, .0065), (.0515, .0000)]
CAVITY = [(.0515, .0000), (.0500, -.0015), (0, -.0015)]
HOSE_START = SOCKET_MIDDLE - SOCKET_AXIS * .010


def hose(u, v):
    """The rubber between body and arm. In some clips the arm comes away from the body, up to 14 cm. The first part sticks
    out of the socket and belongs to the body. The rest stretches along with the arm, see MascotShoulderView.cs."""
    return tube(lambda t: HOSE_START + SOCKET_AXIS * np.interp(t, [0, .25, 1], [0, .022, .038])[..., None], lambda t: .0385 - .0060 * t + .0028 * np.cos(v * TAU * 8))(u, v)


def hose_share(v):
    """How much of the hose follows the arm."""
    return np.clip((v - .25) / .75, 0, 1)


# (angle from the front, height) of the straps: from under the scarf, past the screen, below the arm, to the pack
STRAP = [(49, .450), (47.5, .425), (45, .385), (43.5, .335), (44, .285), (49, .238), (66, .205), (95, .196), (125, .208), (156, .240)]


def strap_frame(v):
    way = lambda t: (lambda q: on_body(q[..., 0], q[..., 1], .0035))(spline(STRAP, t))
    e = 1e-3
    c = way(v)
    along_it = unit(way(np.minimum(v + e, 1)) - way(np.maximum(v - e, 0)))
    out = unit(c * np.array([1, 0, 1]))
    across = unit(np.cross(along_it, out))
    return c, along_it, across, np.cross(across, along_it)


def strap(u, v):
    c, _, across, out = strap_frame(v)
    w, d = np.cos(u * TAU), np.sin(u * TAU)
    return c + across * (np.sign(w) * np.abs(w) ** .7 * .0125)[..., None] + out * (np.sign(d) * np.abs(d) ** .5 * .0036)[..., None]


def buckle(at, half):
    c, along_it, across, out = (q[0] for q in strap_frame(np.array([at])))
    block = box((0, 0, 0), half, 4.5)
    def f(u, v):
        q = block(u, v)
        return c + out * .0035 + across * q[..., :1] + along_it * q[..., 1:2] + out * q[..., 2:]
    return f


# A ball around the point where the arm turns
CAP = [(.0455 * math.sin(a), -.0455 * math.cos(a)) for a in np.linspace(0, 2.32, 9)] + [(.0315, .0325), (.0300, .0220)]
JOINT = [(.032, -.044), (.031, -.020), (.031, -.004), (.027, -.001), (.031, .002), (.031, .010), (.027, .013), (.031, .016), (.030, .030)]
SLEEVE = [(.026, .010), (.034, .0085), (.0385, .013), (.0400, .030), (.0415, .070), (.0440, .108), (.0445, .126), (.0410, .132), (.0310, .132), (.026, .128)]
WRIST = [(.0245, .122), (.0245, .137), (.0215, .1395), (.0245, .142), (.0225, .151), (.0140, .156)]


def palm(u, v):
    a, b = u * TAU, (v - .5) * math.pi
    def p(c, n): return np.sign(c) * np.abs(c) ** (2 / n)
    grow = 1 + .10 * np.sin(b)
    return (on_hand(.178) + FRONT * (p(np.cos(b), 2.6) * p(np.cos(a), 2.4) * .0325 * grow)[..., None]
            + FORE * (p(np.sin(b), 2.6) * .0310)[..., None] + PALM * (p(np.cos(b), 2.6) * p(np.sin(a), 2.4) * .0185)[..., None])


def to_tip(v):
    """More rows near the tip of a finger, so that it is round with few triangles."""
    return 1 - (1 - v) ** 1.6


def finger(points, radius):
    """Two parts with a joint in between. The tip is round."""
    def path(t):
        return spline([on_hand(*q) for q in points], np.minimum(t / .94, 1)) + (path_end(points) * (np.maximum(t - .94, 0) / .06 * radius * .55)[..., None])
    def size(t):
        tip = np.sqrt(np.clip(1 - np.maximum(t - .80, 0) ** 2 / .0401, 0, 1))
        joint = 1 - .16 * np.exp(-((t - .42) / .035) ** 2)
        return radius * (1.04 - .14 * t) * tip * joint
    shape = tube(path, size, reference=tuple(FRONT))
    return lambda u, v: shape(u, to_tip(v))


def path_end(points):
    return unit(on_hand(*points[-1]) - on_hand(*points[-2]))


FINGERS = [finger([(.198, .0215, .000), (.216, .0235, .000), (.234, .0240, -.005), (.250, .0235, -.014)], .0100),
           finger([(.200, .0000, .000), (.219, .0000, -.001), (.239, .0000, -.007), (.256, -.0005, -.018)], .0104),
           finger([(.197, -.0215, .000), (.214, -.0230, -.002), (.230, -.0240, -.009), (.243, -.0240, -.020)], .0098),
           finger([(.168, .0240, -.002), (.180, .0400, -.006), (.196, .0480, -.010), (.212, .0490, -.015)], .0108)]


def mirrored(f):
    return lambda u, v: f(u, v) * np.array([-1, 1, 1])


FIN_FRONT = [(.100, .182), (.152, .156), (.194, .098), (.219, .026), (.231, -.050)]
FIN_BACK = [(.080, .080), (.118, .058), (.162, .020), (.196, -.020), (.222, -.055)]


def fin(angle):
    """Built like a wing: sections from the root in the body to the tip. (distance from the middle, height)"""
    d = np.array([math.sin(angle), 0, math.cos(angle)])
    n = np.array([d[2], 0, -d[0]])
    def f(u, v):
        # The last sixth of the rows rounds off the tip
        t = np.minimum(v * 1.2, 1)
        close = np.sqrt(np.clip(1 - np.maximum(v * 6 - 5, 0) ** 2, 0, 1))
        front, back = spline(FIN_FRONT, t), spline(FIN_BACK, t)
        p = (front + back) / 2 + (front - back) / 2 * (np.cos(u * TAU) * close)[..., None]
        p = p + unit(spline(FIN_FRONT, np.ones(1)) - spline(FIN_FRONT, np.full(1, .9))) * (np.maximum(v * 6 - 5, 0) * .006)[..., None]
        thick = (.0125 - .0085 * t) * np.sign(np.sin(u * TAU)) * np.abs(np.sin(u * TAU)) ** .8 * close
        return d * p[..., :1] + np.array([0, 1, 0]) * p[..., 1:] + n * thick[..., None]
    return f


# ----------------------------------------------------------------------------------------------- paint
# A paint function gets the position and the place on the part (u, v). It returns layers of (where, material)

def flat(mat):
    return lambda p, u, v: ([(np.ones(p.shape[:-1]), mat)], 0)


def seam(distance, width=.0016):
    return np.abs(distance) < width


def groove(distance, width=.0021, depth=.0014):
    return -depth * np.exp(-(distance / width) ** 2)


def plate(distance, rise, soft=.0016):
    """Raised (or sunk, with a negative rise) where the distance is below zero."""
    return rise * smooth(-distance, -soft, soft)


def rounded(x, y, w, h, n=4):
    """Distance to a rounded rectangle, near enough for a thin line."""
    return ((np.abs(x / w) ** n + np.abs(y / h) ** n) ** (1 / n) - 1) * min(w, h)


def screw(x, y, radius=.0046):
    """Returns where it is, and its relief: a sunk ring around the head and a slot in it."""
    d = np.hypot(x, y)
    return d < radius, groove(d - radius - .0008, .0011, .0012) + groove(x + y * .6, .0009, .0011) * (d < radius * .75)


def weave(a, b, pitch=.0052, depth=.00042):
    return depth * np.sin(a * math.pi / pitch) * np.sin(b * math.pi / pitch)


LETTERS = {"S": "01111 10000 10000 01110 00001 00001 11110", "O": "01110 10001 10001 10001 10001 10001 01110",
           "L": "10000 10000 10000 10000 10000 10000 11111", "A": "01110 10001 10001 11111 10001 10001 10001",
           "R": "11110 10001 10001 11110 10100 10010 10001", "-": "00000 00000 00000 01110 00000 00000 00000",
           "2": "01110 10001 00001 00110 01000 10000 11111", "W": "10001 10001 10001 10101 10101 10101 01010",
           "U": "10001 10001 10001 10001 10001 10001 01110", "B": "11110 10001 10001 11110 10001 10001 11110"}


def text(words, x, y, height):
    """Letters of 5 x 7 dots, like on the screens. The middle of the words is at zero."""
    dots = np.array([[c == "1" for letter in words for c in LETTERS[letter].split()[row] + "0"] for row in range(7)])
    size = height / 7
    column, row = np.floor(x / size + dots.shape[1] / 2 - .5).astype(int), np.floor(3.5 - y / size).astype(int)
    inside = (column >= 0) & (column < dots.shape[1]) & (row >= 0) & (row < 7)
    return inside & dots[np.clip(row, 0, 6), np.clip(column, 0, dots.shape[1] - 1)]


def paint_head(p, u, v):
    x, y, z = p[..., 0], p[..., 1] - HEAD[1], p[..., 2]
    top = ((y > .05) | (z < 0)) & (y > -.13)
    hatch = np.where(z < 0, rounded(x, y - .01, .150, .125), 1)
    ear_ring = np.where(np.abs(x) > .10, np.hypot(y, z - EAR_Z) - .098, 1)
    middle = np.where((np.abs(x) > .06) & (ear_ring > 0), z - EAR_Z, 1)
    screws, dents = screw(np.abs(x) - .122, np.abs(y - .01) - .098)
    screws &= z < 0
    # The small holes his voice comes from, below the glass
    holes = np.where(z > 0, np.min([np.hypot(np.abs(x) - k, y + .1745 - k * k * 2) for k in (0, .0125, .025)], 0), 1)
    layers = [(np.ones_like(x), SHELL), (seam(hatch, .0011), SEAM), ((np.abs(x) < .021) & top, CORAL),
              (seam(np.abs(x) - .0300, .0024) & top, CORAL), (seam(middle, .0011), SEAM), (seam(ear_ring, .0011), SEAM),
              (screws, STEEL), (holes < .0036, INK)]
    relief = (plate(hatch, .0022, .0030) + groove(hatch) + groove(middle) + groove(ear_ring) + plate(ear_ring, .0018, .0030)
              + dents * (z < 0) + plate(holes - .0036, -.0022, .0014))
    return layers, relief


def paint_ear(p, u, v):
    r = np.hypot(p[..., 1] - EAR_Y, p[..., 2] - EAR_Z)
    return [(np.ones_like(r), STEEL), (r < .0605, CORAL)], groove(r - .0605) + groove(r - .040, .0024, .0010)


def paint_body(p, u, v):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    turn = np.degrees(np.arctan2(x, z))
    r = np.hypot(x, z)
    arc = lambda degrees: np.radians(np.abs(turn) - degrees) * r
    skirt = (y > .118) & (y < .188)
    upright = np.min([np.where(skirt, np.abs(arc(k)), 1) for k in (31, 71, 112, 150)], 0)
    # Raised plates on the skirt, sunk joints in between
    plates = np.maximum(.0035 - upright, np.abs(y - .153) - .0310)
    chest = np.where(np.abs(turn) < 60, np.hypot(x, y - BELLY_Y) - .1135, 1)
    slots = np.min([rounded(arc(90), y - k, .021, .0036) for k in (.228, .243, .258)], 0)
    screws, dents = np.zeros_like(x, bool), 0
    for degrees, height in ((25.5, .173), (25.5, .133), (33, .410), (78, .173), (105, .173)):
        where, dent = screw(arc(degrees), y - height)
        screws, dents = screws | where, dents + dent
    name = text("WUBBO", np.radians(turn) * r, y - .153, .0205) & (np.abs(turn) < 40)
    layers = [(np.ones_like(y), SHELL), (seam(upright, .0011), SEAM), (seam(y - .418, .0011), SEAM), (seam(y - .118, .0012), SEAM),
              (seam(y - .188, .0011), SEAM), (seam(chest, .0010), SEAM), (name, SEAM), (screws, STEEL), (slots < 0, INK),
              ((y > .094) & (y < .106), CORAL), (y < .088, DARK)]
    relief = (plate(plates, .0016) + groove(upright) + groove(y - .418) + groove(y - .118) + groove(y - .188) + plate(chest, .0022, .0030)
              + groove(chest) + dents + plate(slots, -.0030, .0016) + groove(y - .090, .0018) + groove(y - .070, .0030, .0020) + groove(y - .054, .0030, .0020))
    return layers, relief


def paint_socket(p, u, v):
    q = p * np.array([np.sign(p[..., 0].mean()), 1, 1]) - SOCKET_MIDDLE
    h = q @ SOCKET_AXIS
    r = np.linalg.norm(q - h[..., None] * SOCKET_AXIS, axis=-1)
    a = np.arctan2(q[..., 2], q[..., 1])
    bolts, dents = screw(np.mod(a * 4 / math.pi + .5, 1) * .0525 - .02625, r - .0670, .0036)
    return [(np.ones_like(r), SHELL), (bolts, STEEL), (r < .0590, CORAL), (r < .0528, INK)], dents + groove(r - .0590)


def paint_cap(p, u, v):
    q = p * np.array([np.sign(p[..., 0].mean()), 1, 1]) - SHOULDER
    side = q @ unit(OUT + ARM * -.10)
    r = np.sqrt(np.maximum((q * q).sum(-1) - side ** 2, 0))
    r = np.where(side > 0, r, 1)
    return [(np.ones_like(r), SHELL), (seam(r - .0215, .0010), SEAM), (r < .0120, STEEL)], plate(r - .0215, -.0016) + groove(r - .0120, .0014) + groove(q @ unit(ARM) - .020) + groove(q[..., 2] * .9 + q[..., 1] * .4, .0010) * (r < .009)


def paint_strap(p, u, v):
    edge = np.abs(np.cos(u * TAU)) ** .7 * .0125
    return [(np.ones_like(u), WEBBING), (seam(edge - .0088, .0008) & (np.mod(v * 110, 1) < .6), STITCH)], weave(edge, v * .62, .0030, .00050) + groove(edge - .0088, .0010, .0006)


def paint_pack(p, u, v):
    # Seen from behind, so to the right is to the mascot's own right
    x, y, z = -p[..., 0], p[..., 1] - PACK[1], p[..., 2] - PACK[2]
    back = z < -.018
    on_back = lambda d: np.where(back, d, 1)
    frame, lid = on_back(rounded(x, y, .0745, .0840)), on_back(.030 - y)
    pocket = on_back(rounded(x, y + .034, .0600, .0400))
    vents = on_back(np.min([rounded(x + .027, y + k, .0220, .0036) for k in (.018, .029, .040, .051)], 0))
    latch = on_back(rounded(np.abs(x) - .046, y - .029, .0085, .0135))
    catch = on_back(rounded(np.abs(x) - .046, y - .024, .0050, .0032))
    badge = on_back(np.hypot(x - .029, y + .034))
    ribs = np.where(~back & (z < .02), np.abs(np.mod(y + .006, .024) - .012), 1)
    ring = np.hypot((x - .029) * .92 + (y + .034) * .39, ((y + .034) * .92 - (x - .029) * .39) / .30)
    planet = badge < .0088
    band = (ring > .0122) & (ring < .0150) & ((y + .034) * .92 - (x - .029) * .39 < .0002)
    light = on_back(rounded(x - .055, y - .054, .0068, .0034))
    screws, dents = screw(np.abs(x) - .0620, np.abs(y) - .0715)
    screws &= back
    layers = [(np.ones_like(x), SHELL), (seam(frame, .0011), SEAM), (seam(lid, .0012) & (frame < 0), SEAM), (seam(pocket, .0011), SEAM), (vents < 0, INK),
              (badge < .0205, CREAM), (badge < .0190, SEAM), (planet, CORAL), (band & (badge < .0190), CREAM),
              (text("SOLAR-2", x + .010, y - .054, .0125) & back, CORAL), (latch < 0, STEEL), (light < .0014, INK), (light < 0, GLOW), (screws, STEEL)]
    relief = (plate(frame, .0030, .0030) + groove(frame) + (plate(lid, .0028, .0020) + groove(lid)) * (frame < 0) + plate(pocket, .0042, .0034) + groove(pocket)
              + plate(vents, -.0038, .0018) + plate(badge - .0205, .0009, .0010) + plate(latch, .0040, .0018) + plate(catch, -.0020, .0012)
              + groove(light - .0014) + dents * back + groove(ribs, .0032, .0026))
    return layers, relief


def paint_roll(p, u, v):
    x, r = p[..., 0], np.hypot(p[..., 1] - ROLL[1], p[..., 2] - ROLL[2])
    a = np.arctan2(p[..., 2] - ROLL[2], p[..., 1] - ROLL[1])
    end = np.abs(x) > .0775
    turns = np.where(end, np.mod(r / .0058 + a / TAU, 1) - .5, 1)
    belt = np.abs(np.abs(x) - .046) - .0075
    flap = np.where(end, 1, np.radians(np.degrees(a) + 118) * r)
    layers = [(np.ones_like(x), BLANKET), ((np.abs(x) > .066) & (np.abs(x) < .0705), CREAM), (seam(turns, .10), DARK), (seam(flap, .0010), DARK), (belt < 0, CORAL),
              ((belt < .0012) & (np.abs(a + math.pi * .55) < .22), STEEL)]
    return layers, weave(x, a * .026, .0046, .00050) * ~end + groove(turns, .22, .0016) + groove(flap, .0020, .0018) + plate(belt, .0018, .0014)


def paint_nozzle(p, u, v):
    y = p[..., 1]
    low = v < .6
    return ([(np.ones_like(y), STEEL), (seam(y - .008, .0020) & low, INK), (seam(y + .008, .0020) & low, INK), (v > .76, DARK), (v > .82, GLOW)],
            (groove(y - .008, .0028, .0020) + groove(y + .008, .0028, .0020)) * low)


def paint_sleeve(p, u, v):
    left = p[..., 0].mean() > 0
    q = p * np.array([1 if left else -1, 1, 1]) - ELBOW
    d, front, out = q @ FORE, q @ FRONT, q @ PALM
    panel = np.where(out > 0, rounded(front, d - .061, .0270, .0265), 1)
    layers = [(np.ones_like(d), SHELL), ((d > .098) & (d < .1075), CORAL), (seam(d - .1125, .0011), SEAM), (seam(d - .024, .0011), SEAM), (seam(panel, .0010), SEAM)]
    relief = groove(d - .1125) + groove(d - .024) + groove(panel) + plate(panel, .0018, .0024) + groove(d - .098, .0014, .0009) + groove(d - .1075, .0014, .0009)
    if left:
        # The badge of the travel agency
        badge = np.where(out > 0, np.hypot(front, d - .061), 1)
        tilt, lift = front * .92 - (d - .061) * .39, (d - .061) * .92 + front * .39
        ring = np.hypot(tilt, lift / .30)
        layers += [(badge < .0195, CORAL), (badge < .0175, SEAM), (badge < .0082, CREAM), ((ring > .0112) & (ring < .0140) & (lift > -.0002) & (badge < .0175), CORAL)]
        relief = relief + plate(badge - .0195, .0008, .0010) + groove(badge - .0185, .0010, .0007)
    else:
        bars = np.where(out > 0, np.min([rounded(front, d - .061 - k, .0135, .0030) for k in (-.010, 0, .010)], 0), 1)
        layers += [(bars < 0, INK)]
        relief = relief + plate(bars, -.0022, .0014)
    return layers, relief


def paint_finger(p, u, v):
    v = to_tip(v)
    return [(np.ones_like(u), SHELL), (np.abs(v - .42) < .022, SEAM)], groove(v - .42, .040, .0011)


def paint_palm(p, u, v):
    q = p * np.array([np.sign(p[..., 0].mean()), 1, 1]) - ELBOW
    back = np.where(q @ PALM > 0, rounded(q @ FRONT, q @ FORE - .176, .0200, .0165), 1)
    return [(np.ones_like(u), SHELL), (seam(back, .0009), SEAM)], groove(back) + plate(back, .0014, .0020)


def paint_scarf(p, u, v):
    return [(np.ones_like(u), CLOTH)], weave(v * .66, u * .17)


def paint_knot(p, u, v):
    return [(np.ones_like(u), CLOTH)], weave(u * .15, v * .09)


def paint_tail(p, u, v):
    return ([(np.ones_like(u), CLOTH), ((v > .80) & (v < .835), CREAM), ((v > .865) & (v < .90), CREAM)],
            weave(v * .40, np.cos(u * TAU) * .042) + groove(v - .965, .008, .0010))


def paint_fin(p, u, v):
    rib = np.where((v > .22) & (v < .80), np.abs(np.cos(u * TAU)) - .52, 1)
    tip = v - .84
    return [(np.ones_like(u), CORAL), (seam(rib, .035), SEAM), (seam(tip, .006), SEAM), (tip > .006, SHELL)], groove(rib, .06, .0012) + groove(tip, .010, .0012)


PACK = np.array([0, .282, -.172])
ROLL = np.array([0, .404, -.186])
ROLL_SHAPE = [(0, -.0800), (.0215, -.0795), (.0255, -.0760)] + [(.0261, x) for x in np.linspace(-.0700, .0700, 8)] + [(.0255, .0760), (.0215, .0795), (0, .0800)]

# name, function, columns, rows, wraps along v, poles (start, end), atlas rectangle (x, y, w, h in 1/64), paint, bone, shapes
PARTS = []


def add(name, f, nu, nv, rect, paint, bone, poles=(True, True), loop=False, shapes=None, screen=False, plain=False, turn=False):
    """turn lays the part on its side in the texture. bone is a name, or (from, to, share of the second along v)."""
    PARTS.append(dict(name=name, f=f, nu=nu, nv=nv, rect=rect, paint=paint if callable(paint) else flat(paint), bone=bone,
                      poles=poles, loop=loop, shapes=shapes or {}, screen=screen, plain=plain, turn=turn))


spots = iter(range(63, 39, -1))


def spot():
    """A place in the texture for a part of one colour."""
    return (63, next(spots), 1, 1)


OPEN = dict(poles=(False, False))
add("head", head, 48, 32, (0, 40, 40, 24), paint_head, "Head")
add("visor", visor, 44, 9, spot(), GLASS, "Head", poles=(True, False), screen=True, plain=True)
add("gasket", gasket, 56, 5, spot(), INK, "Head", plain=True, **OPEN)
for s, x in ((-1, 40), (1, 48)):
    add(f"ear{s}", ear(s), 24, 13, (x, 42, 8, 6), paint_ear, "Head", poles=(False, True))
add("foot", lathe([(.017, -.012), (.0165, .004), (.012, .010), (.0105, .018), (0, .019)], MAST_FOOT, axis=MAST), 10, 6, spot(), STEEL, "Head",
    poles=(False, True), plain=True)
top, orbit = ball(mast_line(0)[0](np.array(1.)), .0175), lathe(ORBIT, mast_line(0)[0](np.array(1.)), axis=RING_TILT)
add("mast", mast(), 7, 9, spot(), DARK, "Head", plain=True, shapes={k: mast(b) for k, b in BENDS.items()}, **OPEN)
add("tip", top, 16, 10, spot(), GLOW, "Head", plain=True, shapes={k: on_mast_top(top, b) for k, b in BENDS.items()})
add("orbit", orbit, 26, 6, spot(), CORAL, "Head", plain=True, shapes={k: on_mast_top(orbit, b) for k, b in BENDS.items()}, **OPEN)

add("neck", lathe(NECK, (0, 0, 0)), 20, 16, spot(), DARK, "Body", plain=True, **OPEN)
add("body", lathe(BODY, (0, 0, 0)), 44, 26, (0, 20, 36, 20), paint_body, "Body")
add("porthole", porthole, 28, 4, spot(), GLASS, "Body", poles=(True, False), plain=True)
add("bezel", belly_ring(BELLY_R + .002, .0052, .001), 6, 36, spot(), STEEL, "Body", loop=True, plain=True, **OPEN)
add("bellyglow", belly_ring(BELLY_R - .009, .0026, .0035), 4, 36, spot(), GLOW, "Body", loop=True, plain=True, **OPEN)
add("pack", box(PACK, (.088, .098, .050), 3.8), 28, 14, (40, 48, 22, 16), paint_pack, "Body")
add("roll", lathe(ROLL_SHAPE, ROLL, axis=(1, 0, 0), forward=(0, 0, 1)), 16, 13, (56, 42, 7, 6), paint_roll, "Body", turn=True)
add("nozzle", lathe(NOZZLE, (0, 0, 0)), 26, 18, (42, 34, 14, 6), paint_nozzle, "Body", poles=(False, True))
add("scarflow", scarf(.107, .468, -.006, .034, 0), 18, 36, (0, 13, 36, 7), paint_scarf, "Body", loop=True, turn=True, **OPEN)
add("scarftop", scarf(.093, .505, .007, .029, 2.1), 18, 34, (0, 6, 36, 7), paint_scarf, "Body", loop=True, turn=True, **OPEN)
add("tailA", scarf_tail(TAIL_A, .047, 0, 0), 18, 15, (36, 12, 15, 10), paint_tail, "Body", shapes={"ScarfSway": scarf_tail(TAIL_A, .047, 0, 1)}, **OPEN)
add("tailB", scarf_tail(TAIL_B, .039, 1.4, 0), 18, 15, (51, 12, 13, 10), paint_tail, "Body", shapes={"ScarfSway": scarf_tail(TAIL_B, .039, 1.4, 1)}, **OPEN)
add("knot", box((.030, .474, -.130), (.026, .032, .020), 2.5), 14, 8, (56, 34, 7, 6), paint_knot, "Body")
for i, a in enumerate((math.radians(50), math.radians(-50), math.pi)):
    add(f"fin{i}", fin(a), 16, 12, (42 + i * 7, 22, 7, 12), paint_fin, "Body", poles=(False, True))
for i, s in enumerate((1, -1)):
    bone, side = ("Arm_L", lambda f: f) if s > 0 else ("Arm_R", mirrored)
    add(f"strap{s}", side(strap), 8, 30, (36 + i * 3, 22, 3, 18), paint_strap, "Body", **OPEN)
    add(f"buckle{s}", side(buckle(.225, (.0165, .0095, .0062))), 12, 6, spot(), STEEL, "Body", plain=True)
    add(f"socket{s}", side(lathe(SOCKET, SOCKET_MIDDLE, axis=SOCKET_AXIS)), 28, 7, (40 + i * 11, 40, 11, 2), paint_socket, "Body", **OPEN)
    add(f"cavity{s}", side(lathe(CAVITY, SOCKET_MIDDLE, axis=SOCKET_AXIS)), 28, 2, spot(), INK, "Body", poles=(False, True), plain=True)
    add(f"hose{s}", side(hose), 14, 32, spot(), RUBBER, ("Body", bone.replace("Arm", "Shoulder"), hose_share), plain=True, **OPEN)
    add(f"cap{s}", side(lathe(CAP, SHOULDER, axis=ARM)), 18, 11, (44 + i * 14, 6, 6, 6), paint_cap, bone, poles=(True, False))
    add(f"joint{s}", side(lathe(JOINT, ELBOW, axis=ARM)), 12, 12, spot(), DARK, bone, plain=True, **OPEN)
    add(f"sleeve{s}", side(lathe(SLEEVE, ELBOW, axis=FORE)), 18, 12, (36 + i * 14, 0, 8, 12), paint_sleeve, bone, **OPEN)
    add(f"wrist{s}", side(lathe(WRIST, ELBOW, axis=FORE)), 10, 6, spot(), DARK, bone, plain=True, **OPEN)
    add(f"palm{s}", side(palm), 14, 8, (44 + i * 14, 0, 6, 6), paint_palm, bone)
    for k, f in enumerate(FINGERS):
        add(f"finger{k}{s}", side(f), 7, 11, (i * 18 + k * 3, 0, 3, 6), paint_finger, bone, poles=(False, True))

used = np.zeros((64, 64), int)
for part in PARTS:
    x, y, w, h = part["rect"]
    used[y:y + h, x:x + w] += 1
assert used.max() == 1, "two parts share a place in the texture"


# ----------------------------------------------------------------------------------------------- build

def uv_rect(part):
    x, y, w, h = (k / 64 for k in part["rect"])
    if part["plain"]:
        # Thin parts of one colour read one spot. Spread out, they would fall back to a coarse mip that mixes in their
        # neighbours: the metal ring on the belly then took the colour of the light next to it
        return x + w / 2 - 2 / SIZE, y + h / 2 - 2 / SIZE, 4 / SIZE, 4 / SIZE
    pad = 12 / SIZE
    return x + pad, y + pad, w - 2 * pad, h - 2 * pad


def to_blender(p, origin):
    return np.stack([p[..., 0] + origin[0], -p[..., 2] + origin[1], p[..., 1] + origin[2]], -1)


def build_mesh(parts, name, origin):
    verts, faces, uvs, bones, screens = [], [], [], [], []
    shapes = {}
    for part in parts:
        nu, nv = part["nu"], part["nv"]
        first, last = part["poles"]
        base = len(verts)
        rows = np.arange(nv if part["loop"] else nv + 1) / nv
        index, uv_at, sample_u, sample_v = {}, {}, [], []
        for j, v in enumerate(rows):
            pole = (j == 0 and first) or (j == nv and last and not part["loop"])
            for i in range(1 if pole else nu):
                index[(i, j)] = base + len(sample_u)
                sample_u.append(i / nu)
                sample_v.append(v)
            if pole:
                for i in range(1, nu):
                    index[(i, j)] = index[(0, j)]
        su, sv = np.array(sample_u), np.array(sample_v)
        # Rows are spread evenly in v. A pole samples the function at any u
        points = part["f"](su, sv)
        assert np.isfinite(points).all(), part["name"]
        verts.extend(points)
        for key, f in part["shapes"].items():
            shapes.setdefault(key, []).append((base, f(su, sv)))
        names = part["bone"] if isinstance(part["bone"], tuple) else (part["bone"], part["bone"], np.zeros_like)
        share = names[2](sv)
        bones.extend(zip([names[0]] * len(su), 1 - share, [names[1]] * len(su), share))
        screens.extend(screen(points) if part["screen"] else np.full((len(su), 2), -1000.))
        x0, y0, w, h = uv_rect(part)
        local = []
        for j in range(nv):
            for i in range(nu):
                corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                ids = [index[(a % nu, b % nv if part["loop"] else b)] for a, b in corners]
                coords = [(x0 + w * b / nv, y0 + h * a / nu) if part["turn"] else (x0 + w * a / nu, y0 + h * b / nv) for a, b in corners]
                if ids[0] == ids[1]:
                    ids, coords = ids[1:], [tuple((a + b) / 2 for a, b in zip(coords[0], coords[1]))] + coords[2:]
                elif ids[2] == ids[3]:
                    ids, coords = ids[:3], coords[:2] + [tuple((a + b) / 2 for a, b in zip(coords[2], coords[3]))]
                local.append((ids, coords))
        # Face outwards: away from the middle of a closed part, forwards for a flat patch
        p = np.array(verts)
        total = 0
        middle = HEAD if part["name"] in ("visor", "gasket") else np.array([0, BELLY_Y, 0]) if part["name"].startswith(("porthole", "cavity")) else points.mean(0)
        for ids, _ in local:
            a, b, c = p[ids[0]], p[ids[1]], p[ids[2]]
            total += np.dot(np.cross(b - a, c - a), a - middle)
        # to_blender turns the axes without mirroring
        for ids, coords in local:
            faces.append(ids if total > 0 else ids[::-1])
            uvs.extend(coords if total > 0 else coords[::-1])
    positions = to_blender(np.array(verts), origin)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(positions.tolist(), [], faces)
    mesh.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uvs).ravel())
    # The second coordinates tell the shader where a point is on the face, in LEDs. The rest of the robot is far outside
    mesh.uv_layers.new(name="Screen").data.foreach_set("uv", np.array(screens)[[i for face in faces for i in face]].ravel())
    mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for bone in dict.fromkeys(name for a, _, b, _ in bones for name in (a, b)):
        group = obj.vertex_groups.new(name=bone)
        for i, (a, of_a, b, of_b) in enumerate(bones):
            weight = of_a * (a == bone) + of_b * (b == bone)
            if weight > 0:
                group.add([i], float(weight), "REPLACE")
    if shapes:
        obj.shape_key_add(name="Basis")
        for key in SHAPES:
            moved = positions.copy()
            for start, points in shapes.get(key, []):
                moved[start:start + len(points)] = to_blender(points, origin)
            obj.shape_key_add(name=key).data.foreach_set("co", moved.ravel())
    return obj


def blur(a, passes=3):
    """Takes out the noise of the bake. Texture compression would carry it over to the smoothness."""
    for _ in range(passes):
        for axis in (0, 1):
            p = np.pad(a, [(2, 2) if k == axis else (0, 0) for k in (0, 1)], mode="edge")
            a = sum(np.roll(p, k, axis) * f for k, f in ((-2, .1), (-1, .2), (0, .4), (1, .2), (2, .1)))
            a = a[2:-2] if axis == 0 else a[:, 2:-2]
    return a


def bake_occlusion(origin):
    """Soft contact shadows. Limbs that move are baked apart, or their shadow would stay behind."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = AO_SAMPLES
    scene.world = bpy.data.worlds.new("World")
    scene.world.light_settings.distance = .10
    result = np.ones((AO_SIZE, AO_SIZE))
    arms = [p for p in PARTS if p["bone"] in ("Arm_L", "Arm_R")]
    for i, group in enumerate(([p for p in PARTS if p not in arms], arms)):
        obj = build_mesh([dict(p, shapes={}) for p in group], f"ao{i}", origin)
        obj.data.uv_layers.active_index = 0
        image = bpy.data.images.new(f"ao{i}", AO_SIZE, AO_SIZE, float_buffer=True)
        image.generated_color = (1, 1, 1, 1)
        material = bpy.data.materials.new(f"ao{i}")
        material.use_nodes = True
        node = material.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        material.node_tree.nodes.active = node
        obj.data.materials.append(material)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.bake(type="AO", margin=16)
        pixels = np.array(image.pixels[:]).reshape(AO_SIZE, AO_SIZE, 4)[..., 0]
        for part in group:
            x, y, w, h = (int(k * AO_SIZE / 64) for k in part["rect"])
            shade = blur(pixels[y:y + h, x:x + w])
            # The head comes off in some clips, so only a hint of the shadow between head and scarf
            result[y:y + h, x:x + w] = 1 if part["plain"] else .75 + .25 * shade if part["name"] == "head" else shade
        bpy.data.objects.remove(obj)
    return result.repeat(SIZE // AO_SIZE, 0).repeat(SIZE // AO_SIZE, 1)


def on_facets(part, u, v):
    """The position on the flat faces of the mesh. The exact shape would put a wobble in every painted edge."""
    nu, nv = part["nu"], part["nv"]
    gu, gv = np.meshgrid(np.arange(nu + 1) / nu, np.arange(nv + 1) / nv)
    grid = part["f"](gu, gv)
    x, y = u * nu, v * nv
    i, j = np.minimum(x.astype(int), nu - 1), np.minimum(y.astype(int), nv - 1)
    a, b = (x - i)[..., None], (y - j)[..., None]
    return ((grid[j, i] * (1 - a) + grid[j, i + 1] * a) * (1 - b) + (grid[j + 1, i] * (1 - a) + grid[j + 1, i + 1] * a) * b)


def save(name, rgb):
    image = bpy.data.images.new(name, rgb.shape[1], rgb.shape[0], alpha=rgb.shape[2] == 4)
    image.colorspace_settings.name = "Non-Color"
    rgba = np.ones((*rgb.shape[:2], 4), np.float32)
    rgba[..., :rgb.shape[2]] = rgb
    image.pixels.foreach_set(rgba.ravel())
    image.filepath_raw = os.path.join(ART, "Textures", name + ".png")
    image.file_format = "PNG"
    image.save()


def texture_grid(part, k):
    """u and v for k x k samples in every pixel of the part."""
    x, y, w, h = (int(q * SIZE / 64) for q in part["rect"])
    x0, y0, uw, uh = uv_rect(part)
    px = np.clip(((np.arange(w * k) + .5) / k / SIZE + x / SIZE - x0) / uw, 0, 1)
    py = np.clip(((np.arange(h * k) + .5) / k / SIZE + y / SIZE - y0) / uh, 0, 1)
    if part["turn"]:
        v, u = np.meshgrid(px, py)
    else:
        u, v = np.meshgrid(px, py)
    return (slice(y, y + h), slice(x, x + w)), u, v, lambda a: a.reshape(h, k, w, k, -1).mean((1, 3))


def paint(occlusion):
    """Colour, and a mask with occlusion, smoothness, glow and metal in R, G, B and A. 3 x 3 samples per pixel.
    And a normal map: the relief is a height in metres, its slope over the real surface gives the direction."""
    color, mask, normal = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE, 4)), np.zeros((SIZE, SIZE, 3))
    color[:] = SHELL[0]
    normal[..., 2] = 1
    for part in PARTS:
        place, u, v, shrink = texture_grid(part, 3)
        c, m = np.zeros((*u.shape, 3)), np.zeros((*u.shape, 3))
        layers, relief = part["paint"](on_facets(part, u, v), u, v)
        for where, (rgb, *surface) in layers:
            where = np.asarray(where, bool)
            c[where], m[where] = rgb, surface
        color[place], mask[(*place, slice(1, 4))] = shrink(c), shrink(m)
        if part["plain"] or np.ndim(relief) == 0:
            continue
        surface = part["f"](u, v)
        slope = []
        for axis in (1, 0):
            step = np.linalg.norm(np.gradient(surface, axis=axis), axis=-1)
            # Near a pole a pixel is so small that every slope would become a cliff
            slope.append(np.gradient(relief, axis=axis) / np.maximum(step, 6e-5))
        n = unit(np.stack([-np.clip(slope[0], -1.6, 1.6), -np.clip(slope[1], -1.6, 1.6), np.ones_like(relief)], -1))
        normal[place] = unit(shrink(n))
    mask[..., 0] = np.clip(occlusion, 0, 1)
    save("Mascot_BaseColor", color)
    save("Mascot_Mask", mask)
    save("Mascot_Normal", normal * .5 + .5)


# The icons say what a tap on the mascot does. Lines through points, in LEDs from the middle of the 28 x 28 LEDs
ICONS = {
    "Land": dict(lines=[[(0, 10), (0, -2)], [(-5.5, 3), (0, -2.5), (5.5, 3)]], ground=True),
    "Launch": dict(lines=[[(0, -3), (0, 9)], [(-5.5, 4), (0, 9.5), (5.5, 4)]], ground=True, stars=[(-9, 7), (9.5, 4), (-7.5, -1)]),
    "Next": dict(lines=[[(-8, 0), (7, 0)], [(2, 6), (8, 0), (2, -6)]]),
    "Talk": dict(lines=[[(-7, 9), (7, 9), (9.5, 6.5), (9.5, -1.5), (7, -4), (0, -4), (-5, -9.5), (-5, -4), (-7, -4), (-9.5, -1.5), (-9.5, 6.5), (-7, 9)],
                        [(-4.6, 2.5), (-4.5, 2.5)], [(-.05, 2.5), (.05, 2.5)], [(4.5, 2.5), (4.6, 2.5)]]),
    "Heart": dict(lines=[[(0, -8.5), (-8.2, .4), (-9, 3.6), (-7.4, 7), (-4.4, 7.6), (-1.4, 6), (0, 3.6), (1.4, 6), (4.4, 7.6), (7.4, 7), (9, 3.6), (8.2, .4), (0, -8.5)],
                         [(0, -5.6), (-5.9, .9), (-6.3, 3.6), (-4.4, 4.9), (-2.4, 3.4), (0, .2), (2.4, 3.4), (4.4, 4.9), (6.3, 3.6), (5.9, .9), (0, -5.6)],
                         [(-6.4, 4.9), (-3.6, 5.6)], [(3.6, 5.6), (6.4, 4.9)], [(-3.6, 1.8), (0, -2.4), (3.6, 1.8)]]),
}


def icon(name, lines, ground=False, stars=(), size=256, k=4):
    """White on transparent. Alpha is how bright an LED is: the arrow is full, the ground under it is dim."""
    g = ((np.arange(size * k) + .5) / (size * k) - .5) * 28
    x, y = np.meshgrid(g, g)
    a = np.zeros_like(x)
    if ground:
        height = np.hypot(x, y + 31) - 24
        a = np.where(height < 0, .22, a)
        a = np.where(np.abs(height) < .8, .62, a)
    for star in stars:
        a = np.where(np.hypot(x - star[0], y - star[1]) < .9, .8, a)
    for line in lines:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
            a = np.where(np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)) < 1.55, 1, a)
    # The ground ends before the light ring
    a = np.where(np.hypot(x, y) < 14.4, a, 0)
    a = a.reshape(size, k, size, k).mean((1, 3))
    save("Mascot_Icon_" + name, np.dstack([np.ones_like(a)] * 3 + [a]))


def icon_mesh(origin, half=.072, n=8):
    """The square that shows the belly icon. It follows the glass, with its origin in the middle of the body."""
    def f(u, v):
        x, y = (np.asarray(u) - .5) * 2 * half, BELLY_Y + (np.asarray(v) - .5) * 2 * half
        return vec(x, y - BELLY_Y, body_front(x, y) + .002 + .005 * (1 - (x * x + (y - BELLY_Y) ** 2) / BELLY_R ** 2) + .0012)
    u, v = (g.ravel() for g in np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n))
    faces = [[j * (n + 1) + i + k for k in (0, 1, n + 2, n + 1)] for j in range(n) for i in range(n)]
    mesh = bpy.data.meshes.new("Mascot_Icon")
    mesh.from_pydata(to_blender(f(u, v), origin).tolist(), [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    layer.data.foreach_set("uv", np.array([(u[i], v[i]) for face in faces for i in face]).ravel())
    mesh.shade_smooth()
    obj = bpy.data.objects.new("Mascot_Icon", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def export(name, objects, **options):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(ART, "Models", name + ".fbx"), use_selection=True, bake_anim=False,
                             mesh_smooth_type="OFF", **options)


def add_shoulder_bones(armature):
    """The hose hangs between two bones of its own: Socket stays in the body, Shoulder follows the arm but does not turn along.
    With the arm bone itself, the hose would be wrung out as soon as the arm turns."""
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode="EDIT")
    bones = armature.data.edit_bones
    for side in "LR":
        arm = bones["Arm_" + side]
        out = Vector(to_blender(SOCKET_AXIS, (0, 0, 0)))
        out.x = math.copysign(out.x, arm.head.x)
        scale = armature.matrix_world.to_scale().x
        socket, shoulder = bones.new("Socket_" + side), bones.new("Shoulder_" + side)
        socket.head, shoulder.head = arm.head - out * .038 / scale, arm.head
        socket.tail, shoulder.tail = socket.head + out * .02 / scale, shoulder.head + out * .02 / scale
        socket.parent, shoulder.parent = bones["Body"], socket
    bpy.ops.object.mode_set(mode="OBJECT")


def main():
    for d in ("Models", "Textures"):
        os.makedirs(os.path.join(ART, d), exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=SKELETON)
    armature = bpy.data.objects["Armature"]
    # The same mesh space and bones as the old mesh, so the new one fits the prefabs without any other change
    space = bpy.data.objects["Retrobot"].matrix_world.copy()
    add_shoulder_bones(armature)
    for bone in armature.data.bones:
        bone.use_deform = not bone.name.endswith("_end")
    for o in [o for o in bpy.data.objects if o != armature]:
        bpy.data.objects.remove(o)
    origin = tuple(armature.location)

    paint(bake_occlusion(origin))
    for name, drawing in ICONS.items():
        icon(name, **drawing)

    obj = build_mesh(PARTS, "Mascot", origin)
    obj.data.materials.append(bpy.data.materials.new("Mascot"))
    obj.data.transform(space.inverted(), shape_keys=True)
    obj.parent = armature
    obj.matrix_world = space
    obj.modifiers.new("Armature", "ARMATURE").object = armature
    triangles = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print("MASCOT vertices", len(obj.data.vertices), "triangles", triangles)
    export("Mascot", (armature, obj), add_leaf_bones=False, use_armature_deform_only=True)
    export("Mascot_Icon", [icon_mesh((0, 0, 0))], bake_space_transform=True)


main()
