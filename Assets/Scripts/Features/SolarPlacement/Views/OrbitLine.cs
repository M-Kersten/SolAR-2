using UnityEngine;

/// <summary>
/// The orbit of a planet. It is brightest behind the planet and fades on its way around, so it shows where the planet comes
/// from. OrbitLine.shader draws it as a circle with a radius of 1 around this object, that begins at its Z axis: the planet.
/// </summary>
[RequireComponent(typeof(MeshRenderer))]
public class OrbitLine : MonoBehaviour
{
    /// <summary>In seconds, for all changes. It never goes on or off at once.</summary>
    private const float FadeDuration = .25f;
    /// <summary>Of the orbit of the planet that the player points at.</summary>
    private const float PointedAtStrength = 2.1f;

    private static readonly int ShownProperty = Shader.PropertyToID("_Shown");
    private static readonly int DrawnProperty = Shader.PropertyToID("_Drawn");

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _look;
    private float _strength = 1;
    private float _drawn = 1;
    private float _light = 1;
    private bool _hasChanged = true;

    /// <summary>It would run through something that the player reads.</summary>
    public bool IsInTheWay { get; set; }
    public bool IsPointedAt { get; set; }

    /// <summary>How much of the orbit there is, from 0 to 1. A planet that is born draws it behind itself.</summary>
    public float Drawn
    {
        set => Change(ref _drawn, value);
    }

    /// <summary>How much light of the sun has arrived here, where 1 is normal.</summary>
    public float Light
    {
        set => Change(ref _light, value);
    }

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _look = new MaterialPropertyBlock();
    }

    private void LateUpdate()
    {
        var goal = IsInTheWay ? 0 : IsPointedAt ? PointedAtStrength : 1;
        Change(ref _strength, Mathf.MoveTowards(_strength, goal, Time.deltaTime / FadeDuration * PointedAtStrength));
        if (!_hasChanged)
            return;

        _hasChanged = false;
        var shown = _strength * _light;
        _renderer.enabled = shown > 0 && _drawn > 0;
        _look.SetFloat(ShownProperty, shown);
        _look.SetFloat(DrawnProperty, _drawn);
        _renderer.SetPropertyBlock(_look);
    }

    private void Change(ref float number, float value)
    {
        _hasChanged |= !Mathf.Approximately(number, value);
        number = value;
    }

    /// <param name="back">How far back from the planet, from 0 to 1</param>
    /// <returns>A place on the orbit, in the world</returns>
    public Vector3 PlaceAt(float back)
    {
        var angle = 2 * Mathf.PI * back;
        return transform.TransformPoint(new Vector3(Mathf.Sin(angle), 0, Mathf.Cos(angle)));
    }
}
