"""Wubbo from the game's own build script, cut into parts that can move on their own.
Every part is written around its own turning point. Model axes: x = his left, y = up, z = his back (he looks to -z)."""
import sys, types, os, math
import numpy as np
from kit import *
SRC = "/Users/merijn.kersten/SolAR-2/Assets/Art/Mascot/Source~/build_mascot.py"

def load():
    for n in ("bpy", "mathutils"):
        if n not in sys.modules: sys.modules[n] = types.ModuleType(n); sys.modules[n].Vector = object
    text = open(SRC).read().rstrip(); assert text.endswith("main()"); g = {"__file__": SRC, "__name__": "mascot"}
    exec(compile(text[:-6], SRC, "exec"), g); return g
G = load()
flip = lambda p: np.asarray(p, float) * np.array([1, 1, -1.])
HEAD_PIVOT = flip([0, .555, 0]); MAST_FOOT = flip(G["MAST_FOOT"]); SHOULDER = flip(G["SHOULDER"]); ELBOW = flip(G["ELBOW"])
ARM, FORE, FRONT, PALM = (flip(G[k]) for k in ("ARM", "FORE", "FRONT", "PALM")); UPPER = .054; LOWER = .178
HOSE_START, SOCKET_AXIS = flip(G["HOSE_START"]), flip(G["SOCKET_AXIS"])
TAILS = flip(G["TAIL_A"][0]), flip(G["TAIL_B"][0])
FINGER_AT = [flip(G["on_hand"](*q)) for q in ((.198, .0215, 0), (.200, 0, 0), (.197, -.0215, 0), (.168, .0240, -.002))]
MX = np.array([-1., 1, 1])

def part_mesh(part, fine=2):
    nu, nv = part["nu"] * fine, part["nv"] * fine; first, last = part["poles"]
    u, v = np.meshgrid(np.arange(nu + 1) / nu, np.arange(nv + 1) / nv); u, v = u.ravel(), v.ravel()
    p = part["f"](u % 1.0, np.where(v == 1, 0, v) if part["loop"] else v); P = np.asarray(p, float)
    if part["loop"]:
        P = P.reshape(nv + 1, nu + 1, 3); P[-1] = P[0]; P = P.reshape(-1, 3)
    Q = P.reshape(nv + 1, nu + 1, 3); Q[:, -1] = Q[:, 0]
    if first: Q[0] = Q[0, 0]
    if last and not part["loop"]: Q[-1] = Q[-1, 0]
    P = Q.reshape(-1, 3); x0, y0, w, h = G["uv_rect"](part); U = np.stack([x0 + w * v, y0 + h * u] if part["turn"] else [x0 + w * u, y0 + h * v], 1)
    i, j = np.meshgrid(np.arange(nu), np.arange(nv)); a = (j * (nu + 1) + i).ravel(); s = nu + 1
    F = np.concatenate([np.stack([a, a + 1, a + s + 1], 1), np.stack([a, a + s + 1, a + s], 1)])
    A = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); F = F[A > 1e-14]
    E = np.zeros((len(P), 4)); E[:, :2] = G["screen"](P) if part["screen"] else -1000.
    m = mesh(P, F, U, E); name = part["name"]
    mid = G["HEAD"] if name in ("visor", "gasket") else np.array([0, G["BELLY_Y"], 0]) if name.startswith(("porthole", "cavity")) else P.mean(0)
    if ((m["P"] - mid) * m["N"]).sum() < 0: m["N"] = -m["N"]
    m["P"], m["N"] = flip(m["P"]), flip(m["N"]); return m

def build():
    nodes = {}
    def put(node, m, pivot): m = dict(m); m["P"] = m["P"] - pivot; nodes.setdefault(node, []).append(m)
    for part in G["PARTS"]:
        n = part["name"]; side = "R" if n.endswith("-1") else "L"; k = MX if side == "R" else np.ones(3)
        base = n.rstrip("1").rstrip("-") if n[-1] == "1" and not n.startswith(("fin", "ear")) else n
        if n.startswith("hose"): continue
        m = part_mesh(part, 1 if n in ("mast", "foot") else 2)
        if n.startswith("finger"): f = int(n[6]); put(f"W.f{f}{side}", m, FINGER_AT[f] * k)
        elif part["bone"] == "Head": put("W.mast" if n in ("mast", "tip", "orbit") else "W.head", m, MAST_FOOT if n in ("mast", "tip", "orbit") else HEAD_PIVOT)
        elif part["bone"] == "Body": put("W.tailA" if n == "tailA" else "W.tailB" if n == "tailB" else "W.body", m, TAILS[0] if n == "tailA" else TAILS[1] if n == "tailB" else np.zeros(3))
        elif n.startswith(("cap", "joint")): put("W.arm" + side, m, SHOULDER * k)
        else: put("W.fore" + side, m, ELBOW * k)
    r = {k: join(*v) for k, v in nodes.items()}
    rib = lambda v: .0385 - .0050 * v + .0024 * np.cos(v * TAU * 11)
    r["W.hose"] = hose(rib, 28, 132)
    # The sign on his belly: a place for a small glowing picture
    f = lambda u, v: (lambda x, y: np.stack([x, y, -(G["body_front"](x, y) + .002 + .005 * (1 - (x * x + (y - G["BELLY_Y"]) ** 2) / G["BELLY_R"] ** 2) + .0014)], 1))((u - .5) * .130, G["BELLY_Y"] + (v - .5) * .130)
    m = grid(f, 14, 14); m["N"] = np.where(m["N"][:, 2:] > 0, -m["N"], m["N"]); r["W.icon"] = m
    return r
if __name__ == "__main__":
    r = build(); print({k: len(m["P"]) for k, m in r.items()}); print(SHOULDER, ELBOW, FORE, PALM)
