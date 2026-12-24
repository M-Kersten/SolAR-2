"""Juno, the one you meet at Jupiter. Positions are (side, up, front), side + on its own left.
A queen in armour: the vault of titanium is the head, the dish is the crown and the three solar wings are the skirt."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")]
from family import *

k = Cast("Juno")
BIG = 1.24                                                                          # the head, against the first drawing
B, NECK, HEAD = V(0, .780, 0), V(0, .908, -.005), V(0, 1.118, .005)
CROWN = HEAD + V(0, .126, -.012) * BIG
WINGS = dict(L=60, R=-60, B=180)                                                    # degrees from straight ahead, to its own left
LONG, WIDE, GAP = .245, .140, .012
DROOP = (10, 25, 38)
k.detail = dict(Head=1.7, Dish=1.1, Neck=1.3, WingL1=1.0, WingL2=1.0, WingL3=1.0)
k.bone("Root", (0, 0, 0))
k.bone("Body", B, "Root")
k.bone("Neck", NECK - V(0, .04, 0), "Body")
k.bone("Head", HEAD - V(0, .135, 0), "Neck")
k.bone("Dish", CROWN, "Head")

# ------------------------------------------------------------------------------------------------ body with six sides

R6, H6 = .232, .076
W6 = R6 * .5
KIT = dict(light=((.800, .560, .390), .60, 0, .75), middle=((.640, .420, .280), .54, 0, .75), deep=((.450, .280, .185), .48, 0, .75))


def patches(x, y):
    """Six flat antennas feel the warmth deep under the clouds."""
    layers, folds = foil(np.stack([x, y, x * 0], -1), **KIT, size=.040, depth=.0030)
    plate_ = rect(x, y, .070, .058, .006)
    grid = (np.abs(np.mod(x + .070, .0280) - .014) < .0112) & (np.abs(np.mod(y + .058, .0290) - .0145) < .0117)
    where, heads = screws(x, y, [(i * .080, j * .060) for i in (-1, 1) for j in (-1, 1)], .0044)
    return layers + [(plate_ < 0, WHITE), ((plate_ < -.004) & grid, COPPER), (where, ALU)], np.where(plate_ < .003, plate(plate_, .003) + .0016 * grid, folds) + heads


def front_side(x, y):
    layers, folds = foil(np.stack([x, y, x * 0], -1), **KIT, size=.040, depth=.0030)
    cover = rect(x, y, .100, .062, .010)
    where, heads = screws(x, y, [(i * .090, j * .052) for i in (-1, 1) for j in (-1, 1)], .0048)
    slats, blinds = shutters(np.abs(x) - .070, y, .016, .034, .0115)
    return layers + [(cover < 0, WHITE), (where, ALU)] + slats, np.where(cover < .004, plate(cover, .003) + heads + blinds, folds)


def hinge_side(x, y):
    layers, folds = foil(np.stack([x, y, x * 0 + .3], -1), **KIT, size=.040, depth=.0030)
    bar = rect(x, y - .030, .100, .022, .006)
    return layers + [(bar < 0, TITAN), (np.abs(np.abs(x) - .070) + (bar > -.004) < .012, DARK)], np.where(bar < .004, plate(bar, .003), folds)


def deck(p, d):
    top = p[..., 1] > 0
    layers, folds = foil(p, **KIT, size=.045, depth=.0028)
    edge = d > R6 * .866 * .86
    r = np.hypot(p[..., 0], p[..., 2])
    where, heads = screws(p[..., 0], p[..., 2], [(math.cos(t) * .150, math.sin(t) * .150) for t in np.arange(12) * TAU / 12 + .26], .0050)
    return layers + [(top, PALE), (edge, TITAN), (top & where, ALU)], np.where(top, heads + groove(r - .105, .002, .0024), np.where(edge, 0, folds)) + groove(d - R6 * .866 * .86, .0025, .003)


body = k.at(B)
body.add("body", prism(corners(6, R6, 0), .010, H6, .007, (0, 0, 0), arc=1), None, None,
         drum(6, R6, H6, lambda n, x, y: choose(n, {(1,): front_side, (0, 2, 4): hinge_side}, x, y, patches), deck, 0), "Body")
# side 0 = left front, 1 = front, 2 = right front, 3 = right back, 4 = back, 5 = left back
body.at((0, 0, R6 * .866 + .001)).badge("Jupiter", "Body", .046)


def petticoat(p, u, v):
    layers, folds = foil(p, **KIT, seed=3)
    y = p[..., 1]
    band = np.abs(y + .105) < .0065
    return layers + [(band, TITAN)], np.where(band, .002, folds)


body.add("petticoat", puffed(lathe([(.190, -.066), (.186, -.082), (.160, -.105), (.120, -.150), (.100, -.176), (.060, -.182)], (0, 0, 0)), (0, -.1, 0), .006, .07), 42, 14, petticoat, "Body", inside=(0, -.10, 0))
body.at((0, -.186, 0), frame((0, -1, 0))).bell("motor", .064, .105, "Body", columns=28)
for i, (x, y, z) in enumerate(((.105, 1, -.105), (-.105, 1, -.105), (.150, -1, .075), (-.150, -1, .075))):
    foot = body.at((x, .076 * y, z), frame((0, y, 0)))
    foot.add(f"jet post{i}", lathe([(0, .070), (.012, .068), (.016, .060), (.016, .036), (.011, .030), (.011, .008), (.022, .002), (.022, -.004)], (0, 0, 0)), 14, None,
             bands((0, .34, DARK), base=ALU, grooves=(.40,)), "Body", like="jet post0" if i else None)
    for j, way in enumerate((V(1, .5, 0), V(-.5, .5, .87), V(-.5, .5, -.87))):
        foot.at(V(0, .052, 0) + unit(way) * .014, frame(way)).bell(f"jet{i}{j}", .0095, .020, "Body", like="jet00" if i or j else None, columns=10)

# Three passengers of aluminium: Jupiter with his lightning, Juno with her magnifying glass, Galileo with his telescope
FIGURE = [(0, .0560), (.0055, .0545), (.0078, .0500), (.0078, .0455), (.0052, .0410), (.0052, .0390), (.0110, .0365), (.0122, .0320), (.0100, .0200), (.0135, .0060), (.0145, .0020), (.0145, -.002)]
for i, x in enumerate((-.052, 0, .052)):
    man = body.at((x, .078, .138 - abs(x) * .12))
    man.add(f"figure{i}", lathe(FIGURE, (0, 0, 0)), 14, None, lambda p, u, v: ([(everywhere(u), ((.800, .795, .790), .62, 0, 1)), (v > .90, GOLD)], groove(p[..., 1] - .0395, .0012, .0014)), "Body", like="figure0" if i else None, detail=2.4, wear=.3)
    for s in (1, -1):
        man.add(f"arm{i}{s}", tube(along((.0100 * s, .0335, 0), (.0165 * s, .0300, .004), (.0170 * s, .0310, .0130)), .0030), 6, 4, "alu", "Body", plain=True)
bolt = body.at((-.052 + .017, .078 + .030, .1450))
bolt.add("lightning", tube(polyline((0, -.012, 0), (.004, .002, 0), (-.003, .004, 0), (.002, .020, 0)), .0021, (0, 0, 1)), 5, None, "gold", "Body", plain=True)
glass = body.at((.017, .078 + .036, .1530))
glass.add("magnifier", tube(lambda t: vec(np.cos(t * TAU) * .0072, np.sin(t * TAU) * .0072 + .008, t * 0), .0014, (0, 0, 1)), 6, 14, "gold", "Body", plain=True)
glass.strut("magnifier grip", (0, -.010, 0), (0, .001, 0), .0014, "Body", columns=6)
body.at((.052, .078 + .044, .1400)).strut("telescope", (0, 0, 0), (.004, .011, .026), .0032, "Body", columns=8)

# Two thin feelers that hear radio and plasma
for i, s in enumerate((1, -1)):
    foot = body.point(.050 * s, -.050, -.196)
    k.here.add(f"feeler{i}", tube(along(foot, foot + V(.16 * s, -.21, -.19), foot + V(.30 * s, -.46, -.34)), lambda v: .0055 - .0030 * v), 6, 5, "copper", "Body", plain=True)

# ------------------------------------------------------------------------------------------------ the wings


def wing_top(a, b):
    field, sunk = cells(a, b, WIDE - .010, LONG / 2 - .012, 6, 5, ((.075, .085, .255), .82, 0, .5))
    where, heads = screws(a, b, [(i * (WIDE - .0045), j * (LONG / 2 - .0055)) for i in (-1, 0, 1) for j in (-1, 1)], .0030)
    return [(everywhere(a), WHITE)] + field + [(where, ALU)], sunk + heads


def wing_under(a, b):
    ribs = np.minimum(np.abs(np.mod(a + .035, .070) - .035), np.abs(np.mod(b + .040, .080) - .040))
    return [(everywhere(a), ((.250, .250, .265), .30, 0, 0)), (ribs < .0036, GREY), (np.maximum(np.abs(a) - WIDE, np.abs(b) - LONG / 2) > -.008, WHITE)], plate(ribs - .0036, .0030)


HALF = (WIDE, .0055, LONG / 2)
for S, heading in WINGS.items():
    a = math.radians(heading)
    d = V(math.sin(a), 0, math.cos(a))
    at = B + V(0, .032, 0) + d * (R6 * .866 + .004)
    parent = "Body"
    # Two arms from the body to the first panel
    across = np.cross(UP, d)
    for i, s in enumerate((1, -1)):
        k.here.add(f"wing arm{S}{i}", tube(along(at + across * .070 * s, at + across * .082 * s + d * .055 - UP * .004), .0085), 8, 3, rod(TITAN, (.5,), .16, DARK), "Wing" + S + "1", like="wing armL0" if S != "L" or i else None)
    k.bone("Wing" + S + "1", at, parent)
    at = at + d * .055 - UP * .004
    for n, droop in enumerate(DROOP):
        t = math.radians(droop)
        out, normal = d * math.cos(t) - UP * math.sin(t), UP * math.cos(t) + d * math.sin(t)
        bone = f"Wing{S}{n + 1}"
        if n:
            k.bone(bone, at, f"Wing{S}{n}")
        place = k.at(at + out * (LONG / 2 + GAP / 2), frame(normal, out))
        place.box(f"panel{S}{n}", HALF, faces(HALF, base=WHITE, top=wing_top, under=wing_under), bone, .006, .0030, 1, like="panelL0" if S != "L" or n else None)
        # Hinges
        for i, s in enumerate((1, -1)):
            k.at(at + across * .085 * s).knuckle(f"hinge{S}{n}{i}", across, .0095, .026, bone, TITAN, DARK, like="hingeL00" if S != "L" or n or i else None)
        at = at + out * (LONG + GAP)
    if S == "B":
        end = k.at(at, frame(unit(out * .98 + UP * .05), (0, 1, 0)))
        end.truss("mast", .30, .022, 6, bone, .60, "titan", .0042)
        for i, h in enumerate((.17, .31)):
            end.at((0, h, 0)).box(f"magnet{i}", (.022, .016, .020), faces((.022, .016, .020), base=WHITE, round=lambda a, b: ([], groove(rect(a, b, .012, .009, .003), .0018, .002))), bone, like="magnet0" if i else None)

# ------------------------------------------------------------------------------------------------ neck and head

k.here.add("collar", lathe([(.046, .052), (.064, .046), (.082, .020), (.094, .008), (.094, -.006)], B + V(0, H6 + .002, 0)), 28, None, bands((.30, .52, GOLD), base=TITAN, grooves=(.28, .54)), "Body", inside=B + V(0, H6, 0))
k.here.add("neck", lathe([(.036, .115), (.036, -.060)], NECK), 20, 7, lambda p, u, v: ([(everywhere(u), DARK)], .0030 * np.cos(p[..., 1] * TAU / .0145)), "Neck", inside=NECK)
k.at(HEAD - V(0, .150, .005)).add("neck ring", lathe([(.030, .022), (.050, .019), (.056, .012), (.056, -.010), (.048, -.018), (.030, -.020)], (0, 0, 0)), 24, None, bands((.30, .70, GOLD), base=TITAN, grooves=(.28, .72)), "Head", inside=(0, 0, 0))
for i, s in enumerate((1, -1)):
    k.here.cable(f"neck cable{i}", (NECK + V(.058 * s, -.066, -.052), NECK + V(.062 * s, .000, -.066), NECK + V(.056 * s, .050, -.072), HEAD + V(.055 * s, -.110, -.080)), ("Body", "Head", lambda v: smooth(v, .15, .90)), .0066, 14, "copper" if i else "cable")

head = k.at(HEAD, np.eye(3) * BIG)
HH = .112
HELM = [(-.092, .118), (.092, .118), (.150, .030), (.128, -.092), (.070, -.128), (-.070, -.128), (-.128, -.092), (-.150, .030)]
RE = .071


def helm(p, u, v):
    """The walls of the vault are one centimetre of titanium, against the radiation of Jupiter."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    s, ax = np.sign(x), np.abs(x)
    front, top, under = z > .1165, y > HH - .002, y < -HH + .002
    cheek = (ax > .093) & (z > .031) & ~top & ~under                                # the slanted plates beside the eye
    temple = (ax > .127) & (z < .029) & (z > -.0915) & ~top & ~under
    behind = (z < -.092) & ~top & ~under
    r = np.hypot(x, y)
    layers, relief = [(everywhere(u), TITAN)], np.zeros(u.shape)
    # Rivets along the seams
    rivet = lambda t, w: (np.abs(np.mod(t + .011, .022) - .011) ** 2 + w ** 2) ** .5
    run = np.hypot(ax - .092, z - .118)
    for where, along_, edge in ((cheek, y, np.minimum(run - .010, .096 - run)), (temple, y, np.minimum(np.hypot(ax - .150, z - .030) - .010, .114 - np.hypot(ax - .150, z - .030)))):
        dot = rivet(along_, edge)
        layers.append((where & (dot < .0032), ALU))
        relief = np.where(where, relief + .0016 * smooth(-dot, -.0036, -.0016), relief)
    # Slots of the visor in the cheeks, a gold line over the brow
    slot = rect(np.mod(y + .006, .018) - .009, run - .053, .0036, .026, .0034)
    slot = np.where(np.abs(y + .012) < .045, slot, 1)
    layers.append((cheek & (slot < 0), BLACK))
    relief = np.where(cheek, relief + plate(slot, -.003, .0015), relief)
    brow = np.abs(y - .083) < .0052
    layers.append((brow & ~top & ~under & ~behind, GOLD))
    relief = np.where(~top & ~under & ~behind, relief + plate(np.abs(y - .083) - .0052, .0022, .0015), relief)
    name = temple & text("JUNO", (-z - .032) * s, y - .020, .034)
    layers.append((name, DARK))
    where, heads = screws(x, y, [(i * .080, j * .090 - .004) for i in (-1, 1) for j in (-1,)], .0050)
    layers += [(front & (r < RE * 1.17), BLACK), (front & where, ALU)]
    relief = np.where(front, relief + heads, relief)
    fins = behind & (rect(x, y, .055, .070, .006) < 0)
    layers.append((fins, GREY))
    relief = np.where(fins, .0035 * np.sin(y * TAU / .018), relief)
    seam = np.minimum(np.abs(ax - .040), 1)
    relief = np.where(top, groove(seam, .002, .003) + groove(np.hypot(x, z + .012) - .066, .002, .003), relief)
    layers.append((top & (np.abs(x) < .0055) & (z > .050), CORAL))
    return layers, relief


head.add("helm", prism(HELM, .016, HH, .012, (0, 0, 0), arc=2), None, None, helm, "Head", detail=1.9)
head.at((0, 0, .118)).add("eye rim", lathe([(RE * 1.13, -.030), (RE * 1.11, .012), (RE * 1.15, .021), (RE * 1.22, .023), (RE * 1.28, .018), (RE * 1.30, .006), (RE * 1.30, -.012)], (0, 0, 0), AHEAD, UP), 56, None,
                          bands((0, .38, BLACK), (.62, 1, TITAN), base=GOLD, grooves=(.62,)), "Head", inside=(0, 0, -.03))
head.at((0, 0, .118 - RE * .36)).eye(RE, "Head", lid=((.800, .775, .740), .50, 0, .5), slots=True)
# Beside the head: the cameras that find the way by the stars, like earrings
for i, s in enumerate((1, -1)):
    ear = head.at((.146 * s, .018, -.034), frame(V(s, .12, .10)))
    ear.add(f"star eye{i}", lathe([(0, .030), (.016, .030), (.020, .044), (.027, .046), (.031, .038), (.031, .012), (.038, .006), (.038, -.012)], (0, 0, 0)), 24, None,
            bands((0, .24, GLASS), (.24, .44, DARK), (.72, 1, GOLD), base=TITAN, grooves=(.70,)), "Head", like="star eye0" if i else None)

# The crown listens to Earth
crown = k.at(CROWN, frame(V(0, 1, -.22)) * 1.12)
crown.add("crown foot", lathe([(.030, .034), (.034, .022), (.050, .010), (.062, .002), (.062, -.040)], (0, 0, 0)), 28, None, bands((.52, .72, GOLD), base=TITAN, grooves=(.50, .74)), "Dish", inside=(0, 0, 0))
crown.at((0, .032, 0)).dish(.168, .066, "Dish", "crown", back=PALE, ribs=12, columns=60, thick=.008, middle=.16, hoops=(.50, .80), paint_front=lambda p, d, a: ([(d > .158, GOLD)], 0))
for i in range(12):
    t = (i + .5) * TAU / 12
    way = V(math.cos(t), 0, math.sin(t))
    crown.at((0, .032, 0)).add(f"point{i}", pin(way * .170 + V(0, .058, 0), way * .184 + V(0, .088, 0), .0050, .0066), 8, None, "gold", "Dish", plain=True)
crown.add("crown horn", lathe([(0, .098), (.010, .098), (.014, .110), (.020, .112), (.022, .104), (.014, .080), (.016, .040), (.026, .030)], (0, 0, 0)), 20, None, bands((0, .20, BLACK), (.20, .42, GOLD), base=WHITE), "Dish")

k.make([{"Eye"}, {"LidTop"}, {"LidBottom"}, {"Head"}, {"Neck"}, {"Dish"}, {"WingL1"}, {"WingL2", "WingR2", "WingB2"}, {"WingL3", "WingR3", "WingB3"}],
       faded((.95, .84, .66), .70, .40, .72), heated(.36), chips(.5), pits(.55, .0075, (.16, .09, .05), (.62, .50, .38)))
