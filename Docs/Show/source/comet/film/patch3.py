R="/private/tmp/claude-502/s/858970565733/scratchpad/film/build/"
def edit(f, *pairs):
    s=open(R+f).read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("direct.py",("f = k[\"focus\"]; Z[w]","f = k[\"focus\"]; f = dict(W=\"Wface\", O=\"Oface\").get(f, f) if isinstance(f, str) else f; Z[w]"))
edit("shop.py",("_Color=[.12, .12, .12, 1], _MapOn=1, _Map=\"street.png\", _MapGlow=.50","_Color=[0, 0, 0, 1], _MapOn=1, _Map=\"street.png\", _MapGlow=.62"))
edit("events.py",
 (".0095 * tw[i], 1.6, 2.2, .6, 2.0",".0125 * tw[i], 1.6, 2.2, .6, 2.0"),(".042 * tw[i], .13, .19, .05, .0",".070 * tw[i], .22, .31, .08, .0"),(".024 * np.array([np.sin(i * .21",".034 * np.array([np.sin(i * .21"),(", .0036, 1.4, 1.9, .6",", .0048, 1.4, 1.9, .6"))
edit("episode.py",
 ('E["light"] += [(tz, .42, .25)]','E["light"] += [(tz, .56, .25)]'),
 ('cut(t - .12, (.26, 1.06, -1.22), (-.24, 1.0, .12), 27, ((.12, 1.07, -.98), (-.27, 1.035, .1), 26), focus="Oface"); O.lean.to(t, 0, .3)','cut(t - .12, (.02, 1.05, -1.30), (-.27, .99, .1), 27, ((-.12, 1.06, -1.06), (-.27, 1.02, .1), 26), focus="Oface"); O.lean.to(t, 0, .3); O.turn(t - .1, -10, .3); O.turn(c.b["g4"], -24, .4)'),
 ('O.put("L", t + .5, ("b", .25, .915, -.31), (.1, -1, .25), .10, .55)','O.put("L", t + .5, ("b", .235, .90, -.385), (.1, -1, .2), .10, .55)'),
 ('O.put("L", m["go"] + .1, ("b", .27, .86, -.28), (.1, -1, .25), .05, .35)','O.put("L", m["go"] + .1, ("b", .27, .82, -.33), (.1, -1, .25), .05, .35); stars(m["in"], "Onose", 18, .22)'))
