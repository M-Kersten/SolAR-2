R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("build/episode.py",
 ('O.see(t + .5, "W"); W.see(t + .5, "O"); W.face(t + .5, "surprised")','O.see(t + .74, "W", .42); W.see(t + .80, "O", .42); W.face(t + .74, "surprised")'),
 ('c.t = t + 1.45; W.see(t + 1.1, "cam", .15); O.see(t + 1.1, "cam", .15)','c.t = t + 2.0; W.see(t + 1.5, "cam", .22); O.see(t + 1.44, "cam", .22)'),
 ('((.10, 1.25, -3.4), (.10, 1.30, .8), 40), ap=.006)','((.10, 1.25, -3.4), (.10, 1.30, .8), 40), ap=.006, d=5.2)'),
 ('for i in range(24)]; [W.put("L"','for i in range(74)]; [W.put("L"'),
 ('for i in range(24)]; E["cards"].append(("end", v7 + 1.5, te + 6.2)); c.t = te + 6.4','for i in range(74)]; E["cards"].append(("end", te + .9, te + 11.6)); c.t = te + 12.0; c.song("music/shop", te + .35, te + 11.9, start=8, gain=-14, fade_in=.8, fade_out=1.6)'))
