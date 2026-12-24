"""Curiosity, the one you meet on Mars. Positions are (side, up, front), side + on its own left. About half the real size,
with a shorter body, a bigger head and bigger wheels."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from robotkit import *

FOLDER = sys.argv[-1]
k = Character("Curiosity", FOLDER, size=int(os.environ.get("SIZE", 2048)), samples=64)
V = lambda *a: np.array(a, float)

# sRGB colour, smoothness, glow, metal
WHITE = ((.900, .885, .850), .40, 0, 0)
PALE = ((.735, .725, .700), .32, 0, 0)
GREY = ((.430, .435, .445), .34, 0, 0)
LEG = ((.590, .590, .585), .42, 0, 0)
DARK = ((.135, .140, .155), .40, 0, 0)
CABLE = ((.095, .098, .110), .25, 0, 0)
BLACK = ((.030, .032, .040), .50, 0, 0)
ALU = ((.700, .695, .690), .50, 0, 1)
WORN = ((.640, .630, .610), .40, 0, .75)
SKIN = ((.400, .392, .385), .30, 0, .75)
GOLD = ((.900, .610, .260), .62, 0, 1)
SPRING = ((.980, .760, .420), .40, 0, 1)
GLASS = ((.270, .265, .320), .97, 0, 1)
COAT = ((.350, .270, .450), .97, 0, 1)
TEAL = ((.071, .271, .290), .86, 0, 0)
SAND = ((.965, .867, .690), .80, 0, 0)
CORAL = ((.941, .541, .365), .84, 0, 0)
RUST = ((.561, .176, .106), .84, 0, 0)
DUST = V(.655, .400, .250)


def glow(amount):
    return ((.02, .02, .02), .9, amount, 0)


# ------------------------------------------------------------------------------------------------ paint tools

def faces(center, half, axes=np.eye(3), **sides):
    """Paints a box face by face. Every side gets (a, b): to the right and up for somebody who looks at that side."""
    center, half, axes = V(*center), V(*half), np.array(axes, float)
    base = sides.pop("base", WHITE)
    def paint(p, u, v):
        q = (p - center) @ axes.T
        d = np.abs(q) / half
        most = d.argmax(-1)
        layers, relief = [(np.ones(most.shape, bool), base)], np.zeros(most.shape)
        views = dict(front=(2, 1, q[..., 0], q[..., 1]), back=(2, -1, -q[..., 0], q[..., 1]), left=(0, 1, -q[..., 2], q[..., 1]),
                     right=(0, -1, q[..., 2], q[..., 1]), top=(1, 1, q[..., 0], -q[..., 2]), under=(1, -1, q[..., 0], q[..., 2]))
        for name, draw in sides.items():
            for side in ("left", "right") if name == "sides" else (name,):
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
        layers, relief = [(np.ones(u.shape, bool), base)], np.zeros(u.shape)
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
        layers = [(np.ones(u.shape, bool), base), ((v < ends) | (v > 1 - ends), end)]
        relief = plate(np.abs(v - .5) - .5 + ends, -.0015, .006)
        for at in clamps:
            layers.append((np.abs(v - at) < .022, DARK))
            relief = relief + plate(np.abs(v - at) - .022, .002, .005)
        return layers, relief
    return paint


def frame_of(direction, front=(0, 0, 1)):
    return frame(direction, front)


# ------------------------------------------------------------------------------------------------ bones

HX, HY, HZ = -.125, 1.075, .275                     # the middle of the head
HEAD = V(HX, HY, HZ)
EYE = HEAD + V(0, .004, .092)
MAST = V(HX, .598, .255)
NECK = V(HX, .905, .255)
SHOULDER, ELBOW, WRIST = V(.150, .520, .410), V(.300, .690, .530), V(.250, .545, .775)
TAIL = V(0, .500, -.350)
DISH = V(.165, .690, -.205)
WR = .150
WHEELS = dict(F=(.470, .470), M=(.500, .020), R=(.470, -.430))

k.detail = dict(Head=1.9, Eye=2.8, LidTop=1.5, LidBottom=1.3, Turret=1.35, WheelFL=1.25, Tail=.7, Neck=1.3)
k.bone("Root", (0, 0, 0))
k.bone("Body", (0, .47, 0), "Root")
k.bone("Mast", MAST, "Body")
k.bone("Neck", NECK - V(0, .06, 0), "Mast")
k.bone("Head", NECK, "Neck")
k.bone("Eye", EYE, "Head")
k.bone("LidTop", EYE, "Head")
k.bone("LidBottom", EYE, "Head")
k.bone("ArmTurn", SHOULDER, "Body")
k.bone("Arm", SHOULDER + V(0, .050, 0), "ArmTurn")
k.bone("Forearm", ELBOW, "Arm")
k.bone("Turret", WRIST, "Forearm")
k.bone("Tail", TAIL, "Body")
k.bone("Dish", DISH, "Body")
PIVOT, BOGIE = V(.290, .480, .085), V(.365, .350, -.200)
for s, S in ((1, "L"), (-1, "R")):
    m = V(s, 1, 1)
    k.bone("Rocker" + S, PIVOT * m, "Root")
    k.bone("Bogie" + S, BOGIE * m, "Rocker" + S)
    for w, (x, z) in WHEELS.items():
        parent = ("Rocker" if w == "F" else "Bogie") + S
        if w != "M":
            k.bone(f"Steer{w}{S}", (x * s, .30, z), parent)
        k.bone(f"Wheel{w}{S}", (x * s, WR, z), parent if w == "M" else f"Steer{w}{S}")

# ------------------------------------------------------------------------------------------------ body

BC, BH = V(0, .475, -.010), V(.235, .108, .350)


def body_side(a, b, rear):
    """The name goes to the rear on both sides, clear of the legs. rear = which way that is, -1 or 1."""
    door = rect(a - .160 * rear, b - .004, .150, .070, .014)
    vent = rect(a + .195 * rear, b - .004, .085, .058, .012)
    relief = plate(door, .0022) + groove(door - .004, .003, .003) + plate(vent, -.003)
    relief = relief + np.where(vent < -.006, .0024 * np.sin(b * TAU / .0165), 0)
    where, heads = screws(a, b, [(.160 * rear + i * .138, .004 + j * .058) for i in (-1, 1) for j in (-1, 1)], .0062)
    words = text("CURIOSITY", a - .172 * rear, b - .014, .0295)
    line = np.abs(b + .030) < .0035
    return [(vent < 0, GREY), (words, DARK), (line & (np.abs(a - .172 * rear) < .108), CORAL), (where, ALU)], relief + heads


def body_front(a, b):
    panel = rect(a + .050, b, .155, .078, .016)
    where, heads = screws(a, b, [(-.050 + i * .143, j * .066) for i in (-1, 1) for j in (-1, 1)], .0060)
    lines = groove(a - .118, .002, .002) + groove(rect(a - .172, b, .040, .070, .010), .002, .002)
    return [(where, ALU)], plate(panel, .0022) + groove(panel - .004, .003, .003) + heads + lines


def body_back(a, b):
    grid = rect(a, b, .170, .070, .012)
    return [(grid < 0, GREY)], plate(grid, -.002) + np.where(grid < 0, .002 * np.sin(a * TAU / .03), 0)


k.add("body", box(BC, BH, .030, .016), None, None, faces(BC, BH, left=lambda a, b: body_side(a, b, 1), right=lambda a, b: body_side(a, b, -1), front=body_front, back=body_back), "Body")

DC, DH = V(0, .592, -.010), V(.252, .010, .368)


def deck_top(a, b):
    z = -b
    seams = groove(z - .150, .0022, .0025) + groove(z + .120, .0022, .0025) + groove(np.where(z < .15, a - .070, 1), .0022, .0025)
    hatch = rect(a + .080, z - .010, .100, .085, .018)
    where, heads = screws(a, z, [(x, y) for x in (-.236, 0, .236) for y in (-.35, -.18, 0, .18, .35)]
                          + [(-.080 + i * .088, .010 + j * .073) for i in (-1, 1) for j in (-1, 1)], .0058)
    grip = rect(a - .160, z - .045, .062, .115, .012)
    dots = np.hypot(np.mod(a, .016) - .008, np.mod(z, .016) - .008)
    return ([(hatch < 0, WHITE), (grip < 0, GREY), (where, ALU)],
            seams + plate(hatch, .0024) + groove(hatch - .003, .003, .003) + heads + np.where(grip < 0, plate(dots - .0045, .0018), 0))


k.add("deck", box(DC, DH, .022, .005), None, None, faces(DC, DH, base=PALE, top=deck_top), "Body")

# Cameras that look out for stones, under the front edge of the deck
for i, x in enumerate((-.205, -.168, .010, .047)):
    c = V(x, .556, .347)
    k.add(f"hazcam{i}", lathe([(0, .024), (.009, .024), (.0115, .026), (.0135, .024), (.0135, -.004)], c, (0, 0, 1), (0, 1, 0)), 14, None,
          bands((0, .42, GLASS), base=DARK), "Body", like="hazcam0" if i else None, wear=.5)

# The sign that everybody wears who works together with the travel agency
BADGE = V(-.050, .468, .341)


def badge(p, u, v):
    a, b = p[..., 0] - BADGE[0], p[..., 1] - BADGE[1]
    r = np.hypot(a, b)
    planet = np.hypot(a, b + .004) - .0215
    ring = np.hypot(a, (b + .004 - a * .35) / .30) - .034
    star = lambda x, y, s: np.abs(a - x) ** .6 + np.abs(b - y) ** .6 < s ** .6
    plain = np.hypot((a + .003) / 3.1, b + .0125 - a * .16) - .0040
    small = np.hypot((a - .021) / 2.2, b - .0010) - .0036
    layers = [(np.ones(u.shape, bool), TEAL), (planet < 0, CORAL), ((planet < 0) & ((plain < 0) | (small < 0)), RUST),
              ((planet < 0) & (b > .0122), SAND), (star(.024, .022, .009) | star(-.026, .019, .006) | star(.027, -.018, .0055), SAND),
              (r > .0415, SAND), (r > .0455, ALU)]
    edge = plate(r - .0415, -.0009, .001) + plate(planet, .0009, .001)
    return layers, edge


k.add("badge", lathe([(0, .0085), (.044, .0070), (.0475, .0080), (.050, .0050), (.050, -.004)], BADGE, (0, 0, 1), (0, 1, 0)), 40, None, badge, "Body", wear=.30, detail=2.6)

# ------------------------------------------------------------------------------------------------ on the deck

# The bar that keeps the body level: when the wheels go up on the left, it pushes them down on the right
bar = [(-.245, -.010), (-.030, -.024), (.030, -.024), (.245, -.010), (.245, .010), (.030, .024), (-.030, .024), (-.245, .010)]
k.add("bar", prism(bar, .008, .008, .004, (0, .622, -.125), arc=1), None, None, faces((0, .622, -.125), (.245, .008, .024), base=WHITE,
      top=lambda a, b: ([(np.hypot(a, b) < .017, DARK)], groove(rect(np.abs(a) - .12, b, .075, .006, .005), .002, .002))), "Body")
k.add("bar pivot", lathe([(0, .040), (.012, .040), (.016, .036), (.016, -.002)], (0, .600, -.125)), 14, None, "alu", "Body", plain=True)
for s in (1, -1):
    k.add(f"bar link{s}", tube(along((.236 * s, .622, -.125), (.268 * s, .600, -.090), (.286 * s, .520, .070)), .0075), 8, 5, "dark", "Body", plain=True)

# Mars tastes different everywhere: here the stone powder goes in
for i, (x, z) in enumerate(((-.115, .070), (-.050, .070))):
    k.add(f"inlet{i}", lathe([(0, .017), (.012, .012), (.022, .022), (.027, .022), (.029, .018), (.029, 0)], (x, .602, z)), 18, None,
          bands((0, .30, BLACK), base=ALU), "Body", like="inlet0" if i else None)

# The sundial with the colours that its cameras compare Mars with
SUN = V(.165, .617, .245)


def sundial(a, b):
    r = np.hypot(a, b)
    corner = [((np.hypot(a - .022 * i, b - .022 * j) < .0075), c) for (i, j), c in
              zip(((1, 1), (-1, 1), (-1, -1), (1, -1)), (((.75, .16, .12), .3, 0, 0), ((.18, .45, .22), .3, 0, 0), ((.15, .28, .62), .3, 0, 0), ((.93, .72, .16), .3, 0, 0)))]
    return [(r < .023, WHITE), (r < .0175, GREY), (r < .0125, BLACK)] + corner, plate(r - .023, .0015)


k.add("sundial", box(SUN, (.032, .014, .032), .006, .003), None, None, faces(SUN, (.032, .014, .032), base=DARK, top=sundial), "Body", wear=.45)
k.add("sundial pin", lathe([(0, .030), (.0045, .027), (.0045, .022), (.0016, .018), (.0016, 0)], SUN + V(0, .012, 0)), 8, None, "gold", "Body", plain=True)

# Radio to the satellites around Mars
k.add("radio", lathe([(0, .118), (.030, .116), (.036, .108), (.036, .020), (.042, .016), (.042, 0)], (-.175, .600, -.255)), 24, None,
      bands((0, .34, WHITE), (.78, 1, DARK), base=PALE, ribs=(.36, .72, 14), grooves=(.35, .74)), "Body")
k.add("box", box((-.165, .628, -.130 + .06), (.050, .028, .040), .008, .005), None, None,
      faces((-.165, .628, -.07), (.050, .028, .040), base=WHITE, top=lambda a, b: ([], groove(rect(a, b, .036, .026, .006), .0022, .0025)),
            front=lambda a, b: ([(np.hypot(np.abs(a) - .022, b) < .0085, DARK)], plate(np.hypot(np.abs(a) - .022, b) - .010, .0018))), "Body")
for i, line in enumerate((along((-.115, .612, -.070), (-.060, .610, -.060), (-.030, .609, .010), (-.075, .610, .140), (HX + .01, .612, .205)),
                          along((.165, .612, -.150), (.110, .609, -.060), (.100, .609, .080), (.135, .609, .240), (.150, .606, .330)))):
    k.add(f"deck cable{i}", tube(line, .0062), 8, 22, "cable", "Body", plain=True)

# The dish that listens to Earth
k.add("dish foot", lathe([(0, .098), (.013, .098), (.016, .090), (.016, .030), (.030, .018), (.034, 0)], (DISH[0], .600, DISH[2])), 16, None,
      bands((0, .30, DARK), base=ALU, grooves=(.55,)), "Body")
k.add("dish joint", lathe([(0, .026), (.017, .026), (.021, .021), (.021, -.021), (.017, -.026), (0, -.026)], DISH + V(0, .006, 0), (1, 0, 0)), 16, None, "dark", "Dish", plain=True)
tilt = frame_of((.10, .62, .78), (0, -1, .8))
DC2 = DISH + V(.004, .062, .026)
hexagon = [(math.cos((i + .5) * TAU / 6) * .092, math.sin((i + .5) * TAU / 6) * .092) for i in range(6)]


def dish_top(a, b):
    edge = np.max([a * math.cos(i * TAU / 6) + b * math.sin(i * TAU / 6) for i in range(6)], 0)
    where, heads = screws(a, b, [(math.cos((i + .5) * TAU / 6) * .078, math.sin((i + .5) * TAU / 6) * .078) for i in range(6)], .0045)
    spokes = np.min([np.abs(a * math.sin(t) - b * math.cos(t)) for t in ((i + .5) * TAU / 6 for i in range(3))], 0)
    return ([(edge < .066, PALE), (np.hypot(a, b) < .016, WHITE), (where, ALU)],
            plate(edge - .066, -.0022) + groove(edge - .042, .002, .002) + groove(np.where(edge < .064, spokes, 1), .002, .002) + plate(np.hypot(a, b) - .016, .003) + heads)


k.add("dish", prism(hexagon, .010, .008, .004, DC2, tilt, arc=1), None, None, faces(DC2, (.080, .008, .080), tilt, base=WHITE, top=dish_top), "Dish", wear=.7)
k.add("dish arm", tube(along(DISH + V(0, .005, 0), DISH + V(.002, .030, .004), DC2 - tilt[1] * .006), .012), 10, 4, "dark", "Dish", plain=True)

# ------------------------------------------------------------------------------------------------ warm tail: the nuclear battery

back = unit(V(0, .50, -.87))
R = frame_of(back, (0, 1, .5))
at_tail = lambda t, side=0, up=0: TAIL + back * t + R[0] * side + R[2] * up
k.add("battery", lathe([(0, .312), (.020, .312), (.024, .304), (.052, .304), (.060, .298), (.060, .280), (.055, .276), (.055, .030), (.070, .022), (.074, .010), (.074, -.045), (.050, -.055)], TAIL, back, (0, 1, .5)), 24, None,
      bands((0, .055, ALU), (.055, .135, GREY), (.135, .19, ALU), (.80, 1, DARK), base=GREY, grooves=(.125,)), "Tail")
for i in range(8):
    a = (i + .5) * TAU / 8
    out = R[0] * math.cos(a) + R[2] * math.sin(a)
    axes = np.stack([np.cross(back, out), back, out])
    k.add(f"fin{i}", box(TAIL + back * .165 + out * .088, (.0035, .118, .040), .002, .002, axes, arc=1), None, None,
          faces(TAIL + back * .165 + out * .088, (.0035, .118, .040), axes, base=GREY),
          "Tail", like="fin0" if i else None, wear=.6)
for s in (1, -1):
    c = at_tail(.150, .148 * s)
    side = np.stack([R[0], back, R[2]])
    k.add(f"shield{s}", box(c, (.006, .150, .100), .012, .004, side), None, None, faces(c, (.006, .150, .100), side, base=WHITE,
          sides=lambda a, b: ([], groove(rect(a, b, .078, .128, .016), .003, .003) + groove(np.where(np.abs(a) < .078, np.abs(b) - .045, 1), .0025, .0025))), "Tail",
          like="shield1" if s < 0 else None)
    for j, t in enumerate((.035, .270)):
        k.add(f"shield rod{s}{j}", tube(along(at_tail(t, .050 * s), at_tail(t, .100 * s, .004), at_tail(t, .146 * s)), .0075), 8, 3, "dark", "Tail", plain=True)

# ------------------------------------------------------------------------------------------------ mast and head

k.add("mast foot", lathe([(.030, .070), (.040, .060), (.044, .050), (.044, .022), (.060, .014), (.064, .008), (.064, 0)], MAST), 24, None,
      bands((.62, 1, DARK), base=WHITE, grooves=(.36,)), "Body")
k.add("mast", lathe([(.029, .040), (.029, .118), (.037, .122), (.037, .146), (.029, .150), (.029, .235), (.036, .240)], MAST), 20, None,
      bands((.36, .55, DARK), base=WHITE, grooves=(.10, .84)), "Mast", inside=MAST + V(0, .15, 0))
k.add("mast cable", tube(along(MAST + V(.028, .030, -.026), MAST + V(.030, .080, -.030), MAST + V(.041, .134, -.034), MAST + V(.032, .190, -.030), MAST + V(.040, .250, -.044),
      MAST + V(.050, .330, -.070), HEAD + V(.050, -.060, -.105)), .0078), 8, 24, "cable", ("Mast", "Head", lambda v: smooth(v, .68, .92)), plain=True)
# Weather station: two fingers in the wind
for i, d in enumerate((V(-.090, .012, .030), V(-.030, .012, .095))):
    root = MAST + V(0, .134, 0)
    k.add(f"wind{i}", tube(along(root + unit(d) * .02, root + d * .55, root + d), lambda v: .0065 + .004 * smooth(v, .55, .62)), 10, 7, rod(PALE, ends=.36, end=DARK), "Mast", like="wind0" if i else None)

k.add("neck turn", lathe([(.030, -.075), (.047, -.072), (.050, -.066), (.050, -.034), (.046, -.028), (.030, -.026)], NECK), 24, None,
      bands((.30, .72, DARK), base=ALU, ribs=(.34, .68, 20)), "Neck", inside=NECK - V(0, .05, 0))
k.add("neck hinge", lathe([(0, .058), (.026, .058), (.031, .053), (.031, .034), (.024, .031), (.024, -.031), (.031, -.034), (.031, -.053), (.026, -.058), (0, -.058)], NECK, (1, 0, 0)), 20, None,
      bands((.34, .66, WHITE), base=DARK, grooves=(.12, .88)), "Neck")

BAR, BARH = HEAD + V(0, -.138, .005), V(.128, .024, .060)
k.add("head bar", box(BAR, BARH, .014, .008), None, None, faces(BAR, BARH, base=GREY, back=lambda a, b: ([], groove(np.abs(a) - .06, .002, .002)),
      sides=lambda a, b: ([], groove(rect(a, b, .04, .012, .006), .002, .002))), "Head")

HH = V(.152, .110, .118)


def head_side(a, b):
    panel = rect(a, b, .080, .072, .016)
    slots = np.abs(np.mod(b, .018) - .009) < .0045
    inside = rect(a, b + .010, .046, .040, .006) < 0
    where, heads = screws(a, b, [(i * .070, j * .062) for i in (-1, 1) for j in (-1, 1)], .0052)
    return [(inside & slots, DARK), (where, ALU)], plate(panel, .0022) + groove(panel - .003, .0026, .003) + heads - .0028 * (inside & slots)


def head_top(a, b):
    lid = rect(a, b - .010, .098, .070, .016)
    where, heads = screws(a, b, [(i * .087, .010 + j * .059) for i in (-1, 1) for j in (-1, 1)], .0055)
    return [(where, ALU), ((np.abs(a) < .0055) & (b < -.066), CORAL)], plate(lid, .0022) + groove(lid - .003, .0026, .003) + heads


def head_front(a, b):
    r = np.hypot(a, b - .004)
    where, heads = screws(a, b, [(i * .134, j * .092) for i in (-1, 1) for j in (-1, 1)], .0058)
    laser = np.hypot(a - .128, b + .044)
    return [(where, ALU), (r < .100, DARK)], heads + groove(rect(a, b, .144, .102, .018), .0024, .0026) + plate(r - .110, .003)


def head_back(a, b):
    panel = rect(a, b, .110, .075, .014)
    fins = np.where(rect(a, b, .090, .055, .006) < 0, .0035 * np.sin(a * TAU / .018), 0)
    return [(rect(a, b, .090, .055, .006) < 0, GREY)], plate(panel, .0022) + fins


k.add("head", box(HEAD, HH, .028, .016, arc=4), None, None, faces(HEAD, HH, sides=head_side, top=head_top, front=head_front, back=head_back), "Head")

# The rim around the eye. The shutters come out from behind it
k.add("eye rim", lathe([(.1000, .108), (.0985, .128), (.1015, .136), (.1060, .138), (.1105, .134), (.1125, .124), (.1130, .108)], HEAD + V(0, .004, 0), (0, 0, 1), (0, 1, 0)), 64, None,
      bands((.0, .30, DARK), (.60, 1, WHITE), base=ALU, grooves=(.62,)), "Head", inside=EYE)

ER, IRIS = .0865, V(0, 23, 37, 112)


def eye(pupil=0.0, iris=0.0):
    """The rows slide over the same ball, so the pupil can grow without another texture."""
    def f(u, v):
        t = np.radians(np.interp(v * 112, IRIS, IRIS + V(0, pupil, iris, 0)))
        return EYE + vec(np.sin(t) * np.cos(u * TAU) * ER, np.sin(t) * np.sin(u * TAU) * ER, np.cos(t) * ER)
    f.rows = V(0, 8, 16, 23, 28, 32.5, 37, 43, 52, 63, 76, 92, 112) / 112
    f.poles = (True, False)
    return f


def paint_eye(p, u, v):
    t, a = v * 112, u * TAU
    ring = (t > 23) & (t < 37)
    # Thin fibres that run outwards, bright at the pupil and deep at the edge
    fibre = .5 + .22 * np.sin(a * 37 + 1.6 * np.sin(a * 5)) + .16 * np.sin(a * 71 + 2.1 * np.sin(a * 9) + t * .15)
    bright = np.interp(t, [23, 24, 26, 31, 35.5, 37], [.35, .80, .74, .46, .22, .08]) * (.62 + .76 * fibre)
    bright = np.where(np.abs(t - 30.2 - 1.1 * np.sin(a * 37)) < .5, bright * 1.12, bright)
    layers = [(np.ones(u.shape, bool), COAT), (t < 23, GLASS), ((t > 11.4) & (t < 12.4), COAT)]
    for level in np.linspace(.04, 1, 40):
        layers.append((ring & (bright > level), glow(level)))
    return layers + [((t > 37.6) & (t < 39.4), DARK), ((t > 54) & (t < 55.2), DARK), (t < 1.4, glow(.5))], 0


k.add("eye", eye(), 48, None, paint_eye, "Eye", shapes={"PupilWide": eye(8, 6), "PupilSmall": eye(-11, -7)}, inside=EYE, wear=0)


def paint_lid(p, u, v):
    edge = np.abs(v - .5)
    where, heads = screws((u - .5) * .26, edge * .36, [(x, .055) for x in (-.075, -.025, .025, .075)], .0040)
    return [(np.ones(u.shape, bool), WHITE), (edge < .045, DARK), (v > .5, DARK), (where & (v < .5), ALU)], groove(edge - .075, .010, .002) + heads


k.add("lid top", shell(EYE, .0885, 87, (165, 40), .0055), 22, 9, paint_lid, "LidTop", inside=EYE, wear=.6)
k.add("lid bottom", shell(EYE, .0885, 87, (-165, -50), .0055), 22, 9, paint_lid, "LidBottom", inside=EYE, wear=.6)

# The two cameras for photos do not look alike: one sees wide, one sees far
for i, (x, size, lens) in enumerate(((.066, .036, .0225), (-.066, .036, .0155))):
    c = HEAD + V(x, -.140, .062)
    h = V(size, .031, .048)
    k.add(f"camera{i}", box(c, h, .008, .005), None, None, faces(c, h, base=WHITE, front=lambda a, b, lens=lens: (
        [(rect(a, b, .029, .025, .006) < 0, DARK), (np.hypot(a, b) < lens, ALU), (np.hypot(a, b) < lens - .003, BLACK)], plate(rect(a, b, .029, .025, .006), -.004)),
        sides=lambda a, b: ([], groove(a - .018, .002, .002))), "Head", wear=.7)
    k.add(f"lens{i}", lathe([(0, .0060), (lens * .5, .0048), (lens - .004, 0), (lens - .003, -.003)], c + V(0, 0, h[2] - .001), (0, 0, 1), (0, 1, 0)), 18, None,
          bands((0, .35, COAT), base=GLASS), "Head", wear=0)
for i, s in enumerate((1, -1)):
    c = HEAD + V(.146 * s, -.138, .030)
    k.add(f"ear{i}", box(c, (.019, .021, .042), .006, .004), None, None, faces(c, (.019, .021, .042), base=PALE, front=lambda a, b: (
        [(np.hypot(a, b) < .0125, ALU), (np.hypot(a, b) < .0100, GLASS)], plate(np.hypot(a, b) - .0125, .0016))), "Head", like="ear0" if i else None, wear=.45)

# ------------------------------------------------------------------------------------------------ arm

k.add("arm foot", box(SHOULDER + V(0, -.012, -.050), (.050, .058, .030), .010, .007), None, None, faces(SHOULDER + V(0, -.012, -.050), (.050, .058, .030), base=GREY,
      sides=lambda a, b: ([], groove(rect(a, b, .018, .040, .006), .002, .002))), "Body")
k.add("arm turn", lathe([(0, .056), (.034, .054), (.040, .048), (.040, -.052), (.034, -.060), (0, -.062)], SHOULDER + V(0, -.008, 0)), 22, None,
      bands((.36, .66, DARK), base=ALU, ribs=(.40, .62, 16), grooves=(.33, .69)), "ArmTurn")


def joint(name, at, axis, size, half, bone):
    k.add(name, lathe([(0, half), (size * .74, half), (size * .82, half - .004), (size * .82, half - .014), (size, half - .018), (size, -half + .018), (size * .82, -half + .014),
          (size * .82, -half + .004), (size * .74, -half), (0, -half)], at, axis), 22, None, bands((.36, .64, WHITE), base=DARK, grooves=(.36, .64)), bone)


def limb(name, a, b, bone, radius):
    line = unit(b - a)
    out = unit(np.cross(line, np.cross(UP, line)))
    k.add(name, tube(along(a, a * .67 + b * .33, a * .33 + b * .67, b), radius), 16, 9, rod(WHITE, (.30, .70), .14, ALU), bone)
    cable = [a + out * .030, a * .80 + b * .20 + out * (radius + .010), a * .5 + b * .5 + out * (radius + .006), a * .20 + b * .80 + out * (radius + .010), b + out * .030]
    k.add(name + " cable", tube(along(*cable), .0060), 8, 12, "cable", bone, plain=True)
    return out


hinge = unit(np.cross(UP, ELBOW - SHOULDER))
hinge2 = unit(np.cross(ELBOW - SHOULDER, WRIST - ELBOW))
top = SHOULDER + V(0, .050, 0)
joint("shoulder", top, hinge, .038, .050, "Arm")
limb("upper arm", top, ELBOW, "Arm", .0235)
joint("elbow", ELBOW, hinge2, .037, .050, "Forearm")
limb("forearm", ELBOW, WRIST, "Forearm", .0205)
joint("wrist", WRIST, hinge2, .030, .040, "Turret")

T = unit(V(-.12, -.10, 1))                                                       # the way the hand points
HAND = WRIST + T * .052 + V(0, -.016, 0)
Q = frame(T, (0, 1, 0))
k.add("hand", lathe([(0, .036), (.026, .036), (.034, .032), (.036, .028), (.050, .024), (.054, .018), (.054, -.018), (.048, -.026), (.030, -.030), (0, -.034)], HAND, T, (0, 1, 0)), 28, None,
      bands((0, .17, ALU), (.17, .30, DARK), (.70, 1, DARK), base=WHITE, grooves=(.30, .50, .68)), "Turret")
radial = lambda degrees: Q[0] * math.cos(math.radians(degrees)) + UP * 0 + Q[2] * math.sin(math.radians(degrees))
down, up1, up2, right = radial(-90), radial(38), radial(142), radial(-14)


def tool(name, direction, profile, paint, columns=18, **more):
    k.add(name, lathe(profile, HAND, direction, T), columns, None, paint, "Turret", **more)


# The drill
tool("drill", down, [(0, .158), (.0045, .148), (.0060, .144), (.0060, .118), (.013, .116), (.015, .110), (.015, .098), (.026, .094), (.029, .088), (.029, .046)],
     lambda p, u, v: ([(np.ones(u.shape, bool), WHITE), (v < .60, DARK), (v < .36, ALU)], groove(np.mod(v * 22 + u, 1) - .5, .16, .0016) * (v < .24) + groove(v - .62, .012, .0025)), wear=.8)
for i, s in enumerate((1, -1)):
    side = Q[0] * s
    k.add(f"drill rod{i}", tube(along(HAND + down * .045 + side * .028, HAND + down * .100 + side * .025, HAND + down * .136 + side * .021), .0048), 8, 4, "alu", "Turret", plain=True)
# The camera that takes the selfies, the brush and the instrument that smells what stones are made of
tool("selfie camera", up2, [(0, .083), (.012, .083), (.0135, .087), (.0185, .089), (.022, .086), (.022, .046)],
     lambda p, u, v: ([(np.ones(u.shape, bool), WHITE), (v < .46, DARK), (v < .20, GLASS)], groove(v - .60, .012, .002)), wear=.5)
tool("brush", up1, [(0, .080), (.017, .080), (.019, .076), (.019, .066), (.012, .064), (.012, .058), (.021, .056), (.021, .046)],
     lambda p, u, v: ([(np.ones(u.shape, bool), GOLD), (v < .22, DARK), (v > .62, GREY)], .0012 * np.cos(u * TAU * 16) * (v < .5)))
tool("sniffer", right, [(0, .078), (.014, .078), (.018, .074), (.024, .070), (.024, .046)], bands((0, .24, BLACK), (.24, .42, ALU), base=PALE, grooves=(.55,)), 16)

# ------------------------------------------------------------------------------------------------ legs and wheels

MORSE = [".---", ".--.", ".-.."]                                                    # J P L, as in the real wheels
PROFILE = [(0, .058), (.026, .058), (.033, .050), (.034, .014), (.128, .012), (.133, .072), (.138, .079), (.146, .080), (.1475, .074), (.1490, .040), (.1500, 0),
           (.1490, -.040), (.1475, -.074), (.146, -.080), (.138, -.079), (.133, -.072), (.128, -.012), (.034, -.014), (0, -.016)]


def wheel(center, side, phase):
    base = lathe(PROFILE, (0, 0, 0), (side, 0, 0))
    def f(u, v):
        p = base(u + phase, v)
        r = np.hypot(p[..., 1], p[..., 2])
        cleat = smooth(np.abs(np.mod(u * 24, 1) - .5), .20, .30) * smooth(r, .1440, .1470) * smooth(-np.abs(p[..., 0]), -.079, -.073)
        return center + p * (1 + vec(0, 1, 1) * (cleat * .0062 / np.maximum(r, .05))[..., None])
    f.rows, f.poles = base.rows, base.poles
    return f


def paint_wheel(p, u, v):
    q = p - WHEEL0
    x, r = q[..., 0], np.hypot(q[..., 1], q[..., 2])
    skin = (r > .1435) & (np.abs(x) < .0775)
    disc = (r > .036) & (r < .1275) & (np.abs(x) < .03)
    around = u * TAU * .15
    cleat = np.abs(np.mod(u * 24, 1) - .5)                                          # .5 on a cleat, 0 in between
    layers = [(np.ones(u.shape, bool), SKIN), (r < .034, DARK), (r < .020, ALU), (skin & (cleat > .27), WORN)]
    relief = np.where(skin, plate(.27 - cleat, .0012, .04), 0)
    # Curved springs between the hub and the skin, open in between
    turn = np.mod((np.arctan2(q[..., 2], q[..., 1]) / TAU + (r - .034) * 1.6) * 10, 1) - .5
    spring = np.abs(turn) * r * TAU / 10 - .0066
    layers += [(disc, BLACK), (disc & (spring < 0), GOLD), (disc & (spring < -.0036), SPRING), (disc & (r > .118), SKIN), (disc & (r < .046), ALU)]
    relief = np.where(disc, plate(.118 - r, .004), relief)
    # J P L in Morse: this is how it measures how far it drove
    for row, letter in enumerate(MORSE):
        a = around - (.300 + (2 - row) / 24) * TAU * .15
        place = -.052
        for sign in letter:
            half = .0055 if sign == "." else .0125
            hole = rect(a, x - place - half, .0068, half, .002)
            layers.append((skin & (hole < 0), BLACK))
            place += half * 2 + .010
    # Fourteen years of sharp stones
    for at, x0, size, lean in ((.075, .030, .017, .5), (.165, -.045, .012, -.8), (.545, -.022, .021, .3), (.60, .048, .011, 1.2), (.80, .010, .014, -.4), (.93, -.050, .013, .9)):
        a, b = around - at * TAU * .15, x - x0
        a, b = a * math.cos(lean) - b * math.sin(lean), a * math.sin(lean) + b * math.cos(lean)
        way = np.arctan2(b, a)
        tear = np.hypot(a, b * 2.1) - size * (.62 + .30 * np.abs(np.sin(way * 2.5 + at * 40)))
        layers += [(skin & (tear < .0030), ALU), (skin & (tear < 0), BLACK)]
        relief = relief + np.where(skin, .0022 * np.exp(-(tear / .0035) ** 2), 0)
    return layers, relief


HUB = [(0, .034), (.012, .034), (.015, .030), (.030, .030), (.036, .026), (.036, .012), (.046, .008), (.046, -.012), (.036, -.018), (0, -.018)]
paint_hub = bands((0, .14, ALU), (.14, .34, DARK), (.52, .74, ALU), base=GREY, grooves=(.33,), ribs=(.55, .72, 12))
names = [(w, S) for w in "FMR" for S in "LR"]
phases = (.02, -.05, .40, .55, .21, .74)
for i, (w, S) in enumerate(names):
    x, z = WHEELS[w]
    s = 1 if S == "L" else -1
    center = V(x * s, WR, z)
    if i == 0:
        WHEEL0 = center
    k.add(f"wheel{w}{S}", wheel(center, s, phases[i]), 72, None, paint_wheel, f"Wheel{w}{S}", like="wheelFL" if i else None, wear=("all round", .88))

for s, S in ((1, "L"), (-1, "R")):
    side = lambda f: f if s > 0 else mirrored(f)
    def leg(name, f, nu, nv, paint, bone, **more):
        k.add(name + S, side(f), nu, nv, paint, bone, like=name + "L" if s < 0 and not more.get("plain") else None, **more)
    front, mid, rear = V(.470, 0, .470), V(.500, 0, .020), V(.470, 0, -.430)
    leg("pivot", lathe([(0, .050), (.036, .050), (.044, .044), (.044, .010), (.034, .004), (.034, -.062)], PIVOT, (1, 0, 0)), 22, None,
        bands((0, .30, ALU), (.30, .55, DARK), base=GREY, grooves=(.30, .52)), "Rocker" + S)
    leg("rocker front", tube(bent(PIVOT + V(.018, 0, 0), (.352, .520, .215), front + V(0, .436, -.004), radius=.05), lambda v: .0255 - .002 * v), 16, None, rod(LEG, (.12, .88), .06, ALU), "Rocker" + S)
    leg("rocker rear", tube(along(PIVOT + V(.018, 0, 0), BOGIE), .0245), 16, 3, rod(LEG, (.20, .80), .10, ALU), "Rocker" + S)
    leg("bogie pivot", lathe([(0, .042), (.026, .042), (.034, .036), (.034, -.030), (.026, -.036), (0, -.036)], BOGIE, (1, 0, 0)), 20, None,
        bands((0, .30, ALU), base=DARK, grooves=(.36, .62)), "Bogie" + S)
    leg("bogie mid", tube(bent(BOGIE, (.412, .285, -.035), (.418, WR, .020), radius=.04), .0205), 16, None, rod(LEG, (.18,), .08, ALU), "Bogie" + S)
    leg("bogie rear", tube(bent(BOGIE, (.440, .432, -.325), rear + V(0, .436, .004), radius=.05), .0215), 16, None, rod(LEG, (.18,), .08, ALU), "Bogie" + S)
    k.add("hub" + "M" + S, side(lathe(HUB, (.430, WR, .020), (-1, 0, 0))), 20, None, paint_hub, "Bogie" + S, like=None if s > 0 else "hubML")
    for w, at in (("F", front), ("R", rear)):
        bone = f"Steer{w}{S}"
        more = {} if w == "F" else {}
        shared = "steerL" if not (w == "F" and s > 0) else None
        k.add(f"steer{w}{S}" if shared else "steerL", side(lathe([(0, .470), (.022, .470), (.031, .464), (.033, .456), (.033, .392), (.040, .388), (.040, .352), (.034, .346), (0, .344)], at)), 20, None,
              bands((0, .24, ALU), (.56, .80, DARK), base=WHITE, grooves=(.27, .54)), bone, like=shared)
        shared = "forkL" if shared else None
        k.add(f"fork{w}{S}" if shared else "forkL", side(tube(bent(at + V(.004, .364, 0), at + V(-.112, .364, 0), at + V(-.112, .150, 0), radius=.045),
              lambda v: (np.full_like(v, .010), .023 + .007 * smooth(v, .6, 1)), (0, 0, 1))), 14, None, rod(LEG, (), .10, DARK), bone, like=shared)
        k.add(f"hub{w}{S}", side(lathe(HUB, at + V(-.100, WR, 0), (-1, 0, 0))), 20, None, paint_hub, bone, like="hubML")

PLAIN = dict(alu=ALU, dark=DARK, gold=GOLD, cable=CABLE)
for p in k.parts:
    if p["plain"]:
        p["paint"] = PLAIN[p["paint"]]

# ------------------------------------------------------------------------------------------------ fourteen years on Mars


def weather(c, m, at, out, bend, occlusion, low, wear):
    all_round, wear = isinstance(wear, tuple), wear[1] if isinstance(wear, tuple) else wear
    big, small = noise(at, .110, 4), noise(at, .014, 3, 5)
    # Paint chips off at the edges, more in one place than in another, and the metal shows
    painted = (m[..., 2] < .5) & (m[..., 1] < .02)
    chip = smooth(bend, 50, 80) * smooth(small * .8 + big * .75, .84, .90) * painted * wear
    c[:] = c * (1 - chip[..., None]) + np.array(ALU[0]) * .80 * chip[..., None]
    m[:] = m * (1 - chip[..., None]) + np.array([.5, 0, 1.]) * chip[..., None]
    # Dust lies on top in drifts, creeps into corners, and is thrown up by the wheels
    patch = smooth(big + (small - .5) * .22, .44, .60)
    top = .55 if all_round else smooth(out[..., 1], .45, .98) * (.18 + .74 * patch)
    top = top * patch if all_round else top
    corner = smooth(1 - occlusion, .38, .90) * .58
    gap = smooth(-low, .0008, .0026) * .30
    ground = 0 if all_round else smooth(-at[..., 1], -.36, -.02) * .30 * patch
    dust = 1 - (1 - top) * (1 - corner) * (1 - gap) * (1 - ground) * (1 - .05 * patch)
    dust = dust * np.where(c.max(-1) < .06, .30, 1)                                 # holes stay dark
    dust = np.clip(dust * wear * (.80 + .40 * small), 0, .90)[..., None]
    c[:] = c * (1 - dust) + DUST * (.84 + .32 * small[..., None]) * dust
    m[..., 0] = m[..., 0] * (1 - dust[..., 0]) + .06 * dust[..., 0]
    m[..., 1:] *= 1 - dust


k.build([{"Eye"}, {"LidTop"}, {"LidBottom"}, {"Neck", "Head"}, {"ArmTurn"}, {"Arm"}, {"Forearm"}, {"Turret"}, {"Tail"}, {"Dish"},
         {"WheelFL"}, {"SteerFL"}, {"RockerL", "BogieL"}], weather)
