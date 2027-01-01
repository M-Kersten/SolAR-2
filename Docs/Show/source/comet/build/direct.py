"""The director's tools: a clock that runs on the spoken lines, actors with wishes, cameras, held things and clouds of dots."""
import json, os, unicodedata, wave
import numpy as np
from kit import *
from rig import *
import actors as A, odette as OD, wubbo as WB
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FPS = 25.0
PLAIN = lambda c: unicodedata.normalize("NFD", c.lower())[:1]
SMOOTH = lambda a, hz: np.stack([lowpass(a[:, k], hz) for k in range(a.shape[1])], 1) if a.ndim > 1 else lowpass(a, hz)

class Clock:
    """Lines of speech in a row. Everything else asks here when a line or a word is spoken."""
    def __init__(s, lang): s.lang = lang; s.t = 0.0; s.a, s.b, s.who = {}, {}, {}; s.takes = json.load(open(f"{S}/ep/voice/{lang}/times.json")); s.voices, s.fx, s.music, s.cards = [], [], [], []
    def say(s, i, who, gap=.22, at=None, move=True, gain=0):
        t = s.t + gap if at is None else at; k = s.takes[i]; s.a[i], s.b[i], s.who[i] = t, t + k["length"], who; s.voices.append((t, f"voice/{s.lang}/{i}.wav", gain, who))
        if move: s.t = max(s.t, t + k["length"])
        return t
    def wait(s, d): s.t += d; return s.t
    def word(s, i, *words, n=0, end=False):
        """The moment of a word (the first of these that is in the line)"""
        c = s.takes[i]["chars"]; text = "".join(PLAIN(k[0]) for k in c)
        for w in words:
            p = -1
            for _ in range(n + 1): p = text.find("".join(PLAIN(k) for k in w), p + 1)
            if p >= 0: k = c[p + len(w) - 1 if end else p]; return s.a[i] + k[2 if end else 1]
        raise KeyError(f"{words} not in {i}: {text}")
    def sound(s, name, t, gain=0, pan=0, speed=1.0, cut=None): s.fx.append((t, name, gain, pan, speed, cut))
    def song(s, name, t, end, start=0, gain=0, fade_in=.4, fade_out=1.2): s.music.append((t, end, name, start, gain, fade_in, fade_out))

def loudness(path, n, t0):
    w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; r = w.getframerate(); T = np.arange(n) / FPS; k = int(r * .022); c = np.concatenate([[0], np.cumsum(a * a)]); m = np.clip(((T - t0 + .012) * r).astype(int), -k, len(a) + k)
    return np.sqrt((c[np.clip(m + k, 0, len(a))] - c[np.clip(m - k, 0, len(a))]) / (2 * k))

class Mix:
    """A place that goes from one wish to another. A wish may itself move."""
    def __init__(s, first): s.first = first; s.keys = []
    def to(s, t, goal, d=.4, kind="s"): s.keys.append((t, d, goal, kind)); return s
    def at(s, T, solve):
        v = np.array(np.broadcast_to(solve(s.first), (len(T), 3)), float)
        for t, d, goal, kind in sorted(s.keys, key=lambda k: k[0]):
            a = ease((T - t) / max(d, 1e-3), kind)[:, None]; on = a[:, 0] != 0
            if on.any(): v = v + (np.broadcast_to(solve(goal), v.shape) - v) * a
        return v

class Actor:
    def __init__(s, name, pos, yaw, look):
        s.name = name; s.pos = Track(pos); s.yaw = Track(yaw); s.lean = Track(0.); s.roll = Track(0.); s.squash = Track(0.); s.look = Mix(look); s.nod = Track([0., 0, 0]); s.hand = {}; s.palm = {}; s.curl = {}; s.show = Track(1.); s.blinks = []; s.lines = []; s.hop = []; s.paths = []
    def go(s, t, x, z, d=1.0, y=None, kind="s"):
        s.pos.to(t, [x, s.home[1] if y is None else y, z], d, kind); return s
    def turn(s, t, yaw, d=.5, kind="s"): s.yaw.to(t, yaw, d, kind); return s
    def see(s, t, what, d=.28): s.look.to(t, what, d, "o"); return s
    def tilt(s, t, yaw=0, pitch=0, roll=0, d=.35, kind="s"): s.nod.to(t, [yaw, pitch, roll], d, kind); return s
    def body(s, t, lean=0, roll=0, d=.35, kind="s"): s.lean.to(t, lean, d, kind); s.roll.to(t, roll, d, kind); return s
    def put(s, side, t, where, palm=None, curl=None, d=.38, kind="s"):
        s.hand[side].to(t, where, d, kind)
        if palm is not None: s.palm[side].to(t, unit(np.array(palm, float)), d)
        if curl is not None: s.curl[side].to(t, np.ones(s.fingers) * curl if np.ndim(curl) == 0 else curl, d * .8)
        return s
    def jump(s, t, h=.10, d=.42): s.hop.append((t, h, d)); return s
    def base(s, T): 
        p = s.pos.at(T); 
        for t0, t1, way, _ in s.paths: k = (smooth((T - t0) / .45) * smooth((t1 - T) / .45))[:, None]; q = way(T); q[:, 1] = p[:, 1]; p = p * (1 - k) + q * k
        for t, h, d in s.hop: x = np.clip((T - t) / d, 0, 1); p[:, 1] += h * 4 * x * (1 - x)
        return p
    def heading(s, T, P):
        y = s.yaw.at(T)
        for t0, t1, _, to in s.paths: k = smooth((T - t0) / .35) * smooth((t1 - T) / .45); g = to(T, P); y = y + wrap(g - y) * k
        return y
    def solve(s, w, T, P, Y, things):
        if callable(w): return w(T)
        if isinstance(w, str): return things(w)
        if w[0] == "b": return P + turn(euler(Y), np.array(w[1:], float))
        if w[0] == "w": return np.array(w[1:], float)
        if w[0] == "at": return things(w[1]) + np.array(w[2:], float)
        return np.array(w, float)

class Wubbo(Actor):
    fingers = 4; home = np.array([1.16, .32, .22]); REST = ("b", .285, .20, -.11), ("b", -.285, .20, -.11)
    def __init__(s, look="cam"):
        super().__init__("W", Wubbo.home, 25., look)
        for k, r, m in (("L", 0, 1), ("R", 1, -1)): s.hand[k] = Mix(Wubbo.REST[r]); s.palm[k] = Track(unit(np.array([.9 * m, .1, .25]))); s.curl[k] = Track(np.ones(4) * .28)
        s.eye = []; s.bright = Track(1.); s.sleep = Track(0.); s.eye0 = "neutral"
    def face(s, t, name, d=.12): s.eye.append((t, d, name)); return s
    def rest(s, t, side="LR", d=.45):
        for k in side: m = 1 if k == "L" else -1; s.put(k, t, Wubbo.REST[0 if k == "L" else 1], (.9 * m, .1, .25), .28, d)
        return s
    def arms(s, t, d=.4, up=.10, wide=.46):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", wide * m, .40 + up, -.20), (.25 * m, .25, .9), .0, d, "b")
        return s
    def point(s, side, t, where, d=.35, reach=.40):
        """An arm towards something, first finger out"""
        m = 1 if side == "L" else -1; f = lambda T, w=where: s._toward(w, m, reach); s.put(side, t, f, (.25 * m, .9, .1), np.array([0, .95, .95, .5]), d, "b"); return s
    def _toward(s, w, m, reach): a = s.P + turn(euler(s.Y), WB.SHOULDER * np.array([m, 1, 1])); g = np.broadcast_to(s.solve(w, None, s.P, s.Y, s.things), s.P.shape); return a + unit(g - a) * reach
    def chin(s, t, side="R", d=.4): m = 1 if side == "L" else -1; return s.put(side, t, ("b", .10 * m, .47, -.30), (.35 * m, -.3, -.8), .55, d)
    def hips(s, t, d=.35):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", .23 * m, .17, -.12), (.6 * m, .4, -.5), .8, d)
        return s
    def together(s, t, d=.35):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", .055 * m, .30, -.32), (.75 * m, .25, -.45), .35, d)
        return s
    def clap(s, t, y=.46):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t - .16, ("b", .17 * m, y, -.33), (.95 * m, .1, 0), .05, .12).put(k, t - .05, ("b", .022 * m, y, -.34), (.95 * m, .1, 0), .05, .06, "i").put(k, t + .06, ("b", .15 * m, y, -.33), (.95 * m, .1, 0), .1, .16)
        return s
    def build(s, st, film):
        T = st.T; n = st.n; bob = np.sin(T * TAU * .52) * .012 + wobble(T, 5, .21) * .006; P = s.base(T); soft = SMOOTH(P, 6); v = np.gradient(soft, 1 / FPS, axis=0); s.Y = yaw = spring(np.unwrap(s.heading(T, P), period=360), 2.6, .75); side = turn(euler(-yaw), v); P = P + np.stack([wobble(T, 6, .17) * .006, bob, wobble(T, 7, .15) * .005], 1); s.P = P; s.V = v; s.things = film.thing
        sleep = s.sleep.at(T); lean = spring(np.clip(side[:, 2] * 15, -26, 26) + s.lean.at(T), 2.4, .6) - sleep * 9; roll = spring(np.clip(-side[:, 0] * 14, -28, 28) + s.roll.at(T), 2.2, .55) + wobble(T, 8, .2) * 1.0 + sleep * (7 + 2 * np.sin(T * TAU * .28))
        s.lean_, s.roll_ = lean, roll; q = s.q0 = euler(yaw, lean, roll); face = P + turn(q, np.array([0, .765, 0.])); s.facep = face
    def finish(s, st, film):
        T = st.T; n = st.n; P, yaw = s.P, s.Y; q = euler(yaw, s.lean_, s.roll_); goal = s.look.at(T, lambda w: s.solve(w, T, P, yaw, film.thing)); y, p = aim(goal - s.facep); dy = wrap(y - yaw); sleep = s.sleep.at(T); want = np.stack([np.clip(dy * .86, -68, 68), np.clip((p - s.lean_) * .8, -26, 30)], 1) * (1 - sleep[:, None]); h = spring(want, 3.4, .72); nod = spring(s.nod.at(T), 4.5, .62)
        env = np.zeros(n)
        for t, f, g, who in film.voices:
            if "W" in who: env = np.maximum(env, loudness(f"{S}/ep/{f}", n, t))
        env = np.clip(env / .16, 0, 1.3); slow = lowpass(env, 3.2); fast = lowpass(env, 9)
        head = np.stack([h[:, 0] + nod[:, 0] + wobble(T, 9, .3) * 1.4, h[:, 1] + nod[:, 1] + slow * 6 * np.sin(T * 7.1) * .55 + slow * 2 - sleep * 16, nod[:, 2] - s.roll_ * .45 + wobble(T, 10, .33) * 1.6 + slow * 4 * np.sin(T * 4.3 + 1)], 1)
        hands = {k: spring(s.hand[k].at(T, lambda w: s.solve(w, T, P, yaw, film.thing)), 7.5, .78) for k in "LR"}; s.handp = hands; pal = {k: unit(s.palm[k].at(T)) for k in "LR"}
        E = np.array(np.broadcast_to(A.eyes(s.eye0), (n, 16)), float)
        for t, d, name in sorted(s.eye, key=lambda k: k[0]): a = ease((T - t) / d)[:, None]; E = E + (A.eyes(name) - E) * a
        blink = blinks(T, 21, s.blinks, E[:, 3] < 3) if True else 0; blink = np.maximum(blink, sleep); dx = np.clip(wrap(dy - h[:, 0]) * -.10, -3.2, 3.2); dyy = np.clip((want[:, 1] - h[:, 1]) * .08, -2, 2); E[:, 0] += dx; E[:, 8] += dx; E[:, 1] += dyy; E[:, 9] += dyy; E[:, 3] *= 1 + fast * .10; E[:, 11] *= 1 + fast * .10
        hv = np.gradient(SMOOTH(np.stack([h[:, 0] + yaw, h[:, 1] + s.lean_, s.roll_], 1), 7), 1 / FPS, axis=0); vx = turn(euler(-yaw), s.V); mast = np.stack([spring(np.clip(hv[:, 2] * -.10 + vx[:, 0] * 16 + hv[:, 0] * -.03, -30, 30), 3.1, .22), spring(np.clip(hv[:, 1] * -.08 - vx[:, 2] * 16, -30, 30), 3.1, .22)], 1)
        sway = np.stack([spring(np.clip(wobble(T, 11, .35) * 9 + vx[:, 2] * 22 + vx[:, 0] * -30, -50, 40), 1.6, .4), spring(np.clip(wobble(T, 12, .3) * 7 - vx[:, 1] * 40 + 4, -28, 34), 1.7, .4)], 1); sq = spring(s.squash.at(T), 5, .4) + sleep * .012 * np.sin(T * TAU * .28)
        A.wubbo(st, P, yaw, s.lean_, s.roll_, head, hands["L"], hands["R"], pal["L"], pal["R"], SMOOTH(s.curl["L"].at(T), 9), SMOOTH(s.curl["R"].at(T), 9), E, blink, s.bright.at(T) * (1 + fast * .30) * (1 - sleep * .55), mast, sway, sq, s.show.at(T) > .5, fast)
        qh = mul(q, euler(head[:, 0], head[:, 1], head[:, 2])); s.qh = qh; s.q = q

FACES = dict(  # lid, lower lid, brows left right worried, width, open, round, smile, nose up, nose wide, nose roll
    calm=[1, .15, .1, .1, .05, .032, 0, 0, .30, 0, 0, 0], smile=[.96, .45, .3, .3, .10, .034, 0, 0, .55, 2, .04, 0], joy=[.72, .85, .7, .7, .10, .038, .010, .4, .80, 6, .08, 0], laugh=[.30, 1, .8, .8, .15, .038, .026, .5, .75, 10, .1, 0], wide=[1.32, 0, 1, 1, .30, .028, .006, .6, .1, 4, .02, 0], wow=[1.34, 0, 1.15, 1.15, .35, .022, .020, 1, .1, 6, .05, 0],
    doubt=[.74, .35, 1.0, -.35, -.10, .028, 0, 0, -.12, 0, 0, 3], sly=[.62, .55, .7, .1, -.25, .032, 0, 0, .5, 0, 0, 0], sad=[.62, .1, .05, .05, 1.0, .028, 0, 0, -.5, -6, 0, 0], yuck=[.42, .95, -.45, -.45, -.85, .034, .004, 0, -.85, 14, .22, 0], shock=[1.38, 0, 1.2, 1.2, .5, .026, .018, .9, -.2, 8, .16, 0], savour=[-.12, .62, .75, .75, .25, .030, 0, 0, .45, 9, .06, 0], hush=[.95, .3, .55, .55, .45, .024, .003, .8, .1, 2, 0, 0], proud=[.55, .5, .85, .85, -.05, .032, 0, 0, .6, 12, .02, 0], think=[1, .2, .8, .0, .1, .024, 0, .7, -.05, 0, 0, -3])
SHAPES = {**{c: (1, .030, .5) for c in "aáàä"}, **{c: (1.06, .019, .35) for c in "eéèë"}, **{c: (1.14, .013, .15) for c in "iíïy"}, **{c: (.70, .025, .95) for c in "oóòö"}, **{c: (.58, .014, 1.) for c in "uúü"}, **{c: (.96, 0, 0) for c in "mbp"}, **{c: (.94, .005, 0) for c in "fvw"}, **{c: (1, .009, .25) for c in "lntdszrkghjcxq"}}

def blinks(T, seed, more, off):
    r = np.random.default_rng(seed); t = .8; e = np.zeros(len(T)); times = list(more)
    while t < T[-1] + 1: times.append(t); t += r.uniform(1.8, 4.6)
    for k in times: x = (T - k) / .17; e = np.maximum(e, np.clip(1.35 - np.abs(x - .5) * 2.7, 0, 1) * (x > 0) * (x < 1))
    return np.where(off, 0, e)

class Odette(Actor):
    fingers = 5; home = np.array([-.42, 0, .22]); REST = ("b", .235, .36, -.10), ("b", -.235, .36, -.10)
    def __init__(s, look="W"):
        super().__init__("O", Odette.home, -25., look); s.faces = []; s.face0 = "calm"; s.stretch = Track(0.); s.mitts = []; s.sniffs = []; s.spread = {k: Track(0.) for k in "LR"}; s.cross = Track(0.); s.walk = Track(1.)
        for k, r, m in (("L", 0, 1), ("R", 1, -1)): s.hand[k] = Mix(Odette.REST[r]); s.palm[k] = Track(unit(np.array([.9 * m, .1, .3]))); s.curl[k] = Track(np.ones(5) * .35)
    def face(s, t, name, d=.2): s.faces.append((t, d, name)); return s
    def sniff(s, t, times=1, gap=.22, amount=1.): s.sniffs += [(t + k * gap, amount) for k in range(times)]; return s
    def rest(s, t, side="LR", d=.45):
        for k in side: m = 1 if k == "L" else -1; s.put(k, t, Odette.REST[0 if k == "L" else 1], (.9 * m, .1, .3), .35, d)
        return s
    def clasp(s, t, d=.45):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", .062 * m, .475 + .008 * m, -.255), (.55 * m, .25, -.8), .55, d)
        return s
    def arms(s, t, d=.4, up=0., wide=.37):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", wide * m, .60 + up, -.22), (.3 * m, -.2, .95), .08, d, "b")
        return s
    def cheer(s, t, d=.22, high=.92, wide=.30):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t, ("b", wide * m, high, -.13), (.15 * m, .1, 1.), .05, d, "b")
        return s
    def heart(s, t, side="R", d=.4): m = 1 if side == "L" else -1; return s.put(side, t, ("b", .035 * m, .585, -.215), (.2 * m, .1, -1), .2, d)
    def nose(s, t, side="R", d=.3): m = 1 if side == "L" else -1; return s.put(side, t, lambda T: s.nosep + turn(euler(s.Y), np.array([.064 * m, -.056, -.012])), (.45 * m, -.2, -.8), np.array([.08, .9, .95, .95, .7]), d, "b")
    def point(s, side, t, where, d=.35, reach=.36):
        m = 1 if side == "L" else -1; f = lambda T, w=where: s._toward(w, m, reach); return s.put(side, t, f, (.25 * m, .9, .1), np.array([0, .95, 1, 1, .6]), d, "b")
    def _toward(s, w, m, reach): a = s.P + turn(euler(s.Y), OD.SHOULDER * np.array([m, 1, 1])); g = np.broadcast_to(s.solve(w, None, s.P, s.Y, s.things), s.P.shape); return a + unit(g - a) * reach
    def fan(s, t0, t1, side="L"):
        """Waves the smell away"""
        m = 1 if side == "L" else -1; f = lambda T: s.nosep + turn(euler(s.Y), np.stack([.13 * m + .055 * np.sin(T * TAU * 3.1), -.03 + 0 * T, -.10 + 0 * T], 1)); s.put(side, t0, f, (.2 * m, .1, -1), .05, .25); return s.rest(t1, side)
    def clap(s, t, y=.56):
        for k, m in (("L", 1), ("R", -1)): s.put(k, t - .16, ("b", .13 * m, y, -.27), (.95 * m, .1, 0), .05, .12).put(k, t - .05, ("b", .018 * m, y, -.275), (.95 * m, .1, 0), .05, .06, "i").put(k, t + .06, ("b", .12 * m, y, -.27), (.95 * m, .1, 0), .1, .16)
        return s
    def pinch(s, t, side="R", d=.25): m = 1 if side == "L" else -1; return s.put(side, t, lambda T: s.nosep + turn(euler(s.Y), np.array([.012 * m, -.030, -.012])), (.7 * m, .1, -.6), np.array([.55, .6, .95, 1, .5]), d, "b")
    def build(s, st, film):
        T = st.T; n = st.n; P = s.base(T); soft = SMOOTH(P, 5); v = np.gradient(soft, 1 / FPS, axis=0); sp = np.hypot(v[:, 0], v[:, 2]); s.Y = yaw = spring(np.unwrap(s.heading(T, P), period=360), 2.2, .85); ph = np.cumsum(sp) / FPS / .135 * np.pi; k = np.clip(sp / .30, 0, 1) * s.walk.at(T); dirn = unit(np.stack([v[:, 0], 0 * sp, v[:, 2]], 1) + 1e-9); dirn = turn(euler(-yaw), dirn)
        s.feet = tuple(np.stack([0 * T, np.maximum(0, np.sin(ph + a)) * .045 * k, 0 * T], 1) + dirn * (np.cos(ph + a) * -.055 * k)[:, None] for a in (0, np.pi)); P = P + np.stack([0 * T, np.abs(np.sin(ph)) * .012 * k, 0 * T], 1); s.P = P; s.steps = ph; s.k = k; s.things = film.thing; side = turn(euler(-yaw), v)
        s.lean_ = spring(s.lean.at(T) + np.clip(side[:, 2] * 5, -9, 9), 2.4, .7); s.roll_ = spring(s.roll.at(T) + np.sin(ph) * 2.6 * k, 3, .7) + wobble(T, 31, .16) * .5; env = np.zeros(n)
        for t, f, g, who in film.voices:
            if "O" in who: env = np.maximum(env, loudness(f"{S}/ep/{f}", n, t))
        s.env = np.clip(env / .16, 0, 1.3); q = euler(yaw, s.lean_, s.roll_); s.q = q; s.st_ = .004 * np.sin(T * TAU * .27) + spring(s.stretch.at(T), 5, .45); at = lambda v: P + turn(q, np.asarray(v) * np.stack([1 - s.st_ * .5, 1 + s.st_, 1 - s.st_ * .5], 1)); s.neckp = at(OD.NECK); s.facep = s.neckp + turn(q, (OD.EYE * [0, 1, 1] - OD.NECK0) * OD.HS); s.nosep = s.facep + turn(q, np.array([0, -.03, -.09]))
    def finish(s, st, film):
        T = st.T; n = st.n; P, yaw, q = s.P, s.Y, s.q; goal = s.look.at(T, lambda w: s.solve(w, T, P, yaw, film.thing)); y, p = aim(goal - s.facep); dy = wrap(y - yaw); want = np.stack([np.clip(dy, -100, 100), np.clip(p - s.lean_, -60, 55)], 1); h = spring(np.stack([np.clip(want[:, 0] * .74, -62, 62), np.clip(want[:, 1] * .62, -19, 26)], 1), 2.9, .8)
        F = np.array(np.broadcast_to(FACES[s.face0], (n, 12)), float)
        for t, d, name in sorted(s.faces, key=lambda k: k[0]): a = ease((T - t) / d)[:, None]; F = F + (np.array(FACES[name], float) - F) * a
        sn = np.zeros(n)
        for t, k in s.sniffs: x = (T - t) / .20; sn = np.maximum(sn, k * np.sin(np.pi * np.clip(x, 0, 1)))
        slow = lowpass(s.env, 3.0); nod = spring(s.nod.at(T), 4, .65)
        head = np.stack([h[:, 0] + nod[:, 0] + wobble(T, 32, .22) * 1.2, h[:, 1] + nod[:, 1] + slow * 4.5 * np.sin(T * 6.3) + sn * 5, nod[:, 2] - s.roll_ * .5 + wobble(T, 33, .25) * 1.2 + slow * 3.5 * np.sin(T * 3.9 + 2)], 1); qh = mul(q, euler(head[:, 0], head[:, 1], head[:, 2])); s.qh = qh
        s.nosep = s.neckp + turn(qh, (OD.NOSE + np.array([0, -.012, -.052]) - OD.NECK0) * OD.HS); gaze = SMOOTH(np.stack([np.clip(want[:, 0] - h[:, 0], -27, 27), np.clip(want[:, 1] - h[:, 1], -20, 11)], 1), 11); cr = s.cross.at(T); r = np.random.default_rng(8); dart = np.zeros((n, 2)); t = 0.
        while t < T[-1]: d = r.uniform(.5, 1.7); dart[(T >= t) & (T < t + d)] = r.normal(0, 1, 2) * [1.6, .9]; t += d
        gaze = gaze + dart
        # The mouth: the letters of every line, as shapes
        W = np.ones(n); H = np.zeros(n); R = np.zeros(n); talk = np.zeros(n)
        for i in film.clock.a:
            if "O" not in film.clock.who[i]: continue
            k = film.clock.takes[i]["chars"]; t0 = film.clock.a[i]; tt, vv = [t0 - .02], [(1, 0, 0)]
            for c, a, b in k:
                m = SHAPES.get(c.lower())
                if m: tt.append(t0 + (a + b) / 2 - .02); vv.append(m)
                elif b - a > .10: tt += [t0 + a + .04, t0 + b - .04]; vv += [(1, 0, .1)] * 2
            tt.append(film.clock.b[i] + .05); vv.append((1, 0, 0)); vv = np.array(vv, float); on = (T >= tt[0]) & (T <= tt[-1]); o = np.argsort(tt, kind="stable"); tt = np.array(tt)[o]; vv = vv[o]
            W[on] = np.interp(T[on], tt, vv[:, 0]); H[on] = np.interp(T[on], tt, vv[:, 1]); R[on] = np.interp(T[on], tt, vv[:, 2]); talk[on] = 1
        loud = np.clip(lowpass(s.env, 12) * 1.5, 0, 1.25); H = lowpass(H, 12) * loud; W = lowpass(W, 10); R = lowpass(R, 10); tk = lowpass(talk, 5); F[:, 6] *= 1 - .75 * tk; mouth = np.stack([F[:, 5] * W, F[:, 6] + H * 1.32, np.maximum(F[:, 7] * (1 - tk), 0) + R * tk, F[:, 8] * (1 - .30 * tk * np.clip(H / .03, 0, 1))], 1)
        blink = blinks(T, 35, s.blinks, F[:, 0] < .12); lid = F[:, 0] * (1 - blink) + slow * .04; low = np.maximum(F[:, 1], blink * .5); lid2 = np.stack([lid, lid], 1); brow = F[:, 2:5].copy(); brow[:, :2] += slow[:, None] * .45 + sn[:, None] * .35; nose = np.stack([F[:, 9] + sn * 13, F[:, 10] + sn * .13, F[:, 11] + sn * 3 * np.sin(T * 30)], 1)
        g2 = gaze.copy(); hands = {k: spring(s.hand[k].at(T, lambda w: s.solve(w, T, P, yaw, film.thing)), 6.5, .80) for k in "LR"}; s.handp = hands; hv = np.gradient(SMOOTH(head + np.stack([yaw, s.lean_, s.roll_], 1), 7), 1 / FPS, axis=0); bun = np.stack([spring(np.clip(hv[:, 2] * -.05 + hv[:, 0] * -.02, -12, 12), 2.7, .25), spring(np.clip(hv[:, 1] * -.05, -12, 12), 2.7, .25)], 1); mitt = np.zeros(n, bool)
        for a, b in s.mitts: mitt |= (T >= a) & (T < b)
        s.cross_ = cr; g2[:, 1] -= cr * 16
        A.odette(st, P, yaw, s.lean_, s.roll_, s.st_, head, g2, lid2, low, brow, mouth, nose, hands["L"], hands["R"], unit(s.palm["L"].at(T)), unit(s.palm["R"].at(T)), SMOOTH(s.curl["L"].at(T), 9), SMOOTH(s.curl["R"].at(T), 9), bun, np.stack([head[:, 0] * .10, head[:, 1] * .10], 1), s.feet, mitt, s.show.at(T) > .5, s.spread["L"].at(T), s.spread["R"].at(T))
        if cr.max() > 0:       # cross-eyed: both eyes to the tip of the nose
            for k, m in (("L", 1), ("R", -1)): a, b, c = st.nodes["O.eye" + k]; st.nodes["O.eye" + k] = (a, mul(qh, euler(gaze[:, 0] * (1 - cr) + cr * 27 * m, g2[:, 1])), c)

class Thing:
    """Something that stands somewhere, or moves along with a hand or with something else."""
    def __init__(s, name, at=(0, -9, 0), rot=(0, 0, 0), size=1., show=False): s.name = name; s.place = Mix(("w", *at)); s.rot = Track(np.array(rot, float)); s.size = Track(np.ones(3) * size); s.visible = [(-1, show)]; s.own = None; s.hz = None
    def to(s, t, where, d=.4, kind="s"): s.place.to(t, where, d, kind); return s
    def spin(s, t, yaw=0, pitch=0, roll=0, d=.4, kind="s"): s.rot.to(t, [yaw, pitch, roll], d, kind); return s
    def grow(s, t, v, d=.3, kind="b"): s.size.to(t, np.ones(3) * v if np.ndim(v) == 0 else v, d, kind); return s
    def show(s, t, on=True): s.visible.append((t, on)); return s
    def build(s, st, film):
        T = st.T; s.P = s.place.at(T, lambda w: w(T) if callable(w) else film.thing(w) if isinstance(w, str) else film.thing(w[1]) + np.array(w[2:], float) if w[0] == "at" else np.array(w[1:], float))
        for t, d, high in getattr(s, "arc", []): x = np.clip((T - t) / d, 0, 1); s.P[:, 1] += high * 4 * x * (1 - x)
        s.P = spring(s.P, s.hz[0], s.hz[1]) if s.hz else s.P; r = s.rot.at(T); s.Q = euler(r[:, 0], r[:, 1], r[:, 2]); s.Z = s.size.at(T); s.on = np.zeros(st.n, bool)
        for t, on in sorted(s.visible, key=lambda k: k[0]): s.on[T >= t] = on
        return s

class Case(Thing):
    """The suitcase: place is the middle of the seam. lid: 0 shut, 1 open. flat: how high it still is"""
    H = .085
    def __init__(s, name, **k): super().__init__(name, **k); s.lid = Track(0.); s.flat = Track(1.); s.bump = Track(0.); s.hops = []; s.shakes = []
    def hop(s, t, h=.10, d=.36): s.hops.append((t, h, d)); return s
    def shake(s, t0, t1, k=1.): s.shakes.append((t0, t1, k)); return s
    def nodes(s, st, film):
        T = st.T; P = s.P.copy(); r = s.rot.at(T).copy()
        for t, h, d in s.hops: x = np.clip((T - t) / d, 0, 1); P[:, 1] += h * 4 * x * (1 - x); r[:, 2] += 9 * np.sin(x * TAU) * (1 if int(t * 7) % 2 else -1)
        for a, b, k in s.shakes: on = ((T >= a) & (T < b)) * k * np.clip((T - a) / .15, 0, 1); P += np.stack([np.sin(T * 71) * .007, np.abs(np.sin(T * 53)) * .008, np.sin(T * 61) * .004], 1) * on[:, None]; r[:, 2] += np.sin(T * 67) * 2.2 * on
        q = euler(r[:, 0], r[:, 1], r[:, 2]); fl = spring(s.flat.at(T), 6.5, .32); fl = np.clip(fl, .12, 1.6); w = 1 + (1 - fl) * .35; sc = np.stack([w, fl, w], 1) * s.Z; P = P + turn(q, np.stack([0 * T, -s.H * (1 - fl), 0 * T], 1)); lid = spring(s.lid.at(T), 4.2, .42) * 108; lid = np.maximum(lid, 0)
        hinge = np.array([0, 0, .165]); ql = mul(q, Q((1, 0, 0), lid)); st.node("caseB", P, q, sc, s.on); st.node("caseA", P + turn(q, hinge * sc) - turn(ql, hinge * sc), ql, sc, s.on); st.node("caseH", P + turn(q, np.stack([0 * T, -.040 * fl, 0 * T], 1)), q, sc, s.on); b = spring(s.bump.at(T), 5, .35); st.node("bump", P + turn(q, hinge * sc) - turn(ql, hinge * sc) + turn(ql, np.array([.12, .080, -.04]) * sc), ql, sc * np.maximum(b, 0)[:, None], s.on & (b > .02))

class Dots:
    """Clouds: every dot has a birth, a life and a way to go, so any picture can be worked out on its own."""
    def __init__(s): s.parts = []; s.follows = {}
    def add(s, scene, t0, life, p, v, size, color, alpha, drag=1.0, lift=0., swirl=0., grain=False, seed=0, fade=(.15, .5), window=(-9, 1e9), follow=0):
        t0 = np.atleast_1d(np.asarray(t0, float)); n = len(t0); r = np.random.default_rng(seed + len(s.parts) * 7 + 1); b = lambda a, k: np.broadcast_to(np.asarray(a, float), (n, k)).copy()
        s.parts.append(dict(scene=np.full(n, scene), t0=t0, life=np.broadcast_to(np.asarray(life, float), (n,)).copy(), p=b(p, 3), v=b(v, 3), s0=np.broadcast_to(np.asarray(size[0], float), (n,)).copy(), s1=np.broadcast_to(np.asarray(size[1], float), (n,)).copy(), c=b(color, 3), a=np.broadcast_to(np.asarray(alpha, float), (n,)).copy(), drag=np.full(n, float(drag)), lift=np.full(n, float(lift)), swirl=np.full(n, float(swirl)), grain=np.full(n, float(grain)), ph=r.random((n, 3)) * TAU, spin=r.normal(0, .5, n), turn=r.random(n) * TAU, f0=np.full(n, fade[0]), f1=np.full(n, fade[1]), w0=np.full(n, float(window[0])), w1=np.full(n, float(window[1])), fo=np.full(n, float(follow))))
    def frames(s, T, scene_of, first=0, last=None):
        if not s.parts: return [np.zeros((0, 12), "f4") for _ in T]
        k = {a: np.concatenate([p[a] for p in s.parts]) for a in s.parts[0]}; o = np.argsort(k["t0"]); k = {a: b[o] for a, b in k.items()}; longest = k["life"].max(); res = []
        for i, t in enumerate(T):
            if i < first or (last is not None and i >= last): res.append(np.zeros((0, 12), "f4")); continue
            a, b = np.searchsorted(k["t0"], [t - longest, t]); w = np.arange(a, b); w = w[(k["life"][w] > t - k["t0"][w]) & (k["scene"][w] == scene_of[i]) & (t >= k["w0"][w]) & (t < k["w1"][w])]
            if not len(w): res.append(np.zeros((0, 12), "f4")); continue
            z = {a: b[w] for a, b in k.items()}; age = t - z["t0"]; u = age / z["life"]; d = z["drag"][:, None]; e = np.exp(-d * age[:, None]); p = z["p"] + z["v"] * (1 - e) / d; p[:, 1] += z["lift"] * age ** 2 / 2; sw = z["swirl"][:, None]; ph = z["ph"] + age[:, None] * np.array([1.7, 1.3, 1.9]); p = p + sw * np.sin(ph) * np.minimum(age, 1)[:, None]; v = z["v"] * e + sw * np.cos(ph) * np.array([1.7, 1.3, 1.9]); v[:, 1] += z["lift"] * age
            for j, (az, mid) in s.follows.items():       # a tail turns along with its sun
                m = z["fo"] == j
                if m.any(): g = (az[i] - az[np.clip((z["t0"][m] * FPS).astype(int), 0, len(az) - 1)]) * .90; r_ = p[m] - mid; p[m] = mid + np.stack([r_[:, 0] * np.cos(g) + r_[:, 2] * np.sin(g), r_[:, 1], r_[:, 2] * np.cos(g) - r_[:, 0] * np.sin(g)], 1)
            f = smooth(u / np.maximum(z["f0"], 1e-3)) * (1 - smooth((u - z["f1"]) / np.maximum(1 - z["f1"], 1e-3))); al = z["a"] * f; size = z["s0"] + (z["s1"] - z["s0"]) * (1 - (1 - u) ** 2); c = z["c"] * al[:, None]; aa = np.where(z["grain"] > 1, 1.25, np.where(z["grain"] > 0, 2.0, al)); c = np.where((z["grain"] > 1)[:, None], z["c"], c); size = np.where(z["grain"] > 1, size * f, size)
            res.append(np.concatenate([p, size[:, None], c, aa[:, None], v / FPS, (z["turn"] + z["spin"] * age)[:, None]], 1).astype("f4"))
        return res

class Film:
    def __init__(s, lang): s.lang = lang; s.clock = Clock(lang); s.W = Wubbo(); s.O = Odette(); s.th = {}; s.dots = Dots(); s.shots = []; s.funcs = {}; s.after = []; s.points = {}
    @property
    def voices(s): return s.clock.voices
    def add(s, name, **k): s.th[name] = Thing(name, **k); return s.th[name]
    def cut(s, t, pos, at, fov, to=None, d=None, kind="s", focus=None, ap=.012, scene=0, shake=1., inset=0, light=1.): s.shots.append(dict(t=t, pos=pos, at=at, fov=fov, to=to, d=d, kind=kind, focus=focus, ap=ap, scene=scene, shake=shake, inset=inset, light=light))
    def thing(s, n):
        if n == "O": return s.O.facep + np.array([.24, -.02, -.85])       # played a little to the audience, as on a stage
        if n == "W": return s.W.facep + np.array([-.24, 0, -.85])
        if n == "Oface": return s.O.facep
        if n == "Wface": return s.W.facep
        if n == "Onose": return s.O.nosep
        if n == "cam": return s.camp
        if n in s.points: return np.array(s.points[n], float)
        if n == "ahead": return s.O.P + turn(euler(s.O.Y), np.array([0, 1.0, -1.2]))
        if n in s.funcs: return s.funcs[n](s.T)
        if n[:2] in ("OL", "OR", "WL", "WR") and len(n) == 2: return (s.O if n[0] == "O" else s.W).handp[n[1]]
        return s.th[n].P
    def cameras(s, st):
        T = st.T; n = st.n; s.shots.sort(key=lambda k: k["t"]); P, A_, F, Z, X, C = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros(n), np.zeros((n, 3)), np.zeros(n), np.zeros((n, 4)); s.cutno = np.zeros(n, int)
        for i, k in enumerate(s.shots):
            t1 = s.shots[i + 1]["t"] if i + 1 < len(s.shots) else T[-1] + 1; w = (T >= k["t"] - 1e-6) & (T < t1 - 1e-6) if i else T < t1 - 1e-6; d = k["d"] or max(t1 - k["t"], .1); a = ease((T[w] - k["t"]) / d, k["kind"])[:, None]; to = k["to"] or (k["pos"], k["at"], k["fov"]); val = lambda v: (s.now(v, w) if isinstance(v, str) or callable(v) or (isinstance(v, tuple) and isinstance(v[0], str)) else np.array(v, float))
            P[w] = val(k["pos"]) * (1 - a) + val(to[0]) * a; A_[w] = val(k["at"]) * (1 - a) + val(to[1]) * a; F[w] = (k["fov"] * (1 - a) + to[2] * a)[:, 0]; f = k["focus"]; f = dict(W="Wface", O="Oface").get(f, f) if isinstance(f, str) else f; Z[w] = A_[w] if f is None else val(f); X[w] = k["ap"]; C[w] = [k["scene"], i, k["inset"], k["light"]]; s.cutno[w] = i
            sh = k["shake"] * F[w] / 30; P[w] += np.stack([wobble(T[w], 40 + i, .13) * .006, wobble(T[w], 80 + i, .11) * .005, 0 * T[w]], 1) * sh[:, None]
        return P, A_, F, Z, X, C
    def now(s, v, w):
        r = v(s.T) if callable(v) else s.thing(v) if isinstance(v, str) else np.array(v[1:], float) if v[0] == "w" else s.thing(v[1]) + np.array(v[2:], float); return np.broadcast_to(r, (len(w), 3))[w]
    def build(s, seconds):
        st = Stage(seconds, FPS); s.T = st.T; s.st = st; s.camp = np.zeros((st.n, 3)); s.O.build(st, s); s.W.build(st, s)
        for a in (s.O, s.W): a.handp = {k: np.zeros((st.n, 3)) for k in "LR"}
        for th in s.th.values(): th.P = np.zeros((st.n, 3))
        for turn_ in range(3):       # hands follow things and things follow hands: a few rounds
            for th in s.th.values(): th.build(st, s)
            P, L, F, Z, X, C = s.cameras(st); s.camp = P; s.O.finish(st, s); s.W.finish(st, s)
        for th in s.th.values(): th.nodes(st, s) if isinstance(th, Case) else st.node(th.name, th.P, th.Q, th.Z, th.on)
        P, L, F, Z, X, C = s.cameras(st); y, p = aim(L - P); q = euler(y + 180, -p, 0 * y); fwd = unit(L - P); st.vec("cam:pos", P); st.vec("cam:rot", q); st.vec("cam:lens", F, np.maximum(np.sum((Z - P) * fwd, 1), .12), X); st.vec("cam:scene", C); s.scene = C[:, 0].astype(int)
        for f in s.after: f(st, s)
        return st
