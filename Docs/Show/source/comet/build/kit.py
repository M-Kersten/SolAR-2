"""Shapes in numpy. World: x to the right, y up, z away from the camera. Characters look towards -z.
A mesh is a dict P (points), N (normals), U (picture), E (colour rgb + glow), F (triangles)."""
import math, struct
import numpy as np
TAU = math.tau

def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def lin(c):
    """'#rrggbb' or sRGB numbers to linear light."""
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = np.array(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

def normals(P, F):
    """Smooth, also over seams: points in the same place share a normal."""
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; fn = np.cross(b - a, c - a)
    key = np.round(P * 2e5).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    for k in range(3): np.add.at(acc, inv[F[:, k]], fn)
    return unit(acc[inv])

def mesh(P, F, U=None, E=None, N=None, color=None):
    P = np.asarray(P, float); F = np.asarray(F, int)
    N = normals(P, F) if N is None else np.asarray(N, float)
    U = np.zeros((len(P), 2)) if U is None else np.asarray(U, float)
    if E is None: E = np.ones((len(P), 4)); 
    if color is not None: E = np.ones((len(P), 4)); E[:, :3] = lin(color)
    return dict(P=P, N=N, U=U, E=np.asarray(E, float), F=F)

def out(m, center=None):
    """Turns the normals outwards, away from a middle."""
    c = m["P"].mean(0) if center is None else np.array(center, float)
    if ((m["P"] - c) * m["N"]).sum() < 0: m["N"] = -m["N"]; m["F"] = m["F"][:, ::-1]
    return m

def join(*ms):
    ms = [m for m in ms if m is not None]; k = 0; F = []
    for m in ms: F.append(m["F"] + k); k += len(m["P"])
    r = {c: np.concatenate([m[c] for m in ms]) for c in "PNUE"}; r["F"] = np.concatenate(F); return r

def rot(axis, degrees):
    a = math.radians(degrees); x, y, z = unit(np.array(axis, float)); c, s = math.cos(a), math.sin(a); k = 1 - c
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]])

def move(m, at=(0, 0, 0), turn=None, scale=1, color=None, glow=None):
    s = np.broadcast_to(np.array(scale, float), (3,)); R = np.eye(3) if turn is None else (turn if isinstance(turn, np.ndarray) else rot(*turn))
    r = dict(m); r["P"] = (m["P"] * s) @ R.T + np.array(at, float); r["N"] = unit(m["N"] / s) @ R.T
    if color is not None: r["E"] = m["E"].copy(); r["E"][:, :3] = lin(color)
    if glow is not None: r["E"] = r["E"].copy(); r["E"][:, 3] = glow
    return r

def paint(m, f):
    """f(points, normals) -> colours in linear light (n, 3), or None"""
    m = dict(m); m["E"] = m["E"].copy(); m["E"][:, :3] = f(m["P"], m["N"]); return m

def grid(f, nu, nv, wrap=False, uv=(1, 1)):
    """A cloth f(u, v). With wrap it closes along u."""
    u, v = np.meshgrid(np.arange(nu + 1) / nu, np.arange(nv + 1) / nv); P = np.asarray(f(u.ravel(), v.ravel()), float)
    i, j = np.meshgrid(np.arange(nu), np.arange(nv)); a = (j * (nu + 1) + i).ravel(); w = nu + 1
    if wrap: 
        P = P.reshape(nv + 1, nu + 1, 3); P[:, -1] = P[:, 0]; P = P.reshape(-1, 3)
    F = np.concatenate([np.stack([a, a + 1, a + w + 1], 1), np.stack([a, a + w + 1, a + w], 1)])
    A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); F = F[A > 1e-14]
    return mesh(P, F, np.stack([u.ravel() * uv[0], v.ravel() * uv[1]], 1))

def curve(points, t, closed=False):
    p = np.array(points, float); p = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    s = np.clip(np.asarray(t, float), 0, 1) * (len(p) - 3); i = np.minimum(s.astype(int), len(p) - 4); f = (s - i)[..., None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)

def line(points, n):
    """Straight through the points, with n steps between two of them."""
    p = np.array(points, float); r = [p[:1]]
    for a, b in zip(p, p[1:]): r.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
    return np.vstack(r)

def lathe(profile, n=48, smooth=True, steps=8, squash=1.0):
    """Turns (radius, height) around y. A sharp edge: give the point twice."""
    parts = []; cur = [profile[0]]
    for a, b in zip(profile, profile[1:]):
        if a == b: parts.append(cur); cur = [b]
        else: cur.append(b)
    parts.append(cur); parts = [p for p in parts if len(p) > 1]; ms = []
    for p in parts:
        q = curve(p, np.linspace(0, 1, (len(p) - 1) * steps + 1)) if smooth and len(p) > 2 else np.array(p, float)
        q[:, 0] = np.maximum(q[:, 0], 0); m = len(q) - 1
        f = lambda u, v, q=q, m=m: (lambda k: np.stack([np.cos(u * TAU) * q[k, 0], q[k, 1], np.sin(u * TAU) * q[k, 0] * squash], 1))(np.round(v * m).astype(int))
        g = grid(f, n, m, wrap=True); d = np.gradient(q, axis=0) if m > 1 else np.repeat(q[1:] - q[:1], 2, 0)
        # normal of the profile: to the outside
        nn = np.stack([d[:, 1], -d[:, 0]], 1); nn = unit(nn); k = np.repeat(np.arange(m + 1), n + 1); u = np.tile(np.arange(n + 1) / n, m + 1)
        g["N"] = unit(np.stack([np.cos(u * TAU) * nn[k, 0], nn[k, 1], np.sin(u * TAU) * nn[k, 0] / squash], 1)); ms.append(g)
    r = join(*ms); mid = np.array([0, (r["P"][:, 1].min() + r["P"][:, 1].max()) / 2, 0])
    # Whichever way the profile was drawn: outwards, and a flat disc looks up. Large faces count more
    t = r["P"][r["F"]]; A = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); n_ = r["N"][r["F"]].mean(1)
    if (((t.mean(1) - mid) * n_).sum(1) * A).sum() + (n_[:, 1] * A).sum() * 1e-3 < 0: r["N"] = -r["N"]
    return r

def disc(r, n=48):
    """A round picture that looks to -z."""
    m = grid(lambda u, v: np.stack([np.cos(u * TAU) * v * r, np.sin(u * TAU) * v * r, 0 * u], 1), n, 2, wrap=True); m["N"][:] = [0, 0, -1]; m["U"] = m["P"][:, :2] / (2 * r) + .5; return m

def both(m, t=.0008):
    """A thin sheet with a front and a back."""
    b = dict(m); b["P"] = m["P"] - m["N"] * t; b["N"] = -m["N"]; return join(m, b)

def half(m, up):
    """Only the part above (up=1) or below (up=-1) y = 0, open where it was cut."""
    P = m["P"].copy(); low = P[:, 1] * up < 0; P[low, 1] = 0; F = m["F"]; F = F[~low[F].all(1)]; A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); m = dict(m); m["P"] = P; m["F"] = F[A > 1e-12]; return m

def ball(r=1, n=40, stretch=(1, 1, 1), power=2):
    e = 2 / power; p = lambda c: np.sign(c) * np.abs(c) ** e
    def f(u, v):
        a, b = u * TAU, (v - .5) * math.pi; return np.stack([p(np.cos(b)) * p(np.cos(a)) * stretch[0], p(np.sin(b)) * stretch[1], p(np.cos(b)) * p(np.sin(a)) * stretch[2]], 1) * r
    m = grid(f, n, n // 2, wrap=True)
    if power == 2: m["N"] = unit(m["P"] / np.array(stretch, float) ** 2)
    return out(m)

def box(size, r=.01, n=4, uv=False):
    """A block with round edges. size is the whole size."""
    h = np.array(size, float) / 2; r = min(r, h.min() * .999); ms = []
    t = np.tan(np.linspace(0, math.pi / 4, n + 1)) * r
    for ax in range(3):
        a, b = [(1, 2), (2, 0), (0, 1)][ax]
        ca = np.concatenate([-(h[a] - r) - t[::-1], (h[a] - r) + t]); cb = np.concatenate([-(h[b] - r) - t[::-1], (h[b] - r) + t])
        for s in (-1, 1):
            x, y = np.meshgrid(ca, cb); q = np.zeros((x.size, 3)); q[:, a] = x.ravel(); q[:, b] = y.ravel(); q[:, ax] = s * h[ax]
            c = np.clip(q, -(h - r), h - r); N = unit(q - c); P = c + N * r; w = len(ca); m = len(cb)
            i, j = np.meshgrid(np.arange(w - 1), np.arange(m - 1)); k = (j * w + i).ravel()
            F = np.concatenate([np.stack([k, k + 1, k + w + 1], 1), np.stack([k, k + w + 1, k + w], 1)])
            U = np.stack([(q[:, a] / h[a] + 1) / 2, (q[:, b] / h[b] + 1) / 2], 1); ms.append(mesh(P, F, U, N=N))
    return join(*ms)

def plane(w, h, nx=1, ny=1, bend=0):
    """Upright, looks towards -z, the picture upright as the camera sees it. bend: the sides come forward."""
    m = grid(lambda u, v: np.stack([(u - .5) * w, (v - .5) * h, -bend * (2 * u - 1) ** 2], 1), nx, ny); m["N"] = np.where((m["N"][:, 2:] > 0), -m["N"], m["N"]); return m

def tube(points, r, n=16, m=40, closed=False, caps=True, flat=1.0, ref=(0, 1, 0)):
    """Along a curve. r: a number or r(v). flat < 1 makes it a ribbon."""
    v = np.arange(m + 1) / m; e = 1e-3; c = curve(points, v, closed)
    t = unit(curve(points, (v + e) % 1 if closed else np.minimum(v + e, 1), closed) - curve(points, (v - e) % 1 if closed else np.maximum(v - e, 0), closed))
    side = np.zeros_like(c); s = unit(np.cross(t[0], np.array(ref, float) if abs(np.dot(t[0], ref)) < .95 else np.array([1., 0, 0])))
    for k in range(m + 1): s = unit(s - t[k] * np.dot(s, t[k])); side[k] = s
    if closed:
        a = math.atan2(np.dot(np.cross(side[0], side[-1]), t[0]), np.dot(side[0], side[-1]))
        for k in range(m + 1): x = -a * k / m; side[k] = side[k] * math.cos(x) + np.cross(t[k], side[k]) * math.sin(x)
    up = np.cross(t, side); rr = np.broadcast_to(r(v) if callable(r) else r, v.shape)
    def f(u, w):
        k = np.round(w * m).astype(int); a = u * TAU; return c[k] + side[k] * (np.cos(a) * rr[k])[:, None] + up[k] * (np.sin(a) * rr[k] * flat)[:, None]
    g = grid(f, n, m, wrap=True); k = np.repeat(np.arange(m + 1), n + 1)
    if ((g["P"] - c[k]) * g["N"]).sum() < 0: g["N"] = -g["N"]
    if caps and not closed:
        for k, s in ((0, -1), (m, 1)):
            if rr[k] > 1e-4:
                b = ball(rr[k], 16); b["P"] = c[k] + b["P"][:, :1] * side[k] + b["P"][:, 1:2] * up[k] * flat + b["P"][:, 2:] * t[k] * .6; b["N"] = unit(b["N"][:, :1] * side[k] + b["N"][:, 1:2] * up[k] + b["N"][:, 2:] * t[k]); g = join(g, b)
    return g

def hose(profile, n=20, m=32):
    """A straight tube along z from 0 to 1; the shader bends it. profile: radius at a place from 0 to 1 (a number or f)."""
    v = np.arange(m + 1) / m; r = np.broadcast_to(profile(v) if callable(profile) else profile, v.shape); d = np.gradient(r, v)
    g = grid(lambda u, w: (lambda k: np.stack([np.cos(u * TAU) * r[k], np.sin(u * TAU) * r[k], w], 1))(np.round(w * m).astype(int)), n, m, wrap=True)
    k = np.repeat(np.arange(m + 1), n + 1); u = np.tile(np.arange(n + 1) / n, m + 1); g["N"] = unit(np.stack([np.cos(u * TAU), np.sin(u * TAU), -d[k] * 2.2], 1)); return g

def ring(R, r, n=48, m=14): return tube([(math.cos(a) * R, 0, math.sin(a) * R) for a in np.arange(12) / 12 * TAU], r, m, n, closed=True)

def noise3(p, seed=0):
    """Smooth noise in 3D, 0..1"""
    p = np.asarray(p, float) + 100.5 + seed * 17.3; i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    def h(a): 
        n = (a[..., 0] * 73856093) ^ (a[..., 1] * 19349663) ^ (a[..., 2] * 83492791) ^ (seed * 2654435); n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535
    for k in range(8):
        o = np.array([k & 1, (k >> 1) & 1, k >> 2]); w = np.where(o, f, 1 - f).prod(-1); r = r + h(i + o) * w
    return r
def fbm(p, seed=0, n=5): return sum(noise3(np.asarray(p) * 2.03 ** k, seed + k) / 2 ** k for k in range(n)) / sum(1 / 2 ** k for k in range(n))

def write(path, meshes):
    with open(path, "wb") as f:
        f.write(struct.pack("<i", len(meshes)))
        for name, m in meshes.items():
            assert np.isfinite(m["P"]).all() and np.isfinite(m["N"]).all(), name
            b = name.encode(); f.write(struct.pack("<i", len(b)) + b + struct.pack("<ii", len(m["P"]), m["F"].size))
            for c in "PNUE": f.write(m[c].astype("<f4").tobytes())
            f.write(m["F"].astype("<i4").tobytes())
