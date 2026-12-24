"""Mariner 10, the one you meet at Mercury. Positions are (side, up, front), side + on its own left.
It carries a parasol against the Sun, sails on sunlight with its two wings and looks through two telescopes."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Mariner10")
B, NECK, HEAD = V(0, .740, 0), V(0, .850, .020), V(0, 1.075, .055)
MAST, SHADE = V(0, .800, -.135), V(0, 1.475, -.060)
WING = V(.215, .775, 0)
FAN = V(-.150, .690, .130)
TAIL = V(.060, .680, -.130)
k.detail = dict(Head=1.6, TubeL=1.8, TubeR=1.8, Parasol=.75, Tail=.9, Neck=1.2, WingL=1.0, Fan=1.2)
k.bone("Root", (0, 0, 0))
k.bone("Body", B, "Root")
k.bone("Neck", NECK, "Body")
k.bone("Head", HEAD - V(0, .105, .010), "Neck")
k.bone("Mast", MAST, "Body")
k.bone("Parasol", SHADE - V(0, .06, 0), "Mast")
k.bone("Fan", FAN, "Body")
k.bone("Dish", FAN + V(-.150, .010, .130), "Fan")
k.bone("Tail", TAIL, "Body")
k.bone("Tail2", TAIL + V(.105, -.270, -.230), "Tail")
for S, s in (("L", 1), ("R", -1)):
    k.bone("Tube" + S, HEAD + V(.108 * s, 0, -.020), "Head")
    k.bone("Wing" + S, WING * V(s, 1, 1), "Body")

# ------------------------------------------------------------------------------------------------ body with eight sides

R8, H8 = .206, .078
W8 = R8 * math.sin(math.pi / 8)


def plain_side(x, y):
    return panel(W8 - .008, H8 - .012, .0046, [(everywhere(x), WHITE)])(x, y)


def louvers(x, y):
    layers, relief = shutters(x, y, W8 - .014, H8 - .018, .0165)
    return [(everywhere(x), PALE)] + layers, relief


def name_side(x, y):
    layers, relief = plain_side(x, y)
    return layers + [(text("MARINER 10", x, y + .0535, .0118), DARK)], relief


def ends(p, d):
    layers, folds = foil(p, **NIGHT, size=.05, depth=.0032)
    edge = d > R8 * .924 * .86
    where, heads = screws(p[..., 0], p[..., 2], [(math.cos(t) * .177, math.sin(t) * .177) for t in (np.arange(16) + .5) * TAU / 16], .0046)
    return layers + [(edge, PALE), (edge & where, ALU)], np.where(edge, heads, folds) + groove(d - R8 * .924 * .86, .003, .003)


body = k.at(B)
body.add("body", prism(corners(8, R8), .008, H8, .007, (0, 0, 0), arc=1), None, None,
         drum(8, R8, H8, lambda n, x, y: choose(n, {(2,): name_side, (1, 3, 5, 7): louvers}, x, y, plain_side), ends), "Body")
body.at((0, .022, R8 * .924 + .001)).badge("Mercury", "Body", .042)


def belly(p, u, v):
    layers, folds = foil(p, **SILVER, seed=6)
    return layers + [(np.abs(p[..., 1] + .118) < .0055, DARK)], np.where(np.abs(p[..., 1] + .118) < .0055, .002, folds)


body.add("belly", puffed(lathe([(.172, -.070), (.170, -.084), (.140, -.118), (.080, -.140), (0, -.146)], (0, 0, 0)), (0, -.08, 0), .006, .07), 40, 12, belly, "Body", inside=(0, -.09, 0))
# The nose for light that nobody sees, and a trap for grains from the Sun
violet = body.at((.085, -.112, .098), frame((0, 1, 0), (.25, -.10, 1)))
violet.box("violet nose", (.026, .022, .055), faces((.026, .022, .055), base=WHITE, front=lambda a, b: ([(rect(a, b, .018, .014, .003) < 0, BLACK)], plate(rect(a, b, .018, .014, .003), -.004) + np.where(rect(a, b, .018, .014, .003) < 0, .002 * np.sin(b * TAU / .007), 0)), round=lambda a, b: ([], groove(a - .02, .002, .002))), "Body")
trap = body.at((-.070, -.120, .100), frame((-.2, -.35, 1), (0, 1, 0)))
trap.add("trap", lathe([(0, .030), (.018, .030), (.021, .046), (.027, .048), (.029, .040), (.029, -.020)], (0, 0, 0)), 20, None, bands((0, .26, COPPER), (.26, .46, DARK), base=ALU, grooves=(.62,)), "Body")
for i, (x, z) in enumerate(((.110, -.120), (-.110, -.120))):
    foot = body.at((x, -.115, z), frame((x * 2, -1, z * 2)))
    foot.add(f"jet foot{i}", lathe([(0, .024), (.010, .024), (.014, .018), (.014, -.02)], (0, 0, 0)), 12, None, "dark", "Body", plain=True)
    foot.at((0, .026, 0)).bell(f"jet{i}", .013, .024, "Body", like="jet0" if i else None, columns=12)
body.cable("body cable", ((-.10, .079, .050), (-.120, .088, -.02), (-.085, .086, -.085), (-.02, .090, -.115), (0, .120, -.150)), "Body", .0060, 14)

# ------------------------------------------------------------------------------------------------ the parasol

RP, DROP, N = .455, .150, 8
shade_ = k.at(SHADE)


def canopy(u, v):
    """Cloth between eight ribs: it hangs a little, and its edge curves inwards."""
    s = np.interp(v, [0, .47, .50, .53, 1], [0, 1, 1, 1, 0])
    thick = np.interp(v, [0, .47, .5, .53, 1], [.0045, .0045, 0, -.0045, -.0045])
    q = np.abs(np.mod(u * N, 1) - .5) * 2                                           # 1 on a rib, 0 in between
    sag = 1 - q ** 2
    r = RP * s * (1 - .085 * sag * s ** 2)
    h = -DROP * s ** 1.9 - .022 * sag * s * (1.15 - .5 * s) + thick
    a = u * TAU
    return vec(np.cos(a) * r, h, np.sin(a) * r)


canopy.rows = np.concatenate([V(0, .06, .13, .20, .27, .34, .41, .47), [.5], 1 - V(0, .06, .13, .20, .27, .34, .41, .47)[::-1]])
canopy.poles = (True, True)
CLOTH = ((.905, .880, .820), .16, 0, 0)


def cloth(p, u, v):
    up = v < .5
    s = np.interp(v, [0, .47, .5, .53, 1], [0, 1, 1, 1, 0])
    q = np.abs(np.mod(u * N, 1) - .5) * 2
    rib = (1 - q) * TAU / N * .5 * s * RP                                           # distance to the nearest rib
    middle = q * TAU / N * .5 * s * RP
    weave = .00035 * (np.sin(p[..., 0] * TAU / .0055) + np.sin(p[..., 2] * TAU / .0055))
    gold, folds = foil(p, light=((1.0, .850, .520), .60, 0, .45), middle=((.960, .740, .400), .56, 0, .45), deep=((.860, .610, .290), .52, 0, .45), size=.060, depth=.0040, seed=8)
    hem = np.abs(s - .945) < .013
    stitch = (np.abs(rib - .0085) < .0010) & (np.mod(s * RP, .0130) < .0078)
    hem_stitch = (np.minimum(np.abs(s - .925), np.abs(s - .965)) * RP < .0009) & (np.mod(u * 150, 1) < .6)
    layers = gold + [(up, CLOTH), (up & (stitch | hem_stitch), GREY), (up & hem, CORAL), (up & (s < .13), PALE)]
    wrinkle = .0035 * np.sin((noise(p, .16, 2, 3) * 3 + s * 7) * TAU) * smooth(-rib, -.05, -.005) * smooth(s, .2, .5)
    relief = np.where(up, weave + groove(rib, .0032, .0030) + groove(middle, .0016, .0012) + wrinkle + groove(s - .13, .004, .002), folds)
    return layers, relief


shade_.add("canopy", canopy, N * 6, None, cloth, "Parasol", inside=(0, -.35, 0), detail=.95)
# The main engine sticks out through the parasol, on the side of the Sun
shade_.add("engine foot", lathe([(.030, .034), (.046, .026), (.058, .008), (.062, -.004)], (0, 0, 0)), 28, None, bands((0, .4, DARK), base=ALU, grooves=(.42,)), "Parasol", inside=(0, 0, 0))
shade_.at((0, .032, 0)).bell("engine", .046, .078, "Parasol", columns=28)
for i in range(N):
    t = (i + .5 + .5) * TAU / N
    way = V(math.cos(t), 0, math.sin(t))
    tip = way * (RP + .006) + V(0, -DROP - .004, 0)
    shade_.add(f"tip{i}", pin(tip - way * .020 + V(0, .012, 0), tip + way * .010 - V(0, .006, 0), .0050, .0065), 8, None, "alu", "Parasol", plain=True)
    line = [way * RP * s + V(0, -DROP * s ** 1.9 - .012, 0) for s in (.10, .40, .70, .97)]
    shade_.add(f"rib{i}", tube(along(*line), .0042), 6, 6, "alu", "Parasol", plain=True)
    shade_.add(f"stretch{i}", tube(along(V(0, -.170, 0) + way * .014, way * RP * .52 + V(0, -DROP * .52 ** 1.9 - .013, 0)), .0036), 6, 1, "alu", "Parasol", plain=True)
shade_.add("slider", lathe([(.012, -.148), (.022, -.152), (.024, -.158), (.024, -.182), (.018, -.190), (.010, -.192)], (0, 0, 0)), 18, None, bands((.30, .70, DARK), base=ALU), "Parasol", inside=(0, -.17, 0))
bend = [MAST - V(0, .010, 0), MAST + V(0, .20, -.028), MAST + V(0, .42, .002), SHADE - V(0, .17, 0), SHADE - V(0, .002, 0)]
k.here.add("mast", tube(along(*bend), .0125), 14, 22, rod(WHITE, (.20, .55), .03, ALU), ("Mast", "Parasol", lambda v: smooth(v, .72, .84)))
k.at(MAST).add("mast foot", lathe([(.014, .060), (.022, .056), (.026, .046), (.026, .016), (.040, .010), (.042, .004), (.042, -.02)], (0, 0, 0)), 20, None, bands((.30, .60, DARK), base=ALU, grooves=(.28,)), "Mast", inside=(0, .02, 0))

# ------------------------------------------------------------------------------------------------ head: two telescopes that move apart from each other

k.here.add("neck", lathe([(.030, .110), (.030, -.050)], NECK), 18, 6, lambda p, u, v: ([(everywhere(u), DARK)], .0028 * np.cos(p[..., 1] * TAU / .0140)), "Neck", inside=NECK)
k.at(NECK).add("neck foot", lathe([(.030, .024), (.046, .018), (.054, .006), (.056, -.024), (.056, -.040)], (0, 0, 0)), 24, None, bands((0, .40, ALU), base=GREY, grooves=(.42,)), "Body", inside=(0, -.02, 0))
head = k.at(HEAD)
head.at((0, -.105, -.010)).add("neck turn", lathe([(.028, .026), (.046, .023), (.052, .016), (.052, -.014), (.046, -.021), (.028, -.024)], (0, 0, 0)), 24, None, bands((.28, .72, DARK), base=ALU, ribs=(.32, .68, 20)), "Head", inside=(0, 0, 0))
# One post with an axle through it: every telescope hangs on its own side and turns on its own
post = (.0185, .072, .034)
head.at((0, -.026, -.020)).box("post", post, faces(post, base=PALE, front=panel(.012, .062, .0036), back=panel(.012, .062, .0036), sides=lambda a, b: ([(np.hypot(a, b - .026) < .026, DARK)], plate(np.hypot(a, b - .026) - .026, .002))), "Head", .010, .006)
head.at((0, 0, -.020)).add("axle", lathe([(0, .050), (.024, .050), (.027, .046), (.027, .024), (.020, .022), (.020, -.022), (.027, -.024), (.027, -.046), (.024, -.050), (0, -.050)], (0, 0, 0), (1, 0, 0)), 20, None, bands((.36, .64, ALU), base=DARK, ribs=(.18, .34, 12)), "Head")
# Between them a small nose that feels how warm the ground is
nose = (.0170, .0230, .030)
head.at((0, -.034, .042)).box("nose", nose, faces(nose, base=WHITE, front=lambda a, b: ([(np.hypot(a, np.abs(b) - .0105) < .0085, COPPER), (np.hypot(a, np.abs(b) - .0105) < .0062, BLACK)], plate(np.hypot(a, np.abs(b) - .0105) - .0085, .0015)), sides=lambda a, b: ([], groove(a, .0018, .002))), "Head", .007, .004, detail=2.2)
RT, RE = .0720, .0570
APART = .108


def paint_tube(p, u, v):
    z, a = p[..., 2], np.arctan2(p[..., 1], p[..., 0])
    layers = [(everywhere(u), WHITE), (z > .118, BLACK), (np.abs(z - .066) < .0058, DARK), (np.abs(z + .062) < .0050, DARK), (z < -.150, GREY), (np.abs(z + .015) < .0030, CORAL)]
    where, heads = screws(np.mod(a, TAU / 6) * RT, z, [(x, y) for x in (.018, .056) for y in (.084, -.044, -.082)], .0036)
    relief = heads + groove(z - .030, .0018, .0022) + groove(z + .100, .0018, .0022) + plate(np.abs(z - .066) - .0058, .0028) + plate(np.abs(z + .062) - .0050, .0028) + np.where(z < -.152, .0022 * np.cos(a * 18), 0)
    return layers + [(where, ALU)], relief


for S, s in (("L", 1), ("R", -1)):
    tube_ = head.at((APART * s, 0, 0))
    more = dict(like="telescopeL") if s < 0 else {}
    tube_.add("telescope" + S, lathe([(RE * 1.05, .060), (RE * 1.06, .118), (.0640, .142), (.0685, .145), (.0725, .141), (.0735, .112), (RT, .106), (RT, -.148), (.0650, -.160), (.0330, -.172), (0, -.174)], (0, 0, 0), AHEAD, UP), 36, None,
              paint_tube, "Tube" + S, inside=(0, 0, -.05), detail=2.0, **more)
    tube_.at((0, 0, .076)).eye(RE, "Tube" + S, "" if s > 0 else "2", first="", columns=40)
    # Each telescope has a small finder on top, to know where it looks
    tube_.at((0, .0845, -.010)).add("finder" + S, lathe([(0, .052), (.0085, .052), (.0095, .062), (.0128, .063), (.0140, .058), (.0140, -.052), (.010, -.058), (0, -.058)], (0, 0, 0), AHEAD, UP), 14, None,
                                   bands((0, .14, GLASS), (.14, .30, DARK), base=ALU, grooves=(.55,)), "Tube" + S, like="finderL" if s < 0 else None)
    for j, z in enumerate((-.045, .025)):
        tube_.at((0, .0705, z)).box(f"finder foot{S}{j}", (.0055, .012, .0055), faces((.0055, .012, .0055), base=DARK), "Tube" + S, .002, .001, 1, like="finder footL0" if s < 0 or j else None)
    k.here.cable("eye cable" + S, (HEAD + V(.090 * s, -.010, -.162), HEAD + V(.080 * s, -.060, -.196), HEAD + V(.050 * s, -.130, -.150), NECK + V(.040 * s, .040, -.070), NECK + V(.050 * s, -.030, -.060)), ("Tube" + S, "Body", lambda v: smooth(v, .1, .9)), .0056, 14)

# ------------------------------------------------------------------------------------------------ wings that sail on sunlight

HW = (.300, .0060, .122)
tilt = unit(V(0, .62, .78))


def sail(a, b):
    field, sunk = cells(a, b, HW[0] - .012, HW[2] - .012, 12, 5, ((.105, .090, .270), .84, 0, .5))
    # Every third row is a mirror, that throws away heat
    mirror = (np.mod(np.floor((b + HW[2] - .012) / (2 * (HW[2] - .012)) * 5), 2) == 1) & (np.abs(a) < HW[0] - .012) & (np.abs(b) < HW[2] - .012)
    strip = np.abs(np.mod(a / .0121, 1) - .5) > .46
    where, heads = screws(a, b, [(i * (HW[0] - .0055), j * (HW[2] - .0055)) for i in np.linspace(-1, 1, 5) for j in (-1, 1)], .0032)
    return [(everywhere(a), WHITE)] + field + [(mirror, ((.66, .67, .70), .90, 0, .9)), (mirror & strip, GREY), (where, ALU)], sunk + heads


def sail_back(a, b):
    ribs = np.minimum(np.abs(np.mod(a + .050, .100) - .050), np.abs(np.abs(b) - .050))
    return [(everywhere(a), ((.230, .230, .245), .30, 0, 0)), (ribs < .0042, GREY), (np.maximum(np.abs(a) - HW[0], np.abs(b) - HW[2]) > -.008, WHITE)], plate(ribs - .0042, .0035)


for S, s in (("L", 1), ("R", -1)):
    root = WING * V(s, 1, 1)
    rise = math.radians(8)
    out = V(s * math.cos(rise), math.sin(rise), 0)
    normal = unit(tilt - out * (tilt @ out))
    axes = np.stack([out * s, normal, np.cross(out * s, normal)])
    k.at(root).knuckle("wing joint" + S, (1, 0, 0), .026, .030, "Wing" + S, WHITE, like="wing jointL" if s < 0 else None)
    for i, q in enumerate((1, -1)):
        k.here.add(f"wing arm{S}{i}", tube(along(root + out * .02, root + out * .090 + axes[2] * .080 * q), .0080), 8, 2, rod(ALU, (.5,), .14, DARK), "Wing" + S, like="wing armL0" if s < 0 or i else None)
    wing = k.at(root + out * (.085 + HW[0]), axes)
    wing.box("wing" + S, HW, faces(HW, base=WHITE, top=sail, under=sail_back), "Wing" + S, .008, .0032, 1, like="wingL" if s < 0 else None)
    # Small jets and an eye for the Sun at the tips, as on the real one
    end = wing.at((s * (HW[0] + .016), .004, 0))
    end.box("wing end" + S, (.014, .014, .036), faces((.014, .014, .036), base=GREY, top=lambda a, b: ([(np.hypot(a, b) < .008, GLASS)], plate(np.hypot(a, b) - .009, .0015))), "Wing" + S, .006, .004, like="wing endL" if s < 0 else None)
    for i, q in enumerate((1, -1)):
        end.at((0, 0, .036 * q), frame((0, 0, q), (0, 1, 0))).bell(f"wing jet{S}{i}", .0100, .020, "Wing" + S, like="wing jetL0" if s < 0 or i else None, columns=10)

# ------------------------------------------------------------------------------------------------ the dish on its arm, and a tail that feels magnetism

elbow = FAN + V(-.085, -.045, .060)
DISH = FAN + V(-.150, .010, .130)
k.at(FAN).knuckle("fan joint", unit(V(1, 0, 1)), .022, .034, "Fan", WHITE, like=None)
k.here.add("fan arm", tube(bent(FAN, elbow, DISH, radius=.035), .0110), 12, None, rod(WHITE, (.45,), .08, ALU), "Fan")
aim = unit(V(-.42, .50, .76))
fan = k.at(DISH, frame(aim))
fan.add("dish back", lathe([(0, .030), (.022, .028), (.026, .020), (.026, -.016), (.018, -.024), (0, -.026)], (0, 0, 0)), 16, None, bands((.40, .70, DARK), base=ALU), "Dish")
fan.at((0, .030, 0)).dish(.138, .044, "Dish", ribs=10, columns=48, thick=.008, middle=.14, hoops=(.48, .78), back=PALE)
fan.add("dish horn", lathe([(0, .112), (.012, .112), (.016, .100), (.007, .092), (.007, .040), (.016, .030)], (0, 0, 0)), 14, None, bands((0, .34, WHITE), base=ALU), "Dish")
for i in range(3):
    t = i * TAU / 3
    way = V(math.cos(t), 0, math.sin(t))
    fan.strut(f"dish strut{i}", way * .085 + V(0, .047, 0), way * .008 + V(0, .106, 0), .0030, "Dish", columns=6)

END1 = TAIL + V(.105, -.270, -.230)
END2 = END1 + V(.180, -.090, -.260)
k.at(TAIL).knuckle("tail joint", (1, 0, 0), .024, .036, "Tail", WHITE, like="fan joint")
k.here.add("tail", tube(along(TAIL, END1), .0100), 10, 5, rod(WHITE, (.35, .65), .06, ALU), "Tail")
k.at(END1).knuckle("tail joint2", unit(V(1, 0, .4)), .018, .028, "Tail2", WHITE, like="fan joint")
k.here.add("tail2", tube(along(END1, END2), .0085), 10, 5, rod(WHITE, (.35, .65), .06, ALU), "Tail2", like="tail")
for i, at in enumerate((END1 * .55 + END2 * .45, END2)):
    k.at(at, frame(unit(END2 - END1))).box(f"magnet{i}", (.022, .030, .022), faces((.022, .030, .022), base=WHITE, round=lambda a, b: ([], groove(rect(a, b, .013, .020, .004), .0018, .002))), "Tail2", like="magnet0" if i else None)

k.make([{"Eye", "Eye2"}, {"LidTop", "LidTop2"}, {"LidBottom", "LidBottom2"}, {"TubeL", "TubeR"}, {"Head"}, {"Neck"}, {"Parasol", "Mast"}, {"WingL"}, {"Fan", "Dish"}, {"Tail", "Tail2"}],
       faded((1.0, .94, .80), .45, .40, .75), heated(.22), chips(.55), pits(.6), powder((.52, .47, .41), .30, UP, .34, .25))
