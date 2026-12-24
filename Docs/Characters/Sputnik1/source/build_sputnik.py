"""Sputnik 1, the one you meet above the Earth. Positions are (side, up, front), side + on its own left.
It had no camera and could only say beep. So here its two lamps peep out of the shell, and four antennas do the talking."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Sputnik1")
C, R = V(0, .900, 0), .210
A = unit(V(0, .955, -.297))                                                         # out of the lid. The antennas sweep back this way
s = k.at(C, frame(A))
LID = s.point(0, .004, -.224)
LAMPS = V(0, .002, .086)
MIRROR = ((.800, .800, .810), .93, 0, 1)
SATIN = ((.640, .640, .645), .55, 0, 1)
k.detail = dict(Eyes=1.7, EyeL=2.6, EyeR=2.6, Lid=1.25, Body=1.25, Ear0=1.4)
k.bone("Root", (0, 0, 0))
k.bone("Body", C, "Root")
k.bone("Lid", LID, "Body")
k.bone("Eyes", s.point(0, -.050, .03), "Body")
for S, x in (("L", .066), ("R", -.066)):
    k.bone("Eye" + S, s.point(*(LAMPS + V(x, 0, 0))), "Eyes")

# ------------------------------------------------------------------------------------------------ two half balls of polished metal

turn = lambda radius, a, b, n: [(math.cos(t) * radius, math.sin(t) * radius) for t in np.radians(np.linspace(a, b, n))]


def shell_paint(up):
    """36 bolts hold the halves together, as on the real one. Inside, the lamps shine on the metal."""
    def paint(p, u, v):
        y, d = p[..., 1], np.hypot(p[..., 0], p[..., 2])
        inside = v < .455
        bolt = np.hypot((np.mod(u * 36, 1) - .5) * TAU * .2165 / 36, d - .2165)
        lip = (d > .205) & (np.abs(y) < .019) & ~inside
        layers = [(everywhere(u), MIRROR), (lip, SATIN), (lip & (bolt < .0056), ALU), (inside, ((.200, .150, .115), .45, 0, .6))]
        # Warm light from the lamps on the inside
        near = np.linalg.norm(p - V(0, .02 if up else -.04, .11), axis=-1)
        warm = np.exp(-(near / .105) ** 2) * (.75 if up else .95)
        for level in np.linspace(.05, .9, 14):
            layers.append((inside & (warm > level), ((.200 + level * .1, .130, .08), .45, level * .55, .3)))
        ribs = plate(np.abs(np.mod(u * 12, 1) - .5) * TAU * .19 / 12 - .0045, .004, .002)
        relief = np.where(inside, ribs, np.where(lip, plate(bolt - .0056, .0030, .001) + groove(bolt - .0068, .0014, .0022) + groove(d - .2105, .0016, .002), groove(np.abs(np.arctan2(y, d)) - math.radians(52), .012, .0011)))
        if not up:
            # The plug for the cable, and a valve for the nitrogen inside
            for a0, y0, size in ((-2.2, -.085, .020), (-1.75, -.120, .012)):
                q = np.hypot((np.arctan2(p[..., 2], p[..., 0]) - a0) * d, y - y0)
                layers += [(~inside & (q < size), SATIN), (~inside & (q < size * .62), DARK), (~inside & (q < size * .30), GOLD)]
                relief = relief + np.where(inside, 0, plate(q - size, .0030, .001) + groove(q - size * .62, .0016, .002))
        return layers, relief
    return paint


half = turn(.198, 90, 2, 12) + [(.2005, .0012), (.2230, .0012), (.2245, .0030), (.2245, .0145), (.2230, .0165), (.2130, .0175)] + turn(R, 5.5, 90, 13)
half[0], half[-1] = (0, .198), (0, R)
s.add("lid", lathe(half, (0, 0, 0)), 72, None, shell_paint(True), "Lid", inside=(0, .02, 0))
s.add("bowl", lathe([(r, -h) for r, h in half], (0, 0, 0)), 72, None, shell_paint(False), "Body", inside=(0, -.02, 0))
s.at((0, .003, -.226)).knuckle("hinge", (1, 0, 0), .0135, .052, "Lid", SATIN, DARK)
s.at((0, -.012, -.226)).box("hinge foot", (.030, .010, .012), faces((.030, .010, .012), base=SATIN), "Body", .004, .003)

# ------------------------------------------------------------------------------------------------ inside: the battery is a big nut with the radio in its hole

nut = s.at((0, -.082, 0))
nut.add("battery", prism(corners(8, .150), .008, .030, .006, (0, 0, 0), arc=1), None, None,
        drum(8, .150, .030, lambda n, x, y: ([(everywhere(x), ((.260, .245, .230), .35, 0, .2)), (np.abs(y) < .0035, GOLD)], groove(np.abs(y) - .0035, .0014, .002)),
             lambda p, d: ([(np.ones(d.shape, bool), ((.300, .280, .260), .35, 0, .2)), (np.abs(d - .118) < .0022, GOLD)], groove(d - .075, .003, .004) + groove(np.abs(np.mod(np.arctan2(p[..., 2], p[..., 0]) / TAU * 8, 1) - .5) * .10 + (d < .078), .002, .0035))), "Body")
radio = s.at((0, -.046, .040))
radio.box("radio", (.102, .012, .072), faces((.102, .012, .072), base=((.330, .325, .315), .40, 0, .5), top=panel(.092, .062, .0036, [(np.array(False), DARK)]), round=lambda a, b: ([], groove(b, .0014, .0018))), "Eyes")
for i, (x, z, c, h) in enumerate(((-.030, -.020, GOLD, .026), (.012, -.030, CORAL, .018), (.040, -.018, GOLD, .022), (-.062, -.036, TEAL, .016))):
    radio.at((x, .012, z)).add(f"part{i}", lathe([(0, h), (.0075, h - .001), (.0090, h - .004), (.0090, 0)], (0, 0, 0)), 12, None, bands((.82, 1, ALU), base=c), "Eyes")


def paint_lamp(p, u, v):
    t, a = v * 112, u * TAU
    layers = [(everywhere(u), ((.190, .115, .085), .95, 0, .8)), ((t > 74) & (t < 77), DARK)]
    # White-hot in the middle, then amber, then dark glass: a lamp that also looks somewhere
    bright = np.interp(t, [0, 14, 24, 31, 38, 56], [1, .97, .78, .42, .15, 0])
    for level in np.linspace(.02, 1, 40):
        hot = smooth(np.array(level), .60, .98)
        layers.append((bright > level, ((.10 + .90 * hot, .05 + .80 * hot, .02 + .48 * hot), .92, level, 0)))
    return layers, 0


RL = .0480
for S, x in (("L", .066), ("R", -.066)):
    lamp = s.at(LAMPS + V(x, 0, 0))
    more = dict(like="lampL") if S == "R" else {}
    lamp.add("lamp" + S, ball(RL), 36, None, paint_lamp, "Eye" + S, shapes={"PupilWide": ball(RL, 9, 7), "PupilSmall": ball(RL, -9, -9)}, inside=(0, 0, 0), wear=0, **more)
    lamp.add("socket" + S, lathe([(.0445, -.014), (.0485, -.018), (.0495, -.023), (.0495, -.030), (.040, -.034), (.036, -.042)], (0, 0, 0)), 26, None, bands((0, .55, GOLD), base=DARK, grooves=(.56,)), "Eyes", inside=(0, -.02, 0), like="socketL" if S == "R" else None)
    s.cable("lamp cable" + S, ((x * .9, -.036, .046), (x * 1.3, -.020, .010), (x * 1.0, -.040, -.030)), "Eyes", .0038, 8, "copper")

# ------------------------------------------------------------------------------------------------ four antennas, as long as they are thin

for i, turn_ in enumerate((45, 135, 225, 315)):
    t = math.radians(turn_)
    radial = V(math.cos(t), 0, math.sin(t))
    way = unit(radial * math.sin(math.radians(35)) + V(0, math.cos(math.radians(35)), 0))
    root = radial * .204 + V(0, -.086, 0)
    bone = f"Ear{i}"
    k.bone(bone, s.point(*root), "Body")
    foot = s.at(root, frame(way, radial))
    foot.add(f"ear foot{i}", lathe([(0, .124), (.0055, .122), (.0072, .114), (.0072, .098), (.0105, .094), (.0118, .088), (.0138, .040), (.0175, .020), (.0200, -.004), (.0165, -.026), (0, -.030)], (0, 0, 0)), 22, None,
             bands((0, .22, SATIN), (.22, .33, DARK), base=((.720, .720, .730), .85, 0, 1), grooves=(.34, .70)), bone, like="ear foot0" if i else None, inside=(0, .04, 0))
    s.at(radial * .196 + V(0, -.088, 0), frame(radial)).add(f"ear plate{i}", lathe([(0, .016), (.024, .015), (.029, .011), (.031, .004), (.031, -.014)], (0, 0, 0)), 26, None,
             lambda p, u, v: ([(everywhere(u), SATIN), (np.hypot((np.mod(u * 6, 1) - .5) * .028, np.hypot(p[..., 0], p[..., 2]) - .0265) < .0030, STEEL)], plate(np.hypot((np.mod(u * 6, 1) - .5) * .028, np.hypot(p[..., 0], p[..., 2]) - .0265) - .0030, .002, .001)), "Body", like="ear plate0" if i else None)
    long = .60 if i < 2 else .74
    foot.add(f"rod{i}", tube(along(V(0, .110, 0), V(0, .110 + long * .5, 0), V(0, .110 + long, 0)), lambda v: .0058 - .0026 * v, (0, 0, 1)), 8, 6, "alu", bone, plain=True)
    foot.add(f"rod end{i}", lathe([(0, .112 + long + .012), (.0040, .112 + long + .009), (.0052, .112 + long + .004), (.0040, .112 + long - .002), (0, .112 + long - .004)], (0, 0, 0)), 10, None, "alu", bone, plain=True)

low = math.radians(-33)
s.at(V(0, math.sin(low), math.cos(low)) * (R - .003), frame(V(0, math.cos(low), -math.sin(low)), V(0, math.sin(low), math.cos(low)))).badge("Earth", "Body", .040)


def scratches(w):
    """Polished by hand before the launch, and only three months in space."""
    line = noise(np.stack([w.at[..., 0] * .06 + w.at[..., 1], w.at[..., 1] * .06 + w.at[..., 2], w.at[..., 0]], -1), .006, 2, 40)
    w.cover(smooth(line, .74, .84) * .22 * ~w.lit * (w.m[..., 2] > .5), (.92, .92, .93), (.6, 0, 1))


k.make([{"Eyes", "EyeL", "EyeR"}, {"Lid"}, {"Ear0"}], scratches, pits(.25))
