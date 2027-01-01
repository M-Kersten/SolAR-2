"""Movement. Everything is worked out for all pictures of the film at once: a value is an array over time.
Turns are quaternions (x, y, z, w). yaw > 0 looks to the left of the picture, pitch > 0 looks up, roll > 0 tilts to the left of the picture."""
import math, struct
import numpy as np
from kit import unit, TAU
D = math.pi / 180

def Q(axis, deg):
    a = np.asarray(deg, float) * D / 2; ax = unit(np.array(axis, float)); return np.concatenate([ax * np.sin(a)[..., None], np.cos(a)[..., None]], -1)
def mul(*qs):
    r = qs[0]
    for b in qs[1:]:
        a, b = np.broadcast_arrays(r, b); x, y, z, w = (a[..., k] for k in range(4)); X, Y, Z, W = (b[..., k] for k in range(4))
        r = np.stack([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z], -1)
    return r
def inv(q): return q * np.array([-1, -1, -1, 1.])
def turn(q, v):
    q, v = np.asarray(q, float), np.asarray(v, float); u = q[..., :3]; t = 2 * np.cross(u, np.broadcast_to(v, u.shape[:-1] + (3,))); return v + q[..., 3:] * t + np.cross(u, t)
def euler(yaw=0, pitch=0, roll=0): return mul(Q((0, 1, 0), yaw), Q((1, 0, 0), pitch), Q((0, 0, 1), roll))
def frame(x, y, z):
    """The turn that brings the three axes to x, y, z (arrays of directions)."""
    m = np.stack([x, y, z], -1); t = np.trace(m, axis1=-2, axis2=-1); r = np.empty(m.shape[:-2] + (4,))
    k = np.argmax(np.stack([m[..., 0, 0], m[..., 1, 1], m[..., 2, 2], t], -1), -1)
    for c in range(4):
        w = k == c
        if not w.any(): continue
        n = m[w]
        if c == 3: s = np.sqrt(np.maximum(1 + t[w], 1e-9)) * 2; q = [(n[:, 2, 1] - n[:, 1, 2]) / s, (n[:, 0, 2] - n[:, 2, 0]) / s, (n[:, 1, 0] - n[:, 0, 1]) / s, s / 4]
        else:
            i, j, l = c, (c + 1) % 3, (c + 2) % 3; s = np.sqrt(np.maximum(1 + n[:, i, i] - n[:, j, j] - n[:, l, l], 1e-9)) * 2; q = [0] * 4
            q[i] = s / 4; q[j] = (n[:, j, i] + n[:, i, j]) / s; q[l] = (n[:, l, i] + n[:, i, l]) / s; q[3] = (n[:, l, j] - n[:, j, l]) / s
        r[w] = np.stack(q, -1)
    return r
def between(a, b, up_a, up_b):
    """The turn that brings direction a to b, and up_a as near as it can to up_b."""
    f = lambda d, u: (lambda x: (x, np.cross(d, x)))(unit(np.cross(u, d)))
    a, up_a = np.array(a, float), np.array(up_a, float); xa, ya = f(unit(a), up_a); b = unit(b); xb, yb = f(b, np.broadcast_to(up_b, b.shape))
    A = np.stack([xa, ya, unit(a)], -1); B = np.stack([xb, yb, b], -1); M = B @ A.T; return frame(M[..., 0], M[..., 1], M[..., 2])
def aim(d):
    """yaw and pitch for somebody who looks to -z"""
    d = np.asarray(d, float); return np.degrees(np.arctan2(-d[..., 0], -d[..., 2])), np.degrees(np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])))
def wrap(a): return (np.asarray(a) + 180) % 360 - 180

smooth = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def ease(x, kind="s"):
    x = np.clip(x, 0, 1)
    if kind == "s": return x * x * (3 - 2 * x)
    if kind == "o": return 1 - (1 - x) ** 3
    if kind == "i": return x ** 3
    if kind == "l": return x
    if kind == "b": s = 1.9; return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2          # past it and back
    if kind == "a": s = 1.4; y = x * 2; return np.where(y < 1, .5 * y * y * ((s + 1) * y - s), .5 * ((y - 2) ** 2 * ((s + 1) * (y - 2) + s) + 2))  # first back, then past it
    if kind == "bounce": 
        y = 1 - x; n = 7.5625
        return np.where(x < 1 / 2.75, n * x * x, np.where(x < 2 / 2.75, n * (x - 1.5 / 2.75) ** 2 + .75, np.where(x < 2.5 / 2.75, n * (x - 2.25 / 2.75) ** 2 + .9375, n * (x - 2.625 / 2.75) ** 2 + .984375)))
    raise ValueError(kind)

class Track:
    """A value that goes to other values at certain moments."""
    def __init__(self, v): self.first = np.array(v, float); self.keys = []
    def to(self, t, v, d=.35, kind="s"): self.keys.append((t, d, np.array(v, float), kind)); return self
    def at(self, T):
        v = np.broadcast_to(self.first, T.shape + self.first.shape).astype(float)
        for t, d, goal, kind in sorted(self.keys, key=lambda k: k[0]):
            a = ease((T - t) / max(d, 1e-3), kind); a = a.reshape(a.shape + (1,) * self.first.ndim); v = v * (1 - a) + goal * a
        return v

def spring(x, hz, damping=.6, fps=25.0):
    """Follows x like something with weight."""
    x = np.asarray(x, float); w = hz * TAU; steps = 4; dt = 1 / fps / steps; y = np.empty_like(x); p = x[0].copy() if x.ndim > 1 else x[0]; v = p * 0
    for i in range(len(x)):
        goal = x[i]
        for _ in range(steps): v = v + (w * w * (goal - p) - 2 * damping * w * v) * dt; p = p + v * dt
        y[i] = p
    return y
def wobble(T, seed, hz=.5):
    """Slow aimless movement between about -1 and 1."""
    r = np.random.default_rng(seed); s = 0
    for k in range(4): s = s + np.sin(T * TAU * hz * (.55 + .5 * k + r.random() * .3) + r.random() * TAU) / (1 + k * .6)
    return s / 2.2
def lowpass(x, hz, fps=25.0):
    n = max(int(fps / hz * 1.4), 1) | 1; w = np.hanning(n + 2)[1:-1]; w /= w.sum(); p = n // 2
    if x.ndim == 1: return np.convolve(np.pad(x, p, "edge"), w, "valid")
    return np.stack([lowpass(x[:, k], hz, fps) for k in range(x.shape[1])], 1)

class Stage:
    def __init__(self, seconds, fps=25.0): self.fps = fps; self.n = int(round(seconds * fps)); self.T = np.arange(self.n) / fps; self.nodes = {}; self.vecs = {}
    def node(self, name, pos=(0, 0, 0), q=(0, 0, 0, 1), scale=(1, 1, 1), show=None):
        s = np.asarray(scale, float); s = np.broadcast_to(s[..., None] if s.ndim and s.shape == (self.n,) else s, (self.n, 3)).copy()
        if show is not None: s[~np.asarray(show, bool)] = 0
        self.nodes[name] = (np.broadcast_to(np.asarray(pos, float), (self.n, 3)).copy(), np.broadcast_to(np.asarray(q, float), (self.n, 4)).copy(), s)
    def vec(self, name, *v):
        if len(v) == 1: a = np.asarray(v[0], float); a = np.broadcast_to(a, (self.n, a.shape[-1])); a = np.concatenate([a, np.zeros((self.n, 4 - a.shape[1]))], 1) if a.shape[1] < 4 else a
        else: a = np.stack([np.broadcast_to(np.asarray(k, float), (self.n,)) for k in (list(v) + [0, 0, 0])[:4]], 1)
        self.vecs[name] = a.copy()
    def write(self, path, first=0, last=None):
        last = self.n if last is None else last; nn, vn = list(self.nodes), list(self.vecs)
        blocks = [np.concatenate(self.nodes[k], 1)[first:last] for k in nn] + [self.vecs[k][first:last] for k in vn]; data = np.concatenate(blocks, 1).astype("<f4"); assert np.isfinite(data).all(), [k for k, b in zip(nn + vn, blocks) if not np.isfinite(b).all()]
        with open(path, "wb") as f:
            f.write(struct.pack("<fiii", self.fps, last - first, len(nn), len(vn)))
            for k in nn + vn: b = k.encode(); f.write(struct.pack("<i", len(b)) + b)
            f.write(data.tobytes())

def write_dots(path, frames):
    """frames: for every picture an array (count, 12): place, size, colour x4, speed per picture, turn"""
    n = len(frames); first = np.concatenate([[0], np.cumsum([len(f) for f in frames])]).astype("<i4")
    with open(path, "wb") as f: f.write(struct.pack("<i", n) + first.tobytes()); [f.write(np.asarray(a, "<f4").tobytes()) for a in frames if len(a)]

# ---- arms ----
def two_bones(a, target, l1, l2, pole):
    """Elbow and hand for an arm that starts at a. pole: where the elbow points."""
    d = target - a; r = np.linalg.norm(d, axis=-1, keepdims=True); reach = np.clip(r, abs(l1 - l2) + 1e-4, l1 + l2 - 1e-4); u = d / np.maximum(r, 1e-9); hand = a + u * reach
    c = np.clip((l1 ** 2 + reach ** 2 - l2 ** 2) / (2 * l1 * reach), -1, 1); pole = np.broadcast_to(pole, d.shape); side = unit(pole - u * np.sum(pole * u, -1, keepdims=True))
    return a + u * (l1 * c) + side * (l1 * np.sqrt(1 - c * c)), hand

def test():
    q = euler(np.array([30.]), np.array([0.]), np.array([0.])); print("yaw 30 looks at", turn(q, [0, 0, -1]).round(2)); print("pitch 30 looks at", turn(euler(np.array([0.]), np.array([30.]), np.array([0.])), [0, 0, -1]).round(2))
    print("roll 30, top at", turn(euler(np.array([0.]), np.array([0.]), np.array([30.])), [0, 1, 0]).round(2)); r = np.random.default_rng(1).normal(size=(500, 4)); r = unit(r); f = frame(turn(r, [1, 0, 0]), turn(r, [0, 1, 0]), turn(r, [0, 0, 1])); print("frame", np.abs(np.abs((r * f).sum(1)) - 1).max())
    b = unit(np.random.default_rng(2).normal(size=(200, 3))); q = between((0, -1, 0), b, (0, 0, -1), (0, 1, .2)); print("between", np.abs(turn(q, [0, -1, 0]) - b).max()); print("aim", aim(turn(euler(np.array([40.]), np.array([20.]), np.array([5.])), [0, 0, -1])))
if __name__ == "__main__": test()
