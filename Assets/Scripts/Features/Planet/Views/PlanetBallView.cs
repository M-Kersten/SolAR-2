using UnityEngine;

/// <summary>
/// The ball of a planet with its rings, under the planet that the player points at. PlanetBall.shader does the turning, the
/// clouds and the night. Only this ball comes forward when the player points at it: what they point at stays where it is.
/// </summary>
public class PlanetBallView : MonoBehaviour
{
    /// <summary>How far it comes to the player, as a part of their distance.</summary>
    private const float Forward = .09f;
    // It is there after a third of a second, and goes a little too far
    private const float ForwardSpeed = 13;
    private const float ForwardDamping = .72f;
    /// <summary>Less than this nobody sees.</summary>
    private const float Still = .001f;

    private static readonly int ShownProperty = Shader.PropertyToID("_Shown");
    private static readonly int HeatProperty = Shader.PropertyToID("_Heat");

    [SerializeField, Tooltip("The ball, and the rings if it has them")]
    private Renderer[] _parts;

    private readonly Spring _forward = new(ForwardSpeed, ForwardDamping);
    private MaterialPropertyBlock _look;
    private PlayerRig _playerRig;
    private float _light = 1;
    private float _heat;

    public bool IsPointedAt { get; set; }

    /// <summary>How much light of the sun has arrived here, where 1 is normal.</summary>
    public float Light
    {
        set => Change(ref _light, value, ShownProperty);
    }

    /// <summary>A planet that is just born still glows, from 0 to 1.</summary>
    public float Heat
    {
        set => Change(ref _heat, value, HeatProperty);
    }

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        _playerRig = App.Get<PlayerRig>();
    }

    private void OnDisable()
    {
        IsPointedAt = false;
        _forward.Jump(Vector3.zero);
        transform.localPosition = Vector3.zero;
    }

    private void LateUpdate()
    {
        var goal = IsPointedAt ? 1 : 0;
        if (goal == 0 && _forward.Value.x == 0)
            return;

        var way = _forward.Move(Vector3.right * goal, Time.deltaTime).x;
        if (goal == 0 && Mathf.Abs(way) < Still && Mathf.Abs(_forward.Speed.x) < Still)
        {
            _forward.Jump(Vector3.zero);
            way = 0;
        }

        var planet = transform.parent.position;
        transform.position = Vector3.LerpUnclamped(planet, _playerRig.Camera.transform.position, way * Forward);
    }

    private void Change(ref float number, float value, int property)
    {
        if (Mathf.Approximately(number, value))
            return;

        number = value;
        _look.SetFloat(property, value);
        foreach (var part in _parts)
            part.SetPropertyBlock(_look);
    }
}
