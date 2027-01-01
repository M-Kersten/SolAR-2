using UnityEngine;

/// <summary>
/// The stones between Mars and Jupiter: what was left when the planets were born. AsteroidBelt.shader lets them go around.
/// </summary>
[RequireComponent(typeof(MeshRenderer))]
public class AsteroidBeltView : MonoBehaviour
{
    private static readonly int ShownProperty = Shader.PropertyToID("_Shown");
    private static readonly int Clear = Shader.PropertyToID("_Clear");

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _look;
    private float _shown;
    private Vector4 _clear;

    /// <summary>How many of the stones are there, from 0 to 1.</summary>
    public float Shown
    {
        set
        {
            if (_shown == value)
                return;

            _shown = value;
            UpdateLook();
        }
    }

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _look = new MaterialPropertyBlock();
        UpdateLook();
    }

    /// <summary>No stone floats between the player and something that they read.</summary>
    /// <param name="radius">In metres. With 0 there is nothing to read</param>
    public void KeepClear(Vector3 middle, float radius)
    {
        _clear = new Vector4(middle.x, middle.y, middle.z, radius);
        UpdateLook();
    }

    private void UpdateLook()
    {
        // The planets are switched off until the sun has its place, and then this has not started yet
        if (_look == null)
            return;

        _look.SetFloat(ShownProperty, _shown);
        _look.SetVector(Clear, _clear);
        _renderer.SetPropertyBlock(_look);
        _renderer.enabled = _shown > 0;
    }
}
