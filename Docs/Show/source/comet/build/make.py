"""make.py nl|en   works the whole episode out: shapes, movements, dots, sounds. The renderer then only has to draw."""
import json, os, sys, time
import numpy as np
from kit import *; from rig import *; from world import *
import actors as A, odette as OD, shop as SH, space as SP, episode as EP, events as EV
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def world(lang):
    X, M, O = SH.build(lang); X = dict(X); M = list(M); O = list(O); write(f"{root}/mesh/shop_{lang}.bin", X); x2, m2, o2 = SP.build(); write(root + "/mesh/space.bin", x2); write(root + "/mesh/odette.bin", OD.build()); a, b = A.odette_parts(); a2, b2 = A.wubbo_parts(); [m for m in a2 if m["name"] == "W.icon"][0]["props"].update(_MapOn=1, _Map="icon.clamp.png"); b2.append(("W.icon", "W.icon", "W/W.icon"))
    d = env(); e = np.ones(d.shape) * lin("#6f8f92") * .62; e = e + patch(d, (-.6, .75, -1), (.40, .30), .03)[..., None] * np.array([7.5, 6.9, 5.9]); e = e + patch(d, (1.2, .35, -.4), (.12, .8), .03)[..., None] * np.array([2.6, 2.9, 3.3]); e = e + patch(d, (.1, 1, .6), (.5, .2), .05, (0, 0, 1))[..., None] * np.array([2.6, 2.3, 1.9]); e = e * np.where(d[..., 1:2] < -.05, .62, 1); write_hdr(root + "/tex/shop.hdr.bin", e)
    e = np.ones(d.shape) * lin("#1a2238") * .35; e = e + patch(d, (-.8, .5, -.7), (.25, .25), .04)[..., None] * np.array([9, 8.2, 6.8]); e = e + patch(d, (.9, .1, -.5), (.16, .7), .05)[..., None] * np.array([.8, 1.1, 1.9]); write_hdr(root + "/tex/space.hdr.bin", e)
    sun = lambda d_, c, n, s: dict(type="sun", d=d_, c=c, n=n, spread=s, spec=1); dome = lambda a, b, c, n: dict(type="dome", c=a, c2=b, c3=c, n=n, spec=0); night = dict(sky=list(lin("#0a1026")), skyTop=list(lin("#04060f")), stars=30); sp = dict(env="space.hdr.bin")
    lamp = dict(type="lamp", d=[0, 0, 1], c=[15, 15, 15], n=8, spread=.045, spec=1)
    SC = [dict(name="shop", groups=["shop", "W", "O", "props", "case"], bounds=[0, .9, .2, 3.6], env="shop.hdr.bin", envPower=1, bounceColor=[.13, .105, .088], sky=list(lin("#0d3539")), skyTop=list(lin("#0d3539")), lights=[sun([-.62, 1.0, -1.0], [1.62, 1.42, 1.18], 14, .15), sun([.95, .62, .80], [.95, .92, .98], 6, .14), dome([.52, .52, .55], [.66, .59, .53], [.30, .28, .30], 24), lamp]),
          dict(name="comet", groups=["comet", "R"], bounds=[0, .6, .6, 4.2], envPower=1, bounceColor=[.03, .03, .04], lights=[sun([-.75, .62, -.62], [2.9, 2.55, 2.1], 12, .05), sun([.85, .35, .75], [.30, .42, .75], 5, .12), dome([.10, .12, .20], [.12, .13, .18], [.05, .05, .07], 14)], **night, **sp),
          dict(name="space", groups=["space"], bounds=[60, 0, 0, 1.6], envPower=.7, bounceColor=[.012, .013, .02], lights=[sun([-.92, -.10, .02], [3.3, 2.8, 2.2], 10, .04), dome([.06, .07, .12], [.06, .07, .12], [.03, .03, .05], 10)], **night, **sp),
          dict(name="bits", groups=["bits"], bounds=[90, 0, 0, 3.0], envPower=1.0, bounceColor=[.05, .06, .07], sky=list(lin("#0c3a40")), skyTop=list(lin("#0a2030")), stars=0, lights=[sun([.9, .55, -.7], [1.9, 1.8, 1.7], 12, .08), sun([-.8, .3, .8], [.6, .8, 1.0], 5, .1), dome([.25, .30, .36], [.25, .30, .36], [.12, .14, .16], 14)], env="shop.hdr.bin"),
          dict(name="trip", groups=["trip", "case"], bounds=[120, .3, 0, 3.0], envPower=.9, bounceColor=[.05, .05, .07], sky=list(lin("#141c48")), skyTop=list(lin("#090d26")), stars=46, lights=[sun([-.7, .75, -.75], [2.5, 2.2, 1.8], 14, .07), sun([.9, .3, .6], [.5, .6, 1.0], 6, .12), dome([.20, .22, .32], [.20, .20, .28], [.10, .10, .16], 14)], env="shop.hdr.bin")]
    write_world(f"{root}/ep_{lang}.json", ["mesh/odette.bin", "mesh/wubbo.bin", f"mesh/shop_{lang}.bin", "mesh/space.bin"], M + m2 + a + a2, O + o2 + b + b2, SC)
def snap(st, before=4, after=3):
    """Whoever jumps to another place just before or just after a cut jumps at the cut itself"""
    C = st.vecs["cam:scene"]; cuts = np.nonzero((np.diff(C[:, :2], axis=0) != 0).any(1))[0] + 1; groups = {}; said = []
    for k in st.nodes: groups.setdefault(k[0] if k[:2] in ("W.", "O.", "R.") else "case" if k[:4] in ("case", "bump") else "flask" if k[:5] in ("flask", "stopp") else k, []).append(k)
    for name, ks in groups.items():
        P = np.stack([st.nodes[k][0] for k in ks]); on = np.stack([st.nodes[k][2][:, 0] > 1e-4 for k in ks]); step = np.median(np.linalg.norm(np.diff(P, axis=1), axis=-1), 0); flip = (on[:, 1:] != on[:, :-1]).mean(0) > .5; seen = on.any(0)
        for c in cuts:
            lo, hi = max(c - before, 1), min(c + after, st.n - 2)
            for k in range(lo, hi):
                if k == c - 1 or not (seen[k] or seen[k + 1]): continue
                around = np.median(np.concatenate([step[max(k - 3, 0):k], step[k + 1:k + 4]]))
                if not (flip[k] or (step[k] > .10 and step[k] > 3.5 * around + .02)): continue
                for q in ks:
                    for a in st.nodes[q]:
                        if k < c - 1: a[k + 1:c] = a[k]
                        else: a[c:k + 1] = a[k + 1]
                said.append(f"{name}@{(k + 1) / st.fps:.2f}{'->' if k < c - 1 else '<-'}{c / st.fps:.2f}")
    print("lined up with a cut:", len(said), " ".join(sorted(said, key=lambda s: float(s.split('@')[1].split('-')[0].split('<')[0]))))
def film(lang, dots=True):
    if not SH.PLACES: SH.build(lang)
    t = time.time(); f = EP.staging(lang); EV.setup(f); st = f.build(f.length); print(lang, round(f.length, 2), "s", st.n, "pictures", len(f.shots), "shots", round(time.time() - t, 1), "s of work")
    snap(st); st.write(f"{root}/ep_{lang}.anim")
    if dots: d = f.dots.frames(st.T, f.scene); [d.__setitem__(i, np.concatenate([d[i], v])) for i, v in f.special.items() if f.scene[i] == 0]; write_dots(f"{root}/ep_{lang}.dots", d); print("dots", max(len(x) for x in d), "at most", round(time.time() - t, 1), "s")
    c = f.clock; json.dump(dict(length=f.length, voices=c.voices, fx=c.fx, music=c.music, cards=f.ev["cards"], song1=f.song1, song2=f.song2, starts=c.a, ends=c.b, cuts=[[k["t"], k["scene"]] for k in f.shots]), open(f"{root}/ep_{lang}.sound.json", "w")); return f, st
if __name__ == "__main__":
    for l in sys.argv[1:]: world(l); film(l)
