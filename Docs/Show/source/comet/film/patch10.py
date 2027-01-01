R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("build/make.py",
 ("def film(lang, dots=True):","""def snap(st, before=4, after=3):
    \"\"\"Whoever jumps to another place just before or just after a cut jumps at the cut itself\"\"\"
    C = st.vecs["cam:scene"]; cuts = np.nonzero((np.diff(C[:, :2], axis=0) != 0).any(1))[0] + 1; groups = {}; said = []
    for k in st.nodes: groups.setdefault(k.split(".")[0] if k.split(".")[0] in ("W", "O") or k[:2] in ("W.", "O.", "W/", "O/") else k, []).append(k)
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
def film(lang, dots=True):"""),
 ('st.write(f"{root}/ep_{lang}.anim")','snap(st); st.write(f"{root}/ep_{lang}.anim")'))
