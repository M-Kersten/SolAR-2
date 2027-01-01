using System.Collections;
using UnityEngine;

/// <summary>
/// Somebody flies far away from the deck, looks the other way, and comes back step by step. A light shows how well they hear
/// what the player does. Their voice comes from the same direction, but from so close that the player can hear it.
/// </summary>
public class FarGuestView : MonoBehaviour
{
    // In metres and seconds
    private const float SlowStart = 1.7f;
    private const float Speed = 21;
    /// <summary>In degrees for every metre per second, per second. It leans over to where it goes, and back when it brakes.</summary>
    private const float LeanPerPush = .35f;
    private const float MostLean = 7;
    private const float StillAngle = .02f;
    private const float VoiceDistance = 5;
    /// <summary>The light is on the side of the player.</summary>
    private const float LightInFront = .9f;

    // In degrees
    /// <summary>With all the haze around it. The light itself is a tenth of that.</summary>
    private const float LightSize = 9;
    private const float Horizon = 2;
    private const float FarHeight = 14;
    private const float FarDistance = 45;

    // Without any sound it is still there: a weak light that comes and goes
    private const float WeakLight = .16f;
    private const float PulseDuration = 2.6f;
    private const float LightSpeed = 9;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField]
    private SpacecraftView _guest;

    [SerializeField]
    private WholeBodyView _body;

    [SerializeField, Tooltip("The middle of who flies away")]
    private Transform _middle;

    [SerializeField]
    private Renderer _light;

    [SerializeField, Tooltip("With the same name as the real mouth")]
    private Mouth _farMouth;

    [SerializeField]
    private AudioSource _flightSound;

    private PlayerRig _playerRig;
    private MaterialPropertyBlock _look;
    private Transform _flying;
    private Vector3 _home;
    /// <summary>Where the player was when it left.</summary>
    private Vector3 _eyes;
    private float _brightness;
    private readonly Spring _lean = new(3, .6f);
    /// <summary>In metres per second, per second.</summary>
    private Vector3 _push;

    /// <summary>In metres from the player. 0 when it is back.</summary>
    public float Distance { get; private set; }

    /// <summary>From 0 to 1: how well it hears the player.</summary>
    public float Hearing { get; set; }

    /// <summary>The middle of it, in the world.</summary>
    public Vector3 Place => _middle.position;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _look = new MaterialPropertyBlock();
        _flying = _guest.transform;
        _home = _flying.localPosition;
        _light.enabled = false;
    }

    /// <summary>The player left in the middle of the game.</summary>
    public void StayHome()
    {
        _flying.localPosition = _home;
        _body.FacePlayer();
        Distance = Hearing = _brightness = 0;
        _light.enabled = false;
        _flightSound.Stop();
        _push = Vector3.zero;
        _lean.Jump(Vector3.zero);
    }

    private void Update()
    {
        var lean = Vector3.ClampMagnitude(new Vector3(_push.z, 0, -_push.x) * LeanPerPush, MostLean);
        var tilt = _lean.Move(lean, Time.deltaTime);
        _body.Tilt = _push == Vector3.zero && tilt.magnitude < StillAngle && _lean.Speed.magnitude < StillAngle ? Vector3.zero : tilt;
    }

    /// <summary>Away from the player, or closer again.</summary>
    /// <param name="distance">In metres from the player</param>
    /// <param name="turned">In degrees: 180 when it looks the other way</param>
    public IEnumerator FlyTo(float distance, float turned)
    {
        if (Distance == 0)
            _eyes = _playerRig.Camera.transform.position;

        Distance = distance;
        var ahead = Vector3.ProjectOnPlane(HomePlace - _eyes, Vector3.up).normalized;
        _body.Face(Quaternion.AngleAxis(turned, Vector3.up) * -ahead);
        var height = Mathf.Lerp(Horizon, FarHeight, Mathf.Sqrt(distance / FarDistance));
        var direction = Quaternion.AngleAxis(-height, Vector3.Cross(Vector3.up, ahead)) * ahead;
        yield return Fly(_eyes + direction * distance - (_middle.position - _flying.position));
    }

    /// <summary>To where the player met it, with its face to the player.</summary>
    public IEnumerator ComeHome()
    {
        _body.FacePlayer();
        yield return Fly(HomePlace);
        _flying.localPosition = _home;
        Distance = 0;
    }

    private Vector3 HomePlace => _flying.parent.TransformPoint(_home);

    private IEnumerator Fly(Vector3 goal)
    {
        var start = _flying.position;
        var duration = SlowStart + Vector3.Distance(start, goal) / Speed;
        _flightSound.Play();
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            _flying.position = Vector3.Lerp(start, goal, Mathf.SmoothStep(0, 1, time / duration));
            _push = (goal - start) * ((6 - 12 * time / duration) / (duration * duration));
            yield return null;
        }

        _push = Vector3.zero;
        _flying.position = goal;
    }

    /// <summary>After it has moved.</summary>
    private void LateUpdate()
    {
        var isAway = Distance > 0;
        var eyes = _playerRig.Camera.transform.position;
        var toLight = Place - eyes;
        _farMouth.transform.position = eyes + toLight.normalized * Mathf.Min(VoiceDistance, toLight.magnitude);

        var pulse = .5f - .5f * Mathf.Cos(Time.time / PulseDuration * 2 * Mathf.PI);
        var goal = isAway ? Mathf.Lerp(WeakLight * pulse, 1, Hearing) : 0;
        _brightness = Mathf.Lerp(_brightness, goal, Smoothing.Step(LightSpeed));
        _light.enabled = _brightness > .01f;
        if (!_light.enabled)
            return;

        var distance = toLight.magnitude - LightInFront;
        _light.transform.SetPositionAndRotation(eyes + toLight.normalized * distance, Quaternion.LookRotation(toLight));
        _light.transform.localScale = Vector3.one * (2 * distance * Mathf.Tan(LightSize / 2 * Mathf.Deg2Rad));
        _look.SetFloat(Strength, _brightness);
        _light.SetPropertyBlock(_look);
    }
}
