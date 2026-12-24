"""Cassini, the one you meet at Saturn, with little Huygens on its back. Positions are (side, up, front), side + on its own left.
It flies with its dish in front, as the real one did among the rings: a shield to look over."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Cassini")
F = unit(V(0, -.30, .95))                                                           # where the shield looks
U = unit(V(0, .95, .30))                                                            # out of its back
C = V(0, .80, -.12)
body = k.at(C, frame(F, -U))                                                        # up here = to the shield, front here = its belly
DISH = body.point(0, .290, 0)
NECK, HEAD = V(0, 1.045, .115), V(0, 1.290, .130)
BABY = V(.262, 1.050, -.165)
MAST = body.point(-.200, .170, -.050)

k.detail = dict(Head=1.6, Dish=.72, Baby=1.8, Neck=1.2)
k.bone("Root", (0, 0, 0))
k.bone("Body", C, "Root")
k.bone("Dish", DISH - F * .02, "Body")
k.bone("Neck", NECK, "Body")
k.bone("Head", HEAD - V(0, .100, .010), "Neck")
k.bone("Baby", BABY, "Body")
k.bone("Mast", MAST, "Body")
for S, s in (("L", 1), ("R", -1)):
    k.bone("Whisker" + S, body.point(.150 * s, .205, .130), "Body")

# ------------------------------------------------------------------------------------------------ body in a gold blanket

R12, H12 = .212, .070
W12 = R12 * math.sin(math.pi / 12)


def ring_side(n, x, y):
    cover = panel(W12 - .006, H12 - .012, .0042, [(everywhere(x), WHITE)])
    named = lambda x, y: ([*cover(x, y)[0]], cover(x, y)[1])
    slats = lambda x, y: ([(everywhere(x), PALE)] + shutters(x, y, W12 - .012, H12 - .018, .0150)[0], shutters(x, y, W12 - .012, H12 - .018, .0150)[1])
    dark = lambda x, y: ([(everywhere(x), GREY)], groove(rect(x, y, W12 - .012, H12 - .018, .008), .002, .0024) + groove(y, .0018, .002))
    return choose(n, {(1, 5, 8, 10): slats, (3, 7, 11): dark}, x, y, named)


ring = body.at((0, .170, 0))
ring.add("ring", prism(corners(12, R12), .008, H12, .006, (0, 0, 0), arc=1), None, None, drum(12, R12, H12, ring_side, lambda p, d: ([(np.ones(d.shape, bool), DARK)], groove(d - .17, .003, .003))), "Body")


def blanket(p, u, v):
    layers, folds = foil(p, seed=2)
    a, y = np.arctan2(p[..., 2], p[..., 0]), p[..., 1]
    seam = np.abs(np.mod(a / TAU * 6 + .25, 1) - .5) * TAU / 6 * .17
    straps = np.min([np.abs(y - q) for q in (-.035, -.190, -.330)], 0)
    dots = (seam < .012) & (np.abs(np.mod(y, .030) - .015) < .0040) & (np.abs(seam - .007) < .0034)
    return layers + [(straps < .008, DARK), (dots, ALU)], folds * smooth(straps, .006, .016) + groove(seam, .0024, .004) + plate(straps - .008, .0030)


hull = lathe([(.150, .110), (.190, .100), (.198, .060), (.172, -.010), (.168, -.030), (.172, -.200), (.168, -.360), (.150, -.385)], (0, 0, 0))
body.add("hull", puffed(hull, (0, -.14, 0), .009, .085), 48, 22, blanket, "Body", inside=(0, -.14, 0))
body.add("tail ring", lathe([(.120, -.370), (.186, -.376), (.192, -.384), (.192, -.436), (.186, -.444), (.110, -.450)], (0, 0, 0)), 36, None,
         lambda p, u, v: ([(everywhere(u), GREY), (np.abs(p[..., 1] + .410) < .007, DARK)], groove(np.abs(np.mod(u * 18, 1) - .5) * .06, .0022, .0025) + plate(np.abs(p[..., 1] + .410) - .007, -.002)), "Body")
body.add("tail plate", lathe([(0, -.436), (.120, -.440), (.128, -.436)], (0, 0, 0)), 24, None, lambda p, u, v: foil(p, **NIGHT), "Body", inside=(0, -.30, 0))
for i, s in enumerate((1, -1)):
    motor = body.at((.066 * s, -.452, 0), frame((0, -1, 0), (0, 0, 1)))
    motor.add(f"motor foot{i}", lathe([(.020, .030), (.034, .020), (.040, -.014)], (0, 0, 0)), 16, None, "dark", "Body", plain=True, inside=(0, -.02, 0))
    motor.at((0, .026, 0)).bell(f"motor{i}", .052, .088, "Body", like="motor0" if i else None)

# Three nuclear batteries, between the tail ring and space
for i, angle in enumerate((-72, 0, 72)):
    a = math.radians(angle)
    out = V(math.sin(a), 0, math.cos(a))
    spot = body.at(out * .165 + V(0, -.408, 0), frame(out * .80 + V(0, -.60, 0), (0, 1, .1)))
    spot.add(f"battery foot{i}", lathe([(0, .052), (.022, .050), (.030, .034), (.034, 0), (.034, -.02)], (0, 0, 0)), 16, None, bands((0, .4, ALU), base=DARK), "Body", like="battery foot0" if i else None)
    spot.at((0, .048, 0)).battery(f"battery{i}" if i else "battery", .180, .040, "Body", like="battery" if i else None, fins=8)

# The bucket that catches dust and tastes it, and a box with noses for gas
bucket = body.at((-.185, -.105, -.090), frame(V(-.75, .55, -.45)))
bucket.add("bucket", lathe([(0, .012), (.044, .016), (.052, .074), (.057, .078), (.061, .072), (.052, .004), (.034, -.012), (.020, -.060), (0, -.060)], (0, 0, 0)), 28, None,
           lambda p, u, v: ([(everywhere(u), GOLD), (v < .22, RUST), ((v > .22) & (v < .30), COPPER), (v > .76, DARK)], .0012 * np.cos(u * TAU * 16) * (v < .30) + groove(v - .60, .012, .002)), "Body")
box_at = body.at((.196, -.250, .020))
box_at.box("nose box", (.030, .060, .050), faces((.030, .060, .050), base=PALE, left=lambda a, b: (
    [(np.min([np.hypot(a - x, b - y) for x, y in ((-.02, .026), (.02, .026), (0, -.02))], 0) < .012, ALU), (np.min([np.hypot(a - x, b - y) for x, y in ((-.02, .026), (.02, .026), (0, -.02))], 0) < .009, BLACK)],
    groove(rect(a, b, .042, .052, .008), .002, .002)), round=panel(.022, .050, .0036)), "Body")
for i, (x, y, z) in enumerate(((-.170, .250, .100), (.170, .250, .100), (-.186, -.370, -.075), (.186, -.370, -.075))):
    foot = body.at((x, y, z), frame(V(np.sign(x), .15 if i < 2 else -.5, .35 if i < 2 else -.4)))
    foot.box(f"jet box{i}", (.018, .020, .018), faces((.018, .020, .018), base=GREY), "Body", like="jet box0" if i else None)
    foot.at((0, .022, 0)).bell(f"jet{i}", .0125, .024, "Body", like="jet0" if i else None, columns=12)
body.cable("body cable", ((.120, .130, -.165), (.120, .040, -.170), (.108, -.080, -.150), (.110, -.220, -.146), (.118, -.360, -.140)), "Body", .0062, 14)

# ------------------------------------------------------------------------------------------------ the shield

RD, DD = .500, .118
dish = k.at(DISH, frame(F, -U))
rng = np.random.default_rng(5)
DENTS = [(r * math.cos(t), r * math.sin(t), s) for r, t, s in zip(np.sqrt(rng.uniform(.06, .95, 34)) * RD * .96, rng.uniform(0, TAU, 34), rng.uniform(.004, .015, 34) ** 1.0)]


def struck(p, d, a):
    """Every dent is a grain of ice from the rings."""
    x, z = p[..., 0], p[..., 2]
    # The name runs along the lower edge, as on a plate
    t = np.arctan2(x, z)
    relief, layers = 0, [(d > RD * .955, PALE), (np.abs(d - RD * .86) < .0030, CORAL), (text("CASSINI", t * d, .375 - d, .046) & (z > 0), DARK)]
    for i, (x0, z0, s) in enumerate(DENTS):
        q = np.hypot(x - x0, z - z0)
        relief = relief - .32 * s * np.exp(-(q / (s * .62)) ** 2) + .10 * s * np.exp(-((q - s) / (s * .30)) ** 2)
        if s > .0105:
            layers.append((q < s * .42 * (1 + .3 * np.sin(np.arctan2(z - z0, x - x0) * 5 + i)), ALU))
    return layers, relief


dish.dish(RD, DD, "Dish", back=((.640, .635, .615), .30, 0, 0), ribs=18, columns=80, hoops=(.40, .66), paint_front=struck, detail=.95)
dish.add("horn", lathe([(0, .060), (.026, .060), (.032, .092), (.038, .092), (.040, .078), (.034, .044), (.070, .020), (.082, .002)], (0, 0, 0)), 28, None,
         bands((0, .12, BLACK), (.30, .58, ALU), base=WHITE, grooves=(.62,)), "Dish")
dish.add("boss", lathe([(0, .205), (.030, .210), (.070, .226), (.076, .234), (.074, .246), (.060, .254), (0, .256)], (0, 0, 0)), 36, None, bands((0, .36, ALU), base=WHITE, grooves=(.44,)), "Dish")
dish.at((0, .252, 0), np.stack([V(1, 0, 0), V(0, 0, -1), V(0, 1, 0)])).badge("Saturn", "Dish", .058)
for i in range(6):
    t = (i + .5) * TAU / 6
    way, top = V(math.cos(t), 0, math.sin(t)), V(math.cos(t + (.35 if i % 2 else -.35)), 0, math.sin(t + (.35 if i % 2 else -.35)))
    dish.strut(f"boss strut{i}", way * .265 + V(0, .034, 0), top * .066 + V(0, .236, 0), .0052, "Dish", rod(WHITE, (.5,), .08, ALU), like="boss strut0" if i else None, columns=8)
for i in range(6):
    t = (i + .5) * TAU / 6
    way = V(math.cos(t), 0, math.sin(t))
    k.here.add(f"shield leg{i}", tube(along(body.point(*(way * .185 + V(0, .235, 0))), dish.point(*(way * .270 + V(0, DD * .29 - .008, 0)))), .0100), 10, 4, rod(WHITE, (.5,), .14, ALU),
               ("Body", "Dish", lambda v: smooth(v, .70, .95)), like="shield leg0" if i else None)

    pad = dish.at(way * .270 + V(0, DD * .29 - .012, 0), frame(V(0, -1, 0) + way * .26))
    pad.add(f"shield pad{i}", lathe([(0, .018), (.014, .018), (.019, .013), (.032, .008), (.035, .003), (.035, -.010)], (0, 0, 0)), 18, None, bands((0, .34, ALU), base=GREY, grooves=(.40,)), "Dish", like="shield pad0" if i else None)

# ------------------------------------------------------------------------------------------------ neck: it slides, to look over the shield

k.here.add("neck sleeve", lathe([(.036, .062), (.047, .060), (.052, .054), (.052, .026), (.046, .020), (.046, -.110)], NECK - V(0, .06, 0)), 24, None, bands((0, .40, DARK), base=WHITE, grooves=(.44, .70)), "Body", inside=NECK - V(0, .06, 0))
k.here.add("neck", lathe([(.036, .165), (.036, -.180)], NECK), 20, 6, lambda p, u, v: ([(everywhere(u), ALU), (np.abs(np.mod(p[..., 1], .030) - .015) < .0013, DARK)], groove(np.mod(p[..., 1], .030) - .015, .0016, .0018)), "Neck", inside=NECK)
k.at(NECK + V(0, .158, 0)).add("neck turn", lathe([(.030, .024), (.044, .022), (.050, .016), (.050, -.016), (.044, -.022), (.030, -.024)], (0, 0, 0)), 24, None, bands((.28, .72, DARK), base=ALU, ribs=(.32, .68, 20)), "Neck", inside=(0, 0, 0))
k.here.cable("neck cable", (NECK + V(.058, -.120, -.06), NECK + V(.070, -.02, -.055), NECK + V(.082, .070, -.050), NECK + V(.066, .150, -.060), HEAD + V(.05, -.060, -.09)), ("Body", "Head", lambda v: smooth(v, .15, .85)), .0064, 18)

# ------------------------------------------------------------------------------------------------ head: one eye sees far, one sees wide

head = k.at(HEAD)
AMBER = dict(light=((.960, .720, .340), .62, 0, .80), middle=((.860, .570, .235), .56, 0, .80), deep=((.700, .420, .150), .52, 0, .80))


def camera(name, center, half, R, share):
    """A square telescope with foil around it and an eye at the end."""
    place = head.at(center)
    hx, hy, hz = half
    def skin(a, b):
        layers, folds = foil(np.stack([a, b, a * 0 + hx * 3], -1), **AMBER, size=.040, depth=.0034, seed=len(name))
        line = np.abs(np.mod(a + hz, hz) - hz * .5)
        return layers + [((np.abs(a) > hz - .020), WHITE), (line < .0030, DARK)], folds * (np.abs(a) < hz - .020) + groove(np.abs(a) - hz + .020, .0025, .003)
    def top(a, b):
        layers, relief = skin(b, a)
        lid = rect(a, b + .010, hx * .58, hz * .42, .010)
        where, heads = screws(a, b + .010, [(i * (hx * .58 - .009), j * (hz * .42 - .009)) for i in (-1, 1) for j in (-1, 1)], .0040)
        return layers + [(lid < 0, WHITE), (where, ALU)], np.where(lid < .004, plate(lid, .003) + heads, relief)
    def front(a, b):
        r = np.hypot(a, b)
        where, heads = screws(a, b, [(i * (hx - .013), j * (hy - .013)) for i in (-1, 1) for j in (-1, 1)], .0044)
        return [(everywhere(a), WHITE), (r < R * 1.16, BLACK), (where, ALU)], heads + plate(r - R * 1.16, -.004)
    place.box(name, half, faces(half, sides=skin, top=top, front=front, under=lambda a, b: skin(b, a), back=lambda a, b: (
        [(everywhere(a), GREY)], np.where(rect(a, b, hx - .02, hy - .02, .006) < 0, .003 * np.sin(b * TAU / .015), 0))), "Head", .020, .012, 3)
    place.at((0, 0, hz)).add(name + " rim", lathe([(R * 1.12, -.030), (R * 1.10, .014), (R * 1.14, .022), (R * 1.20, .024), (R * 1.25, .019), (R * 1.27, .008), (R * 1.27, -.012)], (0, 0, 0), AHEAD, UP), 48, None,
                             bands((0, .40, BLACK), (.62, 1, DARK), base=ALU, grooves=(.62,)), "Head", inside=(0, 0, -.03))
    place.at((0, 0, hz - R * .40)).eye(R, "Head", share[0], first=share[1])


camera("far camera", (.080, .012, 0), (.098, .098, .150), .078, ("", ""))
camera("wide camera", (-.096, -.022, .022), (.066, .066, .106), .051, ("2", ""))
head.at((0, -.096, -.012)).box("platform", (.120, .014, .080), faces((.120, .014, .080), base=GREY, round=lambda a, b: ([], groove(np.abs(np.mod(a, .04) - .02) - .016, .0016, .002))), "Head")
# A small window above the wide eye, for warmth and colours that nobody sees
heat = head.at((-.096, .066, -.006))
heat.box("warm eye", (.044, .024, .060), faces((.044, .024, .060), base=WHITE, front=lambda a, b: ([(rect(a, b, .034, .015, .004) < 0, DARK), (np.hypot(np.abs(a) - .015, b) < .0105, COPPER), (np.hypot(np.abs(a) - .015, b) < .0080, GLASS)], plate(rect(a, b, .034, .015, .004), -.003)),
         sides=lambda a, b: ([], groove(rect(a, b, .044, .014, .005), .0018, .002)), top=panel(.034, .048, .0036)), "Head")

# ------------------------------------------------------------------------------------------------ Huygens: it landed on Titan, far from everybody

lean = unit(V(.34, 1, .10))
baby = k.at(BABY, frame(lean))
TILE = ((.660, .400, .215), .18, 0, 0)


def tiles(p, u, v):
    d, a = np.hypot(p[..., 0], p[..., 2]), np.arctan2(p[..., 2], p[..., 0])
    out = v > .46
    row = np.floor(d / .030)
    n = np.maximum(np.floor(row * 6), 5)
    gap = np.minimum(np.abs(np.mod(d / .030, 1) - .5), 9)
    edge = np.minimum((.5 - gap) * .030, (.5 - np.abs(np.mod(a / TAU * n + row * .37, 1) - .5)) * TAU / n * d)
    lot = np.mod(np.sin(row * 12.9 + np.floor(a / TAU * n + row * .37) * 78.2) * 43758.5, 1)
    layers = [(everywhere(u), ((.300, .290, .285), .3, 0, 0)), (out, TILE), (out & (lot > .6), shade(TILE, 1.18)), (out & (lot < .25), shade(TILE, .80)), (out & (edge < .0013), DARK), (np.abs(v - .46) < .035, ALU)]
    return layers, np.where(out, -.002 * smooth(-edge, -.004, -.0005), 0)


baby.add("nest", lathe([(0, .004), (.050, .012), (.110, .044), (.142, .072), (.147, .075), (.150, .070), (.118, .036), (.060, .000), (.030, -.012), (0, -.015)], (0, 0, 0)), 40, None, tiles, "Baby")
for i in range(3):
    t = i * TAU / 3 + .5
    way = V(math.cos(t), 0, math.sin(t))
    k.here.add(f"nest leg{i}", tube(along(BABY + (way * .070) @ baby.axes, BABY * .55 + body.point(.09, -.02, -.13) * .45 + (way * .04) @ baby.axes, body.point(.085 + way[0] * .045, -.030 + way[2] * .07, -.130)), .0075), 8, 5,
               rod(ALU, (.5,), .10, DARK), ("Baby", "Body", lambda v: smooth(v, .0, .25)), like="nest leg0" if i else None)


def coat(p, u, v):
    layers, folds = foil(p, **SILVER, size=.030, depth=.0028, seed=4)
    y = p[..., 1]
    where, heads = screws(u * .50, y, [(x * .0417, .062) for x in range(13)], .0034)
    return layers + [(np.abs(y - .062) < .0085, WHITE), (where, ALU), (y > .148, WHITE)], np.where((np.abs(y - .062) < .0085) | (y > .148), heads, folds) + plate(np.abs(y - .062) - .0085, .0025)


EYEB = .037
baby.add("child", lathe([(0, .166), (.026, .164), (.032, .152), (.060, .138), (.080, .108), (.086, .072), (.084, .050), (.060, .020), (0, .014)], (0, 0, 0)), 32, None, coat, "Baby")
look = k.at(baby.point(0, .098, .056), frame(unit(V(.06, 1, -.04)), V(.10, .05, 1)))
look.add("child rim", lathe([(EYEB * 1.13, -.012), (EYEB * 1.12, .026), (EYEB * 1.18, .031), (EYEB * 1.30, .030), (EYEB * 1.36, .022), (EYEB * 1.36, -.014)], (0, 0, 0), AHEAD, UP), 32, None, bands((0, .34, BLACK), (.60, 1, CORAL), base=ALU, grooves=(.60,)), "Baby", inside=(0, 0, -.02))
look.eye(EYEB, "Baby", "3", first="", columns=32)
for i, s in enumerate((1, -1)):
    baby.add(f"child ear{i}", pin((.034 * s, .150, 0), (.060 * s, .205, -.008), .0034, .0056), 8, None, "dark", "Baby", plain=True)

# ------------------------------------------------------------------------------------------------ the long mast and the whiskers

way = unit(V(-.74, .36, -.58))
mast = k.at(MAST, frame(way))
mast.add("mast can", lathe([(0, .095), (.024, .095), (.035, .090), (.039, .082), (.039, -.03)], (0, 0, 0)), 20, None, bands((0, .22, DARK), base=WHITE, grooves=(.30, .46), ribs=(.50, .95, 12)), "Mast")
mast.at((0, .09, 0)).truss("mast", .86, .020, 14, "Mast", .75, "alu", .0036)
for i, h in enumerate((.55, .955)):
    mast.at((0, h, 0)).box(f"magnet{i}", (.024, .030, .024), faces((.024, .030, .024), base=WHITE, round=lambda a, b: ([], groove(rect(a, b, .014, .020, .004), .0018, .002))), "Mast", like="magnet0" if i else None)
for S, s in (("L", 1), ("R", -1)):
    foot = body.point(.150 * s, .205, .130)
    d = unit(V(.86 * s, -.34, -.10))
    k.at(foot, frame(d)).add("whisker foot" + S, lathe([(0, .060), (.008, .058), (.012, .040), (.018, .030), (.020, -.03)], (0, 0, 0)), 14, None, bands((0, .35, ALU), base=DARK), "Whisker" + S, like="whisker footL" if s < 0 else None)
    k.here.add("whisker" + S, tube(along(foot, foot + d * .42, foot + d * .84), lambda v: .0060 - .0034 * v), 6, 3, "copper", "Whisker" + S, plain=True)

k.make([{"Eye"}, {"LidTop"}, {"LidBottom"}, {"Head"}, {"Neck"}, {"Baby"}, {"Mast"}],
       faded((1.0, .95, .85), .45), chips(.55), pits(.45), powder((.90, .95, .98), .62, F * .55 + UP * .8, .34, .25, gloss=.30))
