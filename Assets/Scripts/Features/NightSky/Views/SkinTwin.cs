using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>A second skin of somebody who moves, in another material and at another place. It does everything that the first one does.</summary>
public class SkinTwin
{
    private readonly SkinnedMeshRenderer _source;
    private readonly Transform[] _sourceBones;

    /// <param name="parent">Everything is seen from there, so what is done to this is done to the twin</param>
    /// <param name="shape">The same mesh with fewer triangles, for a twin that is far away</param>
    public SkinTwin(SkinnedMeshRenderer source, Transform parent, Material[] look, Mesh shape = null)
    {
        _source = source;
        _sourceBones = source.bones;
        Bones = _sourceBones.Select(bone => ChildOf(parent, bone.name)).ToArray();
        Skin = ChildOf(parent, source.name).gameObject.AddComponent<SkinnedMeshRenderer>();
        Skin.sharedMesh = shape != null ? shape : source.sharedMesh;
        Skin.bones = Bones;
        Skin.sharedMaterials = look;
        Skin.shadowCastingMode = ShadowCastingMode.Off;
        Skin.receiveShadows = false;
        // The bones are not where the mesh was made for
        Skin.updateWhenOffscreen = true;
    }

    public SkinnedMeshRenderer Skin { get; }
    /// <summary>With the same names as the real ones.</summary>
    public Transform[] Bones { get; }
    public bool IsSourceSeen => _source.enabled && _source.gameObject.activeInHierarchy;

    /// <summary>For every frame, after the real one has moved.</summary>
    /// <param name="fromWorld">To where the twin has its parent</param>
    public void Follow(Matrix4x4 fromWorld)
    {
        for (var i = 0; i < Bones.Length; i++)
        {
            var place = fromWorld * _sourceBones[i].localToWorldMatrix;
            Bones[i].SetLocalPositionAndRotation(place.GetPosition(), place.rotation);
            Bones[i].localScale = place.lossyScale;
        }

        for (var i = 0; i < _source.sharedMesh.blendShapeCount; i++)
            Skin.SetBlendShapeWeight(i, _source.GetBlendShapeWeight(i));
    }

    private static Transform ChildOf(Transform parent, string name)
    {
        var child = new GameObject(name).transform;
        child.SetParent(parent, false);
        return child;
    }
}
