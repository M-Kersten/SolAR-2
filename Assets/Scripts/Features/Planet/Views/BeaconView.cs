using UnityEngine;

/// <summary>A small light far away that slowly gets brighter and darker, so the player wants to know what it is.</summary>
[RequireComponent(typeof(Renderer))]
public class BeaconView : MonoBehaviour
{
    private static readonly int Brightness = Shader.PropertyToID("_Brightness");

    [SerializeField, Tooltip("From the start of one flash to the start of the next, in seconds")]
    private float _interval = 3.2f;

    [SerializeField, Range(0, 1), Tooltip("The part of that time in which it is on")]
    private float _share = .6f;

    [SerializeField, Range(0, 3)]
    private float _brightest = 1.6f;

    [SerializeField, Range(0, 3), Tooltip("What is left of it in between")]
    private float _least = .15f;

    private Renderer _renderer;
    private MaterialPropertyBlock _properties;

    private void Awake()
    {
        _renderer = GetComponent<Renderer>();
        _properties = new MaterialPropertyBlock();
    }

    private void Update()
    {
        var passed = Time.time % _interval / (_interval * _share);
        var strength = passed < 1 ? Mathf.Pow(Mathf.Sin(passed * Mathf.PI), 2) : 0;
        _properties.SetFloat(Brightness, Mathf.Lerp(_least, _brightest, strength));
        _renderer.SetPropertyBlock(_properties);
    }
}
