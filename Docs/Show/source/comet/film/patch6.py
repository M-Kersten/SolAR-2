R="/private/tmp/claude-502/s/858970565733/scratchpad/film/build/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("direct.py",('st.node("bump", P + turn(ql, np.array([.12, .080, -.04]) * sc), ql','st.node("bump", P + turn(q, hinge * sc) - turn(ql, hinge * sc) + turn(ql, np.array([.12, .080, -.04]) * sc), ql'))
edit("events.py",("v = away * r.uniform(.42, .95, (m, 1)) + r.normal(0, .075, (m, 3))","v = away * r.uniform(.42, .95, (m, 1)) + r.normal(0, .075 if lamp_on.mean() > .5 else .17, (m, 3))"))
edit("episode.py",
 ('[.56, 0, -.18], word("a2", "machine")','[.54, 0, -.30], word("a2", "machine")'),('[.655, 0, -.21], .35)','[.70, 0, -.35], .35)'),
 ('O.look.to(t, ("at", "Wface", -.02, .0, -.30), .6)','O.look.to(t, ("at", "Wface", -.06, -.02, -.42), .6)'),
 ('O.put("L", t - .02, ("b", .20, .80, -.30), (.5, -.1, .85), .55, .3)','O.put("L", t - .02, ("b", .31, .76, -.27), (.5, -.1, .85), .55, .3)'))
