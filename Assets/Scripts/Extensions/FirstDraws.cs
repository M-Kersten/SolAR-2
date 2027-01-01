using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

/// <summary>
/// The graphics chip gets ready for a material when it is drawn for the first time, and that can stop the picture for a moment. For dust
/// that only flies up at the landing that would be in full view. So while the player sees nothing, this draws a triangle without a
/// size with every material that can still show up. It has the same corners as the real shape, because the chip gets ready for those too.
/// </summary>
public static class FirstDraws
{
    /// <summary>In metres. It only has to be somewhere in view, and close enough to throw a shadow.</summary>
    private const float Distance = 1;
    /// <summary>In seconds. By then the triangles have been drawn.</summary>
    private const float Lifetime = 1;

    /// <summary>Of flat particles, that Unity makes itself. That is why they are not in any mesh.</summary>
    private static readonly VertexAttributeDescriptor[] ParticleCorners =
    {
        new(VertexAttribute.Position),
        new(VertexAttribute.Normal),
        new(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4),
        new(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2)
    };

    /// <summary>Of everything in the scene around these eyes, also what is switched off.</summary>
    /// <param name="soon">A prefab that comes into view later without any black before it</param>
    public static void Make(Camera eyes, GameObject soon = null)
    {
        var made = new HashSet<(Material, int, ShadowCastingMode, bool)>();
        var triangles = new Dictionary<int, Mesh>();
        foreach (var root in eyes.gameObject.scene.GetRootGameObjects())
            Draw(root, eyes, made, triangles);
        if (soon != null)
            Draw(soon, eyes, made, triangles);

        foreach (var triangle in triangles.Values)
            Object.Destroy(triangle, Lifetime);
    }

    private static void Draw(GameObject root, Camera eyes, HashSet<(Material, int, ShadowCastingMode, bool)> made,
        Dictionary<int, Mesh> triangles)
    {
        var place = eyes.transform.position + eyes.transform.forward * Distance;
        foreach (var renderer in root.GetComponentsInChildren<Renderer>(true))
        {
            var corners = CornersOf(renderer);
            if (corners == null)
                continue;

            var kind = KindOf(corners);
            // In a mirrored shape the front of a triangle is on the other side
            var isMirrored = renderer.localToWorldMatrix.determinant < 0;
            foreach (var material in renderer.sharedMaterials)
            {
                if (material == null || !made.Add((material, kind, renderer.shadowCastingMode, isMirrored)))
                    continue;

                if (!triangles.TryGetValue(kind, out var triangle))
                    triangles[kind] = triangle = MakeTriangle(corners);
                var settings = new RenderParams(material)
                {
                    camera = eyes,
                    layer = renderer.gameObject.layer,
                    lightProbeUsage = renderer.lightProbeUsage,
                    receiveShadows = renderer.receiveShadows,
                    reflectionProbeUsage = renderer.reflectionProbeUsage,
                    renderingLayerMask = renderer.renderingLayerMask,
                    shadowCastingMode = renderer.shadowCastingMode,
                    worldBounds = new Bounds(place, Vector3.one * .1f)
                };
                Graphics.RenderMesh(settings, triangle, 0, Matrix4x4.TRS(place, Quaternion.identity, new Vector3(isMirrored ? -1 : 1, 1, 1)));
            }
        }
    }

    /// <summary>What the graphics chip gets for every corner. Null for lines, and for something without a shape.</summary>
    private static VertexAttributeDescriptor[] CornersOf(Renderer renderer) => renderer switch
    {
        MeshRenderer => renderer.TryGetComponent<MeshFilter>(out var filter) && filter.sharedMesh != null
            ? filter.sharedMesh.GetVertexAttributes()
            : null,
        // The bones have moved the corners before they are drawn
        SkinnedMeshRenderer { sharedMesh: not null } skinned => Array.FindAll(skinned.sharedMesh.GetVertexAttributes(),
            corner => corner.attribute is not (VertexAttribute.BlendWeight or VertexAttribute.BlendIndices)),
        ParticleSystemRenderer { renderMode: not (ParticleSystemRenderMode.Mesh or ParticleSystemRenderMode.None) } =>
            ParticleCorners,
        _ => null
    };

    private static int KindOf(VertexAttributeDescriptor[] corners)
    {
        var kind = corners.Length;
        foreach (var corner in corners)
            kind = HashCode.Combine(kind, corner);
        return kind;
    }

    /// <summary>Three times the same corner. So nobody can see it, wherever a shader moves it to.</summary>
    private static Mesh MakeTriangle(VertexAttributeDescriptor[] corners)
    {
        var mesh = new Mesh { name = "First draw" };
        mesh.SetVertexBufferParams(1, corners);
        mesh.SetIndexBufferParams(3, IndexFormat.UInt16);
        const MeshUpdateFlags asItIs = MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontRecalculateBounds;
        mesh.SetIndexBufferData(new ushort[3], 0, 0, 3, asItIs);
        mesh.SetSubMesh(0, new SubMeshDescriptor(0, 3), asItIs);
        mesh.UploadMeshData(true);
        return mesh;
    }
}
