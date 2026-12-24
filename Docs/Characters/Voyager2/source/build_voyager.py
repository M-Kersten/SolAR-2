"""Voyager 2, the one you meet at Uranus and at Neptune. Positions are (side, up, front), side + on its own left.
The dish looks home, so it stands behind the head like a fan. The camera platform is the head, its boom the neck."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Voyager2")
OLD = ((.870, .845, .785), .30, 0, 0)                                               # white paint that saw 49 years of space
CREAM = ((.735, .700, .625), .28, 0, 0)

U = unit(V(0, .34, -.94))                                                           # where the dish looks: up and back, home
B = V(0, .80, 0)
bus = k.at(B, frame(U))
F = bus.axes[2]                                                                     # over the body, from its belly to its neck
BIG = 1.20
NECK, JOINT, HEAD = V(0, 1.020, .070), V(0, 1.130, .235), V(0, 1.385, .375)
CHIN = HEAD - V(0, .120, .02) * BIG
DISH = B + U * .165
TAIL = B - F * .225 - U * .02
MAST = bus.point(.235, .0, .06)
WHIP = bus.point(-.235, -.01, -.02)

k.detail = dict(Head=1.6, Dish=.62, Tail=.9, Neck=1.2, Neck2=1.2)
k.bone("Root", (0, 0, 0))
k.bone("Body", B, "Root")
k.bone("Dish", DISH, "Body")
k.bone("Neck", NECK, "Body")
k.bone("Neck2", JOINT, "Neck")
k.bone("Head", CHIN, "Neck2")
k.bone("Tail", TAIL, "Body")
k.bone("Tail2", TAIL + V(0, -.19, -.10), "Tail")
k.bone("Mast", MAST, "Body")
k.bone("WhipA", WHIP, "Body")
k.bone("WhipB", WHIP, "Body")

# ------------------------------------------------------------------------------------------------ body with ten sides

R10, H10 = .250, .078
ten = [(math.cos((i + .5) * TAU / 10) * R10, math.sin((i + .5) * TAU / 10) * R10) for i in range(10)]
WIDE = R10 * math.sin(math.pi / 10)                                                 # half the width of one side


def paint_bus(p, u, v):
    a, d = np.arctan2(p[..., 2], p[..., 0]) / TAU * 10, np.hypot(p[..., 0], p[..., 2])
    n = np.floor(a + .5)
    apothem = d * np.cos((a - n) * TAU / 10)
    x, y = d * np.sin((a - n) * TAU / 10), p[..., 1]
    side = (apothem > R10 * .938) & (np.abs(y) < H10 - .004)
    slat = side & (np.mod(n, 2) == 0)
    sheets, folds = foil(p, **NIGHT, size=.05, depth=.0035)
    plan, bolts = panel(WIDE - .008, H10 - .012)(x, y)
    slats, blinds = shutters(x, y, WIDE - .014, H10 - .016, .0165)
    layers = sheets + [(side, OLD)] + [(side & ~slat & w, m) for w, m in plan] + [(slat & w, m) for w, m in slats]
    belly = (y < -H10 + .004) & (apothem > R10 * .84)
    layers += [(belly, OLD), ((y > H10 - .004) & (apothem > R10 * .84), CREAM)]
    where, heads = screws(x, apothem, [(q * WIDE * .62, R10 * .895) for q in (-1, 1)], .0050)
    layers.append((belly & where, ALU))
    relief = np.where(side, np.where(slat, blinds, bolts), np.where(belly, heads + groove(apothem - R10 * .84, .003, .003), folds))
    return layers, relief


bus.add("bus", prism(ten, .010, H10, .007, (0, 0, 0), arc=1), None, None, paint_bus, "Body")

# The golden record: sounds, music, pictures and hellos in 55 languages
chest = k.at(B - U * H10, frame(F, -U))
disc = chest.at((-.018, .030, 0))
RR = .118


def record(p, u, v):
    a, b = p[..., 0], p[..., 1]
    r = np.hypot(a, b)
    INK = ((.400, .235, .080), .42, 0, .6)
    line = np.full(u.shape, 1.0)
    ring = lambda x, y, q: np.abs(np.hypot(a - x, b - y) - q)
    def segment(x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((a - x0) * dx + (b - y0) * dy) / (dx * dx + dy * dy), 0, 1)
        return np.hypot(a - x0 - t * dx, b - y0 - t * dy)
    marks = [ring(-.043, .037, .031), ring(-.043, .037, .009), segment(-.080, .066, -.046, .052), ring(-.080, .066, .004)]
    marks += [np.maximum(np.abs(rect(a - .043, b - .050, .031, .018, .002)), 0), np.abs(b - .050 - .009 * np.sin((a - .043) * 420) * np.exp(-((a - .043) / .016) ** 2)) + (np.abs(a - .043) > .026)]
    marks += [np.abs(rect(a - .046, b - .006, .026, .018, .002)), ring(.046, .006, .013)]
    # The map with fourteen pulsars: how to find us
    for i in range(14):
        t = i * TAU / 14 + .35 * math.sin(i * 2.7)
        long = .020 + .020 * abs(math.sin(i * 1.9 + .6))
        marks.append(segment(-.034 + math.cos(t) * .003, -.047 + math.sin(t) * .003, -.034 + math.cos(t) * long, -.047 + math.sin(t) * long))
    marks += [ring(.036, -.055, .011), ring(.070, -.055, .011), segment(.047, -.055, .059, -.055), segment(.036, -.050, .036, -.060), segment(.070, -.050, .070, -.060)]
    line = np.min(marks, 0)
    where, heads = screws(a, b, [(math.cos(t) * .108, math.sin(t) * .108) for t in (.4, 1.45, 2.5, 3.55, 4.6, 5.65)], .0045)
    YELLOW = ((1.0, .740, .340), .62, 0, .70)
    layers = [(everywhere(u), YELLOW), (r > .100, shade(YELLOW, .84)), (np.mod(r, .0042) < .0009, shade(YELLOW, .93)), ((line < .00125) & (r < .097), INK), (where, ALU)]
    return layers, groove(line, .0013, .0012) * (r < .098) + groove(r - .100, .002, .002) + heads


disc.add("record", lathe([(0, .0125), (.106, .0125), (.1135, .0135), (RR, .0105), (RR, -.004)], (0, 0, 0), AHEAD, UP), 56, None, record, "Body", wear=.25, detail=2.0)
chest.at((.158, -.128, .0)).badge("Voyager", "Body", .048)

# Straps for the neck, thrusters, and the eye for the stars
bus.at((0, -.035, .215)).box("collar", (.062, .030, .046), faces((.062, .030, .046), base=GREY, round=lambda a, b: ([], groove(rect(a, b, .046, .018, .006), .002, .002))), "Body")
for i, (s, z) in enumerate(((1, .125), (-1, .125), (1, -.205), (-1, -.205))):
    foot = bus.at(((.185 if z > 0 else .062) * s, -.082, z), frame(V(s * .75, -.65, .1)))
    foot.add(f"jet foot{i}", lathe([(0, .030), (.011, .030), (.015, .024), (.015, -.010)], (0, 0, 0)), 12, None, bands((0, .45, DARK), base=ALU), "Body", like="jet foot0" if i else None)
    foot.at((0, .034, 0)).bell(f"jet{i}", .0125, .024, "Body", like="jet0" if i else None, columns=12)
for i, s in enumerate((1, -1)):
    star = bus.at((.125 * s, .02, .218), frame(V(.35 * s, -.25, 1), (0, 1, 0)))
    star.add(f"star eye{i}", lathe([(0, .062), (.013, .062), (.0145, .078), (.0195, .080), (.0215, .074), (.0165, .030), (.0165, -.02)], (0, 0, 0)), 16, None,
             bands((0, .16, GLASS), (.16, .52, DARK), base=OLD, grooves=(.55,)), "Body", like="star eye0" if i else None)

# ------------------------------------------------------------------------------------------------ the dish that looks home

RD, DD = .500, .128
dish = k.at(DISH, frame(U))


def inside(p, d, a):
    return [((d > RD * .94), CREAM), (np.abs(d - RD * .72) < .0022, CREAM)], 0


dish.dish(RD, DD, "Dish", front=OLD, back=((.330, .345, .365), .34, 0, 0), ribs=16, columns=72, paint_front=inside)
dish.add("horn", lathe([(0, .050), (.022, .050), (.028, .085), (.034, .085), (.036, .070), (.030, .040), (.052, .012), (.058, -.002)], (0, 0, 0)), 24, None,
         bands((0, .12, BLACK), (.36, .62, ALU), base=OLD, grooves=(.62,)), "Dish")
dish.add("mirror", lathe([(0, .232), (.030, .238), (.062, .252), (.066, .258), (.062, .264), (.034, .272), (.020, .300), (0, .304)], (0, 0, 0)), 28, None, bands((0, .36, ALU), base=OLD, grooves=(.62,)), "Dish")
for i in range(3):
    t = i * TAU / 3 + math.pi / 6
    way = V(math.cos(t), 0, math.sin(t))
    dish.strut(f"mirror strut{i}", way * .300 + V(0, .040, 0), way * .058 + V(0, .258, 0), .0060, "Dish", rod(OLD, (.5,), .08, ALU), like="mirror strut0" if i else None)
for i in range(5):
    t = (i + .25) * TAU / 5
    way = V(math.cos(t), 0, math.sin(t))
    low, high = B + (way * .205 + V(0, H10 - .01, 0)) @ bus.axes, DISH + (way * .300 + V(0, DD * .36 - .008, 0)) @ bus.axes
    k.here.add(f"dish leg{i}", tube(along(low, high), .0085), 10, 4, rod(OLD, (.5,), .14, ALU), ("Body", "Dish", lambda v: smooth(v, .75, .95)), like="dish leg0" if i else None)
    pad = dish.at(way * .300 + V(0, DD * .36 - .012, 0), frame(V(0, -1, 0) + way * .30))
    pad.add(f"dish pad{i}", lathe([(0, .018), (.013, .018), (.018, .013), (.030, .008), (.033, .003), (.033, -.010)], (0, 0, 0)), 18, None, bands((0, .34, ALU), base=GREY, grooves=(.40,)), "Dish", like="dish pad0" if i else None)
bus.add("dish neck", lathe([(.075, .175), (.082, .165), (.100, .100), (.105, .070)], (0, 0, 0)), 28, None, lambda p, u, v: foil(p, **NIGHT), "Body", inside=(0, .12, 0))

# ------------------------------------------------------------------------------------------------ neck

for name, a, b, bone in (("neck low", NECK, JOINT, "Neck"), ("neck high", JOINT, CHIN - V(0, .030, 0), "Neck2")):
    long = np.linalg.norm(b - a)
    k.at(a, frame(b - a)).truss(name, long, .030, 5, bone, .88, "white", .0062)
k.at(NECK).knuckle("neck joint", (1, 0, 0), .032, .046, "Neck", OLD)
k.at(JOINT).knuckle("middle joint", (1, 0, 0), .029, .044, "Neck2", OLD, like="neck joint")
k.here.cable("neck cable", (NECK + V(.040, -.03, -.03), NECK + V(.052, .045, .02), NECK + V(.040, .070, .110), JOINT + V(.052, .035, .000), JOINT + V(.046, .060, .060), HEAD + V(.06, -.110, .0), HEAD + V(.055, -.07, -.04)),
             ("Neck", "Head", lambda v: smooth(v, .55, .90)), .0066, 26)

# ------------------------------------------------------------------------------------------------ head: the platform with the cameras

head = k.at(HEAD, np.eye(3) * BIG)
RE = .073
EYE = V(0, 0, .108)
TUBE = .094


def brow(f, reach=.046):
    """The hood comes further forward at the top, as eyebrows do on somebody old."""
    def g(u, v):
        p = f(u, v)
        lift = smooth(p[..., 2], .130, .172) * reach * (p[..., 1] / TUBE * .5 + .42)
        return p + lift[..., None] * AHEAD
    return like_shape(g, f)


def paint_tube(p, u, v):
    z, a = p[..., 2], np.arctan2(p[..., 1], np.abs(p[..., 0]))
    gold, folds = foil(p, size=.045, depth=.0035)
    behind = z < -.050
    layers = [(everywhere(u), OLD)] + [(behind & w, m) for w, m in gold]
    layers += [((z > .128), DARK), (np.abs(z + .050) < .007, ALU), (np.abs(z - .060) < .0050, DARK), (np.abs(z + .175) < .006, DARK)]
    side = -z * np.sign(p[..., 0]) * 1.0
    words = text("VOYAGER 2", side, a * TUBE + .006, .0105) & (np.abs(z) < .046)
    where, heads = screws(a * TUBE * 1.0, z, [(x, y) for x in (-.09, -.03, .03, .09) for y in (.045, .075)], .0040)
    layers += [(words, DARK), (where & ~behind, ALU)]
    relief = np.where(behind, folds, heads) + plate(np.abs(z + .050) - .007, .003) + plate(np.abs(z + .175) - .006, .003) + groove(z - .110, .002, .0024) + groove(z - .030, .0018, .002)
    return layers, relief


head.add("telescope", brow(lathe([(.074, .080), (.076, .150), (.079, .172), (.084, .174), (.088, .168), (.089, .128), (TUBE, .120), (TUBE, -.188), (.086, -.204), (.050, -.212), (0, -.212)], (0, 0, 0), AHEAD, UP)), 40, None,
         paint_tube, "Head", inside=(0, 0, -.05), detail=2.0)
head.at(EYE).eye(RE, "Head", lid=OLD)
head.at((0, -.118, -.020)).box("platform", (.112, .018, .070), faces((.112, .018, .070), base=GREY, round=lambda a, b: ([], groove(np.abs(np.mod(a, .04) - .02) - .016, .0016, .002))), "Head")
head.at((0, -.150, -.020)).knuckle("head joint", (0, 1, 0), .036, .030, "Neck2", ALU)
# The camera that sees wide, and the one that sees ultraviolet
wide = head.at((-.072, -.086, .030))
wide.add("wide camera", lathe([(0, .076), (.022, .076), (.024, .092), (.030, .094), (.0335, .088), (.0335, .040), (.029, .034), (.029, -.090), (0, -.096)], (0, 0, 0), AHEAD, UP), 20, None,
         bands((0, .12, GLASS), (.12, .26, DARK), base=OLD, grooves=(.36, .52)), "Head")
uv = head.at((.066, -.082, .000))
uv.box("violet camera", (.024, .024, .078), faces((.024, .024, .078), base=OLD, front=lambda a, b: ([(rect(a, b, .016, .016, .003) < 0, BLACK)], plate(rect(a, b, .016, .016, .003), -.004) + np.where(rect(a, b, .016, .016, .003) < 0, .002 * np.sin(b * TAU / .008), 0)),
       sides=lambda a, b: ([(np.abs(a - .035) < .006, DARK)], groove(np.abs(a - .035) - .006, .002, .002))), "Head")
# The gold cone that feels warmth: with its broken radio it looks like an ear trumpet
ear = head.at((.128, .006, -.030), frame(V(.22, .06, 1), (0, 1, 0)))
ear.add("warm cone", lathe([(0, .010), (.012, .012), (.050, .062), (.058, .066), (.060, .060), (.026, .002), (.024, -.050), (0, -.054)], (0, 0, 0)), 28, None,
        bands((0, .06, DARK), (.52, .60, ALU), base=GOLD, grooves=(.14, .24, .34), ribs=(.70, .92, 12)), "Head")
head.strut("cone foot", (.070, .0, -.045), (.122, .004, -.050), .014, "Head", bands(base=GREY))

# ------------------------------------------------------------------------------------------------ tail: three nuclear batteries

down = unit(V(0, -.86, -.50))
tail = k.at(TAIL, frame(down))
tail.knuckle("tail joint", (1, 0, 0), .030, .044, "Tail", OLD, like="neck joint")
tail.truss("tail mast", .115, .032, 3, "Tail", 1, "white", .0060)
for i in range(3):
    tail.at((0, .110 + i * .124, 0)).battery(f"battery{i}" if i else "battery", .116, .048, "Tail" if i == 0 else "Tail2", like="battery" if i else None)

# ------------------------------------------------------------------------------------------------ the long mast and the two whips, for magnetism and for listening

way = unit(V(.80, .40, -.45))
mast = k.at(MAST, frame(way))
mast.add("mast can", lathe([(0, .125), (.026, .125), (.038, .120), (.042, .112), (.042, -.02)], (0, 0, 0)), 22, None, bands((0, .22, DARK), base=OLD, grooves=(.30, .46), ribs=(.50, .95, 12)), "Mast")
mast.at((0, .12, 0)).truss("mast", .96, .021, 15, "Mast", .75, "alu", .0036)
for i, h in enumerate((.62, 1.08)):
    mast.at((0, h, 0)).box(f"magnet{i}", (.026, .030, .026), faces((.026, .030, .026), base=OLD, round=lambda a, b: ([], groove(rect(a, b, .016, .020, .004), .0018, .002))), "Mast", like="magnet0" if i else None)
bus.at((-.232, -.01, -.02)).box("whip foot", (.022, .034, .034), faces((.022, .034, .034), base=GREY, right=panel(.024, .024, .0036)), "Body")
for bone, d in (("WhipA", V(-.86, .36, -.36)), ("WhipB", V(-.72, -.60, -.30))):
    k.here.add(bone, tube(along(WHIP, WHIP + unit(d) * .5, WHIP + unit(d) * 1.02), lambda v: .0062 - .0034 * v), 6, 3, "copper", bone, plain=True)

k.make([{"Eye"}, {"LidTop"}, {"LidBottom"}, {"Head"}, {"Neck"}, {"Neck2"}, {"Tail", "Tail2"}, {"Mast"}],
       faded((1.0, .94, .80), .60), chips(.65), powder((.82, .88, .92), .42, (0, .6, -.8), .30, .25), pits(1.0))
