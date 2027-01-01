"""Rosetta on her comet, the comet on its way round the Sun, and a look into the ice."""
import numpy as np
from kit import *
from shop import lump
from odette import smoothstep
M, O, X = [], [], {}
c = lambda h, a=1: list(lin(h)) + [a]
def S(name, **k): M.append(dict(name=name, shader="Film/Surface", props={a: (c(v) if isinstance(v, str) and v[0] == "#" else v) for a, v in k.items()}))
def add(n, m, mat, node): X[n] = m; O.append((n, mat, node))

def rosetta():
    """Real parts as a face: the two eyes of the camera OSIRIS, and ROSINA, which smelled the comet, as the nose. She looks to -z. About 1.1 metres high here."""
    S("R.white", _Color="#e9e4d8", _Rough=.45); S("R.foil", _Color="#caa86a", _Color2="#8d6c36", _Kind=5, _Scale=[26, 26, 26, 1], _Bump=1.6, _Rough=.34, _Metal=.85); S("R.dark", _Color="#2a2c33", _Rough=.4); S("R.steel", _Color="#aeb4bf", _Rough=.3, _Metal=1); S("R.coral", _Color="#ee7f52", _Rough=.4); S("R.glass", _Color="#0b0d16", _Rough=.07, _Spec=1.4); S("R.ringglow", _Color="#5a3a10", _Glow=[1, .62, .18, 1.6], _Rough=.4); S("R.panel", _Color="#1b2f6e", _Color2="#0d1738", _Kind=9, _Scale=[22, 1, 1, 1], _Rough=.34, _Spec=.5); S("R.badge", _Color="#1f8a6d", _Rough=.15, _Spec=1.5)
    body = join(box((.62, .50, .44), .045, 5)); add("R.body", body, "R.foil", "R/R.body"); add("R.face", join(move(box((.56, .30, .05), .05, 6), (0, .075, -.215)), move(box((.66, .045, .48), .02, 4), (0, .255, 0)), move(box((.66, .045, .48), .02, 4), (0, -.255, 0))), "R.white", "R/R.body")
    eye = lambda r: join(move(lathe([(r * .86, 0), (r * .86, 0), (r, 0), (r, 0), (r, .085), (r * 1.10, .10), (r * 1.10, .115), (r * .90, .118), (r * .84, .095), (r * .84, .02)], 48), turn=((1, 0, 0), -90)))
    for s, x, r in (("L", .135, .098), ("R", -.135, .082)):
        add("R.eye" + s, move(eye(r), (0, 0, 0)), "R.dark", "R/R.eye" + s); add("R.lens" + s, move(ball(r * .80, 40, (1, 1, .45)), (0, 0, -.045)), "R.glass", "R/R.eye" + s); add("R.iris" + s, move(ring(r * .50, r * .085, 48, 12), (0, 0, -.045 - r * .305), ((1, 0, 0), 90), (1, .6, 1)), "R.ringglow", "R/R.eye" + s); add("R.hood" + s, move(both(lid_shell(r * 1.10)), (0, 0, -.045)), "R.white", "R/R.hood" + s)
    # ROSINA: a round drum with a gold mesh, a real nose shape
    nose = join(move(lathe([(.030, -.02), (.040, .03), (.052, .10), (.066, .150), (.070, .172), (.060, .186), (.052, .176), (.050, .150)], 40), turn=((1, 0, 0), -90))); add("R.nose", nose, "R.coral", "R/R.nose"); add("R.nosein", move(lathe([(0, .158), (.053, .158)], 40, False), turn=((1, 0, 0), -90)), "R.foil", "R/R.nose"); add("R.nosehole", join(*[move(ball(.0125, 14, (1, 1, .4)), (x, y, -.158)) for x, y in ((-.021, -.004), (.021, -.004))]), "R.dark", "R/R.nose")
    # The big dish on her back, and two very long wings
    dish = lathe([(0, 0), (.10, .010), (.20, .045), (.285, .105), (.292, .112), (.284, .116), (.19, .058), (.09, .024), (0, .015)], 60); add("R.dish", join(move(dish, turn=((1, 0, 0), -90))), "R.white", "R/R.dish"); add("R.dishpin", join(tube([(0, 0, -.02), (0, 0, -.19)], .008, 10, 3), move(ball(.024, 20), (0, 0, -.195)), *[tube([(np.cos(a) * .19, np.sin(a) * .19, -.05), (0, 0, -.185)], .0045, 8, 2) for a in (.5, 2.6, 4.7)], tube([(0, 0, .02), (0, -.02, .12)], .028, 16, 3)), "R.steel", "R/R.dish")
    for s, k in (("L", 1), ("R", -1)):
        panels = join(*[move(box((.46, .40, .016), .006, 2), (k * (.30 + i * .485), 0, 0)) for i in range(4)]); frame = join(*[move(box((.012, .42, .022), .004, 2), (k * (.06 + i * .485), 0, 0)) for i in range(5)], tube([(0, 0, 0), (k * .08, 0, 0)], .018, 14, 2)); add("R.wing" + s, panels, "R.panel", "R/R.wing" + s); add("R.wingf" + s, frame, "R.white", "R/R.wing" + s)
    add("R.badge", join(move(disc3(.040, .012), (.205, -.135, -.225))), "R.badge", "R/R.body"); add("R.badgerim", move(ring(.041, .0055, 36, 10), (.205, -.135, -.232), ((1, 0, 0), 90)), "R.white", "R/R.body"); add("R.badgedot", move(ball(.017, 20, (1.25, .9, .5)), (.205, -.135, -.241)), "R.white", "R/R.body")
    add("R.feet", join(*[tube([(sx * .24, -.24, sz * .15), (sx * .30, -.36, sz * .20), (sx * .30, -.46, sz * .20)], .016, 12, 8) for sx in (-1, 1) for sz in (-1, 1)], *[move(lathe([(0, .02), (.05, .012), (.055, 0)], 24), (sx * .30, -.475, sz * .20)) for sx in (-1, 1) for sz in (-1, 1)]), "R.steel", "R/R.body")
def disc3(r, t): return move(lathe([(0, t), (r * .8, t * .9), (r, t * .4), (r, 0)], 36), turn=((1, 0, 0), -90))
def lid_shell(r): return grid(lambda u, v: (lambda a, b: np.stack([np.sin(a) * np.cos(b), np.sin(b), -np.cos(a) * np.cos(b)], 1) * r)((u - .5) * np.pi * .98, v * np.pi * .46), 36, 18)

def comet():
    """A stretch of its surface for her to sit on, and the whole comet for far away."""
    def ground(u, v):
        x, z = (u - .5) * 9, v * 7 - 2.4; p = np.stack([x, 0 * x, z], 1); h = (fbm(p * .55, 21) - .5) * 1.7 + (fbm(p * 1.9, 22) - .5) * .42 + (fbm(p * 7, 23) - .5) * .06; ridge = np.abs(fbm(p * .8, 24, 3) - .5); h -= np.clip(.05 - ridge, 0, 1) * 3.0; far = smoothstep(.6, 3.6, z); flat_ = np.exp(-(x ** 2 + (z - .1) ** 2) / .9); h = h * (1 - .92 * flat_) + far * 1.0 - .10 * flat_; h += .9 * np.exp(-((x + 2.6) ** 2 + (z - 2.6) ** 2) / 1.1) + 1.25 * np.exp(-((x - 2.9) ** 2 + (z - 3.2) ** 2) / 1.4); return np.stack([x, h, z], 1)
    g = grid(ground, 420, 330); g["N"] = np.where(g["N"][:, 1:2] < 0, -g["N"], g["N"]); S("ground", _Color="#45403c", _Color2="#8fa9b8", _Kind=4, _Scale=[1.7, 1.7, 1.7, 1], _Bump=1.0, _Rough=.85); add("ground", g, "ground", "comet/-")
    r = np.random.default_rng(12); rocks = []
    for i in range(46): x, z = r.uniform(-3.6, 3.6), r.uniform(-1.6, 3.6); s = r.uniform(.03, .15); 
    for i in range(60):
        x, z = r.uniform(-3.4, 3.4), r.uniform(-1.4, 3.4); s = r.uniform(.03, .14)
        if x * x + (z - .1) ** 2 < .55: continue
        y = ground(np.array([x / 9 + .5]), np.array([(z + 2.4) / 7]))[0, 1]; b = ball(s, 22); b["P"] = b["P"] * (1 + (fbm(b["P"] / s * 1.6, i) - .5) * 1.0)[:, None]; b["N"] = normals(b["P"], b["F"]); b = out(b); rocks.append(move(b, (x, y + s * .3, z), ((0, 1, 0), r.uniform(0, 360)), (1, .75, 1)))
    add("rocks", join(*rocks), "ground", "comet/-"); X["nucleus"] = lump(1, 210); S("nucleus", _Color="#4b4541", _Color2="#a9c3d1", _Kind=4, _Scale=[2.1, 2.1, 2.1, 1], _Bump=1.1, _Rough=.85, _Frost=[0, 3, 0, 0]); O.append(("nucleus", "nucleus", "space/nucleus")); X["sun"] = ball(1, 60); S("sun", _Color=[0, 0, 0, 1], _Glow=[1, .72, .32, 9], _Rough=1); M[-1]["noShadow"] = True; O.append(("sun", "sun", "space/sun"))

def bits():
    """What a smell is: small bits, stuck in ice, that shake loose. 7 x 5 x 3 bits, all apart"""
    X["bit"] = ball(1, 26); S("bit", _Color="#a6d65c", _Rough=.22, _Skin=.4, _Glow=[0, 0, 0, 0]); O.extend([("bit", "bit", f"bits/bit{i}") for i in range(96)]); X["iceblock"] = box((1.9, 1.12, .9), .10, 6); M.append(dict(name="iceblock", shader="Film/Glass", noShadow=True, glass=True, props=dict(_Color=[.70, .90, 1, .16], _Edge=1.1, _Rough=.1))); O.append(("iceblock", "iceblock", "bits/iceblock"))
def trip():
    for i, m in enumerate(("w_red", "w_giant", "w_ice", "w_green")): O.append(("w1", m, f"trip/trip{i}"))
    O.append(("w1ring", "ringmat", "trip/trip4"))
def build():
    M.clear(); O.clear(); X.clear(); rosetta(); comet(); bits(); trip(); return X, M, O
if __name__ == "__main__": x, m, o = build(); print(len(x), sum(len(k["F"]) for k in x.values()))
