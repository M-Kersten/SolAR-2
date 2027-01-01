R="/private/tmp/claude-502/s/858970565733/scratchpad/film/build/"
def edit(f, *pairs):
    s=open(R+f).read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("shop.py",('O.extend([("next", "nextmat", "shop/next")','X["mote"] = ball(1, 28); S("mote", _Color="#b4d84e", _Glow=[.20, .30, .05, 1], _Rough=.3); O.append(("mote", "mote", "props/mote")); O.extend([("next", "nextmat", "shop/next")'))
edit("events.py",
 ("h = f.O.handp[\"L\"] + np.array([-.012, .085, -.015])","h = f.O.handp[\"L\"] + np.array([.0, .105, -.015])"),
 ("tw = 1 + .25 * np.sin(T * 23)\n","tw = 1 + .16 * np.sin(T * 23); st.node(\"mote\", pos, (0, 0, 0, 1), .0125 * tw, on)\n"),
 ("[[*pos[i], .0125 * tw[i], 1.6, 2.2, .6, 2.0, 0, 0, 0, 0], [*pos[i], .070","[[*pos[i], .070"))
edit("episode.py",('O.put("L", t + .5, ("b", .235, .90, -.385), (.1, -1, .2), .10, .55)','O.put("L", t + .5, ("b", .325, .915, -.345), (.1, -1, .2), .10, .55)'),
 ('O.put("L", m["go"] + .1, ("b", .27, .82, -.33), (.1, -1, .25), .05, .35)','O.put("L", m["go"] + .1, ("b", .33, .85, -.31), (.1, -1, .25), .05, .35)'))
