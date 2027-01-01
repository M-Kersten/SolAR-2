#if UNITY_EDITOR
using System; using System.Collections.Generic; using System.Globalization; using System.IO; using System.Linq; using System.Text; using UnityEditor; using UnityEngine; using UnityEngine.Rendering; using Object = UnityEngine.Object;
/// Five places in the distance on Mercury: the double sunrise, the great cliff, the hollows, the black wall and the crash site. Can run again: it replaces its own objects.
/// SOLAR_READY = folder with lines.json (make_lines.py), Shapes_*.bin (ready_places.py) and lights.txt (light_of_places.py)
public static class BuildMercuryPlaces
{
    const string Prefab = "Assets/Resources/Places/Mercury.prefab", Tex = "Assets/Art/Places/Textures/", Models = "Assets/Art/Places/Models/", Mats = "Assets/Art/Places/Materials/", Own = "Assets/Art/Minigames/MercurySights/", Talk = "Assets/Settings/Dialogs/";
    const float Eyes = 1.45f, Shade = .07f; static Transform _root, _crater, _venus, _mars; static Script _script; static Dictionary<string, LandmarkInfo> _infos; static Dictionary<string, float[]> _lights;
    static string Ready(string file) => Path.Combine(Environment.GetEnvironmentVariable("SOLAR_READY") ?? throw new Exception("SOLAR_READY is empty"), file);
    static T Load<T>(string path) where T : Object { var a = AssetDatabase.LoadAssetAtPath<T>(path); if (a == null) throw new Exception("missing " + path); return a; }
    static Vector3 At(float yaw, float pitch, float far) => Quaternion.Euler(-pitch, yaw, 0) * Vector3.forward * far;

    [Serializable] class Script { public string Doodle; public Place[] Places; public Line[] Lines; }
    [Serializable] class Place { public string Name, Title, Ask, Tell; }
    [Serializable] class Line { public string Name, Text; public int Animation; }

    public static void Run()
    {
        try
        {
            _script = JsonUtility.FromJson<Script>(File.ReadAllText(Ready("lines.json"))); _infos = new();
            _lights = File.ReadAllLines(Ready("lights.txt")).Select(l => l.Split(' ')).ToDictionary(p => p[0], p => p.Skip(1).Select(v => float.Parse(v, CultureInfo.InvariantCulture)).ToArray());
            Words(); Pictures();
            var (root, venus, mars) = (PrefabUtility.LoadPrefabContents(Prefab), PrefabUtility.LoadPrefabContents("Assets/Resources/Places/Venus.prefab"), PrefabUtility.LoadPrefabContents("Assets/Resources/Places/Mars.prefab")); (_root, _venus, _mars) = (root.transform, venus.transform, mars.transform); _crater = _root.Find("Crater");
            Suns();
            Cliff(Spot("Cliff", -116)); Hollows(Spot("Hollows", -138)); Pencil(Spot("Pencil", -128)); Messenger(Spot("Messenger", -90)); Sunrise(Spot("Sunrise", 9)); WhiteSpot(); Ways();
            Set(_root.GetComponent<PaintedWalkView>(), ("_spots", new[] { "Landing", "Crater" }.Concat(_script.Places.Select(p => p.Name)).Select(n => (Object)_root.Find(n).GetComponent<PaintedSpot>()).ToArray()));
            var sights = _root.GetComponent<SightsView>(); if (sights == null) sights = root.AddComponent<SightsView>(); Set(sights, ("_game", Load<MinigameInfo>("Assets/Settings/Minigames/PaintFlake.asset")));
            foreach (var part in _root.GetComponentsInChildren<Component>(true)) if (part == null) throw new Exception("a script is missing");
            PrefabUtility.SaveAsPrefabAsset(root, Prefab); foreach (var g in new[] { root, venus, mars }) PrefabUtility.UnloadPrefabContents(g);
            var planet = Load<PlanetInfo>("Assets/Settings/Planets/Mercury.asset"); var data = new SerializedObject(planet); var stops = data.FindProperty("Stops"); var all = Enumerable.Range(0, stops.arraySize).Select(i => stops.GetArrayElementAtIndex(i).objectReferenceValue).Concat(_script.Places.Select(p => (Object)_infos[p.Name])).Distinct().ToArray(); Set(planet, ("Stops", all));
            AssetDatabase.SaveAssets(); Outside(); Debug.Log("PLAY DONE failed=0 mercury places"); EditorApplication.Exit(0);
        }
        catch (Exception e) { Debug.Log("PLAY FAIL " + e.ToString().Replace("\n", " < ")); EditorApplication.Exit(3); }
    }

    // --- Words ----------------------------------------------------------------------------------------------------------
    static DialogItem Dialog(string path, string text, int animation)
    {
        var d = AssetDatabase.LoadAssetAtPath<DialogItem>(path); if (d == null) { d = ScriptableObject.CreateInstance<DialogItem>(); AssetDatabase.CreateAsset(d, path); }
        // A voice that says something else is not its voice any more
        if (d.Text != text) d.Sound = null; d.Text = text; d.Animation = (BotAnimation)animation; EditorUtility.SetDirty(d); return d;
    }
    static void Words()
    {
        foreach (var p in _script.Places)
        {
            var path = $"Assets/Settings/Landmarks/Mercury_{p.Name}.asset"; var info = AssetDatabase.LoadAssetAtPath<LandmarkInfo>(path); if (info == null) { info = ScriptableObject.CreateInstance<LandmarkInfo>(); AssetDatabase.CreateAsset(info, path); }
            Set(info, ("Name", p.Title), ("InvitationDialog", Dialog($"{Talk}Dialog_Mercury_{p.Name}_Invitation.asset", p.Ask, 6)), ("WelcomeDialog", Dialog($"{Talk}Dialog_Mercury_{p.Name}_Welcome.asset", p.Tell, 11)), ("PaintedStop", ""), ("Climb", 0f), ("IsDetour", true)); _infos[p.Name] = info;
        }
        var game = new SerializedObject(Load<MinigameInfo>("Assets/Settings/Minigames/PaintFlake.asset")); var lines = game.FindProperty("Lines");
        foreach (var l in _script.Lines)
        {
            var at = Enumerable.Range(0, lines.arraySize).Select(i => lines.GetArrayElementAtIndex(i)).FirstOrDefault(e => e.FindPropertyRelative("Name").stringValue == l.Name);
            if (at == null) { lines.arraySize++; at = lines.GetArrayElementAtIndex(lines.arraySize - 1); }
            at.FindPropertyRelative("Name").stringValue = l.Name; at.FindPropertyRelative("Dialog").objectReferenceValue = Dialog($"{Talk}PaintFlake/Dialog_PaintFlake_{l.Name}.asset", l.Text, l.Animation); at.FindPropertyRelative("AsksForStamp").boolValue = false; at.FindPropertyRelative("IsAnswer").boolValue = false;
        }
        game.ApplyModifiedPropertiesWithoutUndo(); Debug.Log($"PLAY {_script.Lines.Length} lines, the game has {lines.arraySize} now");
    }

    // --- Pictures and materials -----------------------------------------------------------------------------------------
    static void Numbers(string path, bool readable, TextureImporterFormat android, int most, TextureWrapMode aside)
    {
        var i = (TextureImporter)AssetImporter.GetAtPath(path); if (i == null) throw new Exception("no picture " + path);
        i.textureType = TextureImporterType.Default; i.sRGBTexture = false; i.mipmapEnabled = false; i.isReadable = readable; i.npotScale = TextureImporterNPOTScale.None; i.filterMode = FilterMode.Bilinear; i.wrapModeU = aside; i.wrapModeV = TextureWrapMode.Clamp; i.alphaSource = android == TextureImporterFormat.RGBA32 ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; i.alphaIsTransparency = false; i.maxTextureSize = most; i.textureCompression = readable ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
        i.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = most, format = android, compressionQuality = 100 }); i.SaveAndReimport();
    }
    static void Pictures()
    {
        // The edge between the land and the sky has to stay sharp, and there the numbers jump
        foreach (var layer in new[] { "Far", "Near" }) Numbers($"{Tex}Mercury_Sunrise_{layer}_Morning.png", false, TextureImporterFormat.ASTC_4x4, 4096, TextureWrapMode.Repeat);
        Numbers(Own + "Hollow_Patch.png", true, TextureImporterFormat.RGBA32, 512, TextureWrapMode.Clamp); Numbers(Own + "CrashPlain_Sunny.png", false, TextureImporterFormat.R8, 512, TextureWrapMode.Clamp);
    }
    static Material Skin(string path, string shader, Action<Material> set)
    {
        var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (m == null) { m = new Material(Shader.Find(shader) ?? throw new Exception("no shader " + shader)); AssetDatabase.CreateAsset(m, path); }
        m.shader = Shader.Find(shader); set(m); EditorUtility.SetDirty(m); return m;
    }
    static void Switch(Material m, string number, string keyword, bool on) { m.SetFloat(number, on ? 1 : 0); if (on) m.EnableKeyword(keyword); else m.DisableKeyword(keyword); }
    static Texture2D Picture(string name) => Load<Texture2D>(Tex + name);
    static void Morning(Material m, string spot, string layer) { var on = spot == "Sunrise"; Switch(m, "_HasSunrise", "_SUNRISE", on); if (on) m.SetTexture("_Morning", Picture($"Mercury_Sunrise_{layer}_Morning.png")); }

    // --- Shapes ---------------------------------------------------------------------------------------------------------
    static Mesh Keep(Mesh mesh, string path)
    {
        mesh.name = Path.GetFileNameWithoutExtension(path); var old = AssetDatabase.LoadAssetAtPath<Mesh>(path); if (old == null) { AssetDatabase.CreateAsset(mesh, path); return mesh; }
        EditorUtility.CopySerialized(mesh, old); EditorUtility.SetDirty(old); return old;
    }
    /// The meshes that ready_places.py wrote for a place
    static Dictionary<string, Mesh> Shapes(string spot)
    {
        var made = new Dictionary<string, Mesh>(); using var r = new BinaryReader(File.OpenRead(Ready($"Shapes_{spot}.bin")));
        for (var parts = r.ReadInt32(); parts > 0; parts--)
        {
            var (letters, points, corners) = (r.ReadInt32(), r.ReadInt32(), r.ReadInt32()); var name = Encoding.UTF8.GetString(r.ReadBytes(letters)); var (p, uv, f) = (new Vector3[points], new Vector2[points], new int[corners]);
            for (var i = 0; i < points; i++) p[i] = new(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); for (var i = 0; i < points; i++) uv[i] = new(r.ReadSingle(), r.ReadSingle()); for (var i = 0; i < corners; i++) f[i] = r.ReadInt32();
            var mesh = new Mesh { indexFormat = points > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; mesh.SetVertices(p); mesh.SetUVs(0, uv); mesh.SetTriangles(f, 0); mesh.RecalculateBounds(); made[name] = mesh;
        }
        return made;
    }
    static Mesh Part(string model, string name) => AssetDatabase.LoadAllAssetsAtPath(model).OfType<Mesh>().FirstOrDefault(m => m.name == name) ?? throw new Exception($"{model} has no {name}, only {string.Join(", ", AssetDatabase.LoadAllAssetsAtPath(model).OfType<Mesh>().Select(m => m.name))}");
    /// Ribbons that start inside a ball and go away from its middle. SolAR/Vapor Jets gives them their length and their width
    static Mesh Jets(int count, float radius)
    {
        const int parts = 7; var (p, n, uv, own, f) = (new List<Vector3>(), new List<Vector3>(), new List<Vector2>(), new List<Vector2>(), new List<int>()); var dice = new System.Random(5); float Chance(float from, float to) => from + (to - from) * (float)dice.NextDouble();
        for (var i = 0; i < count; i++)
        {
            var y = 1 - 2 * (i + .5f) / count; var around = i * 2.39996f + Chance(-.3f, .3f); var way = new Vector3(Mathf.Sqrt(1 - y * y) * Mathf.Cos(around), y, Mathf.Sqrt(1 - y * y) * Mathf.Sin(around)); var tilted = (way + new Vector3(Chance(-.3f, .3f), Chance(-.2f, .4f), Chance(-.3f, .3f))).normalized; var jet = new Vector2((i + .5f) / count, Chance(.6f, 1));
            for (var j = 0; j <= parts; j++) for (var side = -1; side <= 1; side += 2) { p.Add(way * radius); n.Add(tilted); uv.Add(new(side, Mathf.Pow((float)j / parts, 1.4f))); own.Add(jet); }
            for (var j = 0; j < parts; j++) { var at = i * (parts + 1) * 2 + j * 2; f.AddRange(new[] { at, at + 1, at + 2, at + 2, at + 1, at + 3 }); }
        }
        var mesh = new Mesh(); mesh.SetVertices(p); mesh.SetNormals(n); mesh.SetUVs(0, uv); mesh.SetUVs(1, own); mesh.SetTriangles(f, 0); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * .56f); return mesh;
    }
    static Transform Group(Transform parent, string name, Vector3 at = default, Quaternion? turn = null) { var g = new GameObject(name) { layer = parent.gameObject.layer }; g.transform.SetParent(parent, false); g.transform.SetLocalPositionAndRotation(at, turn ?? Quaternion.identity); return g.transform; }
    /// The models of the lunch box and the black stone have their front at +Z. In the game that is where things look away from the player
    static readonly Quaternion FrontToPlayer = Quaternion.Euler(0, 180, 0);
    static MeshRenderer Thing(Transform parent, string name, Mesh mesh, Material skin, bool shadow = false, Vector3 at = default, Quaternion? turn = null)
    {
        var t = Group(parent, name, at, turn); t.gameObject.AddComponent<MeshFilter>().sharedMesh = mesh; var r = t.gameObject.AddComponent<MeshRenderer>(); r.sharedMaterial = skin; Plain(r, shadow); return r;
    }
    static void Plain(Renderer r, bool shadow) { r.shadowCastingMode = shadow ? ShadowCastingMode.On : ShadowCastingMode.Off; r.receiveShadows = shadow; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.allowOcclusionWhenDynamic = false; }

    // --- A place --------------------------------------------------------------------------------------------------------
    /// The places have the Sun in different directions, so each of them gets its own
    static void Suns()
    {
        var sun = _root.Find("Sun"); if (sun == null) return; var changed = 0;
        foreach (var name in new[] { "Landing", "Crater" })
        {
            var spot = _root.Find(name); var own = Object.Instantiate(sun.gameObject, spot, false); own.name = "Sun"; var (from, to) = (sun.GetComponent<Light>(), own.GetComponent<Light>());
            foreach (var part in spot.GetComponentsInChildren<MonoBehaviour>(true))
            {
                var data = new SerializedObject(part); var p = data.GetIterator(); while (p.NextVisible(true)) if (p.propertyType == SerializedPropertyType.ObjectReference && (p.objectReferenceValue == from || p.objectReferenceValue == sun || p.objectReferenceValue == sun.gameObject)) { p.objectReferenceValue = p.objectReferenceValue is Light ? to : p.objectReferenceValue is Transform ? own.transform : own; changed++; }
                data.ApplyModifiedPropertiesWithoutUndo();
            }
        }
        foreach (var part in _root.GetComponentsInChildren<MonoBehaviour>(true)) { var p = new SerializedObject(part).GetIterator(); while (p.NextVisible(true)) if (p.propertyType == SerializedPropertyType.ObjectReference && p.objectReferenceValue != null && (p.objectReferenceValue == sun.GetComponent<Light>() || p.objectReferenceValue == sun)) throw new Exception($"{part.name} still needs the old sun"); }
        Object.DestroyImmediate(sun.gameObject); Debug.Log($"PLAY every place has its own sun, {changed} things follow it");
    }
    static T Copy<T>(Transform from, Transform to, string name) where T : Component { var c = Object.Instantiate(from.gameObject, to, false); c.name = name; return c.GetComponent<T>(); }
    static Transform Spot(string name, float sun)
    {
        var old = _root.Find(name); if (old != null) Object.DestroyImmediate(old.gameObject);
        var spot = Group(_root, name); var painting = Group(spot, "Painting", Vector3.up * Eyes); var model = $"{Models}Mercury_{name}.fbx";
        var ground = Skin($"{Mats}Mercury_{name}_Ground.mat", "SolAR/Painted Ground", m => { m.SetTexture("_Painting", Picture($"Mercury_{name}_Far.jpg")); m.SetColor("_Shade", new Color(Shade, Shade, Shade)); Switch(m, "_HasOpposition", "_OPPOSITION", name != "Sunrise"); Morning(m, name, "Far"); });
        var near = Skin($"{Mats}Mercury_{name}_Near.mat", "SolAR/Painted", m => { m.SetTexture("_Painting", Picture($"Mercury_{name}_Near.jpg")); Morning(m, name, "Near"); });
        var sky = Skin($"{Mats}Mercury_{name}_Sky.mat", "SolAR/Painted Sky", m => { m.SetTexture("_Painting", Picture($"Mercury_{name}_Far.jpg")); Morning(m, name, "Far"); });
        foreach (var (part, skin) in new[] { ("GroundLow", ground), ("Near", near) }) { var r = Copy<MeshRenderer>(_crater.Find("Painting/" + part), painting, part); r.sharedMaterial = skin; r.GetComponent<MeshFilter>().sharedMesh = Part(model, part); }
        if (!Rims.Hang(painting.Find("GroundLow"), sky)) throw new Exception("no rim in " + model);
        if (AssetDatabase.LoadAllAssetsAtPath(model).OfType<Mesh>().Any(m => m.name == "Tables"))
        {
            // What the player puts something on. It is painted like a stone, but a real shadow falls on it
            var skin = Skin($"{Mats}Mercury_{name}_Tables.mat", "SolAR/Painted Ground", m => { var light = name == "Pencil" ? .4f : .14f; m.SetTexture("_Painting", Picture($"Mercury_{name}_Near.jpg")); m.SetColor("_Shade", new Color(light, light, light)); });
            var t = Copy<MeshRenderer>(painting.Find("GroundLow"), painting, "Tables"); t.sharedMaterial = skin; t.GetComponent<MeshFilter>().sharedMesh = Part(model, "Tables");
        }
        var own = Copy<Light>(_root.Find("Landing/Sun"), spot, "Sun"); own.transform.localRotation = Quaternion.LookRotation(-At(sun, name == "Sunrise" ? 8 : 15, 1));
        if (name != "Sunrise") Copy<PlayerShadowView>(_mars.Find("PlayerShadow"), spot, "PlayerShadow").GetComponentsInChildren<Renderer>(true).ToList().ForEach(r => r.sharedMaterial = Load<Material>(Mats + "Mercury_Stone.mat"));
        var dust = Copy<LandingDustView>(_crater.Find("LandingDust"), spot, "LandingDust"); if (name == "Sunrise") dust.GetComponent<Renderer>().sharedMaterial = Skin(Mats + "Mercury_Sunrise_LandingDust.mat", "SolAR/Landing Dust", m => { m.CopyPropertiesFromMaterial(Load<Material>(Mats + "Mercury_LandingDust.mat")); foreach (var c in new[] { "_Color", "_GrainColor" }) m.SetColor(c, new Color(.050f, .058f, .070f)); });
        var marks = Group(spot, "Landmarks"); Group(marks, "Sight", new Vector3(0, 1, 3.6f)); var here = Mark(marks, "Here", _infos[name], new Vector3(0, .5f, 1.5f), 1, marks.Find("Sight"));
        var view = spot.gameObject.AddComponent<PaintedSpot>(); Set(view, ("Name", name), ("Landmark", here), ("Painting", painting), ("Sky", sky), ("PainterHeight", Eyes)); Around(view, "LightAround", $"Mercury_{name}_Far.jpg");
        // Switched on, as on Venus. Everything wakes up when the planet loads, and then only the place where the player is stays on. SightsView also tidies up places where nobody has been
        long Count(string part) { var t = painting.Find(part); return t == null ? 0 : t.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0) / 3; }
        Debug.Log($"PLAY {name}: ground {Count("GroundLow"):N0}, near {Count("Near"):N0}, rim {Count("Rim"):N0}, tables {Count("Tables"):N0} triangles"); return spot;
    }
    static void Around(Object view, string field, string picture)
    {
        var v = _lights[picture]; Light_(view, field, new Vector3(v[0], v[1], v[2]), Of(0), Of(1), Of(2)); Vector3 Of(int c) => new(v[3 + c], v[6 + c], v[9 + c]);
    }
    static void Light_(Object view, string field, Vector3 all, Vector3 red, Vector3 green, Vector3 blue)
    {
        var data = new SerializedObject(view); var t = data.FindProperty(field); foreach (var (name, value) in new[] { ("Average", all), ("Red", red), ("Green", green), ("Blue", blue) }) t.FindPropertyRelative(name).vector3Value = value; data.ApplyModifiedPropertiesWithoutUndo();
    }
    static LandmarkView Mark(Transform parent, string name, LandmarkInfo info, Vector3 at, float radius, Transform sight = null)
    {
        var old = parent.Find(name); if (old != null) Object.DestroyImmediate(old.gameObject);
        var mark = Copy<LandmarkView>(_venus.Find("Volcano/Landmarks/Here"), parent, name); mark.transform.SetLocalPositionAndRotation(at, Quaternion.identity); mark.GetComponentInChildren<SphereCollider>().radius = radius;
        Set(mark, ("Info", info), ("_radius", radius), ("_isNearby", false), ("_arrivalSpot", _root.Find("SpawnPosition")), ("_sight", sight)); return mark;
    }
    /// Something on the land that is far away: a circle of so many degrees around it
    /// The crash site is behind a big rock, as seen from the crater. So beside that rock lies a small new crater on the plain, with the look of the real one.
    /// Without air nothing gets hazy, so nobody can see that it is only 40 metres away. It leans to the player, or they would only see a thin line
    // The name hangs under the circle, and the edge of the crater would hide its first letter. So the circle is a bit higher than the spot
    const float SpotYaw = -66.8f, SpotPitch = -.2f, SpotLean = 20, SpotSize = .0128f, WayAboveSpot = 1.8f;
    static void WhiteSpot()
    {
        var painting = _crater.transform.Find("Painting"); var low = painting.Find("GroundLow").GetComponent<MeshFilter>(); var at = OnLand(painting, low, SpotYaw, SpotPitch); var toPlayer = Vector3.ProjectOnPlane(-at, Vector3.up).normalized;
        var up = Quaternion.AngleAxis(SpotLean, Vector3.Cross(Vector3.up, toPlayer)) * Vector3.up; var old = painting.Find("WhiteSpot"); if (old != null) Object.DestroyImmediate(old.gameObject);
        // You look towards the sun there, so the plain is full of light and shadow. The spot has to be whiter than that
        var skin = Skin(Own + "WhiteSpot.mat", "SolAR/White Crater", m => { m.SetColor("_Fresh", new Color(.98f, .95f, .90f)); m.SetColor("_Shade", new Color(Shade, Shade, Shade)); m.SetFloat("_Blanket", 4); m.SetFloat("_LowestSun", .26f); m.SetFloat("_Nearer", .5f); m.SetFloat("_Shape", .6f); });
        var spot = Thing(painting, "WhiteSpot", Load<Mesh>(Own + "WhiteCrater.asset"), skin, false, at, Quaternion.FromToRotation(Vector3.up, up)); spot.transform.localScale = Vector3.one * (SpotSize * at.magnitude); // as large to the eye wherever it lies
        Debug.Log($"PLAY the white spot is {at.magnitude:F0} m away, and leans {90 - Vector3.Angle(up, -at):F1} degrees to the player");
        // One of the stones of the crater came down behind that rock. Now it does so beside the white spot, as the first one
        var stone = new SerializedObject(painting.Find("Meteorite").GetComponent<FarImpactView>()); var places = stone.FindProperty("_places"); var all = Enumerable.Range(0, places.arraySize).Select(i => places.GetArrayElementAtIndex(i).vector3Value).ToList(); var aside = all.FindIndex(p => Mathf.Atan2(p.x, p.z) * Mathf.Rad2Deg is > -95 and < -60); if (aside < 0) throw new Exception("no stone on that side");
        all.RemoveAt(aside); all.Insert(0, OnLand(painting, low, SpotYaw - 3.6f, SpotPitch + .2f)); for (var i = 0; i < all.Count; i++) places.GetArrayElementAtIndex(i).vector3Value = all[i]; stone.ApplyModifiedPropertiesWithoutUndo(); Debug.Log($"PLAY stones at the crater: {string.Join(", ", all)}");
    }
    /// Where the player looks at the land, from the eyes of the painter
    static Vector3 OnLand(Transform painting, MeshFilter land, float yaw, float pitch)
    {
        var way = At(yaw, pitch, 1); var mesh = land.sharedMesh; var p = mesh.vertices.Select(v => painting.InverseTransformPoint(land.transform.TransformPoint(v))).ToArray(); var f = mesh.triangles; var nearest = float.MaxValue;
        for (var i = 0; i < f.Length; i += 3)
        {
            var (a, ab, ac) = (p[f[i]], p[f[i + 1]] - p[f[i]], p[f[i + 2]] - p[f[i]]); var h = Vector3.Cross(way, ac); var d = Vector3.Dot(ab, h); if (Mathf.Abs(d) < 1e-9f) continue; var u = Vector3.Dot(-a, h) / d; if (u < 0 || u > 1) continue; var q = Vector3.Cross(-a, ab); var v = Vector3.Dot(way, q) / d; if (v < 0 || u + v > 1) continue; var far = Vector3.Dot(ac, q) / d; if (far > 1 && far < nearest) nearest = far;
        }
        return nearest < 1000 ? way * nearest : throw new Exception($"no land at {yaw}/{pitch}");
    }
    static void Way(string from, string name, LandmarkInfo to, float yaw, float pitch, float far, float wide = 4.2f)
    {
        var spot = _root.Find(from); var parent = spot.Find("Landmarks"); Mark(parent != null ? parent : spot, name, to, Vector3.up * Eyes + At(yaw, pitch, far), far * Mathf.Tan(wide * Mathf.Deg2Rad));
    }
    static void Ways()
    {
        var home = _crater.GetComponent<PaintedSpot>().Landmark.Info;
        Way("Crater", "ToCliff", _infos["Cliff"], 72, 3.2f, 3700); Way("Crater", "ToHollows", _infos["Hollows"], 118, -2.2f, 2986); Way("Crater", "ToSunrise", _infos["Sunrise"], 150, 1.2f, 5000); Way("Crater", "ToMessenger", _infos["Messenger"], SpotYaw, SpotPitch + WayAboveSpot, 1150); Way("Crater", "ToPencil", _infos["Pencil"], -7, .8f, 28);
        Way("Cliff", "ToCrater", home, -148, .3f, 3290); Way("Cliff", "ToHollows", _infos["Hollows"], 124.5f, .6f, 2488); Way("Hollows", "ToCrater", home, -149, .4f, 2936); Way("Hollows", "ToCliff", _infos["Cliff"], -75, 5.5f, 2488); Way("Messenger", "ToCrater", home, 39, 1.4f, 1234); Way("Sunrise", "ToCrater", home, 62, 7, 640000 / 100f);
        // The name of the landing place hung half behind the dark stone and the ridge in front of it. A tag hangs from the lower edge of its landmark, but never lower
        // than 1.25 m. So here is a small one, a little higher, just between that stone and the big rock
        var back = _crater.transform.Find("Back"); back.localPosition = Vector3.up * Eyes + At(-113.1f, 1.7f, 15); Set(back.GetComponent<LandmarkView>(), ("_radius", .4f));
        // From the black wall she is really in sight
        var far = Mark(_root.Find("Pencil/Landmarks"), "Hangout", home, Vector3.zero, 1.3f); var like = _root.Find("Landing/Hangout"); var middle = like.Find("Target").localPosition; var at = Vector3.up * Eyes + At(101, 4.5f, 24) - middle; far.transform.SetLocalPositionAndRotation(at, Quaternion.LookRotation(Vector3.ProjectOnPlane(-at, Vector3.up)));
        far.transform.Find("Target").localPosition = middle; EditorUtility.CopySerialized(like.GetComponent<Floating>(), far.gameObject.AddComponent<Floating>());
        var craft = (GameObject)PrefabUtility.InstantiatePrefab(Load<GameObject>("Assets/Prefabs/Characters/Mariner10.prefab"), far.transform); craft.name = "Mariner10"; Set(craft.GetComponent<SpacecraftView>(), ("_isFarAway", true));
    }
    /// Small stones from space, far away. The places come from the painting: there the ground is in sight
    static void Stones(Transform spot, float first, float scale, params Vector3[] places)
    {
        var stone = Copy<FarImpactView>(_root.Find("Landing/Painting/Meteorite"), spot.Find("Painting"), "Meteorite"); stone.transform.localScale = Vector3.one * scale; var data = new SerializedObject(stone); data.FindProperty("_first").floatValue = first; var list = data.FindProperty("_places"); list.arraySize = places.Length; for (var i = 0; i < places.Length; i++) list.GetArrayElementAtIndex(i).vector3Value = places[i]; data.ApplyModifiedPropertiesWithoutUndo();
    }
    static PropButton Button(Transform parent, string name, Vector3 at, Quaternion turn, Vector3 size, Vector2? side = null)
    {
        var b = Copy<PropButton>(_venus.Find("Volcano/LavaSight/Button"), parent, name); b.transform.SetLocalPositionAndRotation(at, turn); b.transform.localScale = Vector3.one; var box = b.GetComponent<BoxCollider>(); box.center = Vector3.zero; box.size = size;
        var help = new SerializedObject(b.GetComponent<HelpSpot>()); help.FindProperty("_side").vector2Value = side ?? Vector2.up; help.FindProperty("_step").intValue = (int)HelpStep.TrySight; help.ApplyModifiedPropertiesWithoutUndo(); return b;
    }
    static T Sight<T>(Transform on, Transform spot, params (PropButton button, Renderer glow)[] choices) where T : SightView
    {
        var view = on.gameObject.AddComponent<T>(); var data = new SerializedObject(view); data.FindProperty("_stop").objectReferenceValue = spot.GetComponent<PaintedSpot>(); var list = data.FindProperty("_choices"); list.arraySize = choices.Length;
        for (var i = 0; i < choices.Length; i++) { var c = list.GetArrayElementAtIndex(i); c.FindPropertyRelative("Button").objectReferenceValue = choices[i].button.GetComponent<PatientButton>(); c.FindPropertyRelative("Help").objectReferenceValue = choices[i].button.GetComponent<HelpSpot>(); c.FindPropertyRelative("Renderer").objectReferenceValue = choices[i].glow; }
        data.ApplyModifiedPropertiesWithoutUndo(); return view;
    }
    static Material PropSkin(string name, string picture) => Skin($"{Own}{name}.mat", "SolAR/Prop", m => { m.CopyPropertiesFromMaterial(Load<Material>("Assets/Art/Minigames/PaintFlake/Materials/Mirror.mat")); m.SetTexture("_BaseMap", Load<Texture2D>($"{Own}{picture}_Color.png")); m.SetTexture("_SurfaceMap", Load<Texture2D>($"{Own}{picture}_Surface.png")); m.SetTexture("_NormalMap", Load<Texture2D>($"{Own}{picture}_Normal.png")); });
    static ParticleSystem Bits(Transform parent, string name, string skin, Action<ParticleSystem> set)
    {
        var t = Group(parent, name); var p = t.gameObject.AddComponent<ParticleSystem>(); var main = p.main; main.loop = true; main.playOnAwake = true; main.scalingMode = ParticleSystemScalingMode.Hierarchy; var give = p.emission; give.rateOverTime = 0; set(p);
        var r = p.GetComponent<ParticleSystemRenderer>(); r.sharedMaterial = Load<Material>(skin); Plain(r, false); return p;
    }
    static ParticleSystem.MinMaxGradient Fading(Color c, float start = 1) { var g = new Gradient(); g.SetKeys(new[] { new GradientColorKey(c, 0), new GradientColorKey(c, 1) }, new[] { new GradientAlphaKey(start, 0), new GradientAlphaKey(start * .5f, .45f), new GradientAlphaKey(0, 1) }); return new ParticleSystem.MinMaxGradient(g); }

    // --- The great cliff ------------------------------------------------------------------------------------------------
    static void Cliff(Transform spot)
    {
        var painting = spot.Find("Painting"); var skin = PropSkin("Lunch", "Lunch"); var model = Own + "Lunch.fbx"; var on = new Vector3(.95f, .47f - Eyes, 1.45f);
        var lunch = Group(painting, "Lunch", on, Quaternion.LookRotation(new Vector3(on.x, 0, on.z)) * Quaternion.Euler(0, 9, 0));
        var box = Thing(lunch, "Box", Part(model, "LunchBox"), skin, true, default, FrontToPlayer); Thing(lunch, "Towel", Part(model, "LunchTowel"), skin, false, default, FrontToPlayer);
        // Its hinge is at the back of the box, and from there it goes to the player
        var lid = Group(lunch, "Lid", new Vector3(0, .0652f, .0786f)); Thing(lid, "Cover", Part(model, "LunchLid"), skin, true, default, FrontToPlayer);
        var apple = Group(lunch, "Apple", new Vector3(-.030f, .046f, 0)); var peel = Skin(Own + "Apple.mat", "SolAR/Drying Apple", m =>
        {
            foreach (var (name, picture) in new[] { ("_BaseMap", "Apple_Color"), ("_SurfaceMap", "Apple_Surface"), ("_NormalMap", "Apple_Normal"), ("_DriedMap", "AppleDried_Color"), ("_DriedSurfaceMap", "AppleDried_Surface"), ("_DriedNormalMap", "AppleDried_Normal") }) m.SetTexture(name, Load<Texture2D>($"{Own}{picture}.png"));
            foreach (var c in new[] { "_KeyColor", "_SkyColor", "_GroundColor" }) m.SetColor(c, skin.GetColor(c));
        });
        var round = Part(Own + "Apple.fbx", "Apple"); if (round.blendShapeCount != 1) throw new Exception($"the apple has {round.blendShapeCount} blend shapes"); Debug.Log($"PLAY the apple dries with {round.GetBlendShapeName(0)}");
        var flesh = Group(apple, "Skin").gameObject.AddComponent<SkinnedMeshRenderer>(); flesh.sharedMesh = round; flesh.sharedMaterial = peel; Plain(flesh, true); flesh.updateWhenOffscreen = false; flesh.localBounds = round.bounds; Thing(apple, "Stalk", Part(Own + "Apple.fbx", "AppleStalk"), peel, true);
        // Without air nothing holds the gas back: thin straight jets out of the skin
        var steam = Skin(Own + "Vapor.mat", "SolAR/Vapor Jets", m => m.SetTexture("_Noise", Load<Material>("Assets/Art/Minigames/PaintFlake/Materials/Mirror_Steam.mat").GetTexture("_Noise")));
        var gas = Thing(apple, "Vapor", Keep(Jets(16, .030f), Own + "VaporJets.asset"), steam); gas.enabled = false;
        var button = Button(lunch, "Button", new Vector3(0, .055f, 0), Quaternion.identity, new Vector3(.30f, .17f, .25f)); var view = Sight<AppleView>(lunch, spot, (button, box)); Set(view, ("_lid", lid), ("_apple", apple), ("_skin", flesh), ("_vapor", gas));
        Stones(spot, 31, 1.7f, new(-109.8f, -16.2f, 140.5f), new(34, -15.8f, 136.4f), new(143.1f, -15.7f, 120));
    }

    // --- The hollows ----------------------------------------------------------------------------------------------------
    static void Hollows(Transform spot)
    {
        var painting = spot.Find("Painting"); var shape = Shapes("Hollows")["Hollow"]; shape.bounds = new Bounds(shape.bounds.center, shape.bounds.size + Vector3.one * .6f); var mesh = Keep(shape, Own + "Hollow.asset"); var patch = Load<Texture2D>(Own + "Hollow_Patch.png");
        var skin = Skin(Own + "Hollow.mat", "SolAR/Growing Hollow", m => { m.SetTexture("_Painting", Picture("Mercury_Hollows_Far.jpg")); m.SetColor("_Shade", new Color(Shade, Shade, Shade)); m.SetTexture("_Shape", patch); m.SetColor("_Fresh", new Color(.66f, .665f, .67f)); m.SetFloat("_Depth", .15f); m.SetFloat("_Edge", .115f); m.SetFloat("_Lumps", .26f); });
        var low = painting.Find("GroundLow").GetComponent<MeshFilter>(); var ground = Thing(painting, "Hollow", mesh, skin); ground.receiveShadows = true;
        // The corners of the net: the first and the last row, and in each the first and the last point
        var p = mesh.vertices; const int across = 84; if (p.Length % across != 0 || Mathf.Abs(Vector3.Distance(p[0], p[across - 1]) - 3.08f) > .1f) throw new Exception($"the net of the hollow has {p.Length} points, its first row is {Vector3.Distance(p[0], p[across - 1])} m"); var corners = new[] { p[0], p[across - 1], p[^1], p[p.Length - across] }; var middle = corners.Aggregate((a, b) => a + b) / 4; for (var i = 0; i < 4; i++) corners[i] = Vector3.MoveTowards(corners[i], middle, .11f);
        low.sharedMesh = Keep(Cut(low.sharedMesh, corners), Models + "Mercury_Hollows_Ground.asset"); Debug.Log($"PLAY the ground has a hole, and {low.sharedMesh.triangles.Length / 3:N0} triangles");
        var grains = Bits(painting, "Grains", "Assets/Art/Minigames/EarthSights/MoonDust.mat", g =>
        {
            var main = g.main; main.startLifetime = new ParticleSystem.MinMaxCurve(.30f, .52f); main.startSpeed = new ParticleSystem.MinMaxCurve(.55f, .95f); main.startSize = new ParticleSystem.MinMaxCurve(.006f, .016f); main.gravityModifier = .377f; main.simulationSpace = ParticleSystemSimulationSpace.Local; main.maxParticles = 60; main.startColor = new Color(.72f, .72f, .72f, 1);
            var s = g.shape; s.shapeType = ParticleSystemShapeType.Cone; s.angle = 24; s.radius = .02f; s.rotation = new Vector3(-90, 0, 0);
        });
        var at = At(42, 0, 2.75f) + Vector3.down * (Eyes - .03f); var button = Button(painting, "HollowButton", at, Quaternion.Euler(0, 42, 0), new Vector3(1.9f, .1f, 2.3f)); var view = Sight<ShadowHollowView>(Group(painting, "ShadowSight"), spot, (button, ground));
        Set(view, ("_shadow", spot.Find("PlayerShadow").GetComponent<PlayerShadowView>()), ("_sun", spot.Find("Sun").GetComponent<Light>()), ("_ground", ground.transform), ("_patch", patch), ("_grains", grains));
        Stones(spot, 44, 1.5f, new(21.7f, -1.6f, 154.6f), new(89.8f, -2.9f, -51.9f), new(-103.6f, -1.3f, 72.6f));
    }
    /// A mesh without what lies inside a convex shape, seen from above. Triangles on its edge are cut there
    static Mesh Cut(Mesh from, Vector3[] hole)
    {
        var (points, faces) = (from.vertices, from.triangles); var kept = new List<Vector3>(points); var made = new List<int>(); var known = new Dictionary<Vector3, int>(); float Side(Vector3 a, Vector3 b, Vector3 p) => (b.x - a.x) * (p.z - a.z) - (b.z - a.z) * (p.x - a.x);
        var turn = Mathf.Sign(Side(hole[0], hole[1], hole[2])); var (low, high) = (hole.Aggregate(Vector3.Min), hole.Aggregate(Vector3.Max));
        int Number(Vector3 p) { if (known.TryGetValue(p, out var n)) return n; kept.Add(p); return known[p] = kept.Count - 1; }
        // Splits along a line: what is on the side of the hole, and what is not
        (List<Vector3> In, List<Vector3> Out) Split(List<Vector3> shape, Vector3 a, Vector3 b)
        {
            var (inside, outside) = (new List<Vector3>(), new List<Vector3>());
            for (var i = 0; i < shape.Count; i++)
            {
                var (p, q) = (shape[i], shape[(i + 1) % shape.Count]); var (sp, sq) = (Side(a, b, p) * turn, Side(a, b, q) * turn); if (sp >= 0) inside.Add(p); if (sp <= 0) outside.Add(p);
                // The same sum for both triangles that share this edge, or there would be cracks
                if (sp * sq < 0) { var first = (p.x, p.z).CompareTo((q.x, q.z)) < 0; var x = first ? Vector3.Lerp(p, q, sp / (sp - sq)) : Vector3.Lerp(q, p, sq / (sq - sp)); inside.Add(x); outside.Add(x); }
            }
            return (inside, outside);
        }
        for (var f = 0; f < faces.Length; f += 3)
        {
            var (a, b, c) = (points[faces[f]], points[faces[f + 1]], points[faces[f + 2]]); var (l, h) = (Vector3.Min(a, Vector3.Min(b, c)), Vector3.Max(a, Vector3.Max(b, c)));
            if (l.x > high.x || h.x < low.x || l.z > high.z || h.z < low.z) { made.AddRange(new[] { faces[f], faces[f + 1], faces[f + 2] }); continue; }
            var rest = new List<Vector3> { a, b, c }; var pieces = new List<List<Vector3>>(); for (var e = 0; e < hole.Length && rest.Count > 2; e++) { var (inside, outside) = Split(rest, hole[e], hole[(e + 1) % hole.Length]); if (outside.Count > 2) pieces.Add(outside); rest = inside; }
            if (rest.Count < 3) { made.AddRange(new[] { faces[f], faces[f + 1], faces[f + 2] }); continue; }
            foreach (var piece in pieces) for (var i = 1; i + 1 < piece.Count; i++) made.AddRange(new[] { Number(piece[0]), Number(piece[i]), Number(piece[i + 1]) });
        }
        var mesh = new Mesh { indexFormat = kept.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; mesh.SetVertices(kept); mesh.SetTriangles(made, 0); mesh.Optimize(); mesh.RecalculateBounds(); return mesh;
    }

    // --- The black wall -------------------------------------------------------------------------------------------------
    static void Pencil(Transform spot)
    {
        var painting = spot.Find("Painting"); var skin = PropSkin("BlackStone", "Lunch"); var cloth = PropSkin("WipeCloth", "Lunch"); var model = Own + "Lunch.fbx";
        var stone = Group(painting, "PaleStone", new Vector3(.47f, .99f - Eyes, .82f), Quaternion.Euler(26, 30, 0)); var front = Group(stone, "Front", new Vector3(0, 0, -.0772f));
        var ink = Skin(Own + "Drawing.mat", "SolAR/Stone Drawing", m => { m.SetVector("_Size", new Vector4(.90f, .84f)); }); var lines = Thing(stone, "Lines", Keep(Shapes("Pencil")["Slab"], Own + "DrawingSheet.asset"), ink);
        var press = Button(front, "Press", Vector3.zero, Quaternion.identity, new Vector3(.88f, .82f, .05f)); Set(press, ("_needsPress", true)); Object.DestroyImmediate(press.GetComponent<PatientButton>()); Object.DestroyImmediate(press.GetComponent<HelpSpot>());
        // The words of Wubbo come closer when something is in front of them, or half of them would be inside this stone. The pointers don't see this layer
        var solid = Group(front, "Solid"); solid.gameObject.layer = LayerMask.NameToLayer("TransparentFX"); solid.gameObject.AddComponent<BoxCollider>().size = new Vector3(.90f, .84f, .05f);
        // On the flat stone. Aside is to the right for the player, and further is away from them. Its top goes from .16 m to the left to .32 m to the right
        var top = new Vector3(1.10f, .62f - Eyes, .33f); var further = new Vector3(top.x, 0, top.z).normalized; var aside = Vector3.Cross(Vector3.up, further); Vector3 On(float right, float away) => top + aside * right + further * away; var facing = Quaternion.LookRotation(further);
        var heap = Thing(painting, "BlackHeap", Part(model, "BlackHeap"), skin, true, On(-.075f, .042f) + Vector3.up * .005f, facing * Quaternion.Euler(0, 25, 0) * FrontToPlayer);
        // It lies on its side, with its tip to the left
        var writes = Part(model, "BlackStone"); var lying = facing * Quaternion.Euler(4, -62, 0); var lowest = writes.vertices.Min(v => (lying * FrontToPlayer * v).y); var rock = Group(painting, "BlackStone", On(-.075f, -.075f) + Vector3.up * -lowest, lying); var rockSkin = Thing(rock, "Stone", writes, skin, true, default, FrontToPlayer);
        var rag = Thing(painting, "Cloth", Part(model, "WipeCloth"), cloth, true, On(.155f, -.01f), facing * Quaternion.Euler(0, -8, 0));
        var tools = Group(painting, "Drawing"); var take = Button(tools, "RockButton", On(-.078f, -.005f) + Vector3.up * .04f, facing, new Vector3(.22f, .13f, .30f)); var wipe = Button(tools, "ClothButton", On(.155f, -.01f) + Vector3.up * .02f, facing, new Vector3(.21f, .11f, .20f));
        var view = Sight<SlabDrawingView>(tools, spot, (take, rockSkin), (wipe, rag)); Set(view, ("_slab", front), ("_size", new Vector2(.90f, .84f)), ("_lines", lines), ("_rock", rock), ("_cloth", rag.transform), ("_press", press), ("_doodle", _script.Doodle));
        Stones(spot, 38, 1.2f, new(83.8f, -1.5f, -22.5f), new(-71, -1.5f, -6.2f), new(74.4f, -1, -52.1f)); var body = writes.vertices.Select(v => rock.InverseTransformPoint(rockSkin.transform.TransformPoint(v)).z).ToArray(); if (body.Max() > .004f || body.Min() > -.05f) throw new Exception($"the tip of the black stone has to look to +Z, but it goes from {body.Min():F3} to {body.Max():F3}"); Debug.Log($"PLAY black stone {writes.bounds.size:F3}, behind its tip from {body.Min():F3} to {body.Max():F3}; heap {heap.bounds.size:F3}");
    }

    // --- The crash site -------------------------------------------------------------------------------------------------
    static void Messenger(Transform spot)
    {
        var painting = spot.Find("Painting"); var sight = Group(painting, "StoneSight"); var plain = Group(painting, "Plain"); plain.gameObject.layer = 2; var floor = plain.gameObject.AddComponent<MeshCollider>(); floor.sharedMesh = Keep(Shapes("Messenger")["Plain"], Own + "CrashPlain.asset");
        var dust = _root.Find("Landing/Painting/Meteorite").GetComponent<MeshRenderer>(); var fans = Enumerable.Range(1, 3).Select(i => { var r = Thing(sight, "Fan" + i, dust.GetComponent<MeshFilter>().sharedMesh, dust.sharedMaterial); r.enabled = false; return (Object)r; }).ToArray();
        var skin = Skin(Own + "WhiteCrater.mat", "SolAR/White Crater", m => { m.SetColor("_Shade", new Color(Shade, Shade, Shade)); m.SetTexture("_Sunny", Load<Texture2D>(Own + "CrashPlain_Sunny.png")); }); var disc = Keep(Disc(5, 44), Own + "WhiteCrater.asset"); var craters = Enumerable.Range(1, 12).Select(i => { var r = Thing(sight, "Crater" + i, disc, skin); r.enabled = false; return (Object)r; }).ToArray();
        var button = Button(sight, "Button", new Vector3(0, -1.95f, 5), Quaternion.Euler(-20, 0, 0) * Quaternion.identity, new Vector3(10.5f, 3.3f, .3f)); var middle = Group(sight, "Middle", At(6, -14, 62)); var view = Sight<MeteorPlainView>(sight, spot, (button, null));
        Set(view, ("_plain", floor), ("_fans", fans), ("_craters", craters), ("_middle", middle));
    }
    static Mesh Disc(float radius, int turns)
    {
        var rings = new[] { .45f, .8f, 1, 1.2f, 1.7f, 2.6f, 3.8f, radius }; var p = new List<Vector3> { Vector3.zero }; var f = new List<int>(); foreach (var r in rings) for (var i = 0; i < turns; i++) { var a = i * 2 * Mathf.PI / turns; p.Add(new(Mathf.Sin(a) * r, 0, Mathf.Cos(a) * r)); }
        for (var i = 0; i < turns; i++) { var j = (i + 1) % turns; f.AddRange(new[] { 0, 1 + i, 1 + j }); for (var r = 0; r + 1 < rings.Length; r++) { var (a, b) = (1 + r * turns, 1 + (r + 1) * turns); f.AddRange(new[] { a + i, b + i, b + j, a + i, b + j, a + j }); } }
        var mesh = new Mesh(); mesh.SetVertices(p); mesh.SetTriangles(f, 0); mesh.bounds = new Bounds(Vector3.zero, new Vector3(radius * 2, 1, radius * 2)); return mesh;
    }

    // --- The double sunrise ---------------------------------------------------------------------------------------------
    static void Sunrise(Transform spot)
    {
        var painting = spot.Find("Painting"); var place = spot.GetComponent<PaintedSpot>();
        // Eyes that are used to the dark. A bit from below too, or the robot would only be a hole in the stars
        Light_(place, "LightAround", new Vector3(.040f, .050f, .066f), new Vector3(0, .010f, .004f), new Vector3(0, .012f, .005f), new Vector3(0, .016f, .007f));
        var skin = Skin(Own + "Mercury_Stars.mat", "SolAR/Rising Stars", m => m.SetTexture("_Morning", Picture("Mercury_Sunrise_Far_Morning.png"))); var stars = Thing(painting, "Stars", Keep(Stars(), Own + "Mercury_Stars.asset"), skin);
        var sight = Group(painting, "SunSight"); var button = Button(sight, "Button", At(9, 4.5f, 7), Quaternion.Euler(-4.5f, 9, 0), new Vector3(2.6f, 1.5f, .2f)); var view = Sight<DoubleSunriseView>(sight, spot, (button, null));
        var horizon = float.Parse(Environment.GetEnvironmentVariable("SOLAR_HORIZON") ?? "-.26", CultureInfo.InvariantCulture); Set(view, ("_sun", spot.Find("Sun").GetComponent<Light>()), ("_direction", 9f), ("_horizon", horizon), ("_sunlight", _root.Find("Landing/Sun").GetComponent<Light>().intensity), ("_stars", stars.transform)); Around(view, "_morningAround", "Mercury_Sunrise_Far.jpg");
    }
    /// The real stars, and three planets that are brighter than all of them: the Earth with its Moon, and Venus
    static Mesh Stars()
    {
        var from = Load<Mesh>("Assets/Art/SolarSystem/Models/FarStars.asset"); var (p, s, l, f) = (new List<Vector3>(), new List<Vector2>(), new List<Vector3>(), new List<int>()); from.GetVertices(p); from.GetUVs(0, s); from.GetUVs(1, l); from.GetTriangles(f, 0); var c = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
        void Add(float yaw, float pitch, float size, float light, float warm)
        {
            var d = At(yaw, pitch, 1); var right = Vector3.Cross(Vector3.up, d).normalized; var above = Vector3.Cross(d, right); size *= Mathf.Deg2Rad; var n = p.Count; foreach (var q in c) { p.Add(d + size * ((q.x * 2 - 1) * right + (q.y * 2 - 1) * above)); s.Add(q); l.Add(new Vector3(light, warm, 0)); }
            f.AddRange(new[] { n, n + 1, n + 2, n, n + 2, n + 3 });
        }
        // Small enough to see the Moon beside it. In reality they are at most .3 degrees from each other, here almost .5
        Add(12, 31, .56f, 1.9f, -1); Add(12.5f, 31.22f, .26f, .75f, .35f); Add(7, 19, 1.05f, 3.4f, .3f);
        var mesh = new Mesh(); mesh.SetVertices(p); mesh.SetUVs(0, s); mesh.SetUVs(1, l); mesh.SetTriangles(f, 0); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 200); Debug.Log($"PLAY {p.Count / 4} stars"); return mesh;
    }

    // --- Checks ---------------------------------------------------------------------------------------------------------
    static void Set(Object o, params (string, object)[] values)
    {
        var s = new SerializedObject(o);
        foreach (var (name, v) in values)
        {
            var p = s.FindProperty(name) ?? throw new Exception($"{o.GetType().Name} has no {name}");
            switch (v) { case bool b: p.boolValue = b; break; case float f: p.floatValue = f; break; case int i: p.intValue = i; break; case Color c: p.colorValue = c; break; case Vector2 w: p.vector2Value = w; break; case Vector3 w: p.vector3Value = w; break; case string t: p.stringValue = t; break; case Object[] list: p.arraySize = list.Length; for (var i = 0; i < list.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = list[i]; break; default: p.objectReferenceValue = (Object)v; break; }
        }
        s.ApplyModifiedPropertiesWithoutUndo();
    }
    /// Whatever this place loads stays in the memory of the headset, so nothing of another planet may hang on it
    static void Outside()
    {
        foreach (var path in AssetDatabase.GetDependencies(Prefab, true).OrderBy(p => p)) if (path.EndsWith(".jpg") || path.EndsWith(".png") || path.EndsWith(".prefab") || path.EndsWith(".wav") || path.EndsWith(".mp3") || path.EndsWith(".ogg")) if (!path.Contains("Mercury")) Debug.Log("PLAY uses " + path);
    }
}
#endif
