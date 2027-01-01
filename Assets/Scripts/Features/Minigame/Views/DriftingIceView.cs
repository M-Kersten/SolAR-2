using System.Collections;
using UnityEngine;

/// <summary>
/// A piece of ice as big as a house. It comes from the rings, goes slowly past the player and away again. It always turns past
/// them equally fast, so there is time to look at it, and it never comes closer than its nearest place.
/// </summary>
public class DriftingIceView : MonoBehaviour
{
    // In degrees before and after the nearest place. It is 800 metres away there, so it is only a dot
    private const float FirstAngle = -89.2f;
    private const float LastAngle = 89.2f;
    /// <summary>When the player has it in front of them. Before that it comes in faster</summary>
    private const float Nearby = 72;
    /// <summary>In degrees per second, for every second.</summary>
    private const float Braking = 9.2f;
    private const float FadeAngle = .05f;

    private static readonly Vector3 Axis = new Vector3(.3f, 1, .15f).normalized;
    private const float TurnSpeed = 5;

    [SerializeField, Tooltip("Where it is closest to the player: to the right of this object, up (both in degrees) and how far (in metres)")]
    private Vector3 _nearest = new(-42, 25, 11.5f);

    [SerializeField, Tooltip("How much it goes down on the way, for every metre")]
    private float _slope = .22f;

    [SerializeField, Tooltip("In degrees per second")]
    private float _speed = 8;

    [SerializeField]
    private Renderer _ice;

    [SerializeField]
    private AudioSource _rumble;

    private MenuModel _menuModel;
    private float _size;
    private float _loudest;

    /// <summary>In degrees from its nearest place. Below 0 it still has to come there.</summary>
    public float Angle { get; private set; }
    public bool IsThere => _ice.enabled;
    public Vector3 Place => _ice.transform.position;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _size = _ice.transform.localScale.x;
        _loudest = _rumble.volume;
        _ice.enabled = false;
    }

    private void OnDisable() => _ice.enabled = false;

    /// <param name="eyes">Of the player</param>
    public IEnumerator Drift(Vector3 eyes)
    {
        var turn = transform.rotation * Quaternion.Euler(-_nearest.y, _nearest.x, 0);
        var nearest = turn * Vector3.forward * _nearest.z;
        var way = (turn * Vector3.right + Vector3.down * _slope).normalized;
        var ice = _ice.transform;
        _ice.enabled = true;
        _rumble.Play();
        for (Angle = FirstAngle; Angle < LastAngle;)
        {
            var along = Mathf.Tan(Angle * Mathf.Deg2Rad) * _nearest.z;
            ice.position = eyes + nearest + way * along;
            ice.localScale = Vector3.one * (_size * Mathf.Min(1, (LastAngle - Angle) / FadeAngle));
            _rumble.volume = _loudest * Mathf.Cos(Angle * Mathf.Deg2Rad);
            yield return null;
            if (_menuModel.IsOpen)
                continue;

            Angle += SpeedAt(Angle) * Time.deltaTime;
            ice.Rotate(Axis, TurnSpeed * Time.deltaTime, Space.World);
        }

        _rumble.Stop();
        _ice.enabled = false;
    }

    /// <summary>In degrees per second. When it is past the player it goes straight on, as fast as it went.</summary>
    private float SpeedAt(float angle)
    {
        var beyond = Mathf.Abs(angle) - Nearby;
        if (beyond <= 0)
            return _speed;
        if (angle < 0)
            return Mathf.Sqrt(_speed * _speed + 2 * Braking * beyond);

        var smaller = Mathf.Cos(angle * Mathf.Deg2Rad) / Mathf.Cos(Nearby * Mathf.Deg2Rad);
        return _speed * smaller * smaller;
    }
}
