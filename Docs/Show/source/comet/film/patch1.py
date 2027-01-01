R="/private/tmp/claude-502/s/858970565733/scratchpad/film/build/"
def edit(f, *pairs):
    s=open(R+f).read()
    for a,b in pairs:
        n=s.count(a)
        if n!=1: print("COUNT",n,f,a[:100])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("actors.py",("np.interp(li, [0, 1, 1.35], [-15, 33, 50])","np.interp(li, [-.12, 0, 1, 1.35], [-23, -15, 33, 50])"))
edit("episode.py",
 # the song: the right words
 ('v4 = w("alle" if nl else "I", 1 if nl else 0) if nl else w("have"); v4 = w("alle") if nl else w("have")','v4 = w("alle", 1) if nl else w("have")'),
 ('v5 = w("Maar" if nl else "But")','v5 = w("Maar", 2) if nl else w("But")'),
 ('v9 = w("Kom", 2) if nl else w("They\'re")','v9 = w("Kom", 3) if nl else w("They\'re")'),
 # she comes in: the door's window first, then her face
 ('cut(2.5, (-1.44, 1.30, .02), (-1.66, 1.30, 1.55), 35, ((-1.40, 1.26, -.05), (-1.58, 1.22, 1.5), 35), d=2.4, focus=(-1.55, 1.25, 1.2))','cut(2.5, (-1.40, 1.26, -.02), (-1.66, 1.30, 1.55), 35, ((-1.26, 1.16, -.12), (-1.50, 1.06, 1.45), 33), d=1.7, focus=(-1.5, 1.15, 1.3))'),
 # she smells the robot: both faces in the picture
 ('O.pos.to(t - .15, [.60, 0, -.24], word("a2", "machine") - t + .1); O.turn(t - .1, -66, .8); cut(t - .05, (.70, 1.06, -2.15), (.72, 1.0, -.15), 30, ((.86, 1.06, -1.75), (.90, 1.03, -.15), 28), focus="Oface")','O.pos.to(t - .15, [.56, 0, -.10], word("a2", "machine") - t + .1); O.turn(t - .1, -52, .8); cut(t - .05, (.66, 1.08, -2.15), (.74, 1.0, -.15), 30, ((.96, 1.09, -1.72), (.90, 1.045, -.15), 27), focus="Onose")'),
 ('O.look.to(t, ("at", "Wface", 0, .02, 0), .6)','O.look.to(t, ("at", "Wface", -.02, .0, -.30), .6)'),
 ('O.pos.to(word("a2", "machine") + .1, [.71, 0, -.22], .35)','O.pos.to(word("a2", "machine") + .1, [.67, 0, -.12], .35)'),
 # the brochure with its title
 ('cut(tv - .05, ("at", "brochure", -.10, .06, -.62), ("at", "brochure", 0, .045, 0), 33, (("at", "brochure", -.04, .05, -.50), ("at", "brochure", 0, .035, 0), 33)','cut(tv - .05, ("at", "brochure", -.12, .04, -.74), ("at", "brochure", 0, .004, 0), 33, (("at", "brochure", -.05, .02, -.61), ("at", "brochure", 0, -.002, 0), 33)'),
 ('cut(tk - .08, (.98, 1.30, -1.75), (.10, 1.35, .6), 36, focus="W")','cut(tk - .08, (.86, 1.24, -2.0), (.34, 1.36, .6), 36, focus="W")'),
 # what they see on the television: they look past the camera
 ('t = c.a["e3"]; cut(t - .12, (1.78, 1.10, -1.02), (1.05, 1.05, -.10), 26, ((1.70, 1.10, -.92), (1.04, 1.06, -.10), 25), focus="Oface")','t = c.a["e3"]; face_on(t - .12); cut(t - .12, (1.66, 1.09, -1.28), (1.05, 1.04, -.10), 26, ((1.56, 1.09, -1.12), (1.04, 1.05, -.10), 25), focus="Oface")'),
 ('t = c.a["e5"]; two(t - .12)','t = c.a["e5"]; face_on(t - .12); two(t - .12)'),
 ('O.see(word("e5", "niets", "nothing"), "tv"); W.see(t + .1, "lump"); W.see(t + 1.4, "tv")','O.see(word("e5", "niets", "nothing"), "tv2"); W.see(t + .1, "lump"); W.see(t + 1.4, "tv2")'),
 ('t = c.a["e7"]; two(t - .12); O.face(t - .1, "hush"); O.see(t - .1, "tv"); O.lean.to(t, -7, .4); W.lean.to(t, -7, .4); W.see(t, "tv")','t = c.a["e7"]; face_on(t - .12); two(t - .12); O.face(t - .1, "hush"); O.lean.to(t, -7, .4); W.lean.to(t, -7, .4)'),
 ('t = c.a["e9"]; cut(t - .10, (1.78, 1.10, -1.02), (1.05, 1.05, -.10), 26, focus="Oface")','t = c.a["e9"]; face_on(t - .10); cut(t - .10, (1.62, 1.09, -1.20), (1.05, 1.045, -.10), 25, focus="Oface")'),
 ('two = lambda t, **k: cut(t, (2.05, 1.13, -1.35), (1.30, 1.02, .05), 30, ((2.0, 1.12, -1.2), (1.28, 1.03, .05), 29), focus="Oface", **k)','two = lambda t, **k: cut(t, (1.90, 1.12, -1.75), (1.32, 1.02, .02), 28, ((1.86, 1.11, -1.58), (1.31, 1.03, .02), 27), focus="Oface", **k); f.points["tv2"] = (2.35, 1.04, -1.25)\n    def face_on(t): O.see(t, "tv2", .01); W.see(t, "tv2", .01); O.turn(t, -36, .01); W.turn(t, -18, .01)\n    def back_on(t): O.see(t, "tv", .01); W.see(t, "tv", .01); O.turn(t, -62, .01); W.turn(t, -40, .01)'),
 ('t = c.b["e10"]; TV(t - .02)','t = c.b["e10"]; back_on(t - .02); TV(t - .02)'),
 ('cut(t + .55, (1.95, 1.13, -1.7), (1.32, 1.02, .05), 30, focus="Oface")','O.turn(t + .5, -46, .02); W.turn(t + .5, 6, .02); cut(t + .55, (1.62, 1.12, -2.0), (1.32, 1.03, .02), 28, focus="Oface")'),
 # far from the Sun
 ('cut(tv - .08, (60.9, .35, -5.2), (60.2, .05, 0), 30, ((60.5, .30, -4.4), (60.1, 0, 0), 30), kind="l", scene=2, ap=.004, shake=0)','cut(tv - .08, (60.5, .30, -3.9), (59.75, .16, 0), 30, ((60.3, .26, -3.3), (59.72, .14, 0), 30), kind="l", scene=2, ap=.004, shake=0)'),
 # the plant faints
 ('cut(t, (-.45, .98, -.55), (-.98, .80, 1.0), 32, focus="plant")','cut(t, (-1.62, 1.02, -.62), (-1.0, .78, 1.0), 30, ((-1.54, 1.0, -.48), (-1.0, .72, 1.0), 29), focus="plant")'),
 # somebody else at the door
 ('E["crowd"] += [(t - .3, 0), (t + .45, -1)]; E["door"] += [(t + .15, 24, .4)]','E["crowd"] += [(t - .3, 0), (t + .35, -1)]; E["door"] += [(t + .15, 47, .45)]'),
 ('tb = word("h6", "o nee", "oh no"); snd("sniffone", tb - .5, 0, -.5)','tb = word("h6", "o nee", "oh no"); f.next = (t + .15, tb, c.b["h6"]); snd("sniffone", tb - .5, 0, -.5)'),
 ('cut(t - .05, (-.72, 1.20, -1.10), (-1.62, 1.20, 1.5), 31, focus="door")','cut(t - .05, (-.70, 1.14, -.98), (-1.62, 1.12, 1.5), 30, ((-.76, 1.12, -.80), (-1.60, 1.10, 1.5), 28), focus="door")'),
 ('O.pos.to(t + 1.5, [-1.42, 0, 2.6], 1.5); O.turn(t + 1.1, 170, .6)','O.pos.to(t + 1.45, [-1.44, 0, 2.05], .9); O.pos.to(t + 2.2, [-.75, 0, 2.15], .8); O.turn(t + 1.0, 170, .5); O.turn(t + 2.1, 268, .4)'),
)
edit("events.py",
 ('st.node("dbell", (-1.32, 2.185, 1.36)','visitor(st, f); st.node("dbell", (-1.32, 2.185, 1.36)'),
 ('def stage(st, f):','''def visitor(st, f):
    """The next one looks in, smells it, and thinks better of it. His hat is quicker than he is."""
    T = st.T; t0, t1, t2 = f.next; one = np.ones(len(T)); p = Track([-1.30, 0., 2.30]); p.to(t0 + .05, [-1.47, 0, 1.80], .5).to(t1 - .02, [-1.47, 0, 1.86], .12).to(t1 + .30, [-1.42, 0, 2.35], .30); lean = Track(0.).to(t0 + .1, -10, .45).to(t1 - .45, -17, .25).to(t1 - .05, 13, .12).to(t1 + .3, 0, .3); tall = Track(0.).to(t1 - .08, .09, .09).to(t1 + .25, 0, .2); hat = Track(0.).to(t1 - .06, .15, .12, "o").to(t1 + .10, .02, .16, "i")
    P, a, s_ = p.at(T), spring(lean.at(T), 4, .55), spring(tall.at(T), 6, .5); nod = np.zeros(len(T))
    for k in range(3): x = (T - (t1 - .52) - k * .13) / .13; nod += np.where((x > 0) & (x < 1), 4 * np.sin(np.pi * np.clip(x, 0, 1)), 0)
    q = euler(-14 * one, a + nod, 3 * np.sin(T * 5)); sc = np.stack([1 - s_ * .5, 1 + s_, 1 - s_ * .5], 1); on = (T > t0) & (T < t2 + .5); st.node("next", P, q, sc, on); st.node("nexthat", P + turn(q, np.stack([0 * T, 1.125 * (1 + s_) + hat.at(T), .01 + 0 * T], 1)), mul(q, euler(0 * one, 6 * one - 60 * hat.at(T), 4 * one)), 1, on)

def stage(st, f):'''),
 ('scale[w & (scene == 2)] = .30; dist[w] = 70; continue','scale[w & (scene == 2)] = .62; dist[w] = 70; continue'),
 ('st.node("sun", C + d * dist[:, None], (0, 0, 0, 1), np.where(dist > 40, .25, 1.15))','st.node("sun", np.where((dist > 40)[:, None], C + np.array([-6.6, 2.5, 13.]), C + d * dist[:, None]), (0, 0, 0, 1), np.where(dist > 40, .075, 1.15))'))
