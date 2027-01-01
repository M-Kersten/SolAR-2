"""Odette, a perfume maker. Her shape is a perfume bottle: the coat is the bottle, her bun is the stopper. She looks to -z, feet at y = 0."""
import numpy as np
from kit import *
SKIN, HAIR, PLUM, GOLD, CREAM = "#d59a75", "#e9e6ec", "#6a2350", "#d9a441", "#f6ead2"
NECK0 = np.array([0, .935, .004]); HEADC = np.array([0, 1.095, -.004]); BY, HS, HAND = .84, 1.42, 1.30      # the body is less high, the head and the hands are larger than drawn here
NECK = np.array([0, .935 * BY + .010, .004]); SHOULDER = np.array([.132, .795 * BY - .006, .002]); UP, LOW, GRIP = .165, .165, .058 * HAND
EYE = np.array([.0520, 1.125, -.1010]); EYE_R = .0365
NOSE = np.array([0, 1.118, -.128]); BROW = np.array([.055, 1.188, -.1185]); BUN = np.array([0, 1.262, .030]); EAR = np.array([.139, 1.085, .008])

def head_at(d, grow=0.0):
    """A point of the head in direction d, from its middle."""
    d = unit(d); p = d * np.array([.140, .172, .146])
    y = p[:, 1] / .172
    wide = 1 + .055 * np.exp(-((y + .28) / .33) ** 2) - .17 * smoothstep(-.35, -1.0, y) - .03 * smoothstep(.35, 1, y)     # full cheeks, a small chin
    p[:, 0] *= wide; p[:, 2] *= 1 - .07 * smoothstep(-.45, -1, y)
    p[:, 2] += .010 * np.exp(-((y - .10) / .16) ** 2) * (d[:, 2] < 0) * np.clip(-d[:, 2], 0, 1) ** 2                       # the eyes lie a little back
    return p + unit(p / np.array([.140, .172, .146]) ** 2) * grow
def smoothstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def sphere_dirs(u, v): a, b = u * TAU + np.pi / 2, (v - .5) * np.pi; return np.stack([np.cos(b) * np.cos(a), np.sin(b), np.cos(b) * np.sin(a)], 1)

def face_z(x, y):
    """How far the face comes forward at a place, seen from the front. In the axes of the head's middle."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); d = np.stack([x.ravel() / .14, y.ravel() / .172, -np.sqrt(np.maximum(1 - (x.ravel() / .14) ** 2 - (y.ravel() / .172) ** 2, .02))], 1)
    for _ in range(12):
        p = head_at(d); d[:, 0] += (x.ravel() - p[:, 0]) / .14; d[:, 1] += (y.ravel() - p[:, 1]) / .172
    return head_at(d)[:, 2].reshape(x.shape)

def build():
    r = {}
    # The head, with its middle at zero of its own node
    h = grid(lambda u, v: head_at(sphere_dirs(u, v)), 96, 72, wrap=True); r["O.head"] = out(h)
    # Hair: the same head, a bit larger, but only behind the hairline. Combed towards the bun
    def hair(u, v):
        d = sphere_dirs(u, v); front = np.clip(-d[:, 2], -1, 1); line_ = .735 - .10 * smoothstep(.15, .75, np.abs(d[:, 0])) * (front > 0) - 1.28 * smoothstep(.42, -.45, front) - .035 * np.exp(-(d[:, 0] / .10) ** 2) * (front > 0)
        on = smoothstep(-.035, .05, d[:, 1] - line_); to = unit(d - unit(BUN - HEADC) * np.sum(d * unit(BUN - HEADC), 1, keepdims=True)); a = np.arctan2(to[:, 0], to[:, 2])
        comb = .0020 * np.sin(a * 46 + 5 * np.sin(a * 3)) + .0014 * np.sin(a * 97) + .0030 * np.sin(a * 9 + 1)
        return head_at(d, 0) + unit(d) * (-.012 + (.029 + comb) * on)[:, None]
    m = out(grid(hair, 300, 130, wrap=True)); r["O.hair"] = m
    def bun(u, v):
        d = sphere_dirs(u, v); a = np.arctan2(d[:, 0], d[:, 2]); swirl = a * 7 + d[:, 1] * 6.5; k = .0052 * np.abs(np.sin(swirl / 1)) ** .6 + .0010 * np.sin(swirl * 9)
        return d * np.array([.092, .080, .090]) * (.93 + k * 11)[:, None]
    pin = join(tube([(-.13, .045, -.05), (0, .02, -.01), (.13, -.02, .03)], .0045, 10, 12), move(ball(.014, 18), (.135, -.022, .031)), move(ball(.008, 14), (-.131, .046, -.051)))
    r["O.bun"] = out(grid(bun, 160, 80, wrap=True)); r["O.pin"] = move(pin, color=GOLD)
    # The nose: from between the eyes, over a proud bridge, to a round tip
    N = lambda *p: tuple(np.array(p) - NOSE)
    bridge = tube([N(0, 1.148, -.128), N(0, 1.120, -.150), N(0, 1.095, -.176), N(0, 1.074, -.196)], lambda v: np.interp(v, [0, .3, .7, 1], [.0105, .0150, .0190, .0225]), 24, 24)
    tip = move(ball(.0285, 32, (1, .93, 1.04)), N(0, 1.070, -.193)); wings = [move(ball(.0165, 22, (.95, .85, 1.25)), N(s * .0215, 1.065, -.172)) for s in (-1, 1)]
    holes = [move(ball(.0062, 14, (1, .6, 1.5)), N(s * .0125, 1.0475, -.186), color="#4a1c14") for s in (-1, 1)]
    nose = join(bridge, tip, *wings); nose = paint(nose, lambda p, n: np.ones((len(p), 3)) * (1 + np.exp(-np.sum((p - np.array(N(0, 1.068, -.205))) ** 2, 1) / .0011)[:, None] * np.array([.10, -.20, -.22]))); r["O.nose"] = join(nose, *holes)
    # Eyes, and lids that turn around the same middle
    r["O.eye"] = ball(EYE_R, 44)
    lid = lambda R, top: (lambda u, v: (lambda a, b: np.stack([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)], 1) * R)((u - .5) * np.pi * 1.06, (v if top else -v) * np.pi * .52))
    up = out(grid(lid(EYE_R * 1.075, True), 40, 20), (0, 0, 0)); rim = tube([(np.sin(a) * EYE_R * 1.075, 0, -np.cos(a) * EYE_R * 1.075) for a in np.linspace(-1.55, 1.55, 9)], .0021, 8, 30); rim = move(rim, color="#2c1024")
    lashes = [tube([(np.sin(a) * EYE_R * 1.07, 0, -np.cos(a) * EYE_R * 1.07), (np.sin(a * 1.05) * EYE_R * 1.30, .004, -np.cos(a * 1.05) * EYE_R * 1.26), (np.sin(a * 1.14) * EYE_R * 1.46, .0135, -np.cos(a * 1.14) * EYE_R * 1.36)], lambda v: .0021 * (1.05 - v), 8, 8) for a in (.35, .68, 1.0, 1.28)]
    lash = move(join(*lashes), color="#1c0a18"); r["O.lidL"] = join(up, rim, lash); r["O.lidR"] = join(up, rim, flipx(lash))
    r["O.lower"] = out(grid(lid(EYE_R * 1.06, False), 36, 16), (0, 0, 0))
    brow = tube([(-.030, -.006, .006), (-.012, .004, -.004), (.012, .008, -.004), (.034, .000, .009)], lambda v: np.interp(v, [0, .25, .7, 1], [.0050, .0078, .0060, .0018]), 14, 24, flat=.75); r["O.browL"] = brow; r["O.browR"] = flipx(brow)
    ear = lambda s: join(move(ball(.028, 24, (.42, 1, .72)), (0, 0, 0)), move(ball(.017, 16, (.5, 1, .6)), (s * .008, 0, -.004), color="#e7a184")); r["O.earL"], r["O.earR"] = ear(1), ear(-1)
    r["O.pearl"] = join(move(ball(.0175, 28), (0, -.030, 0)), move(ball(.0062, 16), (0, -.008, 0), color=GOLD))
    # Neck, coat, collar
    r["O.neck"] = lathe([(.060, .84), (.052, .90), (.050, .96), (.056, 1.00)], 36)
    coat = [(.0, .150), (.225, .150), (.247, .146), (.256, .158), (.254, .185), (.246, .27), (.232, .38), (.213, .50), (.192, .62), (.172, .72), (.156, .790), (.128, .842), (.090, .872), (.060, .884)]
    def coat_f(u, v):
        q = curve(coat, v); a = u * TAU + np.pi / 2; low = smoothstep(.62, .16, q[:, 1]); fold = 1 + low * (.030 * np.sin(a * 7 + .6) + .012 * np.sin(a * 13 + 2)); rr = q[:, 0] * fold; z = np.sin(a) * rr * .90
        return np.stack([np.cos(a) * rr, q[:, 1], z], 1)
    r["O.coat"] = out(grid(coat_f, 180, 120, wrap=True), (0, .5, 0))
    front = lambda y: -np.interp(y, [p[1] for p in coat[3:]], [p[0] for p in coat[3:]]) * .90
    band = grid(lambda u, v: (lambda y: np.stack([(u - .5) * .052 * (1 - .15 * v), y, front(y) * 1.0 - .0075 * (1 - (2 * u - 1) ** 6) - .012 * smoothstep(.62, .16, y)], 1))(.155 + v * .68), 8, 60); band["N"] = np.where(band["N"][:, 2:] > 0, -band["N"], band["N"]); r["O.band"] = band
    buttons = []
    for y in (.70, .56, .42, .28):
        b = lathe([(0, .0085), (.010, .0085), (.0165, .0110), (.0215, .0085), (.0215, 0), (.0215, -.004)], 28); buttons.append(move(b, (0, y, front(y) - .0085 - .012 * float(smoothstep(.62, .16, np.array(y)))), ((1, 0, 0), -90 + 14)))
    r["O.buttons"] = move(join(*buttons), color=GOLD)
    def collar(u, v):
        a, b = u * TAU + np.pi / 2, v * TAU; front_ = np.clip(-np.sin(a), 0, 1); R = .098 + .012 * front_; t = .036 + .010 * front_; k = 1 + .05 * np.sin(a * 11 + np.sin(b * 2)) + .03 * np.sin(a * 23 + b * 3)
        return np.stack([np.cos(a) * (R + np.cos(b) * t * 1.15 * k), .872 + np.sin(b) * t * .92 * k - .018 * front_, np.sin(a) * (R + np.cos(b) * t * 1.15 * k) * .92], 1)
    r["O.collar"] = out(grid(collar, 120, 32, wrap=True)); c = r["O.collar"]; mid = c["P"] * [1, 0, 1]; mid = unit(mid) * .1 + [0, .866, 0]; c["N"] = np.where(((c["P"] - mid) * c["N"]).sum(1, keepdims=True) < 0, -c["N"], c["N"])
    r["O.brooch"] = move(ball(.021, 28, (1, 1.45, .5)), (0, .842, -.151)); r["O.buttons"] = join(r["O.buttons"], move(move(ring(.023, .0036, 32, 10), scale=(1, 1, 1.42)), (0, .842, -.147), ((1, 0, 0), 90), color=GOLD))
    for k in ("O.neck", "O.coat", "O.band", "O.buttons", "O.collar", "O.brooch"): r[k]["P"] = r[k]["P"] * [1, BY, 1]; r[k]["N"] = unit(r[k]["N"] / [1, BY, 1])
    # Boots and stockings
    boot = join(move(ball(.052, 28, (.82, .62, 1.35)), (0, .034, -.022)), move(ball(.040, 24, (.88, 1.35, .95)), (0, .070, .022)), move(box((.052, .030, .050), .008), (0, .014, .030)))
    r["O.boot"] = join(boot, move(tube([(0, .09, .02), (0, .22, .005)], .034, 18, 6), color="#8a7f95"))
    # Arms: a wide sleeve, and a cream glove with fingers that can bend
    r["O.sleeve"] = hose(lambda v: np.interp(v, [0, .12, .5, .85, .95, 1], [.040, .051, .047, .056, .062, .058]), 28, 40); r["O.cuff"] = move(ring(.052, .0135, 40, 14), (0, 0, 0))
    for s, k in (("L", 1), ("R", -1)):
        palm = move(ball(1, 28, (.0165, .0400, .0345), 2.5), (0, -.050, 0)); wrist = tube([(0, .030, 0), (0, -.03, 0)], .0215, 18, 6); r["O.hand" + s] = join(palm, wrist)
    r["O.finger"] = tube([(0, .004, 0), (0, -.020, 0), (0, -.044, 0)], lambda v: np.interp(v, [0, .5, 1], [.0118, .0122, .0112]), 18, 12); r["O.thumb"] = tube([(0, .004, 0), (0, -.020, 0), (0, -.040, 0)], lambda v: np.interp(v, [0, .5, 1], [.0130, .0138, .0125]), 18, 12)
    return r

def flipx(m): m = dict(m); m["P"] = m["P"] * [-1, 1, 1]; m["N"] = m["N"] * [-1, 1, 1]; return m
FINGERS = [np.array([0, -.082, z]) for z in (-.0245, -.0085, .0080, .0235)]; THUMB = np.array([0, -.030, -.028])
if __name__ == "__main__":
    r = build(); print({k: len(m["P"]) for k, m in r.items()}, "mouth z", face_z(0., 1.018 - 1.095))
