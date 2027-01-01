"""Everything that isn't acting: door, bells, lamps, planets, smells, frost, the comet. Reads the events that the staging left in film.ev."""
import numpy as np
from direct import *
import shop as SH, space as SP
rng = np.random.default_rng
class Rosetta:
    """She sits on her comet. Her voice is the light in her eyes."""
    B = np.array([0, .52, 0])
    def __init__(s, f): s.f = f; s.turn_ = Track([0., 0, 0]); s.eye = Track([0., 0]); s.lid = Track(-16.); s.wing = Track([5., 5.]); s.waves = []; s.nose_ = Track(0.); f.after.append(s.build)
    def cam(s, t, k): a = [((.12, .80, -2.75), (0, .58, 0), 34, (.06, .78, -2.5)), ((-.62, .70, -1.55), (.02, .60, -.1), 33, (-.52, .69, -1.38)), ((.34, .64, -1.25), (.03, .60, -.15), 34, (.24, .63, -1.08))][k]; s.f.cut(t, a[0], a[1], a[2], (a[3], a[1], a[2]), scene=1, ap=.007, shake=.6)
    def wave(s, t): s.waves.append(t); return s
    def nod_(s, t): s.turn_.to(t, [0, -10, 0], .18).to(t + .25, [0, 3, 0], .2).to(t + .5, [0, 0, 0], .25)
    def proud(s, t): s.turn_.to(t - .1, [16, 12, -5], .35).to(s.f.clock.b["e4"], [0, 0, 0], .4); s.lid.to(t, 12, .3).to(t + 1.4, -18, .3); s.wing.to(t, [16, 16], .5).to(t + 2.2, [5, 5], .5); s.nose_.to(t, 14, .3).to(t + 1.8, 0, .4)
    def shake(s, a, b): n = int((b - a) / .22); [s.turn_.to(a + i * .22, [11 if i % 2 else -11, -3, 0], .2) for i in range(n)]; s.turn_.to(b, [0, 0, 0], .3); s.lid.to(a, 10, .3).to(b + .3, -16, .3); s.wing.to(a, [-6, -6], .5).to(b + .4, [5, 5], .4)
    def sneaky(s, t): s.eye.to(t, [26, 0], .15).to(t + .5, [-26, 0], .15).to(t + 1.0, [0, 0], .15); s.lid.to(t, 9, .2).to(t + 2.6, -16, .3); s.turn_.to(t, [8, -4, 5], .3).to(t + .5, [-8, -4, -3], .3).to(t + 1.0, [0, -7, 0], .3).to(t + 3, [0, 0, 0], .4); s.wing.to(t, [-14, -14], .5).to(t + 3, [5, 5], .5)
    def joy(s, t): s.turn_.to(t, [0, 6, 8], .25).to(t + .5, [0, 6, -8], .3).to(t + 1.0, [0, 4, 6], .3).to(t + 1.5, [0, 0, 0], .4); s.lid.to(t, -24, .2)
    def build(s, st, f):
        T = st.T; n = st.n; env = np.zeros(n)
        for t, p, g, who in f.voices:
            if who == "R": env = np.maximum(env, loudness(f"{S}/ep/{p}", n, t))
        env = np.clip(env / .16, 0, 1.3); slow, fast = lowpass(env, 3), lowpass(env, 9); r = spring(s.turn_.at(T), 3.2, .5); q = euler(r[:, 0] + wobble(T, 51, .2) * 2 + 8, r[:, 1] + slow * 6 * np.sin(T * 6.1), r[:, 2] + wobble(T, 52, .24) * 1.5 + slow * 4 * np.sin(T * 4.4)); foot = np.array([0, .02, 0]); sq = 1 + .02 * fast; P = foot + turn(q, np.stack([0 * T, .50 * sq, 0 * T], 1)); at = lambda *v: P + turn(q, np.array(v, float)); st.node("R.body", P, q, np.stack([1 / np.sqrt(sq), sq, 1 / np.sqrt(sq)], 1))
        e = spring(s.eye.at(T), 6, .7) + np.stack([wobble(T, 53, .5) * 3, wobble(T, 54, .4) * 2], 1); lid = spring(s.lid.at(T), 5, .7) - slow * 6; bl = blinks(T, 55, [], np.zeros(n, bool)); lid = lid * (1 - bl) + 62 * bl
        for k, x, d in (("L", .135, 1), ("R", -.135, -1)): p = at(x, .085, -.235); qe = mul(q, euler(e[:, 0], e[:, 1])); st.node("R.eye" + k, p, qe, 1 + .03 * fast); st.node("R.hood" + k, p, mul(q, euler(e[:, 0] * .3, -lid + 14)), 1.0)
        st.node("R.nose", at(0, -.055, -.235), mul(q, euler(wobble(T, 56, .5) * 4, spring(s.nose_.at(T), 4, .4) + fast * 7 * np.sin(T * 21), 0 * T)), 1 + .05 * fast); st.node("R.dish", at(.10, .40, .12), mul(q, euler(10 + wobble(T, 57, .15) * 9, 22 + wobble(T, 58, .13) * 6 + slow * 5, 8 + 0 * T)))
        w = spring(s.wing.at(T), 2.0, .35)
        for t in s.waves: x = T - t; w[:, 1] += np.where((x > 0) & (x < 1.7), 11 * np.sin(x * TAU * 2.0) * np.sin(np.clip(x / 1.7, 0, 1) * np.pi) + 9 * np.sin(np.clip(x / 1.7, 0, 1) * np.pi), 0)
        for i, (k, d) in enumerate((("L", 1), ("R", -1))): st.node("R.wing" + k, at(d * .31, .02, .04), mul(q, Q((0, 0, 1), d * (w[:, i] + wobble(T, 60 + i, .3) * 1.5))))
        g = .55 + fast * 2.6; st.vec("R.ringglow:_Glow", np.stack([g * 1.0, g * .62, g * .18, 1 + 0 * T], 1)); st.vec("inset:pos", .10, .74, -2.15); y, p = aim(np.array([[-.10, -.12, 2.15]])); st.vec("inset:rot", euler(y + 180, -p, 0 * y)); st.vec("inset:lens", 34, 2.1, .004)

def frames_of(T, events, first): v = np.full(len(T), first); [v.__setitem__(T >= t, k) for t, k in sorted(events, key=lambda e: e[0])]; return v
def hits(T, times, hz, fade): r = np.zeros(len(T)); [r.__iadd__(np.where(T >= t, np.exp(-np.maximum(T - t, 0) * fade) * np.sin(np.maximum(T - t, 0) * TAU * hz), 0)) for t in times]; return r
SMELL = dict(cold=((.80, .90, 1.0), .27), egg=((.72, .80, .16), .24), horse=((.86, .55, .13), .24), vinegar=((.86, .93, .70), .20))

def visitor(st, f):
    """The next one looks in, smells it, and thinks better of it. His hat is quicker than he is."""
    T = st.T; t0, t1, t2 = f.next; one = np.ones(len(T)); p = Track([-1.30, 0., 2.30]); p.to(t0 + .05, [-1.47, 0, 1.80], .5).to(t1 - .02, [-1.47, 0, 1.86], .12).to(t1 + .30, [-1.42, 0, 2.35], .30); lean = Track(0.).to(t0 + .1, -10, .45).to(t1 - .45, -17, .25).to(t1 - .05, 13, .12).to(t1 + .3, 0, .3); tall = Track(0.).to(t1 - .08, .09, .09).to(t1 + .25, 0, .2); hat = Track(0.).to(t1 - .06, .15, .12, "o").to(t1 + .10, .02, .16, "i")
    P, a, s_ = p.at(T), spring(lean.at(T), 4, .55), spring(tall.at(T), 6, .5); nod = np.zeros(len(T))
    for k in range(3): x = (T - (t1 - .52) - k * .13) / .13; nod += np.where((x > 0) & (x < 1), 4 * np.sin(np.pi * np.clip(x, 0, 1)), 0)
    q = euler(-14 * one, a + nod, 3 * np.sin(T * 5)); sc = np.stack([1 - s_ * .5, 1 + s_, 1 - s_ * .5], 1); on = (T > t0) & (T < t2 + .5); st.node("next", P, q, sc, on); st.node("nexthat", P + turn(q, np.stack([0 * T, 1.125 * (1 + s_) + hat.at(T), .01 + 0 * T], 1)), mul(q, euler(0 * one, 6 * one - 60 * hat.at(T), 4 * one)), 1, on)

def stage(st, f):
    """The shop itself"""
    T = st.T; n = st.n; E = f.ev; Z = np.zeros(n); one = np.ones(n); D = f.dots; W, O = f.W, f.O
    # Door, faces behind the glass, bell
    a = Track(0.); [a.to(t, v, d) for t, v, d in E["door"]]; a = spring(a.at(T), 1.8, .62); sh = Z.copy()
    for t0, t1 in E["shake"]: sh += np.where((T >= t0) & (T < t1), np.sin((T - t0) * TAU * 7) * np.clip((t1 - T) / .1, 0, 1), 0)
    q = Q((0, 1, 0), a + sh * .9); P = np.stack([-2.195 + 0 * T, 0 * T, 1.60 + 0 * T], 1); st.node("door", P, q); who = frames_of(T, E["crowd"], -1); [st.node(f"crowd{i}", P, q, 1, who == i) for i in range(5)]; visitor(st, f); st.node("dbell", (-1.32, 2.185, 1.36), Q((0, 0, 1), hits(T, E["bell"], 3.3, 1.9) * 30))
    st.node("cknob", np.stack([.80 + Z, SH.TOP - .009 * np.clip(sum((np.clip(1 - np.abs(T - t - .03) / .06, 0, 1) for t in E["ting"]), Z), 0, 1), .15 + Z], 1)); st.node("clock1", (-.62, 2.20, 1.545), Q((0, 0, 1), 62 + T * .1)); st.node("clock2", (-.62, 2.20, 1.538), Q((0, 0, 1), -70 + np.floor(T) * 6 + 6 * ease((T % 1) / .12, "b")))
    # The small worlds under glass
    pops = {k: one.copy() for k in SH.PLACES}; alls = [t for t, k in E["worlds"] if k == "all"]; spin_ = np.cumsum(14 + 150 * np.clip(sum((((T > t - .1) & (T < t + .5)) * 1. for t in alls), Z), 0, 1)) / FPS
    for t, k in E["worlds"]:
        x = T - t; b = np.where((x > -.04) & (x < .8), np.sin(np.clip((x + .04) / .26, 0, 1) * np.pi) * np.exp(-np.maximum(x, 0) * 2.0), 0)
        for m in (pops if k == "all" else [k]): pops[m] = pops[m] + b * (.12 if k == "all" else .30)
    for i, (k, (x, y, z, r)) in enumerate(SH.PLACES.items()): h = (pops[k] - 1) * r * .5; at = np.stack([x + Z, y + h, z + Z], 1); st.node("w_" + k, at, euler(spin_ * (1 if i % 2 else -1) + i * 40, Z, 14 + Z), r * pops[k])
    x, y, z, r = SH.PLACES["giant"]; st.node("w_giantring", np.stack([x + Z, y + (pops["giant"] - 1) * r * .5, z + Z], 1), euler(12 + Z, 14 + Z, 17 + Z), r * .80 * pops["giant"])
    # The sign
    on = np.full(n, .22); A, B = on.copy(), on.copy(); s_ = sorted(E["bulbs"], key=lambda e: e[0])
    for i, (t, k) in enumerate(s_):
        w = (T >= t) & (T < (s_[i + 1][0] if i + 1 < len(s_) else 1e9)); r_ = np.clip((T[w] - t) / .35, 0, 1)
        if k == "on": A[w] = .22 + 1.6 * r_; B[w] = .22 + 1.6 * np.clip(r_ * 1.5 - .5, 0, 1); on[w] = r_
        else: p = ((T[w] - t) / (.11 if k == "chase" else .227)).astype(int) % 2; A[w] = np.where(p, 2.6, .5); B[w] = np.where(p, .5, 2.6); on[w] = 1
    A, B, on = (lowpass(v, 10) for v in (A, B, on)); st.vec("bulbA:_Glow", 1, .78, .42, A); st.vec("bulbB:_Glow", 1, .78, .42, B); st.vec("sign:_MapGlow", .12 + .75 * on, 0, 0, 0)
    # The television
    s0 = Track(0.); b0 = Track(0.); [(s0.to(t, s, .12 if s else .5), b0.to(t, b, .10)) for t, s, b in E["tv"]]; st.vec("tvscreen:_Extra", s0.at(T), b0.at(T) * 1.15, 0, 0); hit = hits(T, [E["tvhit"]], 5, 5); st.node("tv", (2.16, .98, .66), euler(26 + hit * 1.5, Z, hit * 3.5))
    # Plant
    droop = np.stack([spring(np.where(T >= f.wilt + i * .055, 1., 0) * np.where(T >= f.perk + i * .03, 0., 1.), 1.7, .42) for i in range(len(SH.LEAVES))]); b, h = SH.STEM[0]; bend = droop.mean(0)
    for i, (p, a, tilt, k) in enumerate(SH.LEAVES): st.node(f"leaf{i}", p + np.stack([.05 * bend * (p[1] - .3), -.10 * bend * (p[1] - .3), Z], 1), mul(Q((0, 1, 0), -a + Z), Q((1, 0, 0), -tilt * .75 - droop[i] * (112 - 2 * i) - wobble(T, 200 + i, .2) * 1.5)), k * 1.15)
    st.vec("stem:_P0", *b, 1); st.vec("stem:_P1", *(b + [0, .25, 0])); st.vec("stem:_P2", np.stack([b[0] + .01 + .03 * bend, b[1] + .45 - .03 * bend, b[2] + Z], 1)); st.vec("stem:_P3", np.stack([b[0] + .05 * bend, b[1] + h - .25 - .08 * bend, b[2] + Z], 1))
    # Frost
    for name, mat, sc in (("case", "caseskin", 26), ("mallow", "mallow", 60), ("lump", "lump", 46), ("peel", "peel", 60)):
        fr = Track(0.); [fr.to(t, v, .5) for t, k, v in E["frost"] if k == name]; [fr.to(t, v, d) for t, k, v, d in E["melt"] if k == name]; st.vec(mat + ":_Frost", fr.at(T), sc, 0, 0)
    # What belongs to the bottle, to the lamp and to the nose
    fl = f.th["flask"]; full = T >= min(e for e in E["perfume"] if not isinstance(e, tuple)); [st.node(k, fl.P, fl.Q, fl.Z, fl.on & (full if k != "stopper" else True)) for k in ("stopper", "flaskin", "flasklabel")]; pg = f.th["peg"]; st.node("peg", O.nosep + turn(O.qh, np.array([0, .020, .012])), O.qh, 1.25, pg.on); pl = f.th["peel"]; st.node("peel", pl.P, euler(T * 40, Z, 6 * np.sin(T * 2)), pl.Z, pl.on); gs = [f.th[f"guess{i}"] for i in range(3)]; [st.node(g.name, g.P, euler(14 * np.sin(T * 1.7 + i) * (i < 2), 8 + Z, 8 * np.sin(T * 1.3 + i * 2)), g.Z, g.on) for i, g in enumerate(gs)]
    L = np.array(f.th["lump"].P); lamp = f.lamp; to = L - lamp.P; y, p = aim(to); st.node("lamp", lamp.P, euler(y, p, Z), 1.0, lamp.on); lit = Track(0.); [lit.to(t, v, .10 if v else .12) for t, v in E["lamp"]]; lit = lit.at(T) * lamp.on; u = unit(to); st.vec("lampbulb:_Glow", 1, .85, .55, 16 * lit); st.vec("lamp:pos", lamp.P + u * .05); st.vec("lamp:dir", u); st.vec("lamp:color", 1.0 * lit, .80 * lit, .50 * lit, np.cos(np.radians(24)))
    room = Track(1.); [room.to(t, v, d) for t, v, d in E["light"]]; f.room = room.at(T)
    # Smells and mist
    ev = sorted(E["steam"], key=lambda e: e[0]); r = rng(3); D.follows[1] = (np.unwrap(np.where(lamp.on, np.arctan2(u[:, 0], u[:, 2]), 0.)), L[int(ev[0][0] * FPS)])
    for i, (t0, kind, k) in enumerate(ev):
        t1 = ev[i + 1][0] if i + 1 < len(ev) else t0
        if k <= 0 or t1 - t0 < .05: continue
        col, al = SMELL[kind]; m = int((t1 - t0) * 62 * k); t = np.sort(r.uniform(t0, t1, m)); fr = np.clip((t * FPS).astype(int), 0, n - 1); lamp_on = lamp.on[fr] & (lit[fr] > .3); away = np.where(lamp_on[:, None], u[fr] * [1, .15, 1], np.array([[-.2, .7, -.35]])); away = unit(away); src = np.where(lamp_on[:, None], L[fr], np.array([[.36, .74, .25]]))
        aim_up = np.where(lamp_on, .30, .1); loose = lamp_on.mean() <= .5; v = away * r.uniform(.42, .95, (m, 1)) + r.normal(0, 1, (m, 3)) * ([.40, .16, .16] if loose else [.075, .075, .075]); al = al * (.55 if loose else 1); v[:, 1] += aim_up * r.uniform(.5, 1.2, m); p = src + r.normal(0, 1, (m, 3)) * [.045, .03, .04] + away * .05; D.add(0, t, r.uniform(1.5, 2.9, m), p, v, (r.uniform(.022, .04, m), r.uniform(.13, .24, m)), np.array(col) * r.uniform(.75, 1.05, (m, 1)), al, drag=.75, lift=.05, swirl=.028, seed=i, follow=int(lamp_on.mean() > .5))
        m2 = m // 2; t = r.uniform(t0, t1, m2); fr = np.clip((t * FPS).astype(int), 0, n - 1); g_ = np.where(lamp_on.mean() > .5, 1, 0); a2 = unit(u[fr] * [1, .2, 1]) if g_ else np.tile([[-.2, .7, -.35]], (m2, 1)); D.add(0, t, r.uniform(1.2, 2.6, m2), (L[fr] if g_ else np.array([[.36, .74, .25]])) + r.normal(0, .04, (m2, 3)), a2 * r.uniform(.4, 1.3, (m2, 1)) + r.normal(0, .10, (m2, 3)) + [0, .30, 0], (.0032, .0022), np.array(col) * 1.6 + .25, .8, drag=.7, swirl=.03, grain=1, seed=i + 50, follow=int(g_))
    for i, (t0, t1, at, k) in enumerate(E["mist"]):
        m = int((t1 - t0) * 70 * k); t = t0 + (t1 - t0) * r.random(m) ** 1.5; an = r.uniform(0, TAU, m); e = np.stack([np.cos(an) * .22, r.uniform(-.05, .07, m), np.sin(an) * .15], 1); D.add(0, t, r.uniform(1.6, 3.2, m), np.array(at) + e, np.stack([np.cos(an) * .30, r.uniform(-.05, .16, m) * k, np.sin(an) * .26 - .05], 1), (.03, r.uniform(.10, .19, m)), (.78, .90, 1.0), .13, drag=1.5, lift=-.16, swirl=.02, seed=i + 90)
    for t, kind, k in E["smell"]: m = 34; t_ = t + r.uniform(0, .5, m); fr = np.clip((t_ * FPS).astype(int), 0, n - 1); D.add(0, t_, r.uniform(1.0, 1.9, m), O.handp["L"][fr] + [0, .06, -.02], r.normal(0, .06, (m, 3)) + [-.22, .18, .02], (.015, .10), (.98, .55, .66), .16 * k, drag=.8, swirl=.02); D.add(0, t_, r.uniform(.8, 1.6, m), O.handp["L"][fr] + [0, .06, -.02], r.normal(0, .12, (m, 3)) + [-.20, .22, .0], (.004, .002), (1.2, .7, .8), .9, grain=1)
    for e in E["perfume"]:
        if isinstance(e, tuple): _, a, b = e; m = int((b - a) * 60); t_ = r.uniform(a, b, m); fr = np.clip((t_ * FPS).astype(int), 0, n - 1); D.add(0, t_, r.uniform(1.2, 2.2, m), pl.P[fr] + r.normal(0, .03, (m, 3)), r.normal(0, .07, (m, 3)) + [0, .24, -.30], (.012, .12), (1.0, .56, .14), .07, drag=.6, swirl=.03); D.add(0, t_, r.uniform(1.2, 2.2, m), pl.P[fr] + r.normal(0, .03, (m, 3)), r.normal(0, .12, (m, 3)) + [0, .26, -.34], (.0035, .002), (1.6, .8, .2), .9, grain=1, drag=.6, swirl=.03)
    for t, p, m, k in E["twinkle"]:
        at = f.thing(p)[min(int(t * FPS), n - 1)] + [0, .06, -.02] if isinstance(p, str) else np.array(p); v = unit(r.normal(0, 1, (m, 3)) + [0, .6, 0]) * r.uniform(.4, 1.5, (m, 1)) * k; D.add(4 if at[0] > 100 else 0, t + r.uniform(0, .18, m), r.uniform(.5, 1.2, m), at + r.normal(0, .06 * k, (m, 3)), v, (r.uniform(.004, .010, m) * max(k, .6), .001), np.array([[1.9, 1.4, .7], [1.2, 1.7, 2.2], [2.2, .9, .6]])[r.integers(3, size=m)], .9, drag=1.6, lift=-.9, grain=1)
    pal = np.array([lin(h) for h in ("#ee7f52", "#f2c14e", "#f8ecd0", "#2fa7a0", "#a52a1c", "#7db7e8")])
    for t, m in E["confetti"]: D.add(0, t + r.uniform(0, 1.6 if m > 60 else .1, m), r.uniform(2.4, 4.2, m), np.stack([r.uniform(-1.1, 2.0, m), r.uniform(2.0, 2.7, m), r.uniform(-1.5, .7, m)], 1), np.stack([r.normal(0, .25, m), r.uniform(-1.0, -.5, m), r.normal(0, .2, m)], 1), (.017, .017), pal[r.integers(len(pal), size=m)] * .85, 1, drag=.35, swirl=.07, grain=2, fade=(.02, .9))
    # Fine dust in the light of the shop
    m = int(T[-1] * 16); t_ = r.uniform(-4, T[-1], m); D.add(0, t_, 7, np.stack([r.uniform(-1.6, 2.2, m), r.uniform(.5, 2.0, m), r.uniform(-1.2, 1.0, m)], 1), r.normal(0, .02, (m, 3)), (.0021, .0021), (.9, .75, .5), .26, drag=.1, swirl=.05, grain=1, fade=(.4, .6))
    # One small bit of comet on its way to a nose
    m_ = f.mote; pos = f.funcs["motep"](T); on = (T >= m_["t0"]) & (T < m_["in"] + .06); idx = np.nonzero(on)[0]; tw = 1 + .16 * np.sin(T * 23); st.node("mote", pos, (0, 0, 0, 1), .017 * tw, on)
    f.special = {i: np.array([[*pos[i], .070 * tw[i], .22, .31, .08, .0, 0, 0, 0, 1]] + [[*(pos[i] + .034 * np.array([np.sin(i * .21 + k * 2.1), np.cos(i * .27 + k * 1.7), np.sin(i * .17 + k)])), .0048, 1.4, 1.9, .6, 2.0, 0, 0, 0, 0] for k in range(4)], "f4") for i in idx}
def mote(f):
    m = f.mote
    def way(T): a = np.array([.30, .78, .20]); h = f.O.handp["L"] + np.array([.0, .105, -.015]); k = ease((T - m["t0"]) / .55)[:, None]; p = a * (1 - k) + h * k; g = ease((T - m["go"]) / max(m["in"] - m["go"], .2), "s")[:, None]; return p * (1 - g) + (f.O.nosep + np.array([0, -.02, -.01])) * g + np.stack([0 * T, .05 * np.sin(np.pi * g[:, 0]), -.05 * np.sin(np.pi * g[:, 0])], 1)
    f.funcs["motep"] = way

def outer(st, f):
    """The comet, the look into the ice and the trip of the suitcase"""
    T = st.T; n = st.n; Z = np.zeros(n); E = f.ev; D = f.dots; r = rng(77); scale = np.ones((n, 3)) * f.room[:, None]; scene = f.scene; C = np.array([60., 0, 0]); d = unit(np.array([-.92, -.10, .38])); dist = np.full(n, 60.); st.node("nucleus", C, euler(T * 7 + 20, 10 + Z, T * 3), .62)
    for k, a, b in E["comet"]:
        w = (T >= a - .02) & (T < b + .02)
        if k == "cold": scale[w & (scene == 2)] = .62; dist[w] = 70; continue
        x = (T[w] - a) / (b - a); near = ease(x * 1.15) if k == "warm" else .45 + .55 * ease(x * 1.4); dist[w] = 15 - 8.2 * near; w2 = w & (scene == 2); scale[w2] = (.35 + 1.05 * near[(scene == 2)[w]])[:, None]; pre = 0 if k == "warm" else 3.0; a0 = a - pre; L = b - a0; tail = -d
        for kind, rate, spread, col, al, sp, bend in (("dust", 460, .15, (1.0, .86, .58), .055, (1.5, 4.2), .30), ("gas", 330, .045, (.30, .62, 1.0), .055, (2.8, 6.0), 0.)):
            m = int(L * rate); t = a0 + L * r.random(m) ** .8; g = np.clip((t - a0 + pre * .9) / (L * .55), .06, 1) ; v = tail * r.uniform(*sp, (m, 1)) * g[:, None] + r.normal(0, spread, (m, 3)) * (1 + 2 * g[:, None]); v[:, 1] += bend * r.uniform(0, 2.2, m) * g; D.add(2, t, r.uniform(2.2, 4.2, m), C + unit(r.normal(0, 1, (m, 3)) - d * -.2) * .42, v, (.12 + .06 * g, r.uniform(.55, 1.25, m) * (.45 + .55 * g)), np.array(col) * r.uniform(.8, 1.1, (m, 1)), al * (.35 + .65 * g), drag=.16, swirl=.05, fade=(.10, .30), window=(a - .03, 1e9))
        m = int(L * 240); t = a0 + L * r.random(m) ** .8; g = np.clip((t - a0 + pre * .9) / (L * .55), .08, 1); D.add(2, t, r.uniform(1.6, 3.6, m), C + unit(r.normal(0, 1, (m, 3))) * .5, tail * r.uniform(1.0, 4.4, (m, 1)) * g[:, None] + r.normal(0, .30, (m, 3)), (.012, .006), np.array([[1.6, 1.3, .8], [.9, 1.3, 1.9]])[r.integers(2, size=m)], .75 * g, drag=.15, grain=1, swirl=.05, window=(a - .03, 1e9))
        m = int(L * 40); t = r.uniform(a0, b, m); g = np.clip((t - a0 + pre * .9) / (L * .55), .1, 1); D.add(2, t, 2.4, C + r.normal(0, .12, (m, 3)), r.normal(0, .10, (m, 3)) + tail * .15, (.65, 1.5), (.85, .92, 1.0), .05 * g, drag=.3, window=(a - .03, 1e9))
    st.node("sun", np.where((dist > 40)[:, None], C + np.array([-6.6, 2.5, 13.]), C + d * dist[:, None]), (0, 0, 0, 1), np.where(dist > 40, .075, 1.15)); f.near = dist
    # Bits of smell, stuck in the ice
    ev = {k: t for k, t in E["bits"]}; tw, tf = ev["warm"], ev["fly"]; heat = ease((T - tw - .15) / 1.6); X, Y, Zz = np.meshgrid(np.linspace(-.80, .80, 8), np.linspace(-.38, .38, 4), np.linspace(-.27, .27, 3)); p0 = np.stack([X.ravel(), Y.ravel(), Zz.ravel()], 1) + r.normal(0, 1, (96, 3)) * [.055, .060, .06]; size = r.uniform(.036, .058, 96); late = r.uniform(0, .85, 96) + (.8 - p0[:, 0]) * .25; v = np.stack([r.uniform(-1.9, -.7, 96), r.uniform(-.1, 1.0, 96), r.uniform(-.9, .3, 96)], 1)
    for i in range(96): amp = .003 + .030 * heat; j = np.stack([np.sin(T * (17 + i % 7) + i), np.sin(T * (19 + i % 5) + i * 2.1), np.sin(T * (15 + i % 6) + i * 1.3)], 1) * amp[:, None]; a = np.maximum(T - tf - late[i], 0)[:, None]; st.node(f"bit{i}", np.array([90., 0, 0]) + p0[i] + j + v[i] * (a * .55 + a * a * .65), (0, 0, 0, 1), size[i] * (1 + .12 * heat))
    h = heat[:, None]; cold, warm = np.array([*lin("#7fb6d6"), 1]), np.array([*lin("#b4d84e"), 1]); st.vec("bit:_Color", cold * (1 - h) + warm * h); st.vec("bit:_Glow", .10 * heat, .16 * heat, .03 * heat, .8); st.node("iceblock", (90, 0, 0), (0, 0, 0, 1), np.stack([1 - .12 * heat, 1 - .25 * heat, 1 - .12 * heat], 1), heat < .97); st.vec("iceblock:_Color", .66, .88, 1.0, .17 * (1 - heat)); st.vec("iceblock:_Edge", 1.1 * (1 - heat), 0, 0, 0); w3 = scene == 3; scale[w3] = (np.array([.55, .72, 1.0]) * (1 - h) + np.array([1.35, 1.05, .70]) * h)[w3]
    m = 150; t = r.uniform(tw + .2, tf + 3, m); D.add(3, t, r.uniform(1.0, 2.2, m), np.stack([90 + r.uniform(-.8, .8, m), r.uniform(-.4, .4, m), r.uniform(-.4, .2, m)], 1), np.stack([r.uniform(-1.0, -.3, m), r.uniform(.1, .5, m), r.uniform(-.3, .1, m)], 1), (.08, .42), (.90, .95, .75), .06, drag=.4, swirl=.05)
    # The planets that the suitcase bounces on
    for i, (x, y, R) in enumerate(((118.6, .35, .44), (119.6, .55, .36), (120.5, .35, .34), (121.4, .30, .46))): st.node(f"trip{i}", (x, y - R, 0), euler(T * (9 + 4 * i), Z, 12 + Z), R)
    st.node("trip4", (119.6, .55 - .36, 0), euler(14 + Z, 16 + Z, 16 + Z), .36 * .82); st.vec("light:scale", scale)

def thumps(st, f):
    T = st.T; P = st.vecs["cam:pos"]; sc = st.vecs["cam:scene"][:, 0]
    for t, k in f.ev["thump"]: x = T - t; a = np.where(x >= 0, np.exp(-np.maximum(x, 0) * 6.5), 0) * k * .030 * (sc != 1); P[:, 0] += a * np.sin(x * 61); P[:, 1] += a * np.cos(x * 53)

def setup(f):
    f.wilt = next(t for t in f.ev["wilt"] if t > 0); f.perk = f.ev["perk"] if "perk" in f.ev else 1e9; mote(f); f.after = [stage, outer, *f.after, thumps]
