"""What the characters share: colours, ways to paint, the eye with its shutters, dishes, gold foil, solar wings, booms, the badge and wear.

Everything is built as if it stands at zero, and a Place puts it on the character, tilted or not."""
import os
import sys

import numpy as np

from robotkit import *
from robotkit import tube as plain_tube

V = lambda *a: np.array(a, float)
AHEAD = V(0, 0, 1)

# sRGB colour, smoothness, glow, metal
WHITE = ((.900, .885, .850), .40, 0, 0)
PALE = ((.735, .725, .700), .32, 0, 0)
GREY = ((.430, .435, .445), .34, 0, 0)
DARK = ((.135, .140, .155), .40, 0, 0)
CABLE = ((.095, .098, .110), .25, 0, 0)
BLACK = ((.030, .032, .040), .50, 0, 0)
ALU = ((.700, .695, .690), .50, 0, 1)
STEEL = ((.440, .435, .430), .42, 0, 1)
GOLD = ((.900, .610, .260), .62, 0, 1)
COPPER = ((.800, .440, .260), .52, 0, 1)
TITAN = ((.735, .715, .685), .50, 0, .62)
GLASS = ((.270, .265, .320), .97, 0, 1)
COAT = ((.350, .270, .450), .97, 0, 1)
TEAL = ((.071, .271, .290), .86, 0, 0)
SAND = ((.965, .867, .690), .80, 0, 0)
CORAL = ((.941, .541, .365), .84, 0, 0)
RUST = ((.561, .176, .106), .84, 0, 0)
PLAIN = dict(alu=ALU, dark=DARK, gold=GOLD, cable=CABLE, white=WHITE, steel=STEEL, copper=COPPER, titan=TITAN, grey=GREY)


def glow(amount):
    return ((.02, .02, .02), .9, amount, 0)


def shade(material, factor, smoothness=None):
    """The same material, lighter or darker."""
    rgb, smoothness_, *rest = material
    return (tuple(min(c * factor, 1) for c in rgb), smoothness if smoothness is not None else smoothness_, *rest)


def everywhere(u):
    return np.ones(u.shape, bool)


def tube(path, radius, reference=None):
    """A tube that does not pinch: it takes the direction that its path never follows to count its round from."""
    if reference is None:
        t = np.linspace(.01, .99, 60)
        way = unit(path(t + .01) - path(t - .01))
        reference = min(np.eye(3), key=lambda e: np.abs(way @ e).max() + .001 * e[0])
    return plain_tube(path, radius, tuple(reference))


# ------------------------------------------------------------------------------------------------ paint tools

def faces(half, **sides):
    """Paints a box round zero face by face. Every side gets (a, b): to the right and up for somebody who looks at that side."""
    half = V(*half)
    base = sides.pop("base", WHITE)
    def paint(q, u, v):
        d = np.abs(q) / half
        most = d.argmax(-1)
        layers, relief = [(np.ones(most.shape, bool), base)], np.zeros(most.shape)
        views = dict(front=(2, 1, q[..., 0], q[..., 1]), back=(2, -1, -q[..., 0], q[..., 1]), left=(0, 1, -q[..., 2], q[..., 1]),
                     right=(0, -1, q[..., 2], q[..., 1]), top=(1, 1, q[..., 0], -q[..., 2]), under=(1, -1, q[..., 0], q[..., 2]))
        for name, draw in sides.items():
            for side in dict(sides=("left", "right"), round=("left", "right", "front", "back"), flat=("top", "under")).get(name, (name,)):
                axis, sign, a, b = views[side]
                here = (most == axis) & (q[..., axis] * sign > 0)
                more, height = draw(a, b)
                layers += [(here & w, m) for w, m in more]
                relief = np.where(here, height, relief)
        return layers, relief
    return paint


def bands(*rows, base=WHITE, grooves=(), ribs=None):
    """For turned parts: (from v, to v, material), grooves at some v, and ribs = (from, to, count) around it."""
    def paint(p, u, v):
        layers, relief = [(everywhere(u), base)], np.zeros(u.shape)
        for a, b, material in rows:
            layers.append(((v >= a) & (v < b), material))
        for at in grooves:
            relief = relief + groove(v - at, .012, .0025)
        if ribs:
            a, b, count = ribs
            relief = relief + .0018 * np.cos(u * TAU * count) * smooth(v, a - .01, a + .01) * smooth(-v, -b - .01, -b + .01)
        return layers, relief
    return paint


def rod(base=WHITE, clamps=(), ends=.07, end=DARK):
    """A tube with metal ends and clamps around it."""
    def paint(p, u, v):
        layers = [(everywhere(u), base), ((v < ends) | (v > 1 - ends), end)]
        relief = plate(np.abs(v - .5) - .5 + ends, -.0015, .006)
        for at in clamps:
            layers.append((np.abs(v - at) < .022, DARK))
            relief = relief + plate(np.abs(v - at) - .022, .002, .005)
        return layers, relief
    paint.wear = .35                                                                # a thin rod is all edge, and would lose all its paint
    return paint


def panel(w, h, bolts=.0052, base=(), inset=.010):
    """A cover with a seam and a screw in every corner, for faces()."""
    def draw(a, b):
        where, heads = screws(a, b, [(i * (w - inset), j * (h - inset)) for i in (-1, 1) for j in (-1, 1)], bolts)
        edge = rect(a, b, w, h, .012)
        return [*base, (where, ALU)], plate(edge, .0020) + groove(edge - .003, .0026, .003) + heads
    return draw


def shutters(a, b, w, h, step=.018, turn=False):
    """Slats that open and close to stay warm or cool, as on the real ones. Returns layers and relief."""
    inside = rect(a, b, w, h, .006)
    x = np.mod((a if turn else b) + h, step) / step
    return ([(inside < .004, DARK), ((inside < 0) & (x < .80), ALU)],
            plate(inside - .004, -.0020) + np.where(inside < 0, .0042 * x, 0))


def crinkle(p, size=.055, depth=.0045, seed=0):
    """The folds of thin foil: soft noise with sharp creases."""
    a, b = noise(p, size, 2, seed), noise(p, size * .42, 2, seed + 3)
    return depth * (np.abs(a * 2 - 1) * 1.7 + np.abs(b * 2 - 1) * .8)


def foil(p, light=((.990, .790, .420), .62, 0, .80), middle=((.930, .670, .310), .58, 0, .80), deep=((.800, .520, .210), .54, 0, .80), size=.055, depth=.0045, seed=0):
    """Gold blanket. Returns layers and relief."""
    folds = crinkle(p, size, depth, seed)
    tone = noise(p, size * 1.4, 3, seed + 9)
    mix = lambda a, b, t: (tuple(x + (y - x) * t for x, y in zip(a[0], b[0])), *(x + (y - x) * t for x, y in zip(a[1:], b[1:])))
    layers = [(np.ones(folds.shape, bool), deep)]
    for i in range(1, 13):
        t = i / 12
        layers.append((tone > .34 + .32 * t, mix(deep, middle, t * 2) if t < .5 else mix(middle, light, t * 2 - 1)))
    return layers, folds


SILVER = dict(light=((.900, .890, .870), .62, 0, .75), middle=((.790, .785, .775), .56, 0, .75), deep=((.660, .655, .650), .50, 0, .75))
NIGHT = dict(light=((.200, .200, .215), .58, 0, .5), middle=((.120, .122, .135), .52, 0, .5), deep=((.070, .072, .084), .48, 0, .5))


def cells(a, b, w, h, nx, ny, color=((.085, .110, .270), .80, 0, .45)):
    """A field of solar cells. Returns layers and relief."""
    x, y = (a + w) / (2 * w) * nx, (b + h) / (2 * h) * ny
    inside = (np.abs(a) < w) & (np.abs(b) < h)
    i, j = np.floor(x), np.floor(y)
    lot = np.mod(np.sin(i * 12.99 + j * 78.2) * 43758.5, 1)
    edge = np.minimum(np.minimum(np.mod(x, 1), 1 - np.mod(x, 1)) * 2 * w / nx, np.minimum(np.mod(y, 1), 1 - np.mod(y, 1)) * 2 * h / ny)
    fine = np.abs(np.mod(x * 3, 1) - .5) * 2 * w / nx / 3
    silver = ((.62, .63, .67), .55, 0, .9)
    layers = [(inside, color), (inside & (lot > .62), shade(color, 1.30)), (inside & (lot < .28), shade(color, .74)),
              (inside & (fine < .0006), shade(color, 1.9)), (inside & (edge < .0013), silver)]
    return layers, np.where(inside, -.0012 * smooth(-edge, -.0032, -.0006), 0)


# ------------------------------------------------------------------------------------------------ shapes

def like_shape(g, f):
    for name in ("rows", "columns", "poles", "open"):
        if hasattr(f, name):
            setattr(g, name, getattr(f, name))
    return g


def corners(sides, R, turn=.5):
    """The corners of a drum. turn = .5 puts a flat side to the front when the sides divide by four, 0 when it has six."""
    return [(math.cos((i + turn) * TAU / sides) * R, math.sin((i + turn) * TAU / sides) * R) for i in range(sides)]


def drum(sides, R, H, side, ends, turn=.5):
    """Paints a drum with flat sides. side(n, x, y) and ends(p, d) return layers and relief: n counts the sides from its own left
    over the front, x and y run over that side, d is the distance to the middle as the sides see it."""
    def paint(p, u, v):
        a, r = np.arctan2(p[..., 2], p[..., 0]) / TAU * sides + .5 - turn, np.hypot(p[..., 0], p[..., 2])
        n = np.floor(a + .5)
        d = r * np.cos((a - n) * TAU / sides)
        here = (d > R * math.cos(math.pi / sides) * .985) & (np.abs(p[..., 1]) < H - .003)
        layers, relief = ends(p, d)
        more, height = side(np.mod(n, sides).astype(int), -r * np.sin((a - n) * TAU / sides), p[..., 1])
        return layers + [(here & w, m) for w, m in more], np.where(here, height, relief)
    return paint


def choose(n, table, x, y, other):
    """Another drawing on every side of a drum: table = {numbers: draw(x, y)}."""
    layers, relief = other(x, y)
    for numbers, draw in table.items():
        here = np.isin(n, numbers)
        more, height = draw(x, y)
        layers, relief = [(w & ~here, m) for w, m in layers] + [(w & here, m) for w, m in more], np.where(here, height, relief)
    return layers, relief


def puffed(f, middle, amount=.010, size=.10, seed=0):
    """Foil lies loosely around what it covers."""
    middle = V(*middle)
    def g(u, v):
        p = f(u, v)
        return p + unit(p - middle) * ((noise(p, size, 2, seed) - .35) * 2 * amount)[..., None]
    return like_shape(g, f)


def ball(radius, pupil=0.0, iris=0.0):
    """The rows slide over the same ball, so the pupil can grow without another texture."""
    rows = V(0, 23, 37, 112)
    def f(u, v):
        t = np.radians(np.interp(v * 112, rows, rows + V(0, pupil, iris, 0)))
        return vec(np.sin(t) * np.cos(u * TAU), np.sin(t) * np.sin(u * TAU), np.cos(t)) * radius
    f.rows = V(0, 8, 16, 23, 28, 32.5, 37, 43, 52, 63, 76, 92, 112) / 112
    f.poles = (True, False)
    return f


def pin(a, b, radius, end=None):
    """A straight rod with round ends."""
    a, b = V(*a), V(*b)
    length, end = np.linalg.norm(b - a), radius if end is None else end
    way = unit(b - a)
    return lathe([(0, length), (end * .7, length - end * .25), (end, length - end), (radius, radius), (radius * .7, radius * .25), (0, 0)], a, way,
                 (0, 0, 1) if abs(way[2]) < .9 else (0, 1, 0))


def polyline(*points):
    points = np.array(points, float)
    marks = np.linspace(0, 1, len(points))
    path = lambda t: np.stack([np.interp(t, marks, points[:, i]) for i in range(3)], -1)
    path.rows = marks
    return path


# ------------------------------------------------------------------------------------------------ painted parts of the eye and the badge

def paint_eye(p, u, v):
    t, a = v * 112, u * TAU
    ring = (t > 23) & (t < 37)
    # Thin fibres that run outwards, bright at the pupil and deep at the edge
    fibre = .5 + .22 * np.sin(a * 37 + 1.6 * np.sin(a * 5)) + .16 * np.sin(a * 71 + 2.1 * np.sin(a * 9) + t * .15)
    bright = np.interp(t, [23, 24, 26, 31, 35.5, 37], [.35, .80, .74, .46, .22, .08]) * (.62 + .76 * fibre)
    bright = np.where(np.abs(t - 30.2 - 1.1 * np.sin(a * 37)) < .5, bright * 1.12, bright)
    layers = [(everywhere(u), COAT), (t < 23, GLASS), ((t > 11.4) & (t < 12.4), COAT)]
    for level in np.linspace(.04, 1, 40):
        layers.append((ring & (bright > level), glow(level)))
    return layers + [((t > 37.6) & (t < 39.4), DARK), ((t > 54) & (t < 55.2), DARK), (t < 1.4, glow(.5))], 0


def paint_lid(color=WHITE, slots=False):
    def paint(p, u, v):
        edge = np.abs(v - .5)
        where, heads = screws((u - .5) * .26, edge * .36, [(x, .055) for x in (-.075, -.025, .025, .075)], .0040)
        layers = [(everywhere(u), color), (edge < .045, DARK), (v > .5, DARK), (where & (v < .5), ALU)]
        relief = groove(edge - .075, .010, .002) + heads
        if slots:
            slot = rect(np.mod((u - .5) * 13, 1) - .5, (edge - .235) * 6, .22, .36, .20)
            layers.append(((slot < 0) & (v < .5) & (np.abs(u - .5) < .27), BLACK))
            relief = relief + plate(slot * .03, -.002, .0012) * (np.abs(u - .5) < .27)
        return layers, relief
    return paint


def planet_art(name, a, b):
    """The planet in the middle of the badge. Returns layers, and the distance to its edge."""
    r = np.hypot(a, b)
    disc = r - .0215
    on = disc < 0
    c = lambda r, g, b: ((r, g, b), .84, 0, 0)
    stripe = lambda y, w, lean=.16, wave=0: np.abs(b - y - a * lean - wave * np.sin(a * 260)) < w
    ring = lambda flat, big, lean=.35: np.hypot((a + b * lean) / big, (b - a * lean) / (big * flat)) - 1
    if name == "Mercury":
        holes = [(-.008, .007, .0052), (.009, .010, .0030), (.006, -.007, .0060), (-.011, -.007, .0030), (-.002, -.015, .0024), (.015, .001, .0022)]
        dark = np.min([np.hypot(a - x, b - y) - s for x, y, s in holes], 0) < 0
        return [(on, c(.804, .741, .651)), (on & dark, c(.500, .455, .395))], disc
    if name == "Venus":
        return [(on, c(.953, .690, .341)), (on & (stripe(.011, .0026, .2, .0016) | stripe(-.003, .0030, .2, .0020) | stripe(-.014, .0018, .2, .0014)), c(.735, .400, .130)),
                (on & stripe(.004, .0011, .2, .0016), c(.985, .860, .620))], disc
    if name == "Earth":
        land = np.min([np.hypot((a - x) / s, (b - y) / t) - 1 for x, y, s, t in ((-.010, .006, .0085, .0065), (-.004, -.008, .0048, .0078), (.013, .008, .0080, .0050), (.014, -.009, .0040, .0036))], 0) < 0
        return [(on, c(.240, .520, .740)), (on & land, c(.420, .640, .340)), (on & (b > .0172), c(.96, .96, .94)), (on & (stripe(-.0010, .0013, .22) & (a < .006) | stripe(.0135, .0010, .1) & (a > -.004)), c(.96, .96, .94))], disc
    if name == "Jupiter":
        spot = np.hypot((a - .007) / 1.7, b + .0085) - .0040
        return [(on, c(.937, .812, .624)), (on & (stripe(.0125, .0021, .06) | stripe(.0035, .0032, .06) | stripe(-.0085, .0030, .06) | stripe(-.0175, .0014, .06)), c(.690, .400, .240)),
                (on & (spot < .0014), c(.965, .867, .690)), (on & (spot < 0), CORAL)], disc
    if name == "Saturn":
        disc = np.hypot(a, b) - .0165
        wide, thin = ring(.30, .0345), ring(.30, .0245)
        band = (wide < 0) & (thin > 0) & ((disc > 0) | (b - a * .35 < 0))
        return [(disc < 0, c(.941, .820, .560)), ((disc < 0) & (stripe(.006, .0020, .35) | stripe(.0125, .0012, .35)), c(.760, .580, .310)), (band, SAND), (band & (np.abs(ring(.30, .0295)) < .035), TEAL)], disc
    # Voyager 2 went to both, so there are two on its badge
    x, y = -.0125, .0075
    one = np.hypot(a - x, b - y) - .0135
    lean = (a - x) * 1.0 + (b - y) * .22, (b - y) - (a - x) * .22
    hoop = np.hypot(lean[0] / .0058, lean[1] / .0215)
    hoop = (hoop < 1) & (hoop > .80) & ((one > 0) | (lean[0] > 0))
    two = np.hypot(a - .0140, b + .0110) - .0135
    blue = lambda q: np.abs(b + .0110 - q - (a - .014) * .2)
    return [(one < 0, c(.663, .867, .878)), (hoop, SAND), (two < 0, c(.250, .440, .800)), ((two < 0) & ((blue(.0045) < .0011) | ((blue(-.0050) < .0013) & (a < .018))), c(.92, .95, .97)),
            ((two < 0) & (np.hypot((a - .0165) / 1.6, b + .0110) < .0026), c(.120, .220, .520))], np.minimum(one, two)


# ------------------------------------------------------------------------------------------------ places

class Place:
    """A spot on the character with its own directions. What is added here is built as if it stands at zero."""

    def __init__(self, cast, center=(0, 0, 0), axes=np.eye(3)):
        self.cast, self.center, self.axes = cast, V(*center), np.array(axes, float)

    def point(self, *p):
        return self.center + V(*p) @ self.axes

    def way(self, *d):
        return V(*d) @ self.axes

    def at(self, center, axes=np.eye(3)):
        return Place(self.cast, self.point(*center), np.array(axes, float) @ self.axes)

    def shape(self, f):
        return like_shape(lambda u, v: self.center + f(u, v) @ self.axes, f)

    def add(self, name, f, nu, nv, paint, bone, plain=False, inside=None, shapes=None, **more):
        size = (self.axes[0] ** 2).sum()                                            # a Place may also be larger or smaller
        inner = paint if plain else lambda p, u, v: paint((p - self.center) @ self.axes.T / size, u, v)
        more.setdefault("wear", getattr(paint, "wear", 1.0))
        self.cast.add(name, self.shape(f), nu, nv, inner, bone, plain=plain, inside=None if inside is None else self.point(*inside),
                      shapes={key: self.shape(s) for key, s in (shapes or {}).items()}, **more)

    def box(self, name, half, paint, bone, radius=.012, bevel=.007, arc=2, **more):
        self.add(name, box((0, 0, 0), half, radius, bevel, arc=arc), None, None, paint, bone, **more)

    # -------------------------------------------------------------------------------------------- parts of the family

    def eye(self, R, head, name="", lid=WHITE, slots=False, across=87, columns=48, open_=(165, 40), under=(-165, -50), detail=2.8, first=""):
        """A ball that looks around, with a pupil that grows and two shutters of metal. first = the eye whose texture it shares."""
        k = self.cast
        for bone in ("Eye", "LidTop", "LidBottom"):
            k.bone(bone + name, self.center, head)
        share = lambda part: None if name == first else part + first
        self.add("eye" + name, ball(R), columns, None, paint_eye, "Eye" + name, shapes={"PupilWide": ball(R, 8, 6), "PupilSmall": ball(R, -11, -7)},
                 inside=(0, 0, 0), wear=0, detail=detail, like=share("eye"))
        self.add("lid top" + name, shell((0, 0, 0), R * 1.023, across, open_, R * .064), 22, 9, paint_lid(lid, slots), "LidTop" + name, inside=(0, 0, 0), wear=.6, detail=1.5, like=share("lid top"))
        self.add("lid bottom" + name, shell((0, 0, 0), R * 1.023, across, under, R * .064), 22, 9, paint_lid(lid), "LidBottom" + name, inside=(0, 0, 0), wear=.6, detail=1.3, like=share("lid bottom"))

    def badge(self, planet, bone, size=.050):
        """The sign that everybody wears who works together with the travel agency."""
        s = size / .050
        def paint(p, u, v):
            a, b = p[..., 0] / s, p[..., 1] / s
            r = np.hypot(a, b)
            star = lambda x, y, q: np.abs(a - x) ** .6 + np.abs(b - y) ** .6 < q ** .6
            art, edge = planet_art(planet, a, b)
            layers = [(everywhere(u), TEAL), (star(.024, .024, .009) | star(-.027, .019, .006) | star(.027, -.020, .0055), SAND), *art, (r > .0415, SAND), (r > .0455, ALU)]
            return layers, (plate(r - .0415, -.0009, .001) + plate(edge, .0009, .001)) * s
        profile = [(0, .0085), (.044, .0070), (.0475, .0080), (.050, .0050), (.050, -.006)]
        self.add("badge", lathe([(r * s, h * s) for r, h in profile], (0, 0, 0), AHEAD, UP), 40, None, paint, bone, wear=.30, detail=2.6 / s)

    def dish(self, R, depth, bone, name="dish", front=WHITE, back=PALE, ribs=12, columns=56, thick=.012, middle=.10, hoops=(.45, .72), paint_front=None, **more):
        """A dish that opens upwards, with its lowest point at zero."""
        r = np.linspace(0, R, 8)
        inner = [(x, depth * (x / R) ** 2) for x in r]
        outer = [(x, depth * (x / R) ** 2 - thick - .012 * (1 - x / R)) for x in r[::-1]]
        edge = [(R + .004, depth + .003), (R + .010, depth), (R + .010, depth - .008), (R + .003, depth - thick - .002)]
        f = lathe(inner + edge + outer, (0, 0, 0))
        split = (f.rows[8] + f.rows[9]) / 2
        def paint(p, u, v):
            d, a = np.hypot(p[..., 0], p[..., 2]), np.arctan2(p[..., 2], p[..., 0])
            inside = v < split
            spoke = lambda n: np.abs(np.mod(a / TAU * n + .5, 1) - .5) * TAU / n * d
            layers = [(everywhere(u), back), (inside, front), (inside & (d < middle * R), GREY), (d > R + .001, ALU)]
            relief = np.where(inside, sum(groove(d - h * R, .0022, .0022) for h in hoops) + groove(np.where(d > hoops[0] * R, spoke(ribs), 1), .0020, .0020) + groove(d - middle * R, .002, .002),
                              plate(spoke(ribs) - .006, .0050, .003) + sum(plate(np.abs(d - h * R) - .007, .0045, .003) for h in hoops))
            if paint_front:
                more_layers, more_relief = paint_front(p, d, a)
                layers += [(inside & w, m) for w, m in more_layers]
                relief = relief + np.where(inside, more_relief, 0)
            return layers, relief
        self.add(name, f, columns, None, paint, bone, **more)

    def truss(self, name, length, radius, bays, bone, end=1.0, color="alu", thick=.0045):
        """A thin mast of three rods with braces, standing up from zero."""
        corner = lambda i, h: V(math.cos(i * TAU / 3), 0, math.sin(i * TAU / 3)) * radius * (1 + (end - 1) * h) + V(0, h * length, 0)
        for i in range(3):
            self.add(f"{name} rod{i}", tube(along(corner(i, 0), corner(i, 1)), thick, (0, 0, 1)), 6, 1, color, bone, plain=True)
        for way in (1, -1):
            self.add(f"{name} brace{way}", tube(polyline(*[corner(way * j, j / bays) for j in range(bays + 1)]), thick * .62, (.3, .2, 1)), 4, None, color, bone, plain=True)

    def battery(self, name, length, radius, bone, like=None, fins=6):
        """A nuclear battery: it makes electricity from its own warmth. It lies along up, from zero."""
        self.add(name, lathe([(0, length), (radius * .5, length), (radius * .62, length - .006), (radius * .95, length - .010), (radius, length - .018), (radius, .018), (radius * .95, .010), (radius * .5, 0), (0, 0)], (0, 0, 0)), 18, None,
                 bands((0, .16, ALU), (.84, 1, ALU), base=GREY, grooves=(.30, .70)), bone, like=like)
        for i in range(fins):
            a = (i + .5) * TAU / fins
            out = V(math.cos(a), 0, math.sin(a))
            fin = self.at(out * radius * 1.35 + V(0, length / 2, 0), np.stack([np.cross(UP, out), UP, out]))
            half = (.0026, length * .40, radius * .52)
            fin.box(f"{name} fin{i}", half, faces(half, base=GREY), bone, .0018, .0016, 1, like=(like or name) + " fin0" if i or like else None, wear=.6)

    def bell(self, name, radius, height, bone, throat=.35, color=STEEL, like=None, columns=24):
        """An engine that blows upwards, its throat at zero."""
        t = np.linspace(0, 1, 6)
        wall = [(radius * (throat + (1 - throat) * x ** .6), height * x) for x in t]
        thin = radius * .06
        profile = [(0, 0)] + wall + [(radius + thin, height)] + [(r + thin, h) for r, h in wall[::-1]] + [(radius * throat + thin, -.012), (0, -.012)]
        f = lathe(profile, (0, 0, 0))
        def paint(p, u, v):
            inside = v < f.rows[6]
            heat = p[..., 1] / height
            layers = [(everywhere(u), color), (inside, shade(color, .55)), (inside & (heat < .25), BLACK), (~inside & (heat > .62) & (heat < .80), ((.50, .40, .52), .5, 0, 1)), (~inside & (heat > .80), ((.40, .46, .62), .5, 0, 1)),
                      (~inside & (heat > .48) & (heat < .62), ((.72, .60, .36), .5, 0, 1))]
            return layers, np.where(inside, 0, sum(plate(np.abs(p[..., 1] - height * q) - .004, .0022, .002) for q in (.32, .66)))
        self.add(name, f, columns, None, paint, bone, like=like)

    def knuckle(self, name, axis, size, half, bone, middle=WHITE, ends=DARK, like=None):
        """A joint that turns around an axis."""
        self.add(name, lathe([(0, half), (size * .74, half), (size * .82, half - size * .1), (size * .82, half - size * .36), (size, half - size * .46), (size, -half + size * .46), (size * .82, -half + size * .36),
                              (size * .82, -half + size * .1), (size * .74, -half), (0, -half)], (0, 0, 0), axis, (0, 0, 1) if abs(axis[2]) < .9 else (0, 1, 0)), 22, None,
                 bands((.36, .64, middle), base=ends, grooves=(.36, .64)), bone, like=like)

    def strut(self, name, a, b, radius, bone, paint=None, like=None, columns=10):
        """A straight rod between two points."""
        self.add(name, pin(a, b, radius), columns, None, paint or "alu", bone, plain=paint is None, like=like)

    def cable(self, name, points, bone, radius=.0060, rows=12, color="cable"):
        self.add(name, tube(along(*points), radius), 8, rows, color, bone, plain=True)


class Cast(Character):
    def __init__(self, name, samples=64):
        super().__init__(name, sys.argv[-1], size=int(os.environ.get("SIZE", 2048)), samples=int(os.environ.get("SAMPLES", samples)))
        self.here = Place(self)

    def at(self, center, axes=np.eye(3)):
        return Place(self, center, axes)

    def make(self, apart, *wear):
        for p in self.parts:
            if p["plain"]:
                p["paint"] = PLAIN[p["paint"]]
        def weather(c, m, at, out, bend, occlusion, low, wear_):
            amount = wear_[1] if isinstance(wear_, tuple) else wear_
            for step in wear:
                step(Wear(c, m, at, out, bend, occlusion, low, amount))
        self.build(apart, weather)


# ------------------------------------------------------------------------------------------------ wear

class Wear:
    """The colours (c) and finish (m) of one part, with the place, direction, bend and corners of every pixel."""
    def __init__(self, c, m, at, out, bend, occlusion, low, amount):
        self.c, self.m, self.at, self.out, self.bend, self.occlusion, self.low, self.amount = c, m, at, out, bend, occlusion, low, amount
        self.big, self.small = noise(at, .110, 4), noise(at, .014, 3, 5)

    def cover(self, share, color, finish=None):
        share = np.clip(share * self.amount, 0, 1)[..., None]
        self.c[:] = self.c * (1 - share) + np.asarray(color, float) * share
        if finish is not None:
            self.m[:] = self.m * (1 - share) + np.array(finish, float) * share

    @property
    def lit(self):
        return self.m[..., 1] > .02

    @property
    def patch(self):
        return smooth(self.big + (self.small - .5) * .22, .44, .60)


def chips(amount=1.0, under=(.56, .555, .55)):
    """Paint comes off at the edges, more in one place than in another, and the metal shows."""
    def step(w):
        painted = (w.m[..., 2] < .5) & ~w.lit
        w.cover(smooth(w.bend, 50, 80) * smooth(w.small * .8 + w.big * .75, .94 - .10 * amount, 1.0 - .10 * amount) * painted, under, (.5, 0, 1))
    return step


def powder(color, amount=.9, facing=UP, corners=.58, gaps=.30, from_=.45, gloss=.06):
    """Something fine that settles on one side, drifts, and creeps into corners."""
    facing = unit(V(*facing))
    def step(w):
        top = smooth(w.out @ facing, from_, .98) * (.18 + .74 * w.patch) * amount
        corner = smooth(1 - w.occlusion, .38, .90) * corners
        gap = smooth(-w.low, .0008, .0026) * gaps
        share = 1 - (1 - top) * (1 - corner) * (1 - gap) * (1 - .05 * w.patch)
        share = share * np.where(w.c.max(-1) < .06, .30, 1) * ~w.lit
        w.cover(np.clip(share * (.80 + .40 * w.small), 0, .92), V(*color) * (.84 + .32 * w.small[..., None]), (gloss, 0, 0))
    return step


def faded(color, amount=.35, low=.35, high=.65, painted_only=True):
    """Sun and radiation change the colour of paint, in clouds."""
    def step(w):
        where = ~w.lit & ((w.m[..., 2] < .5) if painted_only else True)
        w.cover(smooth(w.big, low, high) * amount * where, w.c * V(*color))
    return step


def heated(amount=.8, where=lambda at, out: 1.0):
    """The colours that hot metal gets: straw, purple, blue."""
    def step(w):
        heat = np.clip(where(w.at, w.out) + (w.big - .5) * .9, 0, 1)
        color = np.stack([np.interp(heat, [0, .30, .50, .72, 1], x) for x in ((.62, .80, .58, .36, .30), (.60, .64, .38, .42, .38), (.57, .36, .46, .64, .46))], -1)
        w.cover(smooth(heat, .10, .30) * amount * (w.m[..., 2] > .5) * ~w.lit, color)
    return step


def pits(amount=1.0, size=.0085, dark=(.10, .10, .11), rim=(.80, .79, .77)):
    """Tiny stones that fly faster than a bullet leave tiny craters."""
    def step(w):
        spots = noise(w.at, size, 1, 21) * .75 + noise(w.at, .19, 2, 4) * .42
        edge = 1.005 - .055 * amount
        w.cover(smooth(spots, edge - .030, edge - .012) * ~w.lit * .45, rim)
        w.cover(smooth(spots, edge - .006, edge + .006) * ~w.lit * .62, dark, (.2, 0, .3))
    return step
