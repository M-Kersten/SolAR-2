using UnityEngine;

/// <summary>
/// Turns a spacecraft as a whole to what it looks at. Voyager 2 has to: its neck got stuck at Saturn, so at Uranus it moved
/// with its whole body to follow what it took a photo of. It is heavy, so it starts and stops slowly.
/// </summary>
public class WholeBodyView : MonoBehaviour
{
    // In seconds, and in degrees per second
    private const float TurnTime = .75f;
    private const float MostSpeed = 110;
    /// <summary>For what is high in the sky, it leans back this part of the way. Its head does the rest.</summary>
    private const float Lean = .4f;
    // In degrees
    private const float AlmostThere = .3f;

    [SerializeField]
    private SpacecraftView _guest;

    private Transform _body;
    /// <summary>How it looks at the player.</summary>
    private Quaternion _home;
    private Vector3? _direction;
    private float _turned;
    private float _turnSpeed;
    private float _leaned;
    private float _leanSpeed;
    private bool _isAway;
    private bool _wasTilted;

    private void Awake()
    {
        _body = _guest.transform;
        _home = _body.localRotation;
    }

    /// <summary>To something in the sky. It can be called in every frame, for something that moves.</summary>
    /// <param name="direction">In the world</param>
    public void Face(Vector3 direction)
    {
        _direction = direction;
        _isAway = true;
    }

    public void FacePlayer() => _direction = null;

    /// <summary>On top of all that: it leans over when it flies faster or slower. In degrees, in the world. Zero when it hangs still</summary>
    public Vector3 Tilt { get; set; }

    private void Update()
    {
        if (_isAway)
            Turn();
        if (Tilt != Vector3.zero || _wasTilted)
            _body.rotation = Quaternion.Euler(Tilt) * _body.parent.rotation * _home * Quaternion.Euler(_leaned, _turned, 0);
        _wasTilted = Tilt != Vector3.zero;
    }

    private void Turn()
    {
        var goal = Vector2.zero;
        if (_direction is { } direction)
        {
            var local = Quaternion.Inverse(_body.parent.rotation * _home) * direction;
            goal.x = Mathf.Atan2(local.x, local.z) * Mathf.Rad2Deg;
            goal.y = -Mathf.Asin(Mathf.Clamp(local.normalized.y, -1, 1)) * Mathf.Rad2Deg * Lean;
        }

        _turned = Mathf.SmoothDampAngle(_turned, goal.x, ref _turnSpeed, TurnTime, MostSpeed);
        _leaned = Mathf.SmoothDampAngle(_leaned, goal.y, ref _leanSpeed, TurnTime, MostSpeed);
        _body.localRotation = _home * Quaternion.Euler(_leaned, _turned, 0);
        if (_direction != null || Mathf.Abs(Mathf.DeltaAngle(_turned, 0)) + Mathf.Abs(_leaned) > AlmostThere)
            return;

        _body.localRotation = _home;
        _turned = _turnSpeed = _leaned = _leanSpeed = 0;
        _isAway = false;
    }
}
