using UnityEngine;

/// <summary>A wind meter with cups on a pole. The wind here is far too much for it: the needle lies against its pin, and at last the cups fly off.</summary>
public class WindMeterView : MonoBehaviour
{
    // In degrees. The needle points up when it isn't turned, and the player looks along Z
    private const float Calm = 135;
    private const float AtPin = -148;
    private const float Tremble = 2.2f;
    private const float NeedleSpeed = 1.6f;

    // In degrees per second
    private const float FirstSpeed = 700;
    private const float LastSpeed = 2600;
    private const float SpeedingUp = 420;

    // In metres and seconds
    private const float Forward = 21;
    private const float Upward = 1.3f;
    private const float Aside = .7f;
    private const float FliesFor = 2;

    [SerializeField]
    private Transform _needle;

    [SerializeField, Tooltip("They turn around their Y axis")]
    private Transform _cups;

    [SerializeField, Tooltip("When they fly off")]
    private AudioSource _breakSound;

    private Vector3 _place;
    private float _speed = FirstSpeed;
    private float _angle = Calm;
    private float _flown = -1;

    private bool IsBroken => _flown >= 0;

    private void Awake() => _place = _cups.localPosition;

    /// <summary>The cups are gone with the wind.</summary>
    public void Break()
    {
        if (IsBroken)
            return;

        _flown = 0;
        _breakSound.Play();
    }

    /// <summary>With new cups.</summary>
    public void Restore()
    {
        _flown = -1;
        (_speed, _angle) = (FirstSpeed, Calm);
        _cups.SetLocalPositionAndRotation(_place, Quaternion.identity);
        _cups.gameObject.SetActive(true);
    }

    private void Update()
    {
        _angle = Mathf.Lerp(_angle, AtPin, Smoothing.Step(NeedleSpeed));
        var tremble = Tremble * (Mathf.Sin(Time.time * 47) + .7f * Mathf.Sin(Time.time * 71));
        // It can't go past the pin
        _needle.localRotation = Quaternion.Euler(0, 0, Mathf.Max(AtPin, _angle + tremble));

        _speed = Mathf.MoveTowards(_speed, LastSpeed, SpeedingUp * Time.deltaTime);
        _cups.localRotation = Quaternion.AngleAxis(_speed * Time.deltaTime, Vector3.up) * _cups.localRotation;
        if (!IsBroken || !_cups.gameObject.activeSelf)
            return;

        _flown += Time.deltaTime;
        _cups.localRotation = Quaternion.AngleAxis(500 * Time.deltaTime, new Vector3(1, 0, .4f)) * _cups.localRotation;
        // The wind blows along Z in the world, also when the rail is turned there
        _cups.position = transform.TransformPoint(_place) + new Vector3(Aside * _flown, Upward * _flown, Forward * _flown * Mathf.Min(1, _flown * 2.5f));
        if (_flown > FliesFor)
            _cups.gameObject.SetActive(false);
    }
}
