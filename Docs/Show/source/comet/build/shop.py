"""The shop of Wubbo's Worlds and everything in it. x to the right, y up, z away. The back wall is at z = 1.6."""
import numpy as np
from kit import *
from odette import smoothstep
M, O, X = [], [], {}
c = lambda h, a=1: list(lin(h)) + [a]
def S(name, **k): M.append(dict(name=name, shader="Film/Surface", props={a: (c(v) if isinstance(v, str) and v[0] == "#" else v) for a, v in k.items()}))
def flat(name, pic, **k): S(name, _Color="#ffffff", _MapOn=1, _Map=pic, **k)
def add(mesh_name, m, mat, node="shop/-"): X[mesh_name] = m; O.append((mesh_name, mat, node))
def pic(w, h, at, turn=None, bend=0): return move(plane(w, h, 8 if bend else 1, 1, bend), at, turn)
def bump(m, amount, scale, seed=0): m = dict(m); m["P"] = m["P"] + m["N"] * ((fbm(m["P"] * scale, seed) - .5) * amount)[:, None]; m["N"] = normals(m["P"], m["F"]); m["N"] = m["N"] if (m["N"] * m["P"]).sum() > 0 else -m["N"]; return m

def materials():
    S("wood", _Color="#b0733c", _Color2="#6f3f1f", _Kind=1, _Scale=[5, 5, 5, 1], _Bump=.25, _Rough=.38); S("darkwood", _Color="#6b3b22", _Color2="#3c1d10", _Kind=1, _Scale=[5, 5, 5, 1], _Bump=.25, _Rough=.36)
    S("floor", _Color="#b57a45", _Color2="#6d4022", _Kind=10, _Scale=[8, 8, 8, 1], _Bump=.35, _Rough=.36); S("wall", _Color="#1f7d80", _Color2="#176468", _Kind=3, _Scale=[9, 9, 9, 1], _Bump=.18, _Rough=.85)
    S("panel", _Color="#f3e4c4", _Rough=.5); S("coral", _Color="#ee7f52", _Rough=.38); S("cream", _Color="#f6e8c9", _Rough=.45); S("red", _Color="#a52a1c", _Rough=.4); S("brass", _Color="#d6a24a", _Rough=.26, _Metal=1); S("steel", _Color="#b9bec8", _Rough=.3, _Metal=1); S("black", _Color="#17191d", _Rough=.35)
    S("many", _Color="#ffffff", _Rough=.5); S("cloth", _Color="#ffffff", _Color2=[.82, .82, .82, .5], _Kind=2, _Scale=[120, 120, 120, 1], _Bump=.5, _Rough=.95, _Sheen=.3); S("rug", _Color="#ffffff", _Color2=[.7, .7, .7, .6], _Kind=2, _Scale=[70, 70, 70, 1], _Bump=.9, _Rough=.97, _Sheen=.4)
    S("bulbA", _Color="#fff1cf", _Glow=[1, .78, .42, 2.0], _Rough=.3); S("bulbB", _Color="#fff1cf", _Glow=[1, .78, .42, 2.0], _Rough=.3); S("lampglow", _Color="#fff1cf", _Glow=[1, .80, .50, 4.0], _Rough=.4)
    S("leaf", _Color="#4f9a4b", _Color2="#2f6d36", _Kind=9, _Scale=[34, 1, 1, 1], _Rough=.42, _Skin=.35, _Sheen=.1); S("soil", _Color="#4a2d1c", _Rough=.95, _Kind=7, _Scale=[90, 90, 90, 1], _Bump=.8)
    M.append(dict(name="glass", shader="Film/Glass", noShadow=True, glass=True, props=dict(_Color=[.75, .93, .95, .035]))); M.append(dict(name="frosted", shader="Film/Surface", props=dict(_Color=c("#cfe6e2"), _Glow=[.82, .93, .86, .55], _Rough=.35)))
    S("outside", _Color=[0, 0, 0, 1], _MapOn=1, _Map="street.png", _MapGlow=.62, _Rough=1); M[-1]["noShadow"] = True
    for m in M:
        if m["name"] in ("wall",): m["noShadow"] = True

def room(lang):
    add("floor", move(box((9, .1, 6.2), .005, 1), (0, -.05, -1.4)), "floor"); W = 1.6; D0, D1, DH = -2.20, -1.22, 2.04
    wall = lambda x0, x1, y0, y1: move(box((x1 - x0, y1 - y0, .10), .002, 1), ((x0 + x1) / 2, (y0 + y1) / 2, W + .05))
    add("wall", join(wall(-4.2, D0, 0, 5.4), wall(D1, 4.2, 0, 5.4), wall(D0, D1, DH, 5.4), move(box((.1, 5.4, 6), .002, 1), (-4.2, 2.7, -1.3)), move(box((.1, 5.4, 6), .002, 1), (4.2, 2.7, -1.3))), "wall")
    # Cream panelling below, with a rail on top
    slats = [move(box((.118, .80, .022), .006, 2), (x, .47, W - .012)) for x in np.arange(-4.1, 4.15, .125) if not D0 - .13 < x < D1 + .13]
    rail = [move(box((x1 - x0, .055, .05), .012, 3), ((x0 + x1) / 2, .895, W - .02)) for x0, x1 in ((-4.2, D0 - .09), (D1 + .09, 4.2))]; skirt = [move(box((x1 - x0, .11, .04), .008, 2), ((x0 + x1) / 2, .055, W - .02)) for x0, x1 in ((-4.2, D0 - .09), (D1 + .09, 4.2))]
    add("panels", join(*slats, *rail, *skirt), "panel")
    f = .095; add("frame", join(*[move(box((f, DH + f, .13), .014, 3), (x, (DH + f) / 2, W - .02)) for x in (D0 - f / 2, D1 + f / 2)], move(box((D1 - D0 + 2 * f + .05, f * 1.15, .15), .014, 3), ((D0 + D1) / 2, DH + f * .55, W - .02))), "cream")
    # The street outside: only light
    add("street", move(plane(3.6, 3.6), (-1.75, 1.55, W + 1.05)), "outside")
    # Rug
    prof = [(0, .012), (.42, .012), (.42, .012), (.42, .012), (.80, .012), (1.06, .012), (1.10, .006), (1.10, 0)]; rug = lathe([(0, .012), (1.05, .013), (1.09, .010), (1.10, 0)], 90, True, 40)
    def stripes(p, n): r = np.hypot(p[:, 0], p[:, 2]); k = lin("#f3e2bd") * np.ones((len(p), 3)); k[(r > .98)] = lin("#c5482f"); k[(r > .62) & (r < .80)] = lin("#e98556"); k[(r > .24) & (r < .40)] = lin("#1c6f73"); return k
    add("rug", move(paint(rug, stripes), (.25, 0, -.12), scale=(1.35, 1, .82)), "rug")
    # Posters in frames
    for i, (x, y, w) in enumerate(((-.62, 1.52, .50), (3.02, 1.62, .56), (-2.90, 1.55, .56))):
        h = w * 920 / 640; flat(f"poster{i}", f"poster{i + 1}_{lang}.png", _Rough=.55); add(f"poster{i}", pic(w, h, (x, y, W - .036)), f"poster{i}"); t = .026; add(f"pframe{i}", move(join(*[move(box((w + 2 * t, t, .035), .007, 2), (0, s * (h + t) / 2, 0)) for s in (-1, 1)], *[move(box((t, h + 2 * t, .035), .007, 2), (s * (w + t) / 2, 0, 0)) for s in (-1, 1)]), (x, y, W - .035)), "darkwood")
    # The clock above the first poster
    add("clockrim", move(move(ring(.172, .021, 56, 14), turn=((1, 0, 0), 90)), (-.62, 2.20, W - .05)), "brass"); flat("clockface", "clock.clamp.png", _Rough=.4); add("clockface", move(disc(.172), (-.62, 2.20, W - .045)), "clockface")
    add("hand1", move(box((.016, .100, .008), .004, 2), (0, .040, 0)), "black", "shop/clock1"); add("hand2", move(box((.011, .140, .008), .004, 2), (0, .058, 0)), "red", "shop/clock2")
    # Shelves: a low cabinet with drawers, and three boards
    x0, x1, zz = -.02, 2.42, 1.36; mid = (x0 + x1) / 2; add("cabinet", move(box((x1 - x0, .86, .44), .012, 3), (mid, .43, 1.38)), "wood"); add("cabtop", move(box((x1 - x0 + .06, .035, .50), .012, 3), (mid, .878, 1.36)), "darkwood")
    fronts, knobs = [], []
    for i in range(6):
        for j in range(3): px = x0 + .20 + i * .408; py = .165 + j * .265; fronts.append(move(box((.375, .235, .022), .010, 3), (px, py, 1.152))); knobs += [move(ball(.0165, 20), (px, py - .015, 1.128)), move(box((.090, .036, .008), .003, 2), (px, py + .055, 1.139))]
    add("drawers", join(*fronts), "cream"); add("knobs", join(*knobs), "brass"); add("boards", join(*[move(box((x1 - x0, .030, .30), .008, 2), (mid, y, zz + .07)) for y in (1.34, 1.80)], *[move(box((.035, .98, .30), .008, 2), (x, 1.36, zz + .07)) for x in (x0, mid, x1)]), "darkwood")
    add("shelfback", move(box((x1 - x0, .96, .02), .003, 1), (mid, 1.36, W - .015)), "wood")
    # The sign with small lamps around it
    sx, sy = mid, 2.42; flat("sign", f"sign_{lang}.png", _Rough=.5, _MapGlow=1.0); add("sign", pic(2.30, .4025, (sx, sy, W - .075)), "sign"); add("signbox", move(box((2.42, .50, .07), .03, 4), (sx, sy, W - .036)), "coral")
    n = 44; A, B = [], []
    for i in range(n):
        t = i / n * 2 * (2.36 + .455); t0 = t
        if t < 2.36: q = (sx - 1.18 + t, sy + .2275)
        elif t < 2.36 + .455: q = (sx + 1.18, sy + .2275 - (t - 2.36))
        elif t < 2 * 2.36 + .455: q = (sx + 1.18 - (t - 2.36 - .455), sy - .2275)
        else: q = (sx - 1.18, sy - .2275 + (t - 2 * 2.36 - .455))
        (A if i % 2 else B).append(move(ball(.0165, 14), (*q, W - .080)))
    add("bulbsA", join(*A), "bulbA"); add("bulbsB", join(*B), "bulbB")
    # Lamps on long wires
    for i, (x, z) in enumerate(((-.42, .30), (2.86, .62))):
        shade_ = lathe([(.018, .15), (.035, .13), (.055, .10), (.10, .045), (.165, -.02), (.172, -.032), (.165, -.028), (.095, .038), (.03, .10)], 48); add(f"shade{i}", move(shade_, (x, 2.36, z)), "coral"); add(f"wire{i}", move(tube([(0, .14, 0), (0, 3.2, 0)], .004, 8, 2), (x, 2.36, z)), "black"); add(f"pbulb{i}", move(ball(.045, 24), (x, 2.355, z)), "lampglow")

def door():
    """Its own turning point is the hinge, on the left."""
    w, h = .97, 2.03; hole = .225; cy = 1.42; k = 96
    def ringplate(u, v):
        a = u * TAU; ox, oy = np.cos(a), np.sin(a); s = np.minimum((w / 2 - .02) / np.maximum(np.abs(ox), 1e-6), np.where(oy > 0, (h - .02 - cy), .34) / np.maximum(np.abs(oy), 1e-6)); r = hole + (s - hole) * v; return np.stack([w / 2 + ox * r, cy + oy * r, 0 * a], 1)
    face = grid(ringplate, k, 1, wrap=True); face["N"][:] = [0, 0, -1]; face = move(face, (0, 0, -.022)); back = move(face, (0, 0, .044)); back["N"][:] = [0, 0, 1]; low = move(box((w - .04, 1.10, .044), .004, 2), (w / 2, .56, 0)); edge = [move(box((.03, h, .05), .008, 2), (x, h / 2, 0)) for x in (.015, w - .015)] + [move(box((w, .03, .05), .008, 2), (w / 2, y, 0)) for y in (.015, h - .015)]
    X["door"] = join(face, back, low, *edge); X["doorlines"] = join(*[move(box((.34, .72, .012), .005, 2), (w / 2 + s * .205, .55, -.026)) for s in (-1, 1)]); X["doorring"] = move(move(ring(hole + .012, .022, 64, 14), turn=((1, 0, 0), 90)), (w / 2, cy, -.022)); X["doorglass"] = move(move(lathe([(0, .008), (hole * .7, .006), (hole + .01, 0)], 64), turn=((1, 0, 0), -90)), (w / 2, cy, -.004))
    X["handle"] = join(move(box((.045, .19, .012), .005, 2), (w - .075, 1.0, -.030)), tube([(w - .075, 1.02, -.03), (w - .075, 1.02, -.078), (w - .10, 1.02, -.086), (w - .185, 1.02, -.083)], .0095, 14, 24)); X["crowd"] = move(plane(.45, .45), (w / 2, cy - .005, -.0140))
    for a, b in (("door", "coral"), ("doorlines", "coral"), ("doorring", "brass"), ("doorglass", "frosted"), ("handle", "brass")): O.append((a, b, "shop/door"))
    for i in range(5): M.append(dict(name=f"crowd{i}", shader="Film/Surface", noShadow=True, props=dict(_Color=c("#cfe6e2"), _Glow=[.82, .93, .86, .55], _MapOn=1, _Map=f"crowd{i}.clamp.png", _Rough=.35)))
    X["crowd"] = crowd_disc(w, cy, hole)
    for i in range(5): O.append(("crowd", f"crowd{i}", f"shop/crowd{i}"))
    # The bell above it, on a springy strip
    bell = lathe([(0, .058), (.014, .056), (.026, .040), (.034, .012), (.046, -.006), (.048, -.012), (.044, -.010), (.030, .010), (.02, .036)], 40); X["dbell"] = join(move(bell, (0, -.075, 0)), move(ball(.0105, 16), (0, -.092, 0)), tube([(0, 0, 0), (0, -.02, 0)], .004, 8, 2)); O.append(("dbell", "brass", "shop/dbell")); X["dbellarm"] = tube([(-1.30, 2.24, 1.56), (-1.30, 2.27, 1.46), (-1.31, 2.24, 1.38), (-1.32, 2.185, 1.36)], .0055, 10, 24, flat=.5); O.append(("dbellarm", "brass", "shop/-"))
def crowd_disc(w, cy, r):
    m = lathe([(0, .008), (r * .7, .006), (r + .01, 0)], 64); m = move(move(m, turn=((1, 0, 0), -90)), (w / 2, cy, -.0062)); m["U"] = np.stack([(m["P"][:, 0] - w / 2) / (2 * r) + .5, (m["P"][:, 1] - cy) / (2 * r) + .5], 1); return m

def dome(name, r, x, y, z, world, hh=None):
    """A small world under glass."""
    base = lathe([(0, 0), (r * 1.18, 0), (r * 1.24, .010), (r * 1.20, .026), (r * 1.06, .032), (0, .033)], 44); hh = hh or r * 2.55; g = lathe([(r * 1.10, .030), (r * 1.10, hh * .55), (r * .98, hh * .80), (r * .62, hh * .955), (0, hh)], 48)
    add(name + "_base", move(base, (x, y, z)), "darkwood"); add(name + "_rim", move(move(ring(r * 1.10, .0045, 44, 10), (0, .034, 0)), (x, y, z)), "brass"); add(name + "_glass", move(g, (x, y, z)), "glass"); add(name + "_knob", move(ball(.011, 16), (x, y + hh + .006, z)), "brass"); O.append((world, "w_" + name, "shop/w_" + name)); PLACES[name] = (x, y + .034 + (hh - .034) * .47, z, r * .80); add(name + "_pin", move(tube([(0, .03, 0), (0, hh * .3, 0)], .0035, 8, 2), (x, y, z)), "brass")
PLACES = {}
def worlds():
    X["w1"] = ball(1, 72); X["w1r"] = bump(ball(1, 110), .16, 2.3, 4); rg = lathe([(1.35, .0), (1.60, .012), (1.62, .012), (1.70, .012), (1.72, .012), (2.0, .010), (2.05, 0)], 90, False); rg = paint(rg, lambda p, n: (lambda r: np.where((r > 1.63)[:, None] & (r < 1.72)[:, None], lin("#7a4a2e"), lin("#f0cf98") * (.75 + .25 * np.sin(r * 40))[:, None]))(np.hypot(p[:, 0], p[:, 2]))); X["w1ring"] = both(rg, .022)
    S("w_giant", _Color="#f0c48c", _Color2="#c06a3c", _Kind=12, _Scale=[1.6, 1.6, 1.6, 1], _Rough=.5); S("w_ice", _Color="#e6f5fb", _Color2="#6fb5d6", _Kind=11, _Scale=[2.6, 2.6, 2.6, .52], _Bump=.25, _Rough=.18, _Skin=.3); S("w_lava", _Color="#2c1512", _Color2="#ff6a1e", _Kind=11, _Scale=[3.4, 3.4, 3.4, .56], _Bump=.6, _Rough=.6, _Glow=[1, .16, .03, .30]); S("w_red", _Color="#d0633a", _Color2="#8e3a22", _Kind=11, _Scale=[2.3, 2.3, 2.3, .50], _Bump=.4, _Rough=.8)
    S("w_green", _Color="#2f7fc0", _Color2="#58a34f", _Kind=11, _Scale=[1.9, 1.9, 1.9, .52], _Bump=.2, _Rough=.4); S("w_moon", _Color="#cfcac0", _Color2="#8f897e", _Kind=11, _Scale=[4.2, 4.2, 4.2, .52], _Bump=.7, _Rough=.9); S("w_violet", _Color="#8d5fc0", _Color2="#e49ad0", _Kind=12, _Scale=[1.2, 1.2, 1.2, 1], _Rough=.45); S("w_blue", _Color="#3b6fe0", _Color2="#8fd0f4", _Kind=12, _Scale=[.9, .9, .9, 1], _Rough=.35)
    S("w_dust", _Color="#e6c27a", _Color2="#c08a48", _Kind=11, _Scale=[1.5, 2.4, 1.5, .5], _Rough=.7); S("ringmat", _Color="#ffffff", _Rough=.6)
    dome("giant", .150, .62, .895, 1.33, "w1"); O.append(("w1ring", "ringmat", "shop/w_giantring")); dome("moon", .062, .30, .895, 1.27, "w1r"); dome("red", .098, 1.03, .895, 1.30, "w1r")
    dome("ice", .088, 1.42, .895, 1.29, "w1"); dome("lava", .074, 1.70, .895, 1.27, "w1r"); dome("green", .108, 2.06, .895, 1.31, "w1"); dome("blue", .098, .24, 1.355, 1.42, "w1"); dome("dust", .072, .55, 1.355, 1.39, "w1"); dome("violet", .110, 1.92, 1.355, 1.42, "w1")
    # Books, a globe-less stand, small boxes: the rest of the boards
    r = np.random.default_rng(4); books = []; x = 1.30
    for i in range(9): w = .024 + r.random() * .022; h = .19 + r.random() * .08; books.append(move(box((w - .002, h, .16), .004, 2), (x + w / 2, 1.355 + h / 2, 1.44), ((0, 0, 1), 0 if i < 8 else -13), color=["#c5482f", "#f0c060", "#1c6f73", "#f3e2bd", "#e98556", "#5b2245"][r.integers(6)])); x += w
    add("books", join(*books), "many"); hat = lambda R, h, col, at: join(move(lathe([(0, 0), (R, 0), (R, 0), (R, h * .72), (R, h * .72), (0, h * .72)], 48, False), at, color=col), move(lathe([(R * 1.05, h * .60), (R * 1.05, h * .60), (R * 1.05, h), (R * 1.03, h * 1.02), (0, h * 1.03)], 48, False), at, color="#f3e2bd"))
    add("boxes", join(hat(.125, .16, "#e98556", (.30, 1.815, 1.42)), hat(.095, .13, "#1c6f73", (.30, 1.98, 1.42)), hat(.115, .20, "#c5482f", (2.12, 1.815, 1.42))), "many"); add("trunks", join(*[move(box((w, h, .24), .02, 4), (x, 1.815 + y + h / 2, 1.42), color=k) for w, h, x, y, k in ((.50, .15, .82, 0, "#7a4a2e"), (.42, .12, .80, .15, "#c98f4e"), (.44, .17, 1.62, 0, "#8a2f22"))]), "many")

def counter():
    x, z, w, d, h = .38, .32, 1.16, .50, .60
    add("ctop", move(box((w + .08, .045, d + .08), .018, 4), (x, h + .0225, z)), "wood"); add("cbody", move(box((w, h - .02, d), .02, 4), (x, (h - .02) / 2 + .01, z)), "coral"); add("cpanels", join(*[move(box((.315, .40, .02), .012, 3), (x + (i - 1) * .365, .315, z - d / 2 - .004)) for i in range(3)]), "cream"); add("crail", move(tube([(-w / 2, 0, 0), (w / 2, 0, 0)], .012, 14, 4), (x, .085, z - d / 2 - .055)), "brass")
    add("cstar", join(*[move(move(ring(.062, .008, 36, 10), turn=((1, 0, 0), 90)), (x + (i - 1) * .365, .33, z - d / 2 - .018)) for i in range(3)], *[move(ball(.032, 24, (1, 1, .35)), (x + (i - 1) * .365, .33, z - d / 2 - .018)) for i in range(3)]), "brass")
    bell = join(lathe([(0, .046), (.018, .045), (.036, .033), (.044, .014), (.046, .010)], 40), lathe([(.054, 0), (.054, .008), (.040, .010), (0, .010)], 40)); add("cbell", move(bell, (.80, h + .045, .15)), "brass"); X["cknob"] = join(tube([(0, .04, 0), (0, .058, 0)], .0045, 10, 2), move(ball(.0085, 14), (0, .062, 0))); O.append(("cknob", "brass", "shop/cknob"))
TOP = .645

def props(lang):
    global O
    # The suitcase. Lies flat: the lid turns around the back edge
    w, h, d = .46, .085, .33
    for part, up in (("caseA", 1), ("caseB", -1)):
        X[part] = half(box((w, 2 * h, d), .030, 5), up); X[part + "m"] = join(*[half(move(box((.052, 2 * h + .006, .052), .024, 4), (sx * (w / 2 - .022), 0, sz * (d / 2 - .022))), up) for sx in (-1, 1) for sz in (-1, 1)])
        X[part + "s"] = join(*[half(move(box((.030, 2 * h + .008, d + .008), .012, 3), (sx * .125, 0, 0)), up) for sx in (-1, 1)]); y = -.002 * -up; X[part + "r"] = join(*[move(box((w - .012, .005, .022), .002, 2), (0, y, s_ * (d / 2 - .014))) for s_ in (-1, 1)], *[move(box((.022, .005, d - .012), .002, 2), (s_ * (w / 2 - .014), y, 0)) for s_ in (-1, 1)])
        t = tray(.425, .070, .295); X[part + "i"] = t if up < 0 else move(t, turn=((1, 0, 0), 180))
    hd = tube([(-.062, 0, -.168), (-.060, 0, -.200), (-.035, 0, -.215), (.035, 0, -.215), (.060, 0, -.200), (.062, 0, -.168)], .0095, 14, 40); X["casehandle"] = hd; X["caselock"] = join(*[move(box((.034, .030, .012), .004, 2), (x, 0, -.168)) for x in (-.125, .125)])
    S("caseskin", _Color="#a8452e", _Color2="#7d2c1c", _Kind=5, _Scale=[190, 190, 190, 1], _Bump=.30, _Rough=.42, _Frost=[0, 26, 0, 0]); S("casebelt", _Color="#4a2616", _Color2="#35190d", _Kind=5, _Scale=[260, 260, 260, 1], _Bump=.25, _Rough=.4); S("lining", _Color="#f3d9a4", _Color2="#e98556", _Kind=9, _Scale=[34, 1, 1, 1], _Rough=.85, _Sheen=.3)
    for part in "AB": s = "case" + part; O += [(s, "caseskin", "case/" + s), (s + "m", "brass", "case/" + s), (s + "s", "casebelt", "case/" + s)]
    O += [("caseAi", "lining", "case/caseA"), ("caseBi", "lining", "case/caseB"), ("caseAr", "casebelt", "case/caseA"), ("caseBr", "casebelt", "case/caseB"), ("casehandle", "casebelt", "case/caseH"), ("caselock", "brass", "case/caseH")]
    for i, (x, z, r) in enumerate(((-.03, .02, .075), (.17, -.09, .055), (-.165, .075, .06))): X[f"stick{i}"] = move(disc(r), (x, .0862, z), ((1, 0, 0), 90)); flat(f"stick{i}", f"sticker{i}.clamp.png", _Rough=.45); O.append((f"stick{i}", f"stick{i}", "case/caseA"))
    # What goes in, and what comes back
    X["mallow"] = move(lathe([(0, 0), (.026, 0), (.0325, .005), (.0345, .016), (.0345, .036), (.0325, .047), (.026, .052), (0, .052)], 44), (0, -.026, 0)); S("mallow", _Color="#fff2f0", _Color2="#f7d5d6", _Kind=7, _Scale=[160, 160, 160, 1], _Bump=.25, _Rough=.92, _Sheen=.35, _Skin=.35); O.append(("mallow", "mallow", "props/mallow"))
    X["flask"] = lathe([(0, .002), (.030, .002), (.044, .010), (.052, .030), (.050, .052), (.036, .072), (.019, .083), (.0165, .096), (.019, .100)], 52); X["stopper"] = join(lathe([(0, .096), (.0145, .097), (.0175, .106), (.0175, .113), (0, .114)], 32), move(ball(.0195, 28), (0, .130, 0))); X["flaskin"] = lathe([(0, .008), (.028, .008), (.040, .015), (.046, .030), (.0445, .046), (0, .0465)], 44); M.append(dict(name="flask", shader="Film/Glass", noShadow=True, glass=True, props=dict(_Color=[.80, .95, .95, .10], _Edge=1.2))); S("smell", _Color="#8fb35a", _Rough=.1, _Skin=.6, _Glow=[.25, .42, .10, .35]); X["flasklabel"] = wraplabel(.0525, .062, .060)
    flat("perfume", "perfume.clamp.png", _Rough=.5); M[-1]["props"]["_Color"] = c("#f8ecd0"); O += [("flask", "flask", "props/flask"), ("stopper", "brass", "props/stopper"), ("flaskin", "smell", "props/flaskin"), ("flasklabel", "perfume", "props/flasklabel")]
    X["lump"] = lump(.088, 130); S("lump", _Color="#33302f", _Color2="#9fb9c6", _Kind=4, _Scale=[17, 17, 17, 1], _Bump=1.05, _Rough=.72, _Frost=[.0, 46, 0, 0]); O.append(("lump", "lump", "props/lump"))
    flat("label", f"label_{lang}.png", _Rough=.7); X["label"] = plane(.150, .0933); X["labelback"] = move(box((.150, .0933, .002), .0008, 1), (0, 0, .0014)); X["string"] = tube([(-.066, 0, 0), (-.085, .012, .008), (-.105, .010, .022)], .0014, 8, 12); O += [("label", "label", "props/label"), ("labelback", "cream", "props/label"), ("string", "casebelt", "props/label")]
    flat("brochure", f"brochure_{lang}.png", _Rough=.42); X["brochure"] = move(plane(.225, .315, 10, 1, .006)); X["brochureback"] = move(plane(.225, .315, 10, 1, .006), (0, 0, .0016)); O += [("brochure", "brochure", "props/brochure"), ("brochureback", "cream", "props/brochure")]
    # The big lamp: the light comes out of -z
    refl = lathe([(.030, .150), (.050, .135), (.085, .100), (.118, .045), (.135, -.010), (.140, -.018), (.133, -.014), (.110, .040), (.075, .092), (.03, .12)], 60); refl = move(refl, turn=((1, 0, 0), 90)); X["lamp"] = join(refl, move(tube([(0, 0, .13), (0, 0, .19)], .034, 24, 4), (0, 0, 0)), move(ring(.139, .0065, 60, 10), (0, 0, .017), ((1, 0, 0), 90))); X["lampgrip"] = join(tube([(0, -.02, .165), (0, -.075, .175), (0, -.150, .172)], .0185, 18, 14), move(box((.012, .022, .014), .004, 2), (0, -.055, .150))); X["lampbulb"] = join(move(ball(.050, 30), (0, 0, .045))); X["lampface"] = move(lathe([(0, 0), (.128, 0)], 48, False), (0, 0, .012), ((1, 0, 0), -90))
    S("lampbulb", _Color="#fff3d6", _Glow=[1, .85, .55, 0], _Rough=.3); M.append(dict(name="lampface", shader="Film/Glass", noShadow=True, glass=True, props=dict(_Color=[.9, .95, .95, .05]))); O += [("lamp", "coral", "props/lamp"), ("lampgrip", "black", "props/lamp"), ("lampbulb", "lampbulb", "props/lamp"), ("lampface", "lampface", "props/lamp")]
    # A bump with two plasters, for the song
    X["bump"] = half(move(ball(.062, 40, (1, .75, 1)), (0, 0, 0)), 1); S("bump", _Color="#e8776a", _Color2="#a8452e", _Kind=5, _Scale=[190, 190, 190, 1], _Bump=.25, _Rough=.4, _Skin=.3); O.append(("bump", "bump", "case/bump"))
    strip = lambda a: move(move(tube([(-.050, .026, 0), (-.034, .040, 0), (0, .0480, 0), (.034, .040, 0), (.050, .026, 0)], .0125, 12, 24, flat=.12), turn=((0, 1, 0), a))); X["plaster"] = join(strip(40), move(strip(-50), (0, .0012, 0))); S("plaster", _Color="#f1c79b", _Color2="#e2b081", _Kind=9, _Scale=[3, 1, 1, 1], _Rough=.7); O.append(("plaster", "plaster", "case/bump"))
    # Three marshmallows to choose from, and the experiment for at home
    S("mallowbrown", _Color="#d98f45", _Color2="#8a4a1c", _Kind=7, _Scale=[70, 70, 70, 1], _Bump=.5, _Rough=.7); S("mallowblack", _Color="#241a17", _Color2="#0c0908", _Kind=7, _Scale=[90, 90, 90, 1], _Bump=1.0, _Rough=.8); O.extend([("mallow", "mallowbrown", "props/guess0"), ("mallow", "mallowblack", "props/guess1"), ("mallow", "mallow", "props/guess2")]); flat("ask", "ask.clamp.png", _Rough=.6, _MapGlow=.25); X["ask"] = move(disc(.024), (0, .002, -.0350)); O.append(("ask", "ask", "props/guess2"))
    t = np.linspace(0, 1, 60); a = t * TAU * 2.3; r = .040 * np.sin(np.pi * (.10 + .80 * t)) + .004; X["peel"] = tube(np.stack([np.sin(a) * r, .060 - t * .125, -np.cos(a) * r], 1), lambda v: .0135 * np.sin(np.pi * np.clip(.04 + .92 * v, 0, 1)) ** .6, 12, 200, flat=.22, ref=(0, 1, 0)); S("peel", _Color="#f08a1e", _Color2="#c85f0c", _Kind=7, _Scale=[240, 240, 240, 1], _Bump=.5, _Rough=.42, _Skin=.3, _Frost=[0, 60, 0, 0]); O.append(("peel", "peel", "props/peel"))
    # A clothes peg
    side = join(move(box((.0095, .064, .012), .003, 3), (0, 0, 0))); X["peg"] = join(move(side, (-.0088, .004, 0), ((0, 0, 1), -7)), move(side, (.0088, .004, 0), ((0, 0, 1), 7))); X["pegring"] = move(ring(.0085, .0022, 24, 8), (0, .004, -.006), ((1, 0, 0), 90)); O.extend([("peg", "pegwood", "props/peg"), ("pegring", "steel", "props/peg")]); S("pegwood", _Color="#e2b878", _Color2="#b98a4a", _Kind=1, _Scale=[40, 40, 40, 1], _Bump=.2, _Rough=.6)
    # Oven mitts
    mitt = join(move(ball(1, 34, (.030, .064, .046), 2.4), (0, -.060, .004)), tube([(0, -.030, -.030), (0, -.062, -.060), (0, -.088, -.068)], lambda v: np.interp(v, [0, .5, 1], [.022, .0225, .018]), 18, 14)); mitt = paint(mitt, lambda p, n: lin("#ee7f52") * (.78 + .22 * smoothstep(-.4, .2, np.sin(p[:, 1:2] * 210) * np.sin(p[:, 2:3] * 210)))); X["mitt"] = join(mitt, move(tube([(0, .030, 0), (0, -.012, 0)], .036, 24, 4), color="#f6e8c9")); O += [("mitt", "cloth", "O/O.mittL"), ("mitt", "cloth", "O/O.mittR")]

def tray(w, h, d):
    """The inside of the lower half: a shallow box, seen from above."""
    t = .004; return join(move(box((w, t, d), .001, 1), (0, -h + t, 0)), *[move(box((w, h, t), .001, 1), (0, -h / 2, s * d / 2)) for s in (-1, 1)], *[move(box((t, h, d), .001, 1), (s * w / 2, -h / 2, 0)) for s in (-1, 1)])
def wraplabel(r, w, h):
    m = grid(lambda u, v: (lambda a: np.stack([np.sin(a) * (r + .0008), (v - .5) * h * .62 + .037, -np.cos(a) * (r + .0008)], 1))((u - .5) * w / r), 14, 4); m["N"] = unit(m["P"] * [1, 0, 1]); return m
def lump(size, n):
    """Two pieces of ice that stuck together, like the comet itself. size: about half its length."""
    def f(u, v):
        d = np.stack([np.cos((v - .5) * np.pi) * np.cos(u * TAU), np.sin((v - .5) * np.pi), np.cos((v - .5) * np.pi) * np.sin(u * TAU)], 1); r = []
        t = np.linspace(.02, 1.6, 90)
        def field(p): a = np.linalg.norm((p - [-.36, -.06, 0]) / [.62, .46, .54], axis=-1); b = np.linalg.norm((p - [.50, .20, .02]) / [.40, .37, .39], axis=-1); k = 9; return -np.log(np.exp(-k * a) + np.exp(-k * b)) / k
        g = np.stack([field(d * s) for s in t]); inside = g < 1; last = inside.shape[0] - 1 - np.argmax(inside[::-1], 0); last = np.clip(last, 0, len(t) - 2); a, b = np.take_along_axis(g, last[None], 0)[0], np.take_along_axis(g, last[None] + 1, 0)[0]; r = t[last] + (1 - a) / np.maximum(b - a, 1e-6) * (t[1] - t[0]); return d * np.clip(r, .05, 1.6)[:, None]
    m = out(grid(f, n * 2, n, wrap=True)); p = m["P"]; k = fbm(p * 3.1, 3) - .5; k2 = fbm(p * 9, 8) - .5; ridge = np.abs(fbm(p * 2.2, 12, 3) - .5); m["P"] = (p + m["N"] * (k * .26 + k2 * .07 - np.clip(.05 - ridge, 0, 1) * .9)[:, None]) * size; m["N"] = normals(m["P"], m["F"])
    if (m["N"] * m["P"]).sum() < 0: m["N"] = -m["N"]
    return m

def television():
    """An old set on legs. Its middle is the screen; it looks to -z."""
    body = box((.62, .50, .40), .085, 7); X["tvbody"] = move(body, (.0, 0, .20)); X["tvscreen"] = grid(lambda u, v: (lambda x, y: np.stack([x * .205 - .055, y * .160 + .012, -.012 - .020 * (1 - x * x * .5 - y * y * .5)], 1))(np.sign(2 * u - 1) * np.abs(2 * u - 1), 2 * v - 1), 24, 18); s = X["tvscreen"]; s["N"] = np.where(s["N"][:, 2:] > 0, -s["N"], s["N"])
    X["tvrim"] = move(box((.450, .360, .03), .045, 6), (-.055, .012, .006)); X["tvknobs"] = join(*[move(lathe([(0, .026), (.022, .026), (.028, .018), (.028, 0)], 28), (.235, y, -.002), ((1, 0, 0), -90)) for y in (.115, .035)], *[move(box((.075, .007, .006), .002, 1), (.235, -.055 - i * .018, -.002)) for i in range(5)]); X["tvant"] = join(*[tube([(0, .24, .22), (s * .17, .52, .24)], .0045, 10, 3) for s in (-1, 1)], *[move(ball(.013, 16), (s * .17, .525, .24)) for s in (-1, 1)], move(ball(.04, 24, (1, .55, 1)), (0, .25, .22))); X["tvlegs"] = join(*[tube([(sx * .20, -.24, .20 + sz * .12), (sx * .27, -.70, .20 + sz * .17)], lambda v: .019 - .008 * v, 14, 3) for sx in (-1, 1) for sz in (-1, 1)])
    S("tvscreen", _Color=[.02, .02, .02, 1], _MapOn=-1, _Rough=.10, _Extra=[0, 0, 0, 0]); O.extend([("tvbody", "coral", "shop/tv"), ("tvscreen", "tvscreen", "shop/tv"), ("tvrim", "black", "shop/tv"), ("tvknobs", "brass", "shop/tv"), ("tvant", "steel", "shop/tv"), ("tvlegs", "darkwood", "shop/tv")])

LEAVES = []
def plant():
    x, z = -.98, 1.02; pot = lathe([(0, 0), (.095, 0), (.108, .012), (.130, .17), (.142, .176), (.142, .205), (.130, .208), (.122, .195), (.115, .19)], 48); add("pot", move(pot, (x, 0, z), scale=1.35), "cream"); add("potband", move(lathe([(.1165, .055), (.1275, .125)], 48, False), (x, 0, z), scale=1.36), "red"); add("soil", move(lathe([(0, .19), (.12, .185)], 30, False), (x, 0, z), scale=1.35), "soil")
    def leaf(u, v): w = .066 * np.sin(np.clip(v, 0, 1) ** .75 * np.pi) ** .8 + .002; a = (2 * u - 1); return np.stack([a * w, v * .36, -.075 * (v ** 2) + .020 * a * a - .006], 1)
    m = grid(leaf, 10, 26); m["N"] = np.where(m["N"][:, 2:] > 0, -m["N"], m["N"]); b = dict(m); b["P"] = m["P"] - m["N"] * .003; b["N"] = -m["N"]; X["leaf"] = join(m, b); r = np.random.default_rng(6)
    for i in range(11): a = i * 137.5; h = .36 + .052 * i; k = 1.12 - .035 * i; LEAVES.append((np.array([x + np.sin(math.radians(a)) * .012, h, z - np.cos(math.radians(a)) * .012]), a, 62 - 3.6 * i, k)); O.append(("leaf", "leaf", f"shop/leaf{i}"))
    X["stem"] = hose(lambda v: .012 - .005 * v, 12, 20); S("stem", _Color="#3f7d3c", _Rough=.5, _Tube=1); O.append(("stem", "stem", "shop/-")); STEM.append((np.array([x, .25, z]), .92))
STEM = []

def next_visitor():
    """Somebody who looks in and thinks better of it: a hat, a moustache and a big nose"""
    coat = lathe([(0, 0), (.19, .0), (.20, .03), (.165, .45), (.150, .72), (.115, .84), (.05, .88), (0, .885)], 40); head = move(ball(.135, 40, (1, 1.12, .96)), (0, 1.02, 0)); nose_ = move(ball(.040, 24, (1, .9, 1.2)), (0, 1.02, -.145)); X["next"] = join(move(coat, color="#355a7a"), move(tube([(-.10, .87, -.02), (0, .85, -.09), (.10, .87, -.02), (0, .88, .08)], .036, 14, 40, closed=True), color="#f2c14e"), move(head, color="#e9b48c"), move(nose_, color="#d98568"), *[move(tube([(s * .12, .80, 0), (s * .205, .62, -.01), (s * .215, .44, -.06)], .036, 14, 24), color="#355a7a") for s in (-1, 1)], *[move(ball(.036, 20), (s * .215, .405, -.07), color="#e9b48c") for s in (-1, 1)], *[move(ball(.015, 14, (1, 1, .5)), (0, y, -.128 - .055 * (.80 - y) / .5), color="#f2c14e") for y in (.70, .56, .42)])
    X["nextface"] = join(*[move(ball(.019, 18, (1, 1.25, .5)), (s * .048, 1.065, -.121), color="#14282a") for s in (-1, 1)], *[move(tube([(0, .975, -.140), (s * .045, .972, -.138), (s * .088, .992, -.112)], lambda v: .017 - .012 * v, 12, 16), color="#5b3a1e") for s in (-1, 1)], *[move(ball(.030, 18, (.6, 1.1, .8)), (s * .134, 1.02, 0), color="#dea27c") for s in (-1, 1)]); X["nexthat"] = join(move(lathe([(0, .0), (.185, .004), (.200, .010), (.196, .016), (.125, .016), (.122, .020), (.118, .085), (.095, .125), (.05, .142), (0, .145)], 48), color="#4a2f22"), move(lathe([(.1245, .018), (.1235, .048)], 48, False), color="#c5482f")); S("nextmat", _Color="#ffffff", _Rough=.6, _Sheen=.2); X["mote"] = ball(1, 28); S("mote", _Color="#b4d84e", _Glow=[.20, .30, .05, 1], _Rough=.3); O.append(("mote", "mote", "props/mote")); O.extend([("next", "nextmat", "shop/next"), ("nextface", "nextmat", "shop/next"), ("nexthat", "nextmat", "shop/nexthat")])

def build(lang):
    M.clear(); O.clear(); X.clear(); LEAVES.clear(); STEM.clear(); PLACES.clear(); materials(); room(lang); door(); worlds(); counter(); props(lang); television(); plant(); next_visitor()
    # Suitcases on the floor, to the left
    stack = join(*[move(box((w, h, .30), .026, 4), (x, y + h / 2, 1.28), ((0, 1, 0), a), color=k) for w, h, x, y, a, k in ((.62, .20, -2.95, 0, 4, "#7a4a2e"), (.52, .17, -2.92, .20, -6, "#1c6f73"), (.40, .14, -2.97, .37, 9, "#c98f4e"))]); add("stack", stack, "many"); return X, M, O
if __name__ == "__main__":
    x, m, o = build("nl"); print(len(x), "shapes", sum(len(k["F"]) for k in x.values()), "triangles", len(m), "materials", len(o), "things"); print([k for k, mt, n in o if k not in x], {mt for k, mt, n in o} - {k["name"] for k in m})
