#if UNITY_EDITOR
using System.IO; using System.Linq; using UnityEditor; using UnityEngine; using UnityEngine.Rendering;
/// Hangs the rim of sky beside the ground of a painted place: Rims.Hang(ground, sky). Can run again. The model needs a mesh "Rim" (relief.py makes it)
public static class Rims
{
    /// ground = the object with the mesh GroundLow, sky = the material of the painted sky of that place (shader SolAR/Painted Sky)
    public static bool Hang(Transform ground, Material sky)
    {
        var model = AssetDatabase.GetAssetPath(ground.GetComponent<MeshFilter>().sharedMesh); var mesh = AssetDatabase.LoadAllAssetsAtPath(model).OfType<Mesh>().FirstOrDefault(m => m.name == "Rim");
        var old = ground.parent.Find("Rim"); if (old != null) Object.DestroyImmediate(old.gameObject); if (mesh == null) return false;
        var rim = new GameObject("Rim"); rim.transform.SetParent(ground.parent, false); rim.transform.SetLocalPositionAndRotation(ground.localPosition, ground.localRotation); rim.transform.localScale = ground.localScale; rim.layer = ground.gameObject.layer; rim.transform.SetSiblingIndex(ground.GetSiblingIndex() + 1);
        rim.AddComponent<MeshFilter>().sharedMesh = mesh; var r = rim.AddComponent<MeshRenderer>(); r.sharedMaterial = Paint(Path.GetFileNameWithoutExtension(model), sky);
        r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion; r.allowOcclusionWhenDynamic = false; return true;
    }
    static Material Paint(string place, Material sky)
    {
        if (sky.shader.name != "SolAR/Painted Sky") throw new System.Exception($"{place}: the sky is {sky.shader.name}, and the rim only knows SolAR/Painted Sky");
        var path = $"Assets/Art/Places/Materials/{place}_Rim.mat"; var material = AssetDatabase.LoadAssetAtPath<Material>(path); var isNew = material == null; if (isNew) material = new Material(Shader.Find("SolAR/Painted Rim"));
        material.shader = Shader.Find("SolAR/Painted Rim"); material.CopyPropertiesFromMaterial(sky); material.renderQueue = -1;
        if (isNew) AssetDatabase.CreateAsset(material, path); else EditorUtility.SetDirty(material); return material;
    }
}
#endif
