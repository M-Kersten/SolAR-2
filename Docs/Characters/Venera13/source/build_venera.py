"""Venera 13, the one you meet on Venus. Positions are (side, up, front), side + on its own left.
A deep-sea diver with a hat: the ball keeps the pressure out, the disc braked the fall and the coil on top is the antenna."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Venera13")
C, RB = V(0, .525, 0), .255                                                         # the ball
HAT = V(0, .770, 0)
EYE, RE = V(0, .560, .172), .090
S_, E_, W_ = V(.270, .500, .075), V(.420, .420, .185), V(.440, .185, .335)
DRILL = V(-.330, .300, .120)
HINGE = EYE + V(0, .132, .098)
k.detail = dict(Head=1.2, Body=1.15, Hat=.95, Cap=1.4, Arm=1.2, Forearm=1.2, Hand=1.3, Drill=1.2)
k.bone("Root", (0, 0, 0))
k.bone("Body", (0, .10, 0), "Root")
k.bone("Hat", HAT, "Body")
k.bone("Cap", HINGE, "Body")
k.bone("Arm", S_, "Body")
k.bone("Forearm", E_, "Arm")
k.bone("Hand", W_, "Forearm")
k.bone("Drill", DRILL, "Body")

SHELL = ((.860, .825, .735), .28, 0, 0)                                             # white once
UNDER = ((.520, .470, .400), .30, 0, .35)
IRON = ((.560, .530, .490), .40, 0, .8)

# ------------------------------------------------------------------------------------------------ the ring it landed on

ground = k.at((0, 0, 0))
RO = .345
ground.add("ring", lathe([(.262, .010), (.275, .000), (.318, .000), (.338, .010), (RO, .030), (RO, .058), (.334, .078), (.312, .088), (.276, .086), (.262, .074), (.258, .040), (.262, .010)], (0, 0, 0)), 64, None,
           lambda p, u, v: ([(everywhere(u), IRON), (np.abs(p[..., 1] - .044) < .0058, DARK), ((np.abs(np.mod(u * 24, 1) - .5) < .07) & (p[..., 1] > .070), DARK)],
                            plate(np.abs(p[..., 1] - .044) - .0058, -.0028) + groove(np.abs(np.mod(u * 12, 1) - .5) * .18, .0022, .003) + .0016 * np.cos(u * TAU * 60) * (np.abs(p[..., 1] - .020) < .012)), "Root")
# Teeth, so that it falls straight
for i in range(24):
    t = i * TAU / 24
    out = V(math.cos(t), 0, math.sin(t))
    tooth = ground.at(out * (RO + .012) + V(0, .048, 0), np.stack([np.cross(UP, out), UP, out]))
    corner = [(-.015, .014), (.015, .014), (.020, -.012), (-.020, -.012)]
    tooth.add(f"tooth{i}", prism(corner, .003, .026, .003, (0, 0, 0), arc=1), None, None, faces((.018, .026, .013), base=IRON), "Root", like="tooth0" if i else None)
for i in range(8):
    # Legs in pairs, between the ring and the ball. The ball can lean over them
    t = (i // 2 + .5) * TAU / 4 + (.36 if i % 2 else -.36)
    t2 = (i // 2 + .5) * TAU / 4 + (.15 if i % 2 else -.15)
    low, high = V(math.cos(t) * .300, .078, math.sin(t) * .300), V(math.cos(t2) * .225, .420, math.sin(t2) * .225)
    k.here.add(f"leg{i}", tube(along(low, low * .5 + high * .5, high), .0150), 14, 8, rod(((.640, .600, .530), .34, 0, .3), (.30, .74), .10, DARK), ("Root", "Body", lambda v: smooth(v, .05, .95)), like="leg0" if i else None)
    if i % 2 == 0:
        t0 = (i // 2 + .5) * TAU / 4
        ground.at((math.cos(t0) * .300, .090, math.sin(t0) * .300), frame(UP, V(math.cos(t0), 0, math.sin(t0)))).box(f"leg foot{i}", (.050, .012, .026), faces((.050, .012, .026), base=DARK, top=panel(.040, .020, .0040)), "Root", like="leg foot0" if i else None)

# ------------------------------------------------------------------------------------------------ the ball

ball_ = k.at(C)


def hull(p, u, v):
    y = p[..., 1]
    a = np.arctan2(p[..., 2], p[..., 0])
    r = np.hypot(p[..., 0], p[..., 2])
    n = 10
    seam = np.abs(np.mod(a / TAU * n, 1) - .5) * TAU / n * r
    above = y > .012
    bolts = np.hypot((np.mod(a / TAU * n * 5, 1) - .5) * TAU / n / 5 * r, np.minimum(np.abs(y - .050), np.abs(y - .150)))
    tiles_ = np.minimum(seam, np.abs(y - .102))
    low = np.minimum(np.abs(np.mod(a / TAU * 6 + .5, 1) - .5) * TAU / 6 * r, np.abs(y + .115))
    rust = noise(p, .09, 3, 12)
    layers = [(everywhere(u), UNDER), (above, SHELL), (above & (noise(p + V(0, 1, 0) * 0, .30, 1, 2) > .55), shade(SHELL, .93)), (above & (bolts < .0040), IRON),
              (above & text("VENERA 13", (np.mod(a + TAU, TAU) - math.radians(153)) * -.235, y - .1010 + .024, .0270), DARK), (~above & (rust > .58), ((.43, .34, .27), .3, 0, .3))]
    relief = np.where(above, groove(tiles_, .0030, .0045) + .0018 * smooth(-bolts, -.0046, -.0022), groove(low, .0026, .0035)) + .0030 * (noise(p, .085, 2, 7) - .5)
    return layers, relief


arc = [(math.sin(t) * RB, math.cos(t) * RB) for t in np.radians(np.linspace(0, 180, 33))]
ball_shape = lathe([(0, RB)] + arc[1:-1] + [(0, -RB)], (0, 0, 0))


def open_ball(u, v):
    """Behind the window the ball makes room for the eye. Its edge follows a clean circle that the frame covers."""
    p = ball_shape(u, v)
    front, middle = p[..., 2] > 0, (EYE - C)[1]
    x, y = p[..., 0], p[..., 1] - middle
    r = np.hypot(x, y)
    edge = front & (r > .0995) & (r < .1255)
    pull = np.where(edge, .1125 / np.maximum(r, .01), 1)
    p[..., 0], p[..., 1] = x * pull, y * pull + middle
    p[..., 2] = np.where(edge, np.sqrt(np.maximum(RB ** 2 - p[..., 0] ** 2 - p[..., 1] ** 2, 0)), p[..., 2])
    p[..., 2] = np.where(front & (r <= .0995), .055, p[..., 2])
    return p


def around(f, gap):
    """A ring with an opening in front."""
    g = like_shape(lambda u, v: f(.25 + gap / 2 + u * (1 - gap), v), f)
    g.open = True
    return g


ball_.add("ball", like_shape(open_ball, ball_shape), 72, None, hull, "Body", inside=(0, 0, 0))
ball_.add("flange", around(lathe([(.246, .020), (.274, .020), (.280, .015), (.280, .002), (.276, -.001), (.276, -.005), (.280, -.008), (.280, -.021), (.274, -.026), (.246, -.026)], (0, 0, 0)), .155), 56, None,
          lambda p, u, v: ([(everywhere(u), IRON), (np.hypot((np.mod(u * 30, 1) - .5) * TAU * .265 / 30, np.hypot(p[..., 0], p[..., 2]) - .264) < .0062, DARK)], plate(np.hypot((np.mod(u * 30, 1) - .5) * TAU * .265 / 30, np.hypot(p[..., 0], p[..., 2]) - .264) - .0062, .0036)), "Body", inside=(0, 0, 0))

# The window of the camera, thick as the one of a diver
port = k.at(EYE)
port.add("window", lathe([(RE * 1.10, .010), (RE * 1.08, .078), (RE * 1.12, .092), (RE * 1.19, .098), (RE * 1.48, .098), (RE * 1.55, .092), (RE * 1.57, .082), (RE * 1.57, .058), (RE * 1.50, .050), (RE * 1.40, .044), (RE * 1.38, -.02)], (0, 0, 0), AHEAD, UP), 56, None,
         lambda p, u, v: ([(everywhere(u), COPPER), (np.hypot(p[..., 0], p[..., 1]) < RE * 1.20, ALU), (v < .34, BLACK), (v > .78, DARK)], groove(np.hypot(p[..., 0], p[..., 1]) - RE * 1.22, .0022, .003) + groove(p[..., 2] - .068, .002, .003) * (v > .6)), "Body", inside=(0, 0, 0), detail=1.6)
for i in range(10):
    t = (i + .5) * TAU / 10
    port.at((math.cos(t) * RE * 1.355, math.sin(t) * RE * 1.355, .096), frame(AHEAD, UP)).add(f"bolt{i}", lathe([(0, .0100), (.0085, .0095), (.0100, .0075), (.0100, -.004)], (0, 0, 0)), 6, None, bands((0, .5, IRON), base=IRON), "Body", like="bolt0" if i else None, wear=.6)
port.eye(RE, "Body", lid=((.690, .610, .470), .30, 0, .2))
# Its lens cap: on the real one it flew off after the landing. Here it hangs on a hinge, as an eyebrow
open_ = math.radians(82)
cap = k.at(HINGE, np.stack([V(1, 0, 0), V(0, math.cos(open_), -math.sin(open_)), V(0, math.sin(open_), math.cos(open_))]))
cup = cap.at((0, -.128, .004))


def paint_cap(p, u, v):
    r = np.hypot(p[..., 0], p[..., 1])
    out = v < .47
    return [(everywhere(u), DARK), (out, SHELL), (out & (r < .030), COPPER), (out & (np.abs(r - .092) < .0060), IRON)], np.where(out, plate(r - .030, .0030) + plate(np.abs(r - .092) - .0060, .0025) + groove(r - .060, .0022, .003), 0)


cup.add("cap", lathe([(0, .042), (.050, .038), (.090, .026), (.114, .006), (.121, -.012), (.121, -.022), (.115, -.022), (.108, .000), (.086, .018), (.048, .029), (0, .032)], (0, 0, 0), AHEAD, UP), 44, None, paint_cap, "Cap", inside=(0, 0, -.12))
cap.box("cap arm", (.022, .030, .008), faces((.022, .030, .008), base=IRON), "Cap", .006, .003)
cap.knuckle("cap hinge", (1, 0, 0), .0145, .040, "Cap", IRON)
port.at((0, .118, .076)).box("cap foot", (.046, .020, .022), faces((.046, .020, .022), base=DARK), "Body", .008, .005)
spot = ball_.at(unit(V(.735, .36, .575)) * RB, frame(UP, V(.735, .36, .575)))
spot.add("badge foot", lathe([(.046, .010), (.050, .004), (.050, -.030)], (0, 0, 0), AHEAD, UP), 28, None, "dark", "Body", plain=True, inside=(0, 0, -.01))
spot.at((0, 0, .006)).badge("Venus", "Body", .044)
# It carried microphones, and heard the wind of Venus
for i, s in enumerate((1, -1)):
    ear = ball_.at((.150 * s, .185, .085), frame(V(s * .85, .62, .45)))
    ear.add(f"ear{i}", lathe([(0, .052), (.014, .050), (.024, .042), (.028, .030), (.033, .028), (.033, .018), (.022, .012), (.022, -.02)], (0, 0, 0)), 22, None,
            lambda p, u, v: ([(everywhere(u), IRON), (v < .42, DARK)], np.where(v < .42, .0016 * np.cos(u * TAU * 14) * np.cos(v * 90), 0)), "Body", like="ear0" if i else None)
back = ball_.at((0, .040, -.235), frame(UP, V(0, .1, -1)))
back.add("back window", lathe([(0, .044), (.040, .040), (.062, .026), (.070, .020), (.082, .018), (.084, .008), (.084, -.03)], (0, 0, 0), AHEAD, UP), 36, None, lambda p, u, v: ([(everywhere(u), COPPER), (np.hypot(p[..., 0], p[..., 1]) < .063, SHELL), (np.hypot(p[..., 0], p[..., 1]) < .020, IRON)], groove(np.hypot(p[..., 0], p[..., 1]) - .064, .002, .003)), "Body")
for i, (a, y) in enumerate(((1.95, .10), (2.75, -.02), (4.2, .09))):
    spot = V(math.cos(a), 0, math.sin(a))
    q = spot * math.sqrt(RB ** 2 - y ** 2) + V(0, y, 0)
    ball_.at(q, frame(unit(q), UP)).box(f"box{i}", (.036, .022, .028), faces((.036, .022, .028), base=UNDER, top=panel(.026, .018, .0038), round=lambda a, b: ([], groove(b - .004, .0018, .002))), "Body", like="box0" if i else None)

# ------------------------------------------------------------------------------------------------ the hat

hat = k.at(HAT)
hat.add("throat", lathe([(.118, .070), (.118, .010), (.128, .004), (.134, -.006), (.134, -.040)], (0, 0, 0)), 40, None,
        lambda p, u, v: ([(everywhere(u), SHELL), (p[..., 1] < .002, IRON)], groove(p[..., 1] - .064, .002, .002) + groove(p[..., 1] - .015, .002, .002)), "Hat", inside=(0, 0, 0), detail=1.5)
RD = .430


def brim(p, u, v):
    d, a = np.hypot(p[..., 0], p[..., 2]), np.arctan2(p[..., 2], p[..., 0])
    n = 12
    spoke = np.abs(np.mod(a / TAU * n, 1) - .5) * TAU / n * d
    under = v > .5
    dents = noise(p, .13, 2, 31)
    layers = [(everywhere(u), TITAN), (under, IRON), (~under & (np.hypot((np.mod(a / TAU * n + .5, 1) - .5) * TAU / n * d, np.minimum(np.abs(d - .235), np.abs(d - .395))) < .0052), DARK)]
    relief = np.where(under, plate(spoke - .0070, .0060, .003) + plate(np.abs(d - .30) - .006, .005, .003), groove(spoke, .0024, .003) + groove(d - .190, .0024, .003) + .006 * (dents - .5))
    return layers, relief


hat.add("brim", lathe([(.105, .098), (.200, .094), (.320, .084), (.415, .068), (RD, .062), (RD + .004, .056), (RD - .002, .050), (.410, .056), (.318, .072), (.200, .082), (.105, .086)], (0, 0, 0)), 72, None, brim, "Hat", inside=(0, .078, 0))


def crown(p, u, v):
    y = p[..., 1]
    a = np.arctan2(p[..., 2], p[..., 0])
    return [(everywhere(u), SHELL), (y > .325, IRON), (np.abs(y - .118) < .013, CORAL), (np.hypot((np.mod(a / TAU * 16, 1) - .5) * .06, y - .308) < .0042, DARK)], groove(y - .325, .002, .003) + plate(np.abs(y - .118) - .013, .0024) + groove(np.abs(np.mod(a / TAU * 4, 1) - .5) * .24, .0022, .003) * (y > .135)


hat.add("crown", lathe([(0, .352), (.040, .350), (.120, .338), (.146, .326), (.150, .314), (.150, .104), (.158, .096), (.158, .080)], (0, 0, 0)), 44, None, crown, "Hat", inside=(0, .2, 0))
TURNS = 5
hat.add("coil", tube(lambda t: vec(np.cos(t * TAU * TURNS + 1.2) * .182, .148 + .150 * t, np.sin(t * TAU * TURNS + 1.2) * .182), .0098), 10, TURNS * 30, lambda p, u, v: ([(everywhere(u), COPPER)], groove(np.abs(np.mod(v * TURNS * 4 + .2, 1) - .5) * .28, .003, .002)), "Hat", inside=(0, .2, 0), detail=.8)
for i in range(4):
    t = (i + .5) * TAU / 4
    way = V(math.cos(t), 0, math.sin(t))
    hat.at(way * .172 + V(0, .222, 0), np.stack([np.cross(UP, way), UP, way])).box(f"coil post{i}", (.0095, .098, .024), faces((.0095, .098, .024), base=((.830, .800, .720), .35, 0, 0), round=lambda a, b: ([], groove(np.mod(b, .030) - .015, .0018, .002))), "Hat", .004, .003, 1, like="coil post0" if i else None)
hat.at((0, .350, 0)).add("lug", tube(lambda t: vec(np.cos(t * math.pi) * .034, np.sin(t * math.pi) * .036 - .004, t * 0), .0080, (0, 0, 1)), 10, 12, "steel", "Hat", plain=True)

# ------------------------------------------------------------------------------------------------ the arm that taps the ground, and the drill

mount = k.at(S_)
mount.at((-.030, 0, -.010), frame(UP, V(.96, 0, .28))).box("arm foot", (.036, .046, .030), faces((.036, .046, .030), base=IRON, round=panel(.026, .036, .0040)), "Body", .010, .006)
hinge = unit(np.cross(UP, E_ - S_))
mount.knuckle("shoulder", hinge, .030, .042, "Arm", COPPER, DARK)


def limb(name, a, b, bone, r):
    """Two rods next to each other with braces between them, as on the real arm."""
    along_ = unit(b - a)
    side = unit(np.cross(along_, UP))
    for i, s in enumerate((1, -1)):
        k.here.add(f"{name}{i}", tube(along(a + side * .020 * s, b + side * .016 * s), r), 10, 3, rod(((.640, .600, .530), .34, 0, .3), (.33, .67), .10, IRON), bone, like=f"{name}0" if i else None)
    steps = np.linspace(.16, .84, 5)
    k.here.add(name + " brace", tube(polyline(*[a + (b - a) * t + side * .018 * (1 if i % 2 else -1) for i, t in enumerate(steps)]), r * .55, tuple(np.cross(side, along_))), 5, None, "steel", bone, plain=True)
    top = np.cross(side, along_)
    k.here.cable(name + " cable", (a + top * .026, a * .72 + b * .28 + top * .030, a * .3 + b * .7 + top * .024, b + top * .026), bone, .0055, 9)


limb("upper arm", S_, E_, "Arm", .0100)
k.at(E_).knuckle("elbow", hinge, .027, .038, "Forearm", COPPER, DARK, like="shoulder")
limb("forearm", E_, W_, "Forearm", .0092)
k.at(W_).knuckle("wrist", hinge, .022, .032, "Hand", COPPER, DARK, like="shoulder")
aim = unit(V(.0, -1, .16))
hand = k.at(W_, frame(aim))
hand.add("hand", lathe([(0, .176), (.0045, .170), (.0090, .150), (.022, .122), (.024, .116), (.024, .104), (.030, .100), (.030, .034), (.024, .028), (.024, .010), (0, .006)], (0, 0, 0)), 24, None,
         bands((0, .30, ALU), (.30, .42, DARK), base=IRON, grooves=(.44, .60, .84), ribs=(.47, .76, 12)), "Hand", inside=(0, .07, 0))
for i in range(3):
    t = i * TAU / 3 + .4
    way = V(math.cos(t), 0, math.sin(t))
    hand.strut(f"finger{i}", way * .030 + V(0, .080, 0), way * .036 + V(0, .138, 0), .0050, "Hand", columns=6)

drill = k.at(DRILL)
drill.add("drill box", lathe([(0, .108), (.030, .106), (.038, .098), (.038, .040), (.046, .034), (.046, -.050), (.038, -.058), (.024, -.062), (0, -.064)], (0, 0, 0)), 26, None,
          bands((0, .20, COPPER), (.20, .36, DARK), base=((.640, .600, .530), .34, 0, .3), grooves=(.38, .58, .74), ribs=(.42, .70, 14)), "Drill", inside=(0, .02, 0))


def screw(u, v):
    base = lathe([(0, -.205), (.010, -.192), (.012, -.186), (.012, -.050)], (0, 0, 0))(u, v)
    r = np.hypot(base[..., 0], base[..., 2])
    thread = smooth(np.cos(u * TAU + base[..., 1] * TAU / .024), .2, .9) * smooth(-base[..., 1], .06, .08)
    return base + vec(1, 0, 1) * base * (thread * .0085 / np.maximum(r, .004))[..., None]


screw.poles = (True, False)
drill.add("drill", screw, 14, 44, lambda p, u, v: ([(everywhere(u), STEEL), (np.hypot(p[..., 0], p[..., 2]) > .0165, ALU)], 0), "Drill", inside=(0, -.1, 0))
for i, y in enumerate((.055, -.030)):
    k.here.strut(f"drill arm{i}", C + V(-.215, -.175 + y, .078), DRILL + V(.030, y, -.012), .0110, "Body", rod(IRON, (.5,), .10, DARK), like="drill arm0" if i else None)
k.here.cable("drill cable", (DRILL + V(0, .062, 0), DRILL + V(0, .125, 0), DRILL + V(.004, .170, -.006), C + V(-.285, -.070, .045), C + V(-.222, -.062, .040)), "Body", .0062, 12)


def falling(w):
    """Streaks that ran down while it was still burning hot."""
    a = np.arctan2(w.at[..., 2], w.at[..., 0]) * .3
    line = noise(np.stack([a, w.at[..., 1] * .10, a * 0], -1), .022, 3, 15)
    w.cover(smooth(line, .56, .74) * .55 * smooth(-np.abs(w.out[..., 1]), -.92, -.5) * (w.m[..., 2] < .5) * ~w.lit, (.36, .25, .15), (.18, 0, 0))


k.make([{"Eye"}, {"LidTop"}, {"LidBottom"}, {"Cap"}, {"Hat"}, {"Arm"}, {"Forearm"}, {"Hand"}, {"Drill"}],
       faded((.96, .86, .68), .60, .34, .70), falling, heated(.55, lambda at, out: .25 + .75 * smooth(np.hypot(at[..., 0], at[..., 2]), .24, .43)), chips(1.0, (.40, .33, .27)),
       powder((.790, .640, .340), .44, UP, .42, .28))
