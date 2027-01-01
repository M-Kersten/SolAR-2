R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("Assets/Shaders/Glass.shader",
 ("float3 L = _LightPos.w > .5 ? normalize(_LightPos.xyz - i.wpos) : _LightPos.xyz, H = normalize(L + V);",
  "float3 L = _LightPos.xyz, C = _LightColor.rgb;\n                if (_LightPos.w > .5) { float3 to = _LightPos.xyz - i.wpos; float d2 = dot(to, to); L = to / sqrt(d2); C *= smoothstep(_SpotDir.w, lerp(_SpotDir.w, 1, .35), dot(-L, _SpotDir.xyz)) / max(d2, .01); }\n                float3 H = normalize(L + V);"),
 ("(.04 + f) * _LightColor.rgb * step","(.04 + f) * C * step"),
 ("float3 lit = _LightColor.rgb * saturate","float3 lit = C * saturate"))
edit("build/episode.py",
 ("LUMP = (.36, TOP + .066, .27)","LUMP = (.36, TOP + .0455, .27)"),
 ("up=(.4, 3.2, .3), caset=(.36, .80, .28)","up=(.35, 2.9, -1.0), caset=(.36, .80, -.30)"),
 ('W.see(t - .1, "mallow"); W.tilt(t, roll=9, d=.3)','W.see(t - .1, ("at", "mallow", .10, .02, -.75)); W.tilt(t, roll=9, d=.3)'),
 ('W.turn(t - .3, 55, .5); W.see(t - .2, "lump")','W.turn(t - .3, 40, .5); W.see(t - .2, ("at", "lump", .05, .02, -.60))'),
 ('W.see(tv, "lump")','W.see(tv, ("at", "lump", .05, .02, -.60))'))
