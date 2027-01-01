using System;
using UnityEngine;

/// <summary>Ice that a surfboard or a hand throws up. All of it is one mesh, and the shader knows where every grain is on its way.</summary>
[Serializable]
public class IceSpray
{
    private static readonly int Spray = Shader.PropertyToID("_Spray");
    private static readonly int Way = Shader.PropertyToID("_Way");

    [SerializeField, Tooltip("With the shader Ring Spray, and the same axes as the ring")]
    private Renderer _renderer;

    private MaterialPropertyBlock _look;
    private float _amount;

    /// <summary>For every frame.</summary>
    /// <param name="place">Where it comes from, in the world</param>
    /// <param name="way">Which way it flies, in the axes of the ring. In metres per second</param>
    /// <param name="spread">Over how many metres it starts, along the ring</param>
    /// <param name="amount">From 0 to 1</param>
    /// <param name="stream">How fast the ice goes past, in metres per second</param>
    /// <param name="drag">How quickly the ring takes it along, per second</param>
    public void Show(Vector3 place, Vector3 way, float spread, float amount, float size, float stream, float drag)
    {
        _look ??= new MaterialPropertyBlock();
        _amount = Mathf.Lerp(_amount, amount, Smoothing.Step(8));
        _renderer.enabled = _amount > .01f;
        if (!_renderer.enabled)
            return;

        _renderer.transform.position = place;
        _look.SetVector(Spray, new Vector4(_amount, size, stream, drag));
        _look.SetVector(Way, new Vector4(way.x, way.y, way.z, spread));
        _renderer.SetPropertyBlock(_look);
    }

    public void Stop()
    {
        _amount = 0;
        _renderer.enabled = false;
    }
}
