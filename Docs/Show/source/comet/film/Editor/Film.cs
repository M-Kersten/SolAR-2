// A small film renderer. Python makes the models and decides where everything is; this only draws it, very neatly:
// every frame is the average of many pictures, each with one light, a slightly moved camera and a slightly later moment.
// That gives soft shadows, light from all around, depth of field, smooth edges and motion blur.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Debug = UnityEngine.Debug;

public static class Film
{
    [Serializable] class Prop { public string k; public float[] v; public string t; }
    [Serializable] class MatDef { public string name, shader; public bool noShadow, glass; public Prop[] props; }
    [Serializable] class ObjDef { public string mesh, mat, node; }
    [Serializable] class LightDef { public string type; public float[] d, c, c2, c3; public int n; public float spread, spec = 1; }
    [Serializable] class SceneDef { public string name; public string[] groups; public LightDef[] lights; public float[] bounds, sky, skyTop; public string env, back; public float envPower = 1, bounce; public float[] bounceColor; public int stars; }
    [Serializable] class World { public string[] meshes; public MatDef[] mats; public ObjDef[] objs; public SceneDef[] scenes; }
    [Serializable] class Job { public string cmd, world, anim, parts, output; public int from, to, width, height, samples; public float shutter = .5f; public int[] frames; public float exposure = 1; public bool raw; }

    class Item { public Mesh mesh; public Material mat; public int node; public bool shadow, glass; public string group; public Vector3 middle; }
    class Anim { public int frames, nodes, vecs; public string[] nodeNames, vecNames; public float[] data; public int stride; public float fps; }

    static readonly Dictionary<string, Mesh> meshes = new();
    static readonly Dictionary<string, Material> mats = new();
    static readonly Dictionary<string, Texture> textures = new();
    static readonly Dictionary<string, DateTime> stamps = new();
    static string root;

    public static void Run()
    {
        PlayerSettings.colorSpace = ColorSpace.Linear;
        root = Environment.GetEnvironmentVariable("FILM_ROOT");
        string jobs = Path.Combine(root, "jobs");
        File.WriteAllText(Path.Combine(jobs, "ready"), "");
        Debug.Log("FILM ready " + SystemInfo.graphicsDeviceName + " " + QualitySettings.activeColorSpace + " blend float " + SystemInfo.SupportsBlendingOnRenderTextureFormat(RenderTextureFormat.ARGBFloat));
        DateTime last = DateTime.Now;
        while ((DateTime.Now - last).TotalMinutes < 25)
        {
            string[] waiting = Directory.GetFiles(jobs, "*.json");
            Array.Sort(waiting);
            if (waiting.Length == 0) { System.Threading.Thread.Sleep(40); continue; }
            string file = waiting[0];
            string text = File.ReadAllText(file);
            File.Delete(file);
            string log;
            var watch = Stopwatch.StartNew();
            try
            {
                Job job = JsonUtility.FromJson<Job>(text);
                if (job.cmd == "quit") { File.WriteAllText(Path.ChangeExtension(file, ".done"), "bye"); EditorApplication.Exit(0); return; }
                log = Do(job);
            }
            catch (Exception e) { log = "ERROR " + e; }
            File.WriteAllText(Path.ChangeExtension(file, ".done"), log + $"\n{watch.Elapsed.TotalSeconds:0.0} s");
            last = DateTime.Now;
        }
        EditorApplication.Exit(0);
    }

    static string Do(Job job)
    {
        if (job.cmd == "shaders")
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport | ImportAssetOptions.ForceUpdate);
            var said = new StringBuilder();
            foreach (string guid in AssetDatabase.FindAssets("t:Shader", new[] { "Assets" }))
            {
                var shader = AssetDatabase.LoadAssetAtPath<Shader>(AssetDatabase.GUIDToAssetPath(guid));
                foreach (var m in ShaderUtil.GetShaderMessages(shader)) if (m.severity == UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error) said.AppendLine($"{shader.name}:{m.line} {m.file} {m.message}");
            }
            foreach (Material m in mats.Values) UnityEngine.Object.DestroyImmediate(m);
            mats.Clear();
            return "shaders " + said;
        }
        return Render(job);
    }

    // ---- reading ----

    static string Str(BinaryReader r) => Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));

    static float[] Floats(BinaryReader r, int n)
    {
        byte[] b = r.ReadBytes(n * 4);
        var f = new float[n];
        Buffer.BlockCopy(b, 0, f, 0, b.Length);
        return f;
    }

    static void LoadMeshes(string path)
    {
        DateTime stamp = File.GetLastWriteTime(path);
        if (stamps.TryGetValue(path, out DateTime known) && known == stamp) return;
        stamps[path] = stamp;
        using var r = new BinaryReader(File.OpenRead(path));
        int count = r.ReadInt32();
        for (int i = 0; i < count; i++)
        {
            string name = Str(r);
            int nv = r.ReadInt32(), ni = r.ReadInt32();
            float[] p = Floats(r, nv * 3), n = Floats(r, nv * 3), uv = Floats(r, nv * 2), ex = Floats(r, nv * 4);
            byte[] ib = r.ReadBytes(ni * 4);
            var idx = new int[ni];
            Buffer.BlockCopy(ib, 0, idx, 0, ib.Length);
            var P = new Vector3[nv]; var N = new Vector3[nv]; var U = new Vector2[nv]; var E = new Vector4[nv];
            for (int k = 0; k < nv; k++)
            {
                P[k] = new Vector3(p[k * 3], p[k * 3 + 1], p[k * 3 + 2]);
                N[k] = new Vector3(n[k * 3], n[k * 3 + 1], n[k * 3 + 2]);
                U[k] = new Vector2(uv[k * 2], uv[k * 2 + 1]);
                E[k] = new Vector4(ex[k * 4], ex[k * 4 + 1], ex[k * 4 + 2], ex[k * 4 + 3]);
            }
            if (!meshes.TryGetValue(name, out Mesh m)) meshes[name] = m = new Mesh { name = name, hideFlags = HideFlags.HideAndDontSave };
            m.Clear();
            m.indexFormat = IndexFormat.UInt32;
            m.vertices = P; m.normals = N; m.uv = U; m.SetUVs(1, E); m.triangles = idx;
            m.RecalculateBounds();
            m.UploadMeshData(false);
        }
    }

    static Texture Tex(string name)
    {
        // name.png is a colour, name.data.png is not. Changed files are read again
        string path = Path.Combine(root, "tex", name);
        DateTime stamp = File.GetLastWriteTime(path);
        if (textures.TryGetValue(name, out Texture had) && stamps.TryGetValue(path, out DateTime known) && known == stamp) return had;
        stamps[path] = stamp;
        if (had) UnityEngine.Object.DestroyImmediate(had);
        Texture2D t;
        if (name.EndsWith(".hdr.bin"))
        {
            using var r = new BinaryReader(File.OpenRead(path));
            int w = r.ReadInt32(), h = r.ReadInt32();
            t = new Texture2D(w, h, TextureFormat.RGBAHalf, true, true) { hideFlags = HideFlags.HideAndDontSave };
            float[] f = Floats(r, w * h * 4);
            var c = new Color[w * h];
            for (int i = 0; i < c.Length; i++) c[i] = new Color(f[i * 4], f[i * 4 + 1], f[i * 4 + 2], f[i * 4 + 3]);
            t.SetPixels(c);
            t.Apply(true);
        }
        else
        {
            t = new Texture2D(2, 2, TextureFormat.RGBA32, true, name.Contains(".data.")) { hideFlags = HideFlags.HideAndDontSave };
            t.LoadImage(File.ReadAllBytes(path));
        }
        t.wrapMode = name.Contains(".clamp.") ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
        t.filterMode = FilterMode.Trilinear;
        t.anisoLevel = 9;
        return textures[name] = t;
    }

    static Anim LoadAnim(string path)
    {
        using var r = new BinaryReader(File.OpenRead(path));
        var a = new Anim { fps = r.ReadSingle(), frames = r.ReadInt32(), nodes = r.ReadInt32(), vecs = r.ReadInt32() };
        a.nodeNames = new string[a.nodes]; a.vecNames = new string[a.vecs];
        for (int i = 0; i < a.nodes; i++) a.nodeNames[i] = Str(r);
        for (int i = 0; i < a.vecs; i++) a.vecNames[i] = Str(r);
        a.stride = a.nodes * 10 + a.vecs * 4;
        a.data = Floats(r, a.stride * a.frames);
        return a;
    }

    // ---- drawing ----

    static RenderTexture RT(int w, int h, int depth, RenderTextureFormat f, FilterMode filter = FilterMode.Bilinear)
    {
        var t = new RenderTexture(w, h, depth, f, RenderTextureReadWrite.Linear) { filterMode = filter, wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
        t.Create();
        return t;
    }

    static float Frac(float x) => x - Mathf.Floor(x);

    struct Light { public Vector3 dir, pos; public Vector3 color; public bool spot; public float spec, env, gap; public int group; }

    static string Render(Job job)
    {
        World world = JsonUtility.FromJson<World>(File.ReadAllText(Path.Combine(root, job.world)));
        foreach (string m in world.meshes) LoadMeshes(Path.Combine(root, m));
        Anim anim = LoadAnim(Path.Combine(root, job.anim));
        var nodeOf = new Dictionary<string, int>();
        for (int i = 0; i < anim.nodes; i++) nodeOf[anim.nodeNames[i]] = i;
        var vecOf = new Dictionary<string, int>();
        for (int i = 0; i < anim.vecs; i++) vecOf[anim.vecNames[i]] = i;

        var defs = new Dictionary<string, MatDef>();
        foreach (MatDef d in world.mats)
        {
            defs[d.name] = d;
            Shader shader = Shader.Find(d.shader);
            if (!shader) return "ERROR no shader " + d.shader;
            if (!mats.TryGetValue(d.name, out Material m) || !m || m.shader != shader) mats[d.name] = m = new Material(shader) { hideFlags = HideFlags.HideAndDontSave };
            foreach (Prop p in d.props)
            {
                if (!string.IsNullOrEmpty(p.t)) m.SetTexture(p.k, Tex(p.t));
                else if (p.v.Length == 1) m.SetFloat(p.k, p.v[0]);
                else m.SetVector(p.k, new Vector4(p.v[0], p.v[1], p.v[2], p.v.Length > 3 ? p.v[3] : 1));
            }
        }
        var items = new List<Item>();
        foreach (ObjDef o in world.objs)
        {
            if (!meshes.TryGetValue(o.mesh, out Mesh mesh)) return "ERROR no mesh " + o.mesh;
            if (!mats.TryGetValue(o.mat, out Material mat)) return "ERROR no material " + o.mat;
            int slash = o.node.IndexOf('/');
            string node = slash < 0 ? o.node : o.node.Substring(slash + 1);
            if (!nodeOf.TryGetValue(node, out int index) && node != "-") return "ERROR no node " + node;
            items.Add(new Item { mesh = mesh, mat = mat, node = node == "-" ? -1 : index, shadow = !defs[o.mat].noShadow, glass = defs[o.mat].glass, group = slash < 0 ? "" : o.node.Substring(0, slash), middle = mesh.bounds.center });
        }
        // Which numbers of the animation go to which material
        var sets = new List<(Material mat, int prop, int vec)>();
        for (int i = 0; i < anim.vecs; i++)
        {
            int colon = anim.vecNames[i].IndexOf(':');
            string who = anim.vecNames[i].Substring(0, colon), what = anim.vecNames[i].Substring(colon + 1);
            if (mats.TryGetValue(who, out Material m)) sets.Add((m, Shader.PropertyToID(what), i));
        }

        // Dots of smoke, tail and stars: pos3 size, color4 (premultiplied), velocity3 turn
        float[] dots = null; int[] first = null;
        if (!string.IsNullOrEmpty(job.parts) && File.Exists(Path.Combine(root, job.parts)))
        {
            using var r = new BinaryReader(File.OpenRead(Path.Combine(root, job.parts)));
            int n = r.ReadInt32();
            byte[] b = r.ReadBytes((n + 1) * 4);
            first = new int[n + 1];
            Buffer.BlockCopy(b, 0, first, 0, b.Length);
            dots = Floats(r, first[n] * 12);
        }

        int W = job.width, H = job.height, N = job.samples;
        const int ShadowSize = 4096;
        RenderTexture hdr = RT(W, H, 32, RenderTextureFormat.ARGBHalf), sum = RT(W, H, 0, RenderTextureFormat.ARGBFloat, FilterMode.Point), shadow = RT(ShadowSize, ShadowSize, 32, RenderTextureFormat.RFloat, FilterMode.Point);
        RenderTexture inset = RT(960, 720, 32, RenderTextureFormat.ARGBHalf), insetSum = RT(960, 720, 0, RenderTextureFormat.ARGBFloat);
        var ldr = RT(W, H, 0, RenderTextureFormat.ARGB32);
        var blooms = new RenderTexture[6];
        for (int i = 0; i < 6; i++) blooms[i] = RT(Mathf.Max(W >> (i + 1), 4), Mathf.Max(H >> (i + 1), 4), 0, RenderTextureFormat.ARGBHalf);
        var post = new Material(Shader.Find("Film/Post")) { hideFlags = HideFlags.HideAndDontSave };
        var dotMat = new Material(Shader.Find("Film/Dots")) { hideFlags = HideFlags.HideAndDontSave };
        var skyMat = new Material(Shader.Find("Film/Sky")) { hideFlags = HideFlags.HideAndDontSave };
        var read = new Texture2D(W, H, TextureFormat.RGB24, false, true);
        GraphicsBuffer dotBuffer = null;
        var cmd = new CommandBuffer { name = "film" };

        var frames = new List<int>();
        if (job.frames != null && job.frames.Length > 0) frames.AddRange(job.frames);
        else for (int f = job.from; f < job.to; f++) frames.Add(f);

        Process ff = null; Stream pipe = null;
        bool stills = job.output.Contains("%");
        if (!stills)
        {
            ff = new Process { StartInfo = new ProcessStartInfo("/opt/homebrew/bin/ffmpeg", $"-y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {anim.fps} -i - -vf vflip -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \"{job.output}\"") { RedirectStandardInput = true, UseShellExecute = false } };
            ff.Start();
            pipe = ff.StandardInput.BaseStream;
        }

        var said = new StringBuilder();
        int camP = vecOf["cam:pos"], camQ = vecOf["cam:rot"], camL = vecOf["cam:lens"], camS = vecOf["cam:scene"];
        int insP = vecOf.GetValueOrDefault("inset:pos", -1), insQ = vecOf.GetValueOrDefault("inset:rot", -1), insL = vecOf.GetValueOrDefault("inset:lens", -1);
        int lampP = vecOf.GetValueOrDefault("lamp:pos", -1), lampD = vecOf.GetValueOrDefault("lamp:dir", -1), lampC = vecOf.GetValueOrDefault("lamp:color", -1), mood = vecOf.GetValueOrDefault("light:scale", -1);
        float[] D = anim.data;
        var world2 = new Matrix4x4[anim.nodes];
        var hidden = new bool[anim.nodes];

        Vector4 Vec(int i, int a, int b, float x)
        {
            int p = a * anim.stride + anim.nodes * 10 + i * 4, q = b * anim.stride + anim.nodes * 10 + i * 4;
            return new Vector4(D[p] + (D[q] - D[p]) * x, D[p + 1] + (D[q + 1] - D[p + 1]) * x, D[p + 2] + (D[q + 2] - D[p + 2]) * x, D[p + 3] + (D[q + 3] - D[p + 3]) * x);
        }

        void Pose(int a, int b, float x)
        {
            for (int i = 0; i < anim.nodes; i++)
            {
                int p = a * anim.stride + i * 10, q = b * anim.stride + i * 10;
                var s = new Vector3(D[p + 7] + (D[q + 7] - D[p + 7]) * x, D[p + 8] + (D[q + 8] - D[p + 8]) * x, D[p + 9] + (D[q + 9] - D[p + 9]) * x);
                hidden[i] = D[p + 7] == 0;
                if (D[q + 7] == 0) s = new Vector3(D[p + 7], D[p + 8], D[p + 9]);
                float dot = D[p + 3] * D[q + 3] + D[p + 4] * D[q + 4] + D[p + 5] * D[q + 5] + D[p + 6] * D[q + 6], sign = dot < 0 ? -1 : 1;
                var r = new Quaternion(D[p + 3] + (D[q + 3] * sign - D[p + 3]) * x, D[p + 4] + (D[q + 4] * sign - D[p + 4]) * x, D[p + 5] + (D[q + 5] * sign - D[p + 5]) * x, D[p + 6] + (D[q + 6] * sign - D[p + 6]) * x);
                world2[i] = Matrix4x4.TRS(new Vector3(D[p] + (D[q] - D[p]) * x, D[p + 1] + (D[q + 1] - D[p + 1]) * x, D[p + 2] + (D[q + 2] - D[p + 2]) * x), Quaternion.Normalize(r), s);
            }
            foreach (var (mat, prop, vec) in sets) mat.SetVector(prop, Vec(vec, a, b, x));
        }

        List<Light> Lights(SceneDef scene, int n, bool lampOn = true)
        {
            var list = new List<Light>();
            int total = 0;
            foreach (LightDef d in scene.lights) if (lampOn || d.type != "lamp") total += d.n;
            for (int g = 0; g < scene.lights.Length; g++)
            {
                LightDef d = scene.lights[g];
                if (!lampOn && d.type == "lamp") continue;   // no pictures for a lamp that is off
                int k = Mathf.Max(1, Mathf.RoundToInt((float)n * d.n / total));
                for (int i = 0; i < k; i++)
                {
                    float u = Frac(.5f + i * .7548777f), v = (i + .5f) / k;
                    var l = new Light { group = g, spec = d.spec };
                    if (d.type == "dome")
                    {
                        // Even light from the half ball above, a bit past the horizon
                        float phi = u * Mathf.PI * 2, y = Mathf.Lerp(-.12f, 1, v);
                        l.env = 1f / k; l.gap = Mathf.Sqrt(2 * Mathf.PI / k) * .5f;
                        float s = Mathf.Sqrt(Mathf.Max(0, 1 - y * y));
                        l.dir = new Vector3(Mathf.Cos(phi) * s, y, Mathf.Sin(phi) * s);
                        // c = above, c2 = from the camera side, c3 = from behind the set
                        Vector3 side = Vector3.Lerp(V(d.c3), V(d.c2), -l.dir.z * .5f + .5f);
                        l.color = Vector3.Lerp(side, V(d.c), Mathf.Clamp01(y)) * 2 / k;
                    }
                    else
                    {
                        float a = u * Mathf.PI * 2, rr = Mathf.Sqrt(v) * d.spread;
                        l.spot = d.type == "lamp"; l.gap = d.spread * Mathf.Sqrt(Mathf.PI / k) * .62f;
                        l.pos = new Vector3(Mathf.Cos(a) * rr, Mathf.Sin(a) * rr, 0);
                        if (!l.spot)
                        {
                            Vector3 dir = V(d.d).normalized, x = Vector3.Cross(dir, Vector3.up).normalized, y = Vector3.Cross(x, dir);
                            l.dir = (dir + x * l.pos.x + y * l.pos.y).normalized;
                        }
                        l.color = V(d.c) / k;
                    }
                    list.Add(l);
                }
            }
            // Mix the order, so that no light stands for one moment
            var order = new List<Light>();
            for (int i = 0; i < list.Count; i++) order.Add(default);
            var keys = new float[list.Count]; var ids = new int[list.Count];
            for (int i = 0; i < keys.Length; i++) { keys[i] = Frac(i * .6180339f + .13f); ids[i] = i; }
            Array.Sort(keys, ids);
            for (int i = 0; i < ids.Length; i++) order[i] = list[ids[i]];
            return order;
        }

        void Draw(SceneDef scene, List<Light> lights, int a, int b, float x0, float blur, Vector4 cp, Vector4 cq, Vector4 cl, Vector4 cp2, Vector4 cq2, Vector4 cl2, RenderTexture target, RenderTexture total, int frame, float power)
        {
            int n = lights.Count, w = target.width, h = target.height;
            var groups = new HashSet<string>(scene.groups);
            var use = items.FindAll(i => groups.Contains(i.group));
            Texture env = Tex(scene.env);
            for (int s = 0; s < n; s++)
            {
                float x = x0 + blur * (s + .5f) / n;
                Pose(a, b, x);
                Light l = lights[s];
                // The camera, moved over its lens
                Vector4 p4 = Vector4.Lerp(cp, cp2, x), q4 = Vector4.Lerp(cq, Vector4.Dot(cq, cq2) < 0 ? -cq2 : cq2, x), l4 = Vector4.Lerp(cl, cl2, x);
                Vector3 pos = p4; Quaternion rot = Quaternion.Normalize(new Quaternion(q4.x, q4.y, q4.z, q4.w));
                float fov = l4.x, focus = l4.y, aperture = l4.z;
                float an = s * 2.399963f, ar = Mathf.Sqrt((s + .5f) / n) * aperture;
                Vector2 lens = new Vector2(Mathf.Cos(an), Mathf.Sin(an)) * ar;
                Vector2 jitter = new Vector2(Frac(s * .7548777f + .5f) - .5f, Frac(s * .5698403f + .5f) - .5f) * 1.15f;
                const float near = .03f, far = 400;
                float top = near * Mathf.Tan(fov * Mathf.Deg2Rad / 2), right = top * w / h;
                float sx = -lens.x * near / focus + jitter.x * 2 * right / w, sy = -lens.y * near / focus + jitter.y * 2 * top / h;
                Matrix4x4 proj = Matrix4x4.Frustum(-right + sx, right + sx, -top + sy, top + sy, near, far);
                Vector3 eye = pos + rot * new Vector3(lens.x, lens.y, 0);
                Matrix4x4 view = Matrix4x4.Scale(new Vector3(1, 1, -1)) * Matrix4x4.TRS(eye, rot, Vector3.one).inverse;

                // The light
                Vector3 middle = V(scene.bounds); float reach = scene.bounds[3];
                Vector3 scale = mood >= 0 ? (Vector3)Vec(mood, a, b, x) : Vector3.one;
                Vector3 color = l.color * n * power;
                Matrix4x4 lv, lp; Vector4 lightPos;
                if (l.spot)
                {
                    Vector3 at = Vec(lampP, a, b, x), to = ((Vector3)Vec(lampD, a, b, x)).normalized;
                    Vector3 sideways = Vector3.Cross(to, Vector3.up).normalized, up = Vector3.Cross(sideways, to);
                    at += sideways * l.pos.x + up * l.pos.y;
                    Vector4 lc = Vec(lampC, a, b, x);
                    color = Vector3.Scale(color, lc);
                    lv = Matrix4x4.Scale(new Vector3(1, 1, -1)) * Matrix4x4.TRS(at, Quaternion.LookRotation(to, Vector3.up), Vector3.one).inverse;
                    lp = Matrix4x4.Perspective(110, 1, .04f, 12);
                    lightPos = new Vector4(at.x, at.y, at.z, 1);
                    Shader.SetGlobalVector("_SpotDir", new Vector4(to.x, to.y, to.z, lc.w));
                }
                else
                {
                    color = Vector3.Scale(color, scale);
                    lv = Matrix4x4.Scale(new Vector3(1, 1, -1)) * Matrix4x4.TRS(middle + l.dir * reach * 2, Quaternion.LookRotation(-l.dir, Mathf.Abs(l.dir.y) > .98f ? Vector3.forward : Vector3.up), Vector3.one).inverse;
                    lp = Matrix4x4.Ortho(-reach, reach, -reach, reach, .01f, reach * 4);
                    lightPos = new Vector4(l.dir.x, l.dir.y, l.dir.z, 0);
                }
                cmd.Clear();
                cmd.SetGlobalVector("_LightPos", lightPos);
                cmd.SetGlobalVector("_LightColor", color);
                cmd.SetGlobalFloat("_LightSpec", l.spec);
                cmd.SetGlobalFloat("_LightEnv", l.env * n);
                cmd.SetGlobalMatrix("_ShadowVP", GL.GetGPUProjectionMatrix(lp, true) * lv);
                cmd.SetGlobalVector("_ShadowInfo", new Vector4(l.spot ? 0 : reach * 2 / ShadowSize, 1f / ShadowSize, l.gap, s));
                cmd.SetRenderTarget(shadow);
                cmd.ClearRenderTarget(true, true, new Color(1e4f, 0, 0, 0));
                cmd.SetViewProjectionMatrices(lv, lp);
                cmd.SetGlobalVector("_Eye", l.spot ? lightPos : (Vector4)(middle + l.dir * reach * 2));
                foreach (Item i in use) if (i.shadow && (i.node < 0 || !hidden[i.node])) cmd.DrawMesh(i.mesh, i.node < 0 ? Matrix4x4.identity : world2[i.node], i.mat, 0, 0);

                cmd.SetRenderTarget(target);
                cmd.SetGlobalTexture("_ShadowMap", shadow);
                cmd.SetGlobalTexture("_Env", env);
                cmd.SetGlobalVector("_EnvPower", new Vector4(scene.envPower * scale.x, scene.envPower * scale.y, scene.envPower * scale.z, power));
                Vector3 bounce = scene.bounceColor == null || scene.bounceColor.Length < 3 ? Vector3.zero : Vector3.Scale(V(scene.bounceColor), scale) * power;
                cmd.SetGlobalVector("_Bounce", bounce);
                cmd.SetGlobalVector("_Eye", eye);
                cmd.SetGlobalFloat("_Now", (frame + x) / anim.fps);
                cmd.ClearRenderTarget(true, true, Color.black);
                cmd.SetViewProjectionMatrices(view, proj);
                if (scene.sky != null && scene.sky.Length >= 3)
                {
                    skyMat.SetVector("_Low", V(scene.sky)); skyMat.SetVector("_High", V(scene.skyTop)); skyMat.SetFloat("_Stars", scene.stars);
                    skyMat.SetVector("_CamX", rot * Vector3.right * right / near); skyMat.SetVector("_CamY", rot * Vector3.up * top / near); skyMat.SetVector("_CamZ", rot * Vector3.forward);
                    skyMat.SetVector("_Jit", new Vector4(jitter.x / w, jitter.y / h, 0, 0));
                    if (!string.IsNullOrEmpty(scene.back)) { skyMat.SetTexture("_Back", Tex(scene.back)); skyMat.SetFloat("_HasBack", 1); } else skyMat.SetFloat("_HasBack", 0);
                    cmd.DrawProcedural(Matrix4x4.identity, skyMat, 0, MeshTopology.Triangles, 3);
                }
                foreach (Item i in use) if (!i.glass && (i.node < 0 || !hidden[i.node])) cmd.DrawMesh(i.mesh, i.node < 0 ? Matrix4x4.identity : world2[i.node], i.mat, 0, 1);
                var glass = use.FindAll(i => i.glass && (i.node < 0 || !hidden[i.node]));
                glass.Sort((p, q) => (((q.node < 0 ? q.middle : world2[q.node].MultiplyPoint(q.middle)) - eye).sqrMagnitude).CompareTo(((p.node < 0 ? p.middle : world2[p.node].MultiplyPoint(p.middle)) - eye).sqrMagnitude));
                foreach (Item i in glass) cmd.DrawMesh(i.mesh, i.node < 0 ? Matrix4x4.identity : world2[i.node], i.mat, 0, 1);
                if (dots != null && frame < first.Length - 1 && first[frame + 1] > first[frame] && dotBuffer != null)
                {
                    dotMat.SetBuffer("_Dots", dotBuffer);
                    dotMat.SetVector("_Right", rot * Vector3.right); dotMat.SetVector("_Up", rot * Vector3.up);
                    dotMat.SetFloat("_Later", x);
                    dotMat.SetFloat("_Power", 1);
                    cmd.DrawProcedural(Matrix4x4.identity, dotMat, 0, MeshTopology.Triangles, 6 * (first[frame + 1] - first[frame]));
                }
                cmd.SetGlobalTexture("_MainTex", target);
                cmd.SetGlobalFloat("_Weight", 1f / n);
                cmd.SetRenderTarget(total);
                if (s == 0) cmd.ClearRenderTarget(false, true, Color.clear);
                cmd.DrawProcedural(Matrix4x4.identity, post, 0, MeshTopology.Triangles, 3);
                Graphics.ExecuteCommandBuffer(cmd);
            }
        }

        foreach (int f0 in frames)
        {
            int f = Mathf.Clamp(f0, 0, anim.frames - 1), g = Mathf.Min(f + 1, anim.frames - 1);
            Vector4 sc = Vec(camS, f, f, 0), sc2 = Vec(camS, g, g, 0);
            bool cut = sc.x != sc2.x || sc.y != sc2.y;
            int b = cut ? f : g;
            SceneDef scene = world.scenes[(int)sc.x];
            if (dots != null)
            {
                int count = first[f + 1] - first[f];
                dotBuffer?.Release();
                dotBuffer = null;
                if (count > 0)
                {
                    dotBuffer = new GraphicsBuffer(GraphicsBuffer.Target.Structured, count, 48);
                    dotBuffer.SetData(dots, first[f] * 12, 0, count * 12);
                }
            }
            // What is on the television
            if (sc.z >= 1)
            {
                SceneDef second = world.scenes[(int)sc.z - 1];
                Draw(second, Lights(second, Mathf.Max(8, N / 2)), f, b, 0, job.shutter, Vec(insP, f, f, 0), Vec(insQ, f, f, 0), Vec(insL, f, f, 0), Vec(insP, b, b, 0), Vec(insQ, b, b, 0), Vec(insL, b, b, 0), inset, insetSum, f, 1);
                Shader.SetGlobalTexture("_Inset", insetSum);
            }
            else Shader.SetGlobalTexture("_Inset", Texture2D.blackTexture);
            bool lampOn = lampC >= 0 && (((Vector3)Vec(lampC, f, f, 0)).sqrMagnitude + ((Vector3)Vec(lampC, b, b, 0)).sqrMagnitude) > 1e-8f;
            Draw(scene, Lights(scene, N, lampOn), f, b, 0, job.shutter, Vec(camP, f, f, 0), Vec(camQ, f, f, 0), Vec(camL, f, f, 0), Vec(camP, b, b, 0), Vec(camQ, b, b, 0), Vec(camL, b, b, 0), hdr, sum, f, 1);

            // Glow, tone and grain
            cmd.Clear();
            cmd.SetGlobalTexture("_MainTex", sum);
            for (int i = 0; i < 6; i++)
            {
                cmd.SetGlobalVector("_Texel", new Vector4(1f / (i == 0 ? W : blooms[i - 1].width), 1f / (i == 0 ? H : blooms[i - 1].height), i == 0 ? 1 : 0, 0));
                cmd.SetRenderTarget(blooms[i]);
                cmd.DrawProcedural(Matrix4x4.identity, post, 1, MeshTopology.Triangles, 3);
                cmd.SetGlobalTexture("_MainTex", blooms[i]);
            }
            for (int i = 4; i >= 0; i--)
            {
                cmd.SetGlobalVector("_Texel", new Vector4(1f / blooms[i + 1].width, 1f / blooms[i + 1].height, 0, 0));
                cmd.SetGlobalTexture("_MainTex", blooms[i + 1]);
                cmd.SetRenderTarget(blooms[i]);
                cmd.DrawProcedural(Matrix4x4.identity, post, 2, MeshTopology.Triangles, 3);
            }
            cmd.SetGlobalTexture("_MainTex", sum);
            cmd.SetGlobalTexture("_Bloom", blooms[0]);
            cmd.SetGlobalVector("_Texel", new Vector4(1f / W, 1f / H, f, sc.w == 0 ? 1 : sc.w));
            cmd.SetGlobalFloat("_Exposure", job.exposure);
            cmd.SetRenderTarget(ldr);
            cmd.DrawProcedural(Matrix4x4.identity, post, 3, MeshTopology.Triangles, 3);
            Graphics.ExecuteCommandBuffer(cmd);
            RenderTexture.active = ldr;
            read.ReadPixels(new Rect(0, 0, W, H), 0, 0, false);
            RenderTexture.active = null;
            if (stills) { read.Apply(false); File.WriteAllBytes(job.output.Replace("%", f0.ToString("00000")), read.EncodeToJPG(93)); }
            else { byte[] raw = read.GetRawTextureData(); pipe.Write(raw, 0, raw.Length); }
        }
        if (ff != null) { pipe.Flush(); pipe.Close(); ff.WaitForExit(); said.Append("ffmpeg " + ff.ExitCode + " "); }
        dotBuffer?.Release();
        foreach (var t in new[] { hdr, sum, shadow, inset, insetSum, ldr }) { t.Release(); UnityEngine.Object.DestroyImmediate(t); }
        foreach (var t in blooms) { t.Release(); UnityEngine.Object.DestroyImmediate(t); }
        UnityEngine.Object.DestroyImmediate(post); UnityEngine.Object.DestroyImmediate(dotMat); UnityEngine.Object.DestroyImmediate(skyMat); UnityEngine.Object.DestroyImmediate(read);
        return said + $"{frames.Count} frames";
    }

    static Vector3 V(float[] a) => a == null || a.Length < 3 ? Vector3.zero : new Vector3(a[0], a[1], a[2]);
}
