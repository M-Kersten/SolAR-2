using UnityEngine;

/// <summary>
/// The model sun: a ball with fire around it. It is heavy, so it follows the hand of the player with a bit of a delay, and
/// gives a little when they let go of it. Its flames hang back while it moves.
/// </summary>
public class SunView : MonoBehaviour
{
    // It swings about once per second, and is still after two swings
    private const float SwaySpeed = 7;
    private const float SwayDamping = .38f;
    /// <summary>How much of a change in speed the ball does not follow at once.</summary>
    private const float Weight = .16f;
    /// <summary>In metres per second, downwards, when nobody holds it any more.</summary>
    private const float Drop = .13f;
    /// <summary>In metres. It never hangs further from the place where the player holds it.</summary>
    private const float MostSway = .05f;
    /// <summary>A hand trembles. This is how fast the measured speed follows the real one.</summary>
    private const float SpeedSmoothing = 9;
    /// <summary>In seconds. The flames are where the sun was so long ago.</summary>
    private const float FlameDelay = .16f;
    /// <summary>In metres.</summary>
    private const float MostDrag = .14f;
    /// <summary>In metres. Less than this nobody sees.</summary>
    private const float Still = .0002f;

    private static readonly int Shown = Shader.PropertyToID("_Shown");
    private static readonly int Drag = Shader.PropertyToID("_Drag");

    [SerializeField]
    private Renderer _ball;

    [SerializeField]
    private Renderer _fire;

    private readonly Spring _sway = new(SwaySpeed, SwayDamping);
    private MaterialPropertyBlock _look;
    private SolarPlacementView _placement;
    private Vector3 _lastPlace;
    private Vector3 _speed;
    private float _light = 1;
    private bool _isStill = true;

    /// <summary>How bright it is, where 1 is normal.</summary>
    public float Light
    {
        set
        {
            if (Mathf.Approximately(_light, value))
                return;

            _light = value;
            ShowLook();
        }
    }

    private void Awake()
    {
        _look = new MaterialPropertyBlock();
        _placement = GetComponentInParent<SolarPlacementView>(true);
        _placement.OnHeldChanged += GiveALittle;
    }

    private void OnDestroy() => _placement.OnHeldChanged -= GiveALittle;

    private void OnEnable() => _lastPlace = _placement.transform.position;

    private void GiveALittle()
    {
        if (_placement.IsHeld)
            return;

        _sway.Push(Vector3.down * Drop);
        _isStill = false;
    }

    private void LateUpdate()
    {
        var place = _placement.transform.position;
        if (Time.deltaTime <= 0 || _isStill && place == _lastPlace)
            return;

        var before = _speed;
        _speed = Vector3.Lerp(_speed, (place - _lastPlace) / Time.deltaTime, Smoothing.Step(SpeedSmoothing));
        _lastPlace = place;
        _sway.Push((before - _speed) * Weight * SwaySpeed);
        var sway = Vector3.ClampMagnitude(_sway.Move(Vector3.zero, Time.deltaTime), MostSway);
        _isStill = sway.magnitude < Still && _sway.Speed.magnitude < Still && _speed.magnitude < Still;
        if (_isStill)
        {
            _sway.Jump(Vector3.zero);
            _speed = sway = Vector3.zero;
        }

        transform.position = place + sway;
        ShowLook();
    }

    private void ShowLook()
    {
        _look.SetFloat(Shown, _light);
        _ball.SetPropertyBlock(_look);
        _look.SetVector(Drag, Vector3.ClampMagnitude((_speed + _sway.Speed) * -FlameDelay, MostDrag));
        _fire.SetPropertyBlock(_look);
    }
}
