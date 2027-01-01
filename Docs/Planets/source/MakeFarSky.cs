using System.IO; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
/// Put it in Assets/Editor for a moment, and set FAR_SKY to the folder that far_sky.py wrote to
public static class MakeFarSky
{
    public static void Run()
    {
        try { Make(); EditorApplication.Exit(0); } catch (System.Exception e) { Debug.Log("PLAY FAIL " + e); EditorApplication.Exit(3); }
    }
    static void Make()
    {
        const string home = "Assets/Art/SolarSystem/"; var from = System.Environment.GetEnvironmentVariable("FAR_SKY") + "/";
        var picture = home + "Textures/FarSky.png"; File.Copy(from + "FarSky.png", picture, true); AssetDatabase.ImportAsset(picture);
        var i = (TextureImporter)AssetImporter.GetAtPath(picture); i.textureShape = TextureImporterShape.TextureCube; i.generateCubemap = TextureImporterGenerateCubemap.Cylindrical; i.sRGBTexture = true; i.mipmapEnabled = true; i.filterMode = FilterMode.Bilinear; i.alphaSource = TextureImporterAlphaSource.None; i.maxTextureSize = 512;
        i.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = 512, format = TextureImporterFormat.ASTC_6x6, compressionQuality = 100 }); i.SaveAndReimport();
        var cube = AssetDatabase.LoadAssetAtPath<Cubemap>(picture); Debug.Log($"PLAY cube {cube.width} {cube.format} {UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(cube) / 1024} kB");
        using var r = new BinaryReader(File.OpenRead(from + "FarStars.bin")); var n = r.ReadInt32(); var p = new Vector3[n * 4]; var s = new Vector2[n * 4]; var l = new Vector3[n * 4]; var t = new int[n * 6]; var c = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
        for (var k = 0; k < n; k++)
        {
            var d = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()).normalized; var light = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); var size = Mathf.Deg2Rad * (.17f + .2f * Mathf.Min(1.4f, light.x)); var right = Vector3.Cross(Vector3.up, d).normalized; var above = Vector3.Cross(d, right);
            for (var j = 0; j < 4; j++) { p[k * 4 + j] = d + size * ((c[j].x * 2 - 1) * right + (c[j].y * 2 - 1) * above); s[k * 4 + j] = c[j]; l[k * 4 + j] = light; }
            var v = new[] { 0, 1, 2, 0, 2, 3 }; for (var j = 0; j < 6; j++) t[k * 6 + j] = k * 4 + v[j];
        }
        var mesh = new Mesh { name = "FarStars" }; mesh.SetVertices(p); mesh.SetUVs(0, s); mesh.SetUVs(1, l); mesh.SetTriangles(t, 0); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 200); mesh.UploadMeshData(false);
        var at = home + "Models/FarStars.asset"; var old = AssetDatabase.LoadAssetAtPath<Mesh>(at); if (old != null) { EditorUtility.CopySerialized(mesh, old); mesh = old; } else AssetDatabase.CreateAsset(mesh, at);
        var mat = home + "Materials/FarStars.mat"; var material = AssetDatabase.LoadAssetAtPath<Material>(mat); if (material == null) { material = new Material(Shader.Find("SolAR/Far Stars")); AssetDatabase.CreateAsset(material, mat); }
         
        const string prefab = "Assets/Prefabs/SolarSystem.prefab"; var root = PrefabUtility.LoadPrefabContents(prefab); var sky = root.transform.Find("FarSky")?.gameObject;
        if (sky == null) { sky = new GameObject("FarSky", typeof(MeshFilter), typeof(MeshRenderer), typeof(FarSkyView)); sky.transform.SetParent(root.transform, false); }
        sky.layer = root.layer; sky.GetComponent<MeshFilter>().sharedMesh = mesh; var draw = sky.GetComponent<MeshRenderer>(); draw.sharedMaterial = material; draw.enabled = false; draw.shadowCastingMode = ShadowCastingMode.Off; draw.receiveShadows = false; draw.lightProbeUsage = LightProbeUsage.Off; draw.reflectionProbeUsage = ReflectionProbeUsage.Off; draw.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
        PrefabUtility.SaveAsPrefabAsset(root, prefab); PrefabUtility.UnloadPrefabContents(root); AssetDatabase.SaveAssets(); Debug.Log($"PLAY made {n} stars, {mesh.vertexCount} corners");
    }
}
