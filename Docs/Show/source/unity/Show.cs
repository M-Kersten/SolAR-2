#if UNITY_EDITOR
using System; using System.Collections; using System.Collections.Generic; using System.Diagnostics; using System.Globalization; using System.IO; using System.Linq; using System.Reflection;
using Unity.Collections; using UnityEditor; using UnityEngine; using UnityEngine.Rendering; using UnityEngine.Rendering.Universal; using UnityEngine.UIElements;
using Debug = UnityEngine.Debug; using Object = UnityEngine.Object;

/// Films a TV show in the game. Reads files with one command per line from the folder SOLAR_SHOW, so a shot can change while Unity runs.
[DefaultExecutionOrder(-32000)]
public class Show : MonoBehaviour
{
    const int Fps = 30; const BindingFlags All = (BindingFlags)(-1);
    static string Out => Environment.GetEnvironmentVariable("SOLAR_SHOW") ?? "";
    PlayerRig _rig; DialogModel _talk; PlanetModel _planets; PlayerStateModel _state; FaderModel _fader; LandmarkModel _marks;
    Pose _frame = Pose.identity; Vector3 _pos, _at, _pos0, _at0, _pos1, _at1; float _fov = 45, _fov0, _fov1, _t0, _t1; Func<Vector3> _follow, _landing; bool _hasCam;
    readonly Dictionary<string, ShowActor> _actors = new(); readonly Dictionary<string, DialogItem> _lines = new(); float _voiceEnd; string _error; Pose _home; void Loose() { _hasCam = false; _follow = null; _rig.Camera.transform.localPosition = _home.position; _rig.Camera.transform.localRotation = _home.rotation; }
    static readonly HashSet<string> Hidden = new() { "RetrobotView", "RobotHandView", "SpokenWordsView", "SignpostView", "LandmarkRingsView", "LandmarkTagView", "HelpArrowView", "DrawnRingView", "PassportWristView", "PlanetTagView", "ComfortVignetteView" };

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Boot() { if (Out == "") return; Edition.IsDemo = false; Edition.OpensAllPlanets = true; PlayerPrefs.DeleteAll(); DontDestroyOnLoad(new GameObject("Show", typeof(Show), typeof(ShowCamera))); }
    void Awake() => Application.logMessageReceived += (m, s, t) => { if (t is LogType.Exception or LogType.Error or LogType.Assert) { _error = m; Debug.Log("SHOW ERROR " + m + " @ " + string.Join(" < ", s.Split('\n').Take(4))); } };
    static T One<T>() where T : Object => Object.FindObjectsByType<T>(FindObjectsInactive.Include).FirstOrDefault();
    static object Field(object o, string f) { for (var t = o.GetType(); t != null; t = t.BaseType) { var x = t.GetField(f, All); if (x != null) return x.GetValue(o); } throw new Exception("no field " + f); }
    static void Set(object o, string f, object v) { for (var t = o.GetType(); t != null; t = t.BaseType) { var x = t.GetField(f, All); if (x != null) { x.SetValue(o, v); return; } } throw new Exception("no field " + f); }
    static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
    Vector3 P(string[] a, int i) => _frame.position + _frame.rotation * new Vector3(F(a[i]), F(a[i + 1]), F(a[i + 2]));
    string L(Vector3 w) { var v = Quaternion.Inverse(_frame.rotation) * (w - _frame.position); return FormattableString.Invariant($"{v.x:F2} {v.y:F2} {v.z:F2}"); }

    IEnumerator Start()
    {
        Application.runInBackground = true; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; ShaderUtil.allowAsyncCompilation = false; Time.captureFramerate = Fps; EditorUtility.audioMasterMute = true; yield return null;
        _rig = One<PlayerRig>(); _talk = One<DialogModel>(); _planets = One<PlanetModel>(); _state = One<PlayerStateModel>(); _fader = One<FaderModel>(); _marks = One<LandmarkModel>(); ShowCamera.Eye = _rig.Camera; _home = new Pose(_rig.Camera.transform.localPosition, _rig.Camera.transform.localRotation);
        // Nobody in the game says anything by themselves: their lines go to a model that nobody listens to
        var nobody = new GameObject("Nobody").AddComponent<DialogModel>(); foreach (var f in typeof(DialogModel).GetFields()) f.SetValue(nobody, f.GetValue(_talk)); Set(One<DialogController>(), "_dialogModel", nobody);
        Set(One<VoiceView>(), "_volume", 0f); foreach (var p in (AudioSource[])Field(One<MusicView>(), "_players")) p.mute = true;
        foreach (var g in AssetDatabase.FindAssets("t:DialogItem")) { var d = AssetDatabase.LoadAssetAtPath<DialogItem>(AssetDatabase.GUIDToAssetPath(g)); if (d != null) _lines[d.name] = d; }
        Debug.Log($"SHOW ready, {_lines.Count} lines"); File.WriteAllText(Out + "/ready", "");
        var done = 0;
        while (true)
        {
            var file = $"{Out}/{done + 1:000}.txt"; if (!File.Exists(file)) { yield return null; continue; }
            done++; _error = null; var log = new List<string>();
            foreach (var raw in File.ReadAllLines(file))
            {
                var line = raw.Split('#')[0].Trim(); if (line == "") continue; var a = line.Split(' ', StringSplitOptions.RemoveEmptyEntries); IEnumerator run = null;
                try { run = Do(a, log); } catch (Exception e) { log.Add($"FAILED {line}: {e}"); }
                while (run != null) { object now; try { if (!run.MoveNext()) break; now = run.Current; } catch (Exception e) { log.Add($"FAILED {line}: {e}"); break; } yield return now; }
                if (_error != null) { log.Add($"ERROR at {line}: {_error}"); _error = null; }
            }
            File.WriteAllLines($"{Out}/{done:000}.log", log); File.WriteAllText($"{Out}/{done:000}.done", "");
        }
    }
    static IEnumerator Sleep(float s) { for (var end = Time.time + s; Time.time < end - .001f;) yield return null; }
    static IEnumerator Until(Func<bool> ok, float max) { for (var end = Time.time + max; !ok() && Time.time < end;) yield return null; }

    IEnumerator Do(string[] a, List<string> log)
    {
        switch (a[0])
        {
            case "wait": yield return Sleep(F(a[1])); break;
            case "voice": yield return Until(() => Time.time >= _voiceEnd + (a.Length > 1 ? F(a[1]) : 0), 60); break; // until the line is over
            case "lang": One<SettingsController>().SetLanguage(Enum.Parse<Language>(a[1])); yield return Sleep(.5f); break;
            case "frame": // the point that all coordinates are measured from
                if (a[1] == "kiosk") { var k = One<KioskView>().transform; _frame = new Pose(k.position, k.rotation); }
                else if (a[1] == "eyes") _frame = new Pose(_rig.Camera.transform.position, Quaternion.LookRotation(_rig.FlatForward));
                else { var o = Find(a[1]); _frame = new Pose(o.position, Quaternion.identity); }
                log.Add($"frame {_frame.position} yaw {_frame.rotation.eulerAngles.y:F0}"); break;
            case "cam": _follow = null; _pos = _pos0 = _pos1 = P(a, 1); _at = _at0 = _at1 = P(a, 4); _fov = _fov0 = _fov1 = F(a[7]); _t1 = 0; _hasCam = true; break;
            case "move": _follow = null; _pos0 = _pos; _at0 = _at; _fov0 = _fov; _pos1 = P(a, 1); _at1 = P(a, 4); _fov1 = F(a[7]); _t0 = Time.time; _t1 = Time.time + F(a[8]); break; // goes on while the next commands run
            case "flyto": { var o = Find(a[1]); var far = F(a[2]); _pos0 = _pos; _at0 = _at; _fov0 = _fov; _fov1 = F(a[3]); _t0 = Time.time; _t1 = Time.time + F(a[4]); var side = a.Length > 5 ? new Vector3(F(a[5]), F(a[6]), 0) * far : Vector3.zero; var from = _pos0; _follow = () => o.position; _landing = () => o.position + (from - o.position).normalized * far + side; } break;
            case "free": _hasCam = false; break;
            case "bell": One<KioskModel>().GetType(); { var k = One<KioskView>(); var g = (KioskGuideView)Field(k, "_guide"); g.JumpUp(); foreach (var c in new[] { "_card" }) ((Transform)Field(k, c)).gameObject.SetActive(false); } yield return Sleep(1.2f); break;
            case "guide": { var g = (KioskGuideView)Field(One<KioskView>(), "_guide"); if (a[1] == "down") g.JumpDown(); else if (a[1] == "up") g.JumpUp(); else if (a[1] == "look") { Set(g, "_thing", Find(a[2])); Set(g, "_lookUntil", Time.time + F(a[3])); } else g.Play(Enum.Parse<BotAnimation>("Do_" + a[1])); } break;
            case "say": Say(a, log); break;
            case "gone": Destroy(_actors[a[1]].gameObject); _actors.Remove(a[1]); break;
            case "actor": { var o = Instantiate(((KioskGuideView)Field(One<KioskView>(), "_guide")).gameObject); o.name = a[1]; o.SetActive(true); var act = o.AddComponent<ShowActor>(); act.Take(P(a, 2), F(a[5])); _actors[a[1]] = act; yield return null; act.Ready(); } break; // name x y z size
            case "face": { var act = _actors[a[1]]; if (a[2] == "cam") act.Goal = () => _rig.Camera.transform.position; else if (a.Length > 4) { var p = P(a, 2); act.Goal = () => p; } else { var o = Find(a[2]); act.Goal = () => o.position; } } break;
            case "walk": _actors[a[1]].Walk(P(a, 2), F(a[5])); break;
            case "anim": _actors[a[1]].Play(a[2]); break;
            case "mood": { var c = Object.FindObjectsByType<CharacterView>(FindObjectsInactive.Exclude).First(x => x.name.Contains(a[1])); c.Feel(a[2]); } break;
            case "hide": Hidden.Add(a[1]); break;
            case "show": Hidden.Remove(a[1]); break;
            case "off": Find(a[1]).gameObject.SetActive(false); break;
            case "on": Find(a[1]).gameObject.SetActive(true); break;
            case "studio": if (a[1] == "off") { Destroy(GameObject.Find("Studio")); break; } Studio(a[1]); break;
            case "home": Loose(); One<PlayerStateController>().BackToMainMenu(); yield return Until(() => _state.CurrentPlayerState == PlayerState.Intro && !_fader.IsFading, 8); yield return Sleep(1); break;
            case "still": foreach (var o in Object.FindObjectsByType<PlanetPosterView>(FindObjectsInactive.Include)) o.gameObject.SetActive(false); break;
            case "space": { var player = One<PlayerStateController>(); Loose(); if (_state.CurrentPlayerState == PlayerState.Intro) { player.RiseSun(); yield return Sleep(2.5f); } player.BackToSpace(); yield return Until(() => _state.CurrentPlayerState == PlayerState.Space && !_fader.IsFading, 6); yield return Sleep(1); } break;
            case "land": { Loose(); var name = Enum.Parse<PlanetName>(a[1]); var v = Object.FindObjectsByType<PlanetView>(FindObjectsInactive.Include).First(p => p.PlanetName == name); One<PlanetController>().Select(v); yield return Sleep(1); One<PlanetController>().Land(); yield return Until(() => _state.CurrentPlayerState == PlayerState.Surface && One<PlanetSurfaceView>() != null && _marks.All.Length > 0 && !_fader.IsFading, 60); foreach (var l in _marks.All) log.Add($"mark {l.Info.name} {l.Middle}"); } break;
            case "travel": { Loose(); var goal = _marks.All.First(l => l.Info.name == a[1]); _marks.GetType(); One<LandmarkController>().GetType(); Set(_marks, "<Invited>k__BackingField", goal); One<LandmarkController>().Travel(); yield return Until(() => _marks.Current != null && _marks.Current.Info.name == a[1] && !_fader.IsFading, 15); log.Add("at " + _marks.Current?.Info.name); } break;
            case "shot": yield return null; ShowCamera.Shoot($"{Out}/{a[1]}.jpg", _fov); yield return null; yield return null; break;
            case "roll": ShowCamera.Begin(Out, a[1]); Debug.Log("SHOW roll " + a[1]); break;
            case "cut": yield return null; ShowCamera.Finish(); break;
            case "find": foreach (var t in Object.FindObjectsByType<Transform>(FindObjectsInactive.Include).Where(t => t.name.Contains(a[1], StringComparison.OrdinalIgnoreCase)).Take(40)) log.Add($"{Path(t)} | {L(t.position)} | {(t.gameObject.activeInHierarchy ? "on" : "off")} {string.Join(",", t.GetComponents<Component>().Skip(1).Select(c => c.GetType().Name))}"); break;
            case "tree": foreach (var r in Find(a[1]).GetComponentsInChildren<Renderer>(false)) log.Add($"{Path(r.transform)} | mid {L(r.bounds.center)} size {r.bounds.size}"); break;
            case "seen": foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude).Where(r => r.enabled && !r.forceRenderingOff)) log.Add($"{Path(r.transform)} | mid {L(r.bounds.center)} size {r.bounds.size}"); break;
            case "lines": foreach (var d in _lines.Values.Where(d => (d.name + d.Text).Contains(a[1], StringComparison.OrdinalIgnoreCase))) log.Add($"{d.name} | {d.Text} | {d.Words} | {d.VoiceDuration:F2}"); break;
            case "speed": ShowCamera.Speed = F(a[1]); break;
            case "quit": EditorApplication.Exit(0); break;
            default: throw new Exception("what is " + a[0]);
        }
    }
    /// say WHO DIALOG [ANIMATION]: WHO is guide, an actor, or a part of the name of a mouth
    void Say(string[] a, List<string> log)
    {
        var part = a[2].Split(':'); var line = _lines["Dialog_" + part[0]]; if (part.Length > 1) { var n = Enum.Parse<PlanetName>(part[1]); line = line.About(n, n); } var g = One<KioskView>() != null ? (KioskGuideView)Field(One<KioskView>(), "_guide") : null;
        _actors.TryGetValue(a[1], out var act); var mouth = a[1] == "guide" ? g.Mouth : act != null ? act.Mouth : Object.FindObjectsByType<Mouth>(FindObjectsInactive.Exclude).First(m => m.name.Contains(a[1]) || m.Name.Contains(a[1]) || m.GetComponentInParent<CharacterView>()?.name.Contains(a[1]) == true);
        var said = Instantiate(line); said.name = line.name; if (a.Length > 3) said.Animation = Enum.Parse<BotAnimation>("Do_" + a[3]); _talk.StartTalking(said, mouth); if (act != null) act.Play(said.Animation.ToString()[3..]);
        _voiceEnd = Time.time + said.VoiceDuration; ShowCamera.Note($"{{\"t\":{(ShowCamera.Frames / (float)Fps).ToString("F3", CultureInfo.InvariantCulture)},\"who\":\"{a[1]}\",\"line\":\"{a[2]}\",\"clip\":\"{said.Voice?.name}\",\"d\":{said.VoiceDuration.ToString("F3", CultureInfo.InvariantCulture)},\"text\":\"{said.Words.Replace("\"", "'").Replace("\n", " ")}\"}}"); if (said.Voice == null) log.Add("NO VOICE " + a[2]);
    }
    static Transform Find(string name) => Object.FindObjectsByType<Transform>(FindObjectsInactive.Include).OrderByDescending(t => t.gameObject.activeInHierarchy).FirstOrDefault(t => t.name == name) ?? throw new Exception("nothing is called " + name);
    static string Path(Transform t) => t.parent == null ? t.name : Path(t.parent) + "/" + t.name;

    /// A floor and a round wall around the kiosk, with pictures from the stage folder
    void Studio(string wall)
    {
        Material Skin(string file) { var t = new Texture2D(2, 2, TextureFormat.RGB24, true); t.LoadImage(File.ReadAllBytes($"{Out}/{file}")); t.anisoLevel = 8; t.wrapMode = TextureWrapMode.Clamp; var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { mainTexture = t }; m.SetTexture("_BaseMap", t); m.SetFloat("_Cull", 0); return m; }
        var old = GameObject.Find("Studio"); if (old != null) Destroy(old); var root = new GameObject("Studio").transform; root.SetPositionAndRotation(new Vector3(_frame.position.x, _rig.FloorHeight, _frame.position.z), _frame.rotation);
        const float radius = 3.4f, height = 4.2f, half = 100; const int steps = 64; var verts = new List<Vector3>(); var uv = new List<Vector2>(); var tris = new List<int>();
        for (var i = 0; i <= steps; i++) { var yaw = Mathf.Lerp(-half, half, i / (float)steps) * Mathf.Deg2Rad; var d = new Vector3(Mathf.Sin(yaw), 0, Mathf.Cos(yaw)) * radius; verts.Add(d); verts.Add(d + Vector3.up * height); uv.Add(new Vector2(i / (float)steps, 0)); uv.Add(new Vector2(i / (float)steps, 1)); if (i < steps) { var v = i * 2; tris.AddRange(new[] { v, v + 1, v + 2, v + 2, v + 1, v + 3 }); } }
        var mesh = new Mesh(); mesh.SetVertices(verts); mesh.SetUVs(0, uv); mesh.SetTriangles(tris, 0); mesh.RecalculateBounds(); var w = new GameObject("Wall", typeof(MeshFilter), typeof(MeshRenderer)); w.transform.SetParent(root, false); w.GetComponent<MeshFilter>().mesh = mesh; w.GetComponent<MeshRenderer>().material = Skin(wall);
        var f = GameObject.CreatePrimitive(PrimitiveType.Quad); f.name = "Floor"; Destroy(f.GetComponent<Collider>()); f.transform.SetParent(root, false); f.transform.localRotation = Quaternion.Euler(90, 0, 0); f.transform.localScale = Vector3.one * 7.6f; f.transform.localPosition = Vector3.down * .004f; f.GetComponent<MeshRenderer>().material = Skin("floor.png");
    }

    void Update()
    {
        foreach (var name in Hidden) if (Kinds.TryGetValue(name, out var type) || Kinds.TryAdd(name, type = typeof(App).Assembly.GetType(name))) if (type != null) foreach (var c in Object.FindObjectsByType(type, FindObjectsInactive.Exclude)) foreach (var r in ((Component)c).GetComponentsInChildren<Renderer>()) r.forceRenderingOff = true;
        if (_rig == null || !_hasCam) return;
        if (_follow != null) { _pos1 = _landing(); _at1 = _follow(); } if (_t1 > 0) { var s = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(_t0, _t1, Time.time)); _pos = Vector3.Lerp(_pos0, _pos1, s); _at = Vector3.Lerp(_at0, _at1, s); _fov = Mathf.Lerp(_fov0, _fov1, s); }
        // Somebody holds this camera, so it is never quite still
        var t = Time.time; var sway = new Vector3(Mathf.PerlinNoise(t * .22f, 1) - .5f, Mathf.PerlinNoise(2, t * .25f) - .5f, 0) * .5f;
        _rig.Camera.transform.SetPositionAndRotation(_pos, Quaternion.LookRotation(_at - _pos) * Quaternion.Euler(sway.x * _fov / 45, sway.y * _fov / 45, 0)); ShowCamera.Fov = _fov;
    }
    static readonly Dictionary<string, Type> Kinds = new();
}

/// The guide of the kiosk on another stage. Stands on its feet, and turns to what it looks at
[DefaultExecutionOrder(-9)]
public class ShowActor : MonoBehaviour
{
    public Func<Vector3> Goal; public Mouth Mouth; Animator _animator; Transform _body; float _height, _size; Vector3 _place, _from; float _t0, _t1; Renderer _shade; static Material _ink;
    static object Field(object o, string f) => o.GetType().GetField(f, BindingFlags.NonPublic | BindingFlags.Instance).GetValue(o);
    public void Take(Vector3 at, float size) { _place = at; _size = size; var g = GetComponent<KioskGuideView>(); g.enabled = false; Mouth = g.Mouth; _animator = (Animator)Field(g, "_animator"); _body = (Transform)Field(g, "_body"); _height = (float)Field(g, "_bodyHeight"); _shade = Instantiate((Renderer)Field(g, "_shade")); transform.position = at; transform.localScale = Vector3.one * size; }
    public void Ready() { _animator.SetFloat("Motion_X", 0); _animator.SetFloat("Motion_Y", 0); _shade.enabled = true; if (_ink == null) _ink = new Material(_shade.sharedMaterial) { hideFlags = HideFlags.HideAndDontSave }; _shade.sharedMaterial = new Material(_ink); _shade.sharedMaterial.SetFloat("_Strength", .9f); _shade.transform.SetParent(null, true); _shade.transform.localScale = Vector3.one * (.24f * _size); var o = GetComponent<Collider>(); if (o != null) o.enabled = false; }
    public void Play(string trigger) => _animator.SetTrigger("Do_" + trigger);
    public void Walk(Vector3 to, float duration) { _from = _place; _place = to; _t0 = Time.time; _t1 = Time.time + duration; }
    void Update() { var s = _t1 > 0 ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(_t0, _t1, Time.time)) : 1; transform.position = _t1 > 0 ? Vector3.Lerp(_from, _place, s) : _place; if (Goal == null) return; var to = Vector3.ProjectOnPlane(Goal() - transform.position, Vector3.up); if (to.sqrMagnitude > .0001f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(to), 1 - Mathf.Exp(-5 * Time.deltaTime)); }
    void OnDestroy() { if (_shade != null) Destroy(_shade.gameObject); }
    void LateUpdate() { if (_body == null) return; if (_shade != null) _shade.transform.position = transform.position + Vector3.up * .012f; var lift = _body.position.y - transform.position.y - _height * _size; _animator.transform.position -= Vector3.up * lift; }
}

[DefaultExecutionOrder(32000)]
public class ShowCamera : MonoBehaviour
{
    static readonly int W = int.TryParse(Environment.GetEnvironmentVariable("SHOW_WIDTH"), out var w) ? w : 1920; static int H => W * 9 / 16; const int Fps = 30;
    public static Camera Eye; public static float Fov = 45, Speed = 1; public static int Frames; static bool _on; static Process _movie; static FileStream _sound; static StreamWriter _notes; static RenderTexture _rt, _tiny; static Texture2D _tex; static readonly Stopwatch Watch = Stopwatch.StartNew(); static double _next; static byte[] _bytes, _wave; static string _shot; static float _shotFov;
    static readonly MethodInfo BeforeRender = typeof(Application).GetMethod("InvokeOnBeforeRender", (BindingFlags)(-1)); static readonly Type Ui = typeof(UIDocument).Assembly.GetType("UnityEngine.UIElements.UIElementsRuntimeUtility"); static readonly MethodInfo Repaint = Ui.GetMethod("RepaintPanels", (BindingFlags)(-1)), Offscreen = Ui.GetMethod("RenderOffscreenPanels", (BindingFlags)(-1));
    public static void Begin(string folder, string clip)
    {
        _movie = Process.Start(new ProcessStartInfo("/opt/homebrew/bin/ffmpeg", $"-y -hide_banner -loglevel error -f rawvideo -pix_fmt rgba -s {W}x{H} -r {Fps} -i - -vf vflip -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p \"{folder}/{clip}.mp4\"") { RedirectStandardInput = true, UseShellExecute = false }); _sound = File.Create($"{folder}/{clip}.f32"); _notes = new StreamWriter($"{folder}/{clip}.jsonl");
        Frames = 0; AudioRenderer.Start(); EditorUtility.audioMasterMute = false; _on = true;
    }
    public static void Note(string what) { if (_on) _notes.WriteLine(what); }
    public static void Finish() { if (!_on) return; _on = false; EditorUtility.audioMasterMute = true; AudioRenderer.Stop(); _movie.StandardInput.BaseStream.Flush(); _movie.StandardInput.Close(); _movie.WaitForExit(); _sound.Close(); _notes.Close(); Debug.Log($"SHOW clip: {Frames} frames"); }
    public static void Shoot(string file, float fov) { _shot = file; _shotFov = fov; }
    static RenderTexture Make() => new(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
    static void Draw(float fov) { if (_rt == null) { _rt = Make(); _tex = new Texture2D(W, H, TextureFormat.RGBA32, false); } var old = Eye.fieldOfView; Eye.fieldOfView = fov; RenderPipeline.SubmitRenderRequest(Eye, new UniversalRenderPipeline.SingleCameraRequest { destination = _rt }); Eye.fieldOfView = old; RenderTexture.active = _rt; _tex.ReadPixels(new Rect(0, 0, W, H), 0, 0, false); RenderTexture.active = null; }
    void LateUpdate()
    {
        Repaint.Invoke(null, new object[] { false }); if (Offscreen != null && Time.frameCount < 30) Offscreen.Invoke(null, null); if (Eye == null) return; BeforeRender.Invoke(null, null);
        if (_shot != null) { Draw(_shotFov); var c = new Texture2D(W, H, TextureFormat.RGB24, false); c.SetPixels32(_tex.GetPixels32()); File.WriteAllBytes(_shot, c.EncodeToJPG(88)); Destroy(c); _shot = null; }
        else if (_on)
        {
            Draw(Fov); var data = _tex.GetRawTextureData<byte>(); _bytes ??= new byte[data.Length]; data.CopyTo(_bytes); _movie.StandardInput.BaseStream.Write(_bytes, 0, _bytes.Length);
            var n = AudioRenderer.GetSampleCountForCaptureFrame() * 2; if (n > 0) { using var wave = new NativeArray<float>(n, Allocator.Temp); AudioRenderer.Render(wave); _wave = wave.Reinterpret<byte>(4).ToArray(); _sound.Write(_wave, 0, _wave.Length); } Frames++;
        }
        else { if (_tiny == null) _tiny = new RenderTexture(64, 64, 24); RenderPipeline.SubmitRenderRequest(Eye, new UniversalRenderPipeline.SingleCameraRequest { destination = _tiny }); }
        var now = Watch.Elapsed.TotalSeconds; if (_next > now) System.Threading.Thread.Sleep((int)((_next - now) * 1000)); _next = Math.Max(_next, now) + 1.0 / Fps / (_on ? 1 : Speed);
    }
}
#endif
