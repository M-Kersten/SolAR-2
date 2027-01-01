R="/private/tmp/claude-502/s/858970565733/scratchpad/film/build/"
def edit(f, *pairs):
    s=open(R+f).read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("direct.py",
 ("def __init__(s): s.parts = []","def __init__(s): s.parts = []; s.follows = {}"),
 ("fade=(.15, .5), window=(-9, 1e9)):","fade=(.15, .5), window=(-9, 1e9), follow=0):"),
 ("w1=np.full(n, float(window[1]))))","w1=np.full(n, float(window[1])), fo=np.full(n, float(follow))))"),
 ("v[:, 1] += z[\"lift\"] * age\n","v[:, 1] += z[\"lift\"] * age\n            for j, (az, mid) in s.follows.items():       # a tail turns along with its sun\n                m = z[\"fo\"] == j\n                if m.any(): g = (az[i] - az[np.clip((z[\"t0\"][m] * FPS).astype(int), 0, len(az) - 1)]) * .90; r_ = p[m] - mid; p[m] = mid + np.stack([r_[:, 0] * np.cos(g) + r_[:, 2] * np.sin(g), r_[:, 1], r_[:, 2] * np.cos(g) - r_[:, 0] * np.sin(g)], 1)\n"))
edit("events.py",
 ("ev = sorted(E[\"steam\"], key=lambda e: e[0]); r = rng(3)","ev = sorted(E[\"steam\"], key=lambda e: e[0]); r = rng(3); D.follows[1] = (np.unwrap(np.where(lamp.on, np.arctan2(u[:, 0], u[:, 2]), 0.)), L[int(ev[0][0] * FPS)])"),
 ("al, drag=.75, lift=.05, swirl=.028, seed=i)","al, drag=.75, lift=.05, swirl=.028, seed=i, follow=int(lamp_on.mean() > .5))"),
 ("drag=.7, swirl=.03, grain=1, seed=i + 50)","drag=.7, swirl=.03, grain=1, seed=i + 50, follow=int(g_))"),
 ("h = f.O.handp[\"L\"] + np.array([.012, -.060, -.045])","h = f.O.handp[\"L\"] + np.array([-.012, .085, -.015])"),
 ("np.array([[*pos[i], .0075 * tw[i], 1.5, 2.1, .6, 2.0, 0, 0, 0, 0], [*pos[i], .030 * tw[i], .10, .15, .04, .0, 0, 0, 0, 1]], \"f4\")","np.array([[*pos[i], .0095 * tw[i], 1.6, 2.2, .6, 2.0, 0, 0, 0, 0], [*pos[i], .042 * tw[i], .13, .19, .05, .0, 0, 0, 0, 1]] + [[*(pos[i] + .024 * np.array([np.sin(i * .21 + k * 2.1), np.cos(i * .27 + k * 1.7), np.sin(i * .17 + k)])), .0036, 1.4, 1.9, .6, 2.0, 0, 0, 0, 0] for k in range(4)], \"f4\")"))
edit("make.py",("c=[34, 34, 34]","c=[15, 15, 15]"))
edit("shop.py",("_MapGlow=1.05","_MapGlow=.50"),
 ('move(nose_, color="#d98568"))','move(nose_, color="#d98568"), *[move(tube([(s * .12, .80, 0), (s * .205, .62, -.01), (s * .215, .44, -.06)], .036, 14, 24), color="#355a7a") for s in (-1, 1)], *[move(ball(.036, 20), (s * .215, .405, -.07), color="#e9b48c") for s in (-1, 1)], *[move(ball(.015, 14, (1, 1, .5)), (0, y, -.128 - .055 * (.80 - y) / .5), color="#f2c14e") for y in (.70, .56, .42)])'))
edit("episode.py",
 ('O.look.to(t + .28, "Wface", .1)','O.look.to(t + .28, "W", .1)'),
 ('Oc(t - .12, .45, to=((.02, 1.08, -.70), (-.38, 1.06, .16), 26)); O.lean.to(t, -3, .3); O.face(t - .1, "hush"); O.put("L", t + .05, ("w", .02, .84, .20), (.3, .6, .6), np.array([.45, .8, .95, .95, .5]), .3)','cut(t - .12, (.26, 1.06, -1.22), (-.24, 1.0, .12), 27, ((.12, 1.07, -.98), (-.27, 1.035, .1), 26), focus="Oface"); O.lean.to(t, 0, .3); O.face(t - .1, "hush"); O.put("L", t - .05, ("w", .12, .80, .16), (.1, -1, .1), .12, .3)'),
 ('O.put("L", t + .5, ("b", .16, .72, -.29), (.5, .1, .8), np.array([.45, .8, .95, .95, .5]), .5); O.see(t + .1, ("w", .1, .80, .2)); O.see(t + .6, "OL")','O.put("L", t + .5, ("b", .25, .915, -.31), (.1, -1, .25), .10, .55); O.see(t - .1, ("w", .12, .92, .0)); O.see(t + .55, "motep")'),
 ('O.put("L", m["go"], ("b", .20, .68, -.29), (.3, -.7, .6), .1, .25)','O.put("L", m["go"] + .1, ("b", .27, .86, -.28), (.1, -1, .25), .05, .35)'))
