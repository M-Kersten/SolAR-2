R="/private/tmp/claude-502/s/858970565733/scratchpad/film/"
def edit(f, *pairs):
    s=open(R+f).read()
    for p in pairs:
        a,b=p[:2]; want=p[2] if len(p)>2 else 1; n=s.count(a)
        if n!=want: print("COUNT",n,f,a[:110])
        if n<1: continue
        s=s.replace(a,b)
    open(R+f,"w").write(s)
edit("Assets/Editor/Film.cs",
 ("public bool spot; public float spec, env; public int group; }","public bool spot; public float spec, env, gap; public int group; }"),
 ("List<Light> Lights(SceneDef scene, int n)","List<Light> Lights(SceneDef scene, int n, bool lampOn = true)"),
 ("foreach (LightDef d in scene.lights) total += d.n;","foreach (LightDef d in scene.lights) if (lampOn || d.type != \"lamp\") total += d.n;"),
 ("LightDef d = scene.lights[g];\n","LightDef d = scene.lights[g];\n                if (!lampOn && d.type == \"lamp\") continue;   // no pictures for a lamp that is off\n"),
 ("l.env = 1f / k;","l.env = 1f / k; l.gap = Mathf.Sqrt(2 * Mathf.PI / k) * .5f;"),
 ("l.spot = d.type == \"lamp\";","l.spot = d.type == \"lamp\"; l.gap = d.spread * Mathf.Sqrt(Mathf.PI / k) * .62f;"),
 ("new Vector4(l.spot ? 0 : reach * 2 / ShadowSize, 1f / ShadowSize, l.spot ? 1 : 0, s)","new Vector4(l.spot ? 0 : reach * 2 / ShadowSize, 1f / ShadowSize, l.gap, s)"),
 ("Draw(scene, Lights(scene, N), f, b,","bool lampOn = lampC >= 0 && (((Vector3)Vec(lampC, f, f, 0)).sqrMagnitude + ((Vector3)Vec(lampC, b, b, 0)).sqrMagnitude) > 1e-8f;\n            Draw(scene, Lights(scene, N, lampOn), f, b,"))
s=open(R+"Assets/Shaders/Film.hlsl").read()
a=s.index("float Shadow(float3 p, float3 n, float3 L)"); b=s.index("// ---- noise ----"); h0=s.index("float Hash(float3 p)"); h1=s.index("\n",h0)
hashline=s[h0:h1+1]
new='''// A soft shadow is a stack of hard ones, one for every place of the light. Each of them is blurred by the gap between two
// neighbouring places, so that the edges flow together: _ShadowInfo.z is that gap for a thing one metre away.
float Shadow(float3 p, float3 n, float3 L)
{
    float d = LightDepth(p);
    bool lamp = _LightPos.w > .5;
    float texel = lamp ? d * 2.86 * _ShadowInfo.y : _ShadowInfo.x;
    float slope = 1 - saturate(dot(n, L));
    p += n * texel * (1.2 + 2.2 * slope);
    float4 c = mul(_ShadowVP, float4(p, 1));
    c.xyz /= c.w;
    float2 uv = float2(c.x * .5 + .5, .5 - c.y * .5);
    if (any(uv < 0) || any(uv > 1) || (lamp && c.w < 0)) return 1;
    d = LightDepth(p) - texel * (.6 + 1.2 * slope);
    float3 X = normalize(_ShadowVP[0].xyz), Y = -normalize(_ShadowVP[1].xyz);
    float2 deeper = float2(dot(n, X), dot(n, Y)) / max(abs(dot(n, L)), .12);
    float per = _ShadowInfo.y / max(texel, 1e-6), gap = _ShadowInfo.z, away = 0, hits = 0, lit = 0;
    float spin = Hash(p * 713.1 + _ShadowInfo.w * 7.77) * 6.2831853, reach = lamp ? .03 : min(gap, .12);
    [unroll] for (int i = 0; i < 5; i++)
    {
        float a = spin + i * 2.399963, r = reach * sqrt((i + .3) / 5); float2 o = float2(cos(a), sin(a)) * r;
        float z = tex2Dlod(_ShadowMap, float4(uv + o * per, 0, 0)).r, limit = d + clamp(dot(o, deeper), -2.5 * r, 2.5 * r) - r * .12;
        if (z < limit) { away += limit - z; hits++; }
    }
    if (hits < .5) return 1;
    away /= hits;
    float wide = clamp(lamp ? gap * away / max(d - away, .05) : gap * away, texel * .9, .12);
    [unroll] for (int k = 0; k < 6; k++)
    {
        float a = spin * 1.7 + 1 + k * 2.399963, r = wide * sqrt((k + .5) / 6); float2 o = float2(cos(a), sin(a)) * r;
        lit += step(d + clamp(dot(o, deeper), -2.5 * r, 2.5 * r) - r * .12, tex2Dlod(_ShadowMap, float4(uv + o * per, 0, 0)).r);
    }
    return lit / 6;
}

'''
s=s[:a]+hashline+new+s[b:h0]+s[h1+1:]
s=s.replace("float nl = dot(n, L), vis = Shadow(p, s.ng, L) * smoothstep(-.12, .10, dot(s.ng, L));\n    float soft = Shadow(p, s.ng, L);","float nl = dot(n, L), soft = Shadow(p, s.ng, L), vis = soft * smoothstep(-.12, .10, dot(s.ng, L));")
open(R+"Assets/Shaders/Film.hlsl","w").write(s)
