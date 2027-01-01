R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("build/events.py",
 ("v = away * r.uniform(.42, .95, (m, 1)) + r.normal(0, .075 if lamp_on.mean() > .5 else .17, (m, 3))",
  "loose = lamp_on.mean() <= .5; v = away * r.uniform(.42, .95, (m, 1)) + r.normal(0, 1, (m, 3)) * ([.40, .16, .16] if loose else [.075, .075, .075]); al = al * (.55 if loose else 1)"))
