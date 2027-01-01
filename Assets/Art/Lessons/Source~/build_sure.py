"""Draws the last picture of every lesson, "How sure are we?", for players of 13 and older. Run it from this folder:
   python3 build_sure.py [name of one planet]
It writes ../<Planet>/<Planet>_Sure.png and the one with Dutch words in ../<Planet>/Dutch. Every picture has three strips, and how
they are drawn says how sure it is: what somebody measured is in full ink, what follows from that is a sketch in pencil, and what
nobody knows yet is in the dark. Every fact in them has a source in Docs/Lessons/README.md."""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

from ink_kit import HERE, SCALE, SIZE, X, Y, Mask, Print, cloud, curve, down, font, shade, smooth, stone
from build_earth import sputnik
from build_mercury import craters
from build_neptune import neptune, ring
from build_saturn import cassini, saturn
from build_uranus import diamond, sideways, stars
from build_venus import ground, lander

WORDS = {"en": ("Measured", "Worked out", "Still a mystery"), "nl": ("Gemeten", "Uitgepuzzeld", "Nog een raadsel")}
INK, CREAM, RED, YELLOW, NIGHT = "14282a", "f8ecd0", "9c2418", "f6c679", ("16393d", "061517")
GRAPHITE, SHADOW, FAINT = ("aaa797", "34352f"), ("3a7377", "1b474b"), ("68a8a6", "2f7377")
# A strip is as wide as the picture, and so high
HIGH, GAP = 320, 20


# --- What all pictures have in common ---

def night(p, seed, count=46):
    p.ink(None, *NIGHT, np.clip(.25 + np.hypot(X - 620, Y - 120) / 900, 0, 1))
    if count:
        stars(p, seed, count)


def question(p, x=828, y=164, size=250):
    p.flat(Mask().text("?", x, y, size, "mm"), YELLOW)


def paper(p):
    """Squared paper, for what somebody works out."""
    p.ink(None, "fbf2dc", "e6d5ae", .24)
    lines = Mask()
    for at in range(20, 1000, 48):
        lines.line([(at, -10), (at, HIGH + 20)], 2.4)
        if at < HIGH:
            lines.line([(-10, at), (1010, at)], 2.4)
    p.ink(lines, "a9c2bb", "8fb0aa", .3, cover=.62)


def pencil(p, *lines, width=7., cover=1.):
    """Every line goes over the paper twice, like in a quick sketch."""
    mask, again = Mask(), Mask()
    for k, points in enumerate(lines):
        mask.line(points, width)
        again.line([(x + 2.5 * math.sin(i * .21 + k), y + 3 + 2 * math.cos(i * .17 + k)) for i, (x, y) in enumerate(points)], width * .45)
    p.ink(again, *GRAPHITE, .48, hard=.3, cover=.55 * cover)
    p.ink(mask, *GRAPHITE, .74, hard=.3, cover=cover)


def hatch(p, place, step=15, width=4., cover=.7):
    """A shadow in pencil: slanted lines within a shape."""
    lines = Mask()
    for at in range(-400, 1400, step):
        lines.line([(at, HIGH + 10), (at + 260, -10)], width)
    p.ink(lines.within(place), *GRAPHITE, .5, hard=.3, cover=cover)


def point(tip, way, size=26):
    """The head of an arrow, for the pencil."""
    a = math.atan2(way[1], way[0])
    return [(tip[0] - size * math.cos(a + s * .5), tip[1] - size * math.sin(a + s * .5)) if s else tip for s in (-1, 0, 1)]


def arrow(points):
    (ax, ay), (bx, by) = points[-2], points[-1]
    return points, point((bx, by), (bx - ax, by - ay))


def pen(p, tip, angle=-38, long=190):
    """The pencil itself, with its tip where the last line ends."""
    a = math.radians(angle)
    at = lambda points: [(tip[0] + u * math.cos(a) - v * math.sin(a), tip[1] + u * math.sin(a) + v * math.cos(a)) for u, v in points]
    p.ink(Mask().shape([(x + 8, y + 12) for x, y in at([(0, 0), (34, -13), (long, -13), (long, 13), (34, 13)])]), "8a7a5a", "6a5a40", .5, cover=.35)
    p.ink(Mask().shape(at([(0, 0), (34, -13), (34, 13)])), "f0d2a0", "c8975a", .4)
    p.ink(Mask().shape(at([(0, 0), (12, -5), (12, 5)])), *GRAPHITE, .9)
    p.ink(Mask().shape(at([(34, -13), (long - 34, -13), (long - 34, 13), (34, 13)])), "f0a23c", "b8561e", np.clip(.3 + (Y - tip[1]) / 400 + .3, 0, 1))
    p.ink(Mask().shape(at([(34, -13), (long - 34, -13), (long - 34, -4), (34, -4)])), "ffd27a", "e8983a", .3)
    p.ink(Mask().shape(at([(long - 34, -13), (long - 20, -13), (long - 20, 13), (long - 34, 13)])), "f4ead0", "8a7a66", .5)
    p.ink(Mask().shape(at([(long - 20, -13), (long, -12), (long + 5, 0), (long, 12), (long - 20, 13)])), "e8705a", "a13c22", .4)


def waves(y, start=-20, end=1020, high=7, long=38, lift=0.):
    return [(x, y + high * math.sin(x / long + lift)) for x in range(start, end + 1, 8)]


# --- Earth: Sputnik ---

def earth_measured(p):
    p.ink(None, "fbdc9c", "ec9a45", np.clip(.1 + Y / 420, 0, 1))
    p.ink(Mask().shape(curve([(-40, 262), (160, 232), (390, 268), (640, 240), (860, 266), (1040, 244)]) + [(1040, 420), (-40, 420)]), "5f9f7c", "1f5a4c", down(220, 330))
    sound = Mask()
    for r in (84, 122, 160):
        sound.line(ring(526, 152, r, -42, 42), 7).line(ring(526, 152, r, 138, 222), 7)
    p.flat(sound, RED)
    sputnik(p, 526, 152, 37, -14)
    # The clock that counts one round
    x, y, r = 830, 168, 106
    p.ink(Mask().circle(x + 8, y + 12, r + 14), "8a4a2c", "5a2c1c", .5, cover=.4)
    p.ink(Mask().shape([(x - 17, y - r - 32), (x + 17, y - r - 32), (x + 17, y - r), (x - 17, y - r)]), "e9713f", "a13c22", .4)
    p.ink(Mask().circle(x, y, r + 12), "e9713f", "8f3020", np.clip(.3 + (X - x + Y - y) / 420, 0, 1))
    p.ink(Mask().circle(x, y, r), "fffaf0", "e9d8b2", np.clip(.1 + np.hypot(X - x, Y - y) / 420, 0, 1))
    marks = Mask()
    for k in range(12):
        c, s = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)
        marks.line([(x + c * (r - 16), y + s * (r - 16)), (x + c * (r - 7), y + s * (r - 7))], 6)
    p.flat(marks, INK)
    p.flat(Mask().text("96", x, y - 14, 92, "mm").text("min", x, y + 50, 48, "mm"), INK)


def earth_worked_out(p):
    paper(p)
    # Its tone falls while it flies past, fastest when it is nearest
    pencil(p, [(300, 292), (300, 116)], [(288, 280), (560, 280)], *arrow([(540, 280), (566, 280)]), width=6)
    tone = [(318 + 218 * t, 200 + 62 * math.tanh((t - .5) * 7)) for t in np.linspace(0, 1, 44)]
    p.flat(Mask().line(tone, 10), "c23a22")
    pencil(p, *arrow([(576, 196), (618, 196)]), width=8)
    x, y, r = 764, 172, 66
    hatch(p, Mask().circle(x, y, r).cut(Mask().circle(x - 24, y - 22, r)))
    turn = lambda points, a=math.radians(-24): [(x + (u - x) * math.cos(a) - (v - y) * math.sin(a), y + (u - x) * math.sin(a) + (v - y) * math.cos(a)) for u, v in points]
    way = turn(ring(x, y, 136, 0, 360, .42))
    behind = Mask().dashes([q for q in way[80:] if math.dist(q, (x, y)) > r + 5], 6, 16, 12)
    p.ink(behind, *GRAPHITE, .7)
    pencil(p, ring(x, y, r), way[:82], curve([(x - 40, y - 34), (x - 14, y - 46), (x + 2, y - 24), (x - 20, y - 6), (x - 8, y + 18), (x - 26, y + 34)]))
    at = way[16]
    p.flat(Mask().circle(*at, 13), "c23a22")
    pen(p, (way[2][0] + 4, way[2][1] - 4), -46, 170)


def earth_mystery(p):
    night(p, 5)
    far = np.hypot(X - 520, Y - 1180)
    p.ink(Mask().circle(520, 1180, 960), "4f9aa0", "16393d", np.clip((960 - far) / 50, 0, 1), cover=.9)
    p.ink(Mask().circle(520, 1180, 936), "1c474c", "0a2427", np.clip((936 - far) / 90, 0, 1))
    # It burns up, and only its glow shows where it was
    way = curve([(226, 128), (350, 146), (470, 178), (566, 220)], steps=24)
    for wide, inks, cover in ((46, ("a8452b", "6a2116"), .45), (30, ("e9713f", "b8472a"), .8), (15, ("f6c679", "ec9a45"), 1.)):
        tail = Mask()
        for i, (a, b) in enumerate(way):
            tail.circle(a, b, max(1.5, wide / 2 * (i / len(way)) ** .8))
        p.ink(tail, *inks, .3, cover=cover)
    p.ink(Mask().circle(566, 220, 13), "fffaf0", "fff0c8", .1)
    sparks, random = Mask(), np.random.default_rng(6)
    for _ in range(26):
        t = random.uniform(.2, 1.12)
        a, b = 226 + 340 * t, 128 + 92 * t ** 1.5
        sparks.circle(a + random.uniform(-16, 26), b + random.uniform(-32, 32) * t, random.uniform(2.4, 5.6))
    p.flat(sparks, YELLOW)
    question(p)


# --- Mars: the round stones ---

def mars_measured(p):
    p.ink(None, "fbd9a0", "e99650", np.clip(.1 + Y / 380, 0, 1))
    p.ink(Mask().shape(curve([(-40, 214), (200, 190), (480, 206), (760, 184), (1040, 204)]) + [(1040, 420), (-40, 420)]), "c65a35", "7a2a1a", down(170, 330))
    # A ruler, and the stones to the same scale: 60 units are 1 cm. The largest one is 4 cm
    start, cm, top = 350, 60, 218
    p.ink(Mask().shape([(start - 14, top + 8), (944, top + 8), (944, top + 88), (start - 14, top + 88)]), "5a1c12", "3a100a", .5, cover=.5)
    p.ink(Mask().shape([(start - 20, top), (938, top), (938, top + 80), (start - 20, top + 80)]), "fff3d4", "dcb878", .28)
    marks = Mask()
    for k in range(0, 20):
        marks.line([(start + k * cm / 2, top + 1), (start + k * cm / 2, top + (24 if k % 2 == 0 else 14))], 4.5)
    p.flat(marks, INK)
    for x, wide, seed, inks in ((start + 2 * cm, 4 * cm, 12, ("efc08c", "8a4a2c")), (start + 5.6 * cm, 2 * cm, 31, ("d8c6a8", "6f5a4a")), (start + 7.4 * cm, 1.2 * cm, 44, ("e6a06a", "8c3d24")), (start + 8.8 * cm, .7 * cm, 52, ("c9b9a0", "5f4c40"))):
        stone(p, x, top - wide / 2 * .78, wide / 2, 1, seed, inks)
    p.flat(Mask().text("4 cm", start + 2 * cm, top + 52, 48, "mm"), RED)


def mars_worked_out(p):
    paper(p)
    bed = curve([(330, 166), (450, 182), (610, 210), (770, 232), (920, 238)], steps=20)
    at = lambda x: float(np.interp(x, [q[0] for q in bed], [q[1] for q in bed]))
    for k, lift in enumerate((74, 48)):
        p.ink(Mask().dashes([(x, at(x) - lift - 5 * math.sin(x / 26 + k)) for x in range(470 + k * 22, 912, 6)], 7, 46, 26), "5fa8a8", "2b6a6e", .5)
    pencil(p, bed)
    for x, r, round_, seed in ((396, 36, 0, 12), (610, 31, .5, 12), (820, 27, 1, 12)):
        outline = [(x + r * 1.05 * math.cos(a) * f, at(x) - r + r * math.sin(a) * f) for a, f in zip(np.linspace(0, 2 * math.pi, 7 if round_ == 0 else 9 if round_ == .5 else 40), [1, .92, 1.08, .95, 1.06, .93, 1] * 6)] if round_ < 1 else ring(x, at(x) - r, r)
        outline = outline if round_ != .5 else curve(outline[:-1], True, 5)
        p.ink(Mask().shape(outline), "fbf2dc", "e6d5ae", .24)
        hatch(p, Mask().shape(outline).cut(Mask().circle(x - r * .5, at(x) - r * 1.5, r)), 12)
        pencil(p, list(outline) + [outline[0]])
    # How far they rolled
    y = 284
    pencil(p, [(400, y), (516, y)], [(704, y), (820, y)], point((394, y), (-1, 0)), point((826, y), (1, 0)), width=6)
    p.flat(Mask().text("50 km", 610, y, 56, "mm"), "c23a22")
    pen(p, (884, 232), -46, 150)


def mars_mystery(p):
    night(p, 7, 0)
    surface = waves(74, high=8, long=46)
    p.ink(Mask().shape(surface + [(1020, 420), (-20, 420)]), "1f5358", "08201f", down(60, 320))
    p.ink(Mask().line(surface, 7), "5fa39d", "2b6a6e", .4)
    # Very small, and maybe never there at all
    for x, y, long, r, turn in ((372, 196, 62, 25, -18), (560, 246, 50, 21, 24), (596, 138, 40, 18, -34), (214, 250, 42, 18, 12)):
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        ends = [(x - c * long / 2, y - s * long / 2), (x + c * long / 2, y + s * long / 2)]
        p.ink(Mask().line(ends, 2 * r + 9), *FAINT, .2, cover=.9)
        p.ink(Mask().line(ends, 2 * r - 3), "1c4a4e", "0c2a2c", .5)
        p.ink(Mask().circle(x + c * long * .22, y + s * long * .22, r * .42), *FAINT, .25)
        tails = Mask()
        for k in (-.5, 0, .5):
            tails.line(curve([(ends[0][0] + k * 14 * -s, ends[0][1] + k * 14 * c), (ends[0][0] - c * 30 + (k * 30 + 7) * -s, ends[0][1] - s * 30 + (k * 30 + 7) * c), (ends[0][0] - c * 58 + (k * 44 - 7) * -s, ends[0][1] - s * 58 + (k * 44 - 7) * c)]), 4.5)
        p.ink(tails, *FAINT, .3)
    question(p)


# --- Venus: Venera 13 ---

def venus_measured(p):
    p.ink(None, "f9cf7e", "dd7a35", np.clip(.1 + Y / 360, 0, 1))
    ground(p, 226, 7)
    lander(p, 452, 292, 236)
    # Hotter than an oven
    x, top, bottom = 668, 54, 226
    p.ink(Mask().line([(x, top), (x, bottom)], 46).circle(x, bottom + 26, 40), "fbf3e0", "d8c096", .25)
    p.ink(Mask().line([(x, top + 14), (x, bottom)], 20).circle(x, bottom + 26, 27), "f0835c", "a13c22", .45)
    marks = Mask()
    for k in range(6):
        marks.line([(x + 23, top + 10 + k * 30), (x + 42, top + 10 + k * 30)], 5)
    p.flat(marks, INK)
    wide, high, y = 128, 50, 132
    p.ink(Mask().shape([(x + 180 - wide, y - high), (x + 177 + wide, y - high + 4), (x + 180 + wide, y + high - 2), (x + 184 - wide, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text("464 °C", x + 180, y - 1, 64, "mm"), RED)


def venus_worked_out(p):
    paper(p)
    # The same opening from above, twice in one year
    slopes = Mask()
    for x, y, r, far in ((412, 186, 40, 104), (716, 176, 66, 128)):
        for k in range(16):
            a = k * math.pi / 8 + .2
            slopes.line([(x + math.cos(a) * (r + 20), y + math.sin(a) * (r + 20) * .86), (x + math.cos(a) * (far - 14 * (k % 2)), y + math.sin(a) * (far - 14 * (k % 2)) * .86)], 4.5)
    p.ink(slopes, *GRAPHITE, .5, hard=.3, cover=.7)
    small = ring(412, 186, 40, high=.9)
    large = curve([(650, 176), (672, 124), (724, 112), (776, 138), (790, 184), (756, 232), (700, 238), (660, 214)], True)
    for shape in (small, large):
        p.ink(Mask().shape(shape), "8a877a", "2c2d28", .62, hard=.3, cover=.85)
        pencil(p, list(shape) + [shape[0]], width=8)
    pencil(p, *arrow([(532, 184), (578, 184)]), width=8)
    p.flat(Mask().text("1991", 562, 76, 60, "mm"), "c23a22")
    pen(p, (796, 190), -36, 160)


def venus_mystery(p):
    night(p, 9, 0)
    p.ink(Mask().shape([(-20, 236), (60, 220), (150, 150), (196, 128), (238, 130), (300, 186), (420, 226), (520, 240), (520, 420), (-20, 420)]), *SHADOW, np.clip(.35 + (Y - 130) / 190, 0, 1), cover=.85)
    for k, y in enumerate((196, 232, 272, 312)):
        line = waves(y, 260 - k * 90, 1020, 9 + 2 * k, 30 + 8 * k, k * 1.4)
        p.ink(Mask().shape(line + [(1020, 420), (line[0][0], 420)]), ("2b6a6e", "235a5f", "1b4a4e", "143b3f")[k], ("1b474b", "153c40", "0f3033", "0a2427")[k], down(y - 12, y + 60), cover=.96)
        p.ink(Mask().line(line, 5.5), "7fbab4", "3a7377", .35, cover=.8)
    question(p, 800, 142, 236)


# --- Mercury: the ice ---

def mercury_measured(p):
    p.ink(None, "2f7377", "12454a", np.clip(.15 + Y / 420, 0, 1))
    stars(p, 11, 26, lambda a, b: b < 230 and a > 330)
    x, y, r = 842, 292, 216
    ball = Mask().circle(x, y, r)
    p.ink(ball, "e6c094", "6b4631", np.clip(.2 + (X - x + r) / (2.2 * r), 0, 1))
    craters(p, x, y + 40, r * .84, 5, 17, ball)
    # Near the pole, some of them shine back
    bright = Mask().circle(806, 118, 25, 10).circle(858, 104, 20, 8).circle(884, 136, 27, 11)
    p.ink(Mask().circle(806, 118, 33, 15).circle(858, 104, 28, 12).circle(884, 136, 35, 16), "5a4438", "1c1613", .7)
    p.ink(bright, "fff6d8", "f6c679", .22)
    # A dish on Earth
    p.ink(Mask().shape(curve([(-40, 288), (180, 268), (420, 284), (600, 318)]) + [(600, 420), (-40, 420)]), "5f9f7c", "1f5a4c", .5)
    stand = Mask().line([(352, 284), (380, 222)], 11).line([(412, 284), (384, 222)], 11).line([(362, 258), (402, 258)], 8)
    p.ink(stand, "f4ead0", "8a7a66", .5)
    a = math.radians(-22)
    turn = lambda points: [(384 + u * math.cos(a) - v * math.sin(a), 204 + u * math.sin(a) + v * math.cos(a)) for u, v in points]
    p.ink(Mask().shape(turn(curve([(20, -84), (-14, -52), (-27, 0), (-14, 52), (20, 84)]))), "f4ead0", "8a7a66", np.clip((Y - 120) / 170, 0, 1))
    p.ink(Mask().shape(turn(curve([(20, -84), (34, -40), (37, 0), (34, 40), (20, 84), (8, 40), (4, 0), (8, -40)], True))), "fffdf2", "c0b89e", .35)
    p.ink(Mask().line(turn([(22, 0), (74, 0)]), 7).circle(*turn([(78, 0)])[0], 9), "e9713f", "a13c22", .4)
    p.flat(Mask().dashes([(470 + 320 * t, 156 - 62 * t) for t in np.linspace(0, 1, 60)], 8, 24, 18), CREAM)
    back = Mask()
    for k, far in enumerate((64, 104, 146, 190)):
        back.line(ring(826, 110, far, 176, 216), 10 - k)
    p.flat(back, YELLOW)


def mercury_worked_out(p):
    paper(p)
    edge = curve([(250, 176), (352, 168), (420, 132), (462, 160), (506, 246), (560, 276), (640, 280), (716, 272), (762, 240), (800, 156), (838, 130), (900, 166), (980, 172)])
    hatch(p, Mask().shape(edge + [(980, 420), (250, 420)]).cut(Mask().shape([(q[0], q[1] + 34) for q in edge] + [(980, 430), (250, 430)])), 16)
    pencil(p, edge, width=8)
    for x, tall, wide, lean in ((568, 76, 30, -10), (628, 116, 38, 4), (690, 66, 28, 12)):
        foot = 274
        shape = [(x - wide / 2, foot), (x - wide / 2 + lean, foot - tall * .7), (x + lean * 1.4, foot - tall), (x + wide / 2 + lean, foot - tall * .66), (x + wide / 2, foot)]
        p.ink(Mask().shape(shape), "d4ecec", "7fb8c0", .34)
        pencil(p, shape + [shape[0]], [shape[2], (x + lean * .3, foot)], width=6)
    word = Mask().text("H", 590, 78, 88, "mm").text("2", 640, 104, 52, "mm").text("O", 694, 78, 88, "mm")
    p.flat(word, "c23a22")
    pen(p, (842, 126), -28, 140)


def mercury_mystery(p):
    night(p, 13)
    p.ink(Mask().shape(curve([(-40, 226), (120, 220), (250, 206), (310, 232), (360, 266), (480, 276), (600, 266), (650, 228), (710, 204), (860, 220), (1040, 224)]) + [(1040, 420), (-40, 420)]), *SHADOW, np.clip(.3 + (Y - 200) / 120, 0, 1), cover=.9)
    p.ink(Mask().shape(curve([(380, 268), (430, 248), (500, 255), (560, 246), (592, 266), (480, 282)], True)), "a8d4d0", "4f9a9c", .35, cover=.85)
    # Did it come from a comet?
    head = (560, 142)
    for far, wide, inks, cover in ((330, 92, ("2b6a6e", "16393d"), .8), (270, 56, ("6fb0a8", "2b6a6e"), .75), (190, 26, ("dff0e4", "8fc3ba"), .8)):
        a = math.radians(203)
        c, s = math.cos(a), math.sin(a)
        tail = [(head[0] + c * u - s * v, head[1] + s * u + c * v) for u, v in ((0, -wide * .28), (far * .5, -wide * .5), (far, -wide * .42), (far * .93, 0), (far * 1.02, wide * .46), (far * .5, wide * .5), (0, wide * .28))]
        p.ink(Mask().shape(tail), *inks, np.clip(np.hypot(X - head[0], Y - head[1]) / far, 0, 1), cover=cover * np.clip(1.15 - np.hypot(X - head[0], Y - head[1]) / far, 0, 1)[..., None])
    p.ink(Mask().circle(*head, 23), "fffdf2", "a8d4d0", shade(*head, 26))
    question(p, 842, 150, 236)


# --- Jupiter: the sea in Europa ---

def europa(p, x, y, r):
    ball = Mask().circle(x, y, r)
    p.ink(ball, "fffaf0", "8fb0b0", np.clip(.32 + ((X - x) * .6 + (Y - y) * .5) / (2.1 * r), 0, 1))
    random, lines = np.random.default_rng(4), Mask()
    for _ in range(12):
        a, b = random.uniform(0, 2 * math.pi), random.uniform(1.8, 3.4)
        one, two = (x + r * math.cos(a), y + r * math.sin(a)), (x + r * math.cos(a + b), y + r * math.sin(a + b))
        lines.line(curve([one, ((one[0] + two[0]) / 2 + random.uniform(-.3, .3) * r, (one[1] + two[1]) / 2 + random.uniform(-.3, .3) * r), two]), random.uniform(3, 6))
    p.ink(lines.within(ball), "d98a5c", "8a4426", .4, cover=.85)


def jupiter_measured(p):
    p.ink(None, "2f7377", "12454a", np.clip(.1 + Y / 460, 0, 1))
    stars(p, 15, 30)
    # The magnetism of Jupiter bends around something in there
    x, y, r = 556, 172, 92
    lines = Mask()
    for k in range(-4, 5):
        side = math.copysign(1, k) if k else 1
        bend = 64 * math.exp(-abs(k) * .42)
        lines.line(curve([(x + k * 64 - 14, -30), (x + k * 62 + side * bend * .35, y - 84), (x + k * 58 + side * bend * 1.15, y), (x + k * 62 + side * bend * .35, y + 84), (x + k * 64 - 14, 350)]), 7)
    p.flat(lines, YELLOW)
    p.ink(Mask().circle(x, y, r + 12), "2f7377", "12454a", .4)
    europa(p, x, y, r)
    # The spacecraft Galileo: an umbrella, a body and a long pole
    gx, gy, u = 838, 116, 11.5
    a = math.radians(-28)
    at = lambda points: [(gx + (b * math.cos(a) - d * math.sin(a)) * u, gy + (b * math.sin(a) + d * math.cos(a)) * u) for b, d in points]
    p.ink(Mask().line(at([(-1, 3), (-15, 6)]), 5).line(at([(1, 3), (7, 6)]), 5), "f4ead0", "8a7a66", .3)
    p.ink(Mask().shape(at([(-1.9, .4), (1.9, .4), (1.6, 6.4), (-1.6, 6.4)])), "ffd88a", "8a5420", .4)
    p.ink(Mask().shape(at([(6, 5), (8.6, 5.4), (8.3, 7.8), (5.7, 7.3)])), "8a7a66", "2c241c", .5)
    p.ink(Mask().shape(at(curve([(-5.4, -2.6), (-3, -.2), (0, .7), (3, -.2), (5.4, -2.6)]))), "e8c070", "8a5420", .5)
    p.ink(Mask().shape(at(curve([(-5.4, -2.6), (0, -1.1), (5.4, -2.6), (0, -3.7)], True))), "ffe6a8", "c8883c", .35)
    p.ink(Mask().line(at([(0, -2.4), (0, -5.6)]), 4), "f4ead0", "8a7a66", .3)


def jupiter_worked_out(p):
    paper(p)
    x, y, r = 560, 170, 128
    inner = ring(x, y, r - 54)
    p.ink(Mask().circle(x, y, r - 20), "a8d8dc", "5fa8b4", .42)
    p.ink(Mask().circle(x, y, r - 54), "fbf2dc", "e6d5ae", .24)
    hatch(p, Mask().circle(x, y, r - 54), 15)
    pencil(p, ring(x, y, r), ring(x, y, r - 20), inner)
    swell = Mask()
    for k in range(10):
        a = k * 36 + 10
        swell.line([(x + (r - 37 + 5 * math.sin(d * 1.9)) * math.cos(math.radians(a + d * 2.4)), y + (r - 37 + 5 * math.sin(d * 1.9)) * math.sin(math.radians(a + d * 2.4))) for d in np.linspace(-4.4, 4.4, 14)], 5)
    p.ink(swell, "2b7a88", "14505c", .6)
    # Salt water lets electricity through
    bolt = [(806, 62), (752, 164), (794, 164), (764, 262), (858, 138), (812, 138), (846, 62)]
    p.ink(Mask().shape(bolt), "f6c679", "ec9a45", .35)
    pencil(p, bolt + [bolt[0]], width=7)
    pencil(p, curve([(740, 196), (716, 214), (690, 212)]), point((684, 210), (-1, -.15), 20), width=6)
    pen(p, (850, 62), -8, 120)


def jupiter_mystery(p):
    night(p, 17, 0)
    p.ink(None, "1f5358", "06181b", np.clip(.05 + Y / 330, 0, 1), cover=.9)
    # Below the ice
    ice = [(-20, -20), (-20, 58), (60, 92), (120, 64), (210, 112), (300, 70), (380, 98), (470, 60), (560, 106), (650, 74), (740, 94), (830, 58), (920, 102), (1020, 66), (1020, -20)]
    p.ink(Mask().shape(ice), "7fb8b2", "24585c", down(-10, 104), cover=.9)
    p.ink(Mask().line(ice[1:-1], 6), "cfe5d6", "5fa39d", .35)
    # Something, or nothing at all
    for x, y, s, cover in ((430, 190, 1., 1.), (606, 232, .62, .8), (250, 232, .5, .65)):
        arms = Mask()
        for k in range(-3, 4):
            arms.line(curve([(x + k * 15 * s, y + 6 * s), (x + k * 19 * s + 9 * s, y + 40 * s), (x + k * 15 * s - 9 * s, y + 74 * s), (x + k * 21 * s + 5 * s, y + (100 - 7 * abs(k)) * s)]), 6.5 * s)
        p.ink(arms, *SHADOW, .32, cover=cover)
        bell = curve([(x - 62 * s, y + 10 * s), (x - 54 * s, y - 32 * s), (x, y - 62 * s), (x + 54 * s, y - 32 * s), (x + 62 * s, y + 10 * s), (x + 30 * s, y + 2 * s), (x, y + 12 * s), (x - 30 * s, y + 2 * s)], True)
        p.ink(Mask().shape(bell), "4f9a9c", "1b474b", np.clip(.25 + (Y - y + 62 * s) / (110 * s), 0, 1), cover=cover)
        p.flat(Mask().circle(x - 15 * s, y - 16 * s, 6.5 * s, 8.5 * s).circle(x + 15 * s, y - 16 * s, 6.5 * s, 8.5 * s), "f6e8b8")
    question(p, 838, 196, 230)


# --- Saturn: the rings ---

def saturn_measured(p):
    p.ink(None, "2f7377", "12454a", np.clip(.1 + Y / 420, 0, 1))
    stars(p, 19, 22, lambda a, b: b < 200)
    # The rings above, and the clouds of the planet below
    far = np.hypot(X - 620, (Y + 620) * 1.0)
    for inner, outer, light, dark, amount in ((560, 600, "a8946c", "4a3a28", .5), (604, 676, "fff0cc", "a87c46", .3), (686, 704, "ecd4a4", "86623a", .4)):
        band = smooth(far, inner - 2, inner + 2) * (1 - smooth(far, outer - 2, outer + 2))
        p.ink(None, light, dark, np.clip(amount + .18 * np.sin(far * .8) * np.sin(far * .23), 0, 1), cover=band[..., None])
    low = np.hypot(X - 560, Y - 1560)
    p.ink(Mask().circle(560, 1560, 1318), "fdf0c8", "b8803c", np.clip((1318 - low) / 80 + .12 * np.sin(low / 6), 0, 1))
    rain, random = Mask(), np.random.default_rng(3)
    for _ in range(64):
        a, t = random.uniform(330, 960), random.uniform(0, 1)
        rain.circle(a, 104 + 130 * t + 10 * math.cos((a - 620) / 130), random.uniform(3.2, 6.6))
    p.flat(rain, "f2fbf4")
    fall = Mask()
    for a in (408, 742, 856):
        fall.arrow([(a, 128), (a, 206)], 8)
    p.flat(fall, YELLOW)
    cassini(p, 572, 158, 11.5, -.5)


def saturn_worked_out(p):
    paper(p)
    c, s = math.cos(-.3), math.sin(-.3)
    lean = lambda x, y, points: [(x + (u - x) * c - (v - y) * s, y + (u - x) * s + (v - y) * c) for u, v in points]
    for x, r, rings in ((430, 62, True), (826, 62, False)):
        y = 178
        hatch(p, Mask().circle(x, y, r).cut(Mask().circle(x - 22, y - 20, r)))
        if rings:
            for far in (88, 100, 112, 124):
                points = lean(x, y, ring(x, y, far, high=.32))
                pencil(p, points[:81], [q for q in points[80:] if math.dist(q, (x, y)) > r + 4][:30], [q for q in points[80:] if math.dist(q, (x, y)) > r + 4][-30:], width=5)
        else:
            p.ink(Mask().dashes(lean(x, y, ring(x, y, 112, 0, 180, .32)), 4, 8, 20), *GRAPHITE, .4, cover=.6)
        pencil(p, ring(x, y, r), lean(x, y, curve([(x - 54, y - 22), (x, y - 12), (x + 54, y - 22)])), width=7)
    # A very long time
    x, y = 628, 148
    glass = [(x - 34, y - 62), (x + 34, y - 62), (x + 30, y - 34), (x + 5, y), (x + 30, y + 34), (x + 34, y + 62), (x - 34, y + 62), (x - 30, y + 34), (x - 5, y), (x - 30, y - 34)]
    p.ink(Mask().shape([(x - 17, y - 22), (x + 17, y - 22), (x + 2, y - 2), (x - 2, y - 2)]).shape([(x - 28, y + 58), (x, y + 26), (x + 28, y + 58)]), "f6c679", "c8883c", .4)
    pencil(p, glass + [glass[0]], [(x - 44, y - 64), (x + 44, y - 64)], [(x - 44, y + 64), (x + 44, y + 64)], [(x, y), (x, y + 30)], width=6)
    pencil(p, *arrow([(572, 252), (690, 252)]), width=8)
    pen(p, (886, 150), -40, 140)


def saturn_mystery(p):
    night(p, 21, 30)
    # How many candles?
    x, top, foot = 620, 176, 300
    away = np.hypot(X - x, (Y - 92) * 1.1)
    p.ink(None, "f6c679", "e9813f", .3, cover=(np.clip(1 - away / 330, 0, 1) ** 2 * .6)[..., None])
    p.ink(Mask().circle(x, foot, 236, 22), "3a7377", "16393d", .4)
    for wide, a, b, inks in ((186, 236, foot - 4, ("e8b070", "8a4a24")), (134, top, 240, ("f4d8a0", "a8682c"))):
        p.ink(Mask().shape([(x - wide, a), (x + wide, a), (x + wide, b), (x - wide, b)]).circle(x, b, wide, 15), *inks, np.clip(.2 + np.abs(X - x) / (wide * 1.5), 0, 1))
        p.ink(Mask().circle(x, a, wide, 16), "fff6e0", "e6c48c", .25)
        drops = Mask()
        for k in range(-5, 6):
            drops.line([(x + k * wide / 5.5, a + 7), (x + k * wide / 5.5, a + 20 + 11 * ((k * 7) % 3))], 17)
        p.ink(drops, "fff6e0", "e6c48c", .25)
    # Of course it has a ring
    p.ink(Mask().line(ring(x, 232, 254, 0, 180, .17), 13), "fff0cc", "a87c46", .32)
    p.ink(Mask().line(ring(x, 232, 284, 4, 176, .17), 6), "ecd4a4", "86623a", .4)
    for k in (-3, -2, 2, 3):
        a = x + k * 38
        p.ink(Mask().line([(a, top - 2), (a, top - 52)], 12), ("9fd4cc", "f0835c")[k % 2], ("2b7a80", "a13c22")[k % 2], .4)
        p.ink(Mask().shape(curve([(a, top - 94), (a + 10, top - 70), (a, top - 58), (a - 10, top - 70)], True)), "fffaf0", "f6b84c", .35)
    question(p, x, top - 64, 158)


# --- Uranus: on its side ---

def uranus_measured(p):
    p.ink(None, "2f7377", "12454a", np.clip(.1 + Y / 460, 0, 1))
    stars(p, 23, 30, lambda a, b: not 360 < a < 800)
    x, y, r = 560, 168, 70
    upright = Mask().dashes([(x, b) for b in range(34, 300, 3)], 6, 15, 12)
    p.flat(upright, CREAM)
    axis = (.985, -.139, .1)
    sideways(p, x, y, r, axis, (-.5, .5, .7), dot=False)
    a = math.radians(8)
    p.flat(Mask().line([(x + r * 1.0, y + r * 1.0 * math.tan(a)), (x + 236, y + 236 * math.tan(a))], 9).line([(x - r * 1.02, y - r * math.tan(a)), (x - 236, y - 236 * math.tan(a))], 9), "e8482c")
    p.flat(Mask().arrow(ring(x, y, 186, -88, 2), 8), YELLOW)
    wide, high, lx, ly = 74, 46, 826, 86
    p.ink(Mask().shape([(lx - wide, ly - high), (lx + wide - 3, ly - high + 4), (lx + wide, ly + high - 2), (lx - wide + 4, ly + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text("98°", lx, ly - 1, 64, "mm"), RED)


def uranus_worked_out(p):
    paper(p)
    x, y, r = 652, 176, 92
    hatch(p, Mask().circle(x, y, r).cut(Mask().circle(x - 32, y - 28, r)))
    a = math.radians(28)
    pole = lambda far: (x + far * math.sin(a), y - far * math.cos(a))
    pencil(p, ring(x, y, r), [pole(r + 3), pole(r + 42)], [pole(-r - 3), pole(-r - 34)])
    pencil(p, *arrow(ring(x, y, r + 34, -48, -8)), width=7)
    # Another world comes flying
    bx, by, br = 440, 166, 42
    hatch(p, Mask().circle(bx, by, br), 12)
    pencil(p, ring(bx, by, br), *[[(bx - 58 - k * 3, by + k * 21), (bx - 112 - 16 * (k % 2), by + k * 21 + 4)] for k in (-1, 0, 1)])
    burst = Mask()
    for k in range(9):
        b = math.radians(140 + k * 11)
        burst.line([(x - r + 2 - 12 + 24 * math.cos(b) * .7, y - 4 + 34 * math.sin(b)), (x - r - 12 + (52 + 14 * (k % 2)) * math.cos(b) * .6, y - 4 + (62 + 14 * (k % 2)) * math.sin(b))], 7)
    p.flat(burst, "c23a22")
    pen(p, (pole(r + 42)[0] + 3, pole(r + 42)[1] - 2), -14, 170)


def uranus_mystery(p):
    night(p, 25, 0)
    p.ink(None, "2f8f96", "0a2e36", np.clip(.3 + Y / 300, 0, 1), cover=.72)
    fall = Mask()
    spots = ((330, 226, 27), (452, 196, 23), (528, 246, 34), (600, 150, 27), (690, 236, 24), (204, 258, 22), (536, 92, 17), (692, 96, 17))
    for a, b, size in spots:
        fall.line([(a, b - size * 1.5), (a, b - size * 3.1)], 4).line([(a + size * .6, b - size * 1.4), (a + size * .6, b - size * 2.3)], 3.4)
    p.flat(fall, "8fd0d4")
    for seed, (a, b, size) in enumerate(spots):
        diamond(p, a, b, size, seed)
    question(p, 842, 166)


# --- Neptune: warm inside, and a moon that was caught ---

def neptune_measured(p):
    p.ink(None, "2f7377", "12454a", np.clip(.1 + Y / 460, 0, 1))
    stars(p, 27, 30, lambda a, b: a > 700 or b > 250)
    x, y, r = 560, 170, 92
    neptune(p, x, y, r, clouds=((.34, -.5, .2, .05), (-.2, -.1, .6, .04)))
    # As long as they are strong: one in, and more than two out
    unit = 96
    p.flat(Mask().arrow([(x - r - 30 - unit, y + 30), (x - r - 30, y + 30)], 14), YELLOW)
    sun = Mask().circle(x - r - 30 - unit - 46, y + 30, 20)
    for k in range(8):
        c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
        sun.line([(x - r - 172 + c * 28, y + 30 + s * 28), (x - r - 172 + c * 38, y + 30 + s * 38)], 6)
    p.flat(sun, YELLOW)
    heat = Mask()
    for k, b in enumerate((-62, 0, 62)):
        start = x + math.sqrt(r * r - min(b * b, r * r * .9)) + 24
        long = unit * (1 if k < 2 else .6) * 1.25
        heat.arrow([(start + long * t, y + b + 9 * math.sin(t * 2 * math.pi)) for t in np.linspace(0, 1, 24)], 15)
    p.flat(heat, "f0835c")


def neptune_worked_out(p):
    paper(p)
    x, y, r = 620, 182, 46
    hatch(p, Mask().circle(x, y, r).cut(Mask().circle(x - 16, y - 14, r)), 12)
    pencil(p, ring(x, y, r))
    # The other moons go one way
    inner = ring(x, y, 76, 40, -290)
    p.ink(Mask().dashes(inner, 5, 15, 11), *GRAPHITE, .7)
    pencil(p, *arrow(ring(x, y, 76, 100, 62))[1:], width=6)
    # And Triton came from far away, and was caught the wrong way round
    way = curve([(232, 196), (350, 146), (470, 92), (590, 58), (690, 62), (742, 110), (754, 182), (730, 254), (660, 300), (574, 302), (506, 258), (484, 186)], steps=18)
    p.flat(Mask().line(way, 9), "c23a22")
    p.flat(Mask().line(arrow(way)[1], 9), "c23a22")
    p.ink(Mask().circle(232, 200, 27), "fbf2dc", "e6d5ae", .2)
    hatch(p, Mask().circle(232, 200, 27).cut(Mask().circle(222, 190, 26)), 10)
    pencil(p, ring(232, 200, 27), width=6)
    pen(p, (764, 118), -30, 160)


def neptune_mystery(p):
    night(p, 29, 0)
    p.ink(None, "1f4f8c", "081c3c", np.clip(.25 + Y / 420, 0, 1), cover=.85)
    for k, y in enumerate((70, 140, 224, 292)):
        p.ink(Mask().line(curve([(-40, y + 14), (250, y - 6), (560, y + 8), (820, y - 10), (1040, y + 6)]), 15 + 7 * (k % 2)), "3a74b8", "1c418e", .45, cover=.4)
    # It falls apart
    x, y = 500, 196
    u, v = (X - x) / 150, (Y - y) / 84
    far = np.hypot(u, v)
    gone = smooth(u + .9 * (cloud(9, 12) - .5) * 2.4, .05, .95)
    p.ink(None, "12306a", "050f2a", .6, cover=((1 - smooth(far, .84, 1.02)) * (1 - gone))[..., None])
    p.ink(None, "ffffff", "bcd8f0", .2, cover=(smooth(.12 - np.abs(far - 1.12), 0, .07) * smooth(-v, -.5, .3) * (1 - gone) * .9)[..., None])
    bits, random = Mask(), np.random.default_rng(12)
    for _ in range(70):
        a, b = random.uniform(.1, 2.0), random.uniform(-.9, .9)
        bits.circle(x + a * 128, y + b * 78 * (1 - a * .18), random.uniform(3, 11) * (1.25 - a * .42))
    p.ink(bits, "12306a", "050f2a", .6, cover=.9)
    question(p, 862)


PLANETS = ("Earth", "Mars", "Venus", "Mercury", "Jupiter", "Saturn", "Uranus", "Neptune")


def label(p, words, left, y, size=46):
    wide, high = font(size).getlength(words) / SCALE + 40, size * .74
    p.ink(Mask().shape([(left, y - high), (left + wide - 3, y - high + 3), (left + wide, y + high - 2), (left + 4, y + high)]), "fbf0d6", "ecd9b0", .25)
    p.flat(Mask().text(words, left + 20, y - 1, size), INK)


def build(planet):
    number = PLANETS.index(planet)
    page = Print(301 + number)
    strips = []
    for k, part in enumerate(("measured", "worked_out", "mystery")):
        strip = Print(331 + number * 3 + k)
        globals()[f"{planet.lower()}_{part}"](strip)
        strips.append(strip)
    rough = (cloud(5, 340 + number) - .5) * 5
    for k, strip in enumerate(strips):
        top = k * (HIGH + GAP)
        first, rows = round(top * SIZE / 1000), round(HIGH * SIZE / 1000)
        art = np.zeros_like(page.art)
        art[first:first + rows] = strip.art[:min(rows, SIZE - first)]
        edge = smooth(np.minimum(Y - top, top + HIGH - Y) + rough, 1.5, 4.5)[..., None]
        page.art = page.art * (1 - edge) + art * edge
    clean = page.art
    for language, words in WORDS.items():
        page.art = clean
        for k, word in enumerate(words):
            label(page, word, 46, k * (HIGH + GAP) + (76 if k == 0 else 58))
        folder = os.path.join(HERE, "..", planet, *(["Dutch"] if language == "nl" else []))
        os.makedirs(folder, exist_ok=True)
        page.save(os.path.join(folder, f"{planet}_Sure.png"))


if __name__ == "__main__":
    wanted = [name for name in sys.argv[1:] if name in PLANETS] or PLANETS
    with Pool(min(4, len(wanted))) as pool:
        pool.map(build, wanted)
