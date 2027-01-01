using DG.Tweening;
using UnityEngine;

/// <summary>
/// A yellow arrow that shows the player what they need. It hangs next to it, with the tip towards it. When the player looks
/// somewhere else, the arrow comes into their view and points in the direction in which they have to turn.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class HelpArrowView : MonoBehaviour
{
    // The model is 15 cm long, and looks like that from this distance. Further away it grows, so it always looks as large
    private const float RealDistance = 1.35f;
    private const float Gap = .014f;
    // It never goes further from the middle than this, in degrees. Some places are as wide as the view
    private const float LargestAngle = 11;

    // From the middle of the view, in degrees. It takes more to lose sight of something than to find it
    private const float FoundAngle = 27;
    private const float LostAngle = 34;
    // Where the arrow is while the player has to turn: in view, but not in front of what they look at
    private const float TurnAngle = 15;
    private const float TurnDistance = 1;

    private const float FollowSpeed = 7;
    // It taps twice and then waits, like the finger of somebody who shows something. In metres and seconds
    private const float TapLength = .026f;
    private const float TapForward = .12f;
    private const float TapBack = .2f;
    private const int Taps = 2;
    private const float TapEvery = 2.6f;
    /// <summary>Time to get there first, before it taps.</summary>
    private const float FirstTap = .5f;
    /// <summary>How flat it gets for a moment when it touches.</summary>
    private const float Squash = .08f;
    private const float FloatLength = .003f;
    private const float FloatSpeed = 1.7f;
    private const float AppearDuration = .34f;
    private const float DisappearDuration = .16f;

    [SerializeField, Tooltip("Points down, with the tip in the middle of this object")]
    private Transform _arrow;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private HelpModel _helpModel;
    private PlayerRig _playerRig;
    /// <summary>From the eyes of the player.</summary>
    private Vector3 _place;
    private Vector3 _pointing;
    /// <summary>In seconds, since the arrow came.</summary>
    private float _time;
    private bool _isShown;
    private bool _isInView;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _helpModel = App.Get<HelpModel>();
        _playerRig = App.Get<PlayerRig>();
        _arrow.localScale = Vector3.zero;
        _arrow.gameObject.SetActive(false);
    }

    /// <summary>After the player and what it points at have moved.</summary>
    private void LateUpdate()
    {
        var target = _helpModel.Target;
        if (target.HasValue)
            Follow(target.Value);
        if (target.HasValue != _isShown)
            Show(target.HasValue);
        if (_arrow.gameObject.activeSelf)
            Hang();
    }

    private void Show(bool isShown)
    {
        _isShown = isShown;
        _arrow.DOKill();
        if (!isShown)
        {
            _arrow.DOScale(0, DisappearDuration)
                .SetEase(Ease.InQuad)
                .OnComplete(() => _arrow.gameObject.SetActive(false))
                .SetLink(gameObject);
            return;
        }

        _time = 0;
        _arrow.gameObject.SetActive(true);
        _arrow.DOScale(1, AppearDuration).SetEase(Ease.OutBack).SetLink(gameObject);
        _audioSource.PlayOneShot(_sound);
    }

    private void Follow(HelpTarget target)
    {
        var head = _playerRig.Camera.transform;
        var angle = Vector3.Angle(head.forward, target.Bounds.center - head.position);
        _isInView = angle < (_isInView ? LostAngle : FoundAngle);
        var (place, pointing) = _isInView ? NextTo(target, head.position) : TowardsTurn(target, head);

        // It starts where it has to be, and flies from there
        var step = _arrow.gameObject.activeSelf ? Smoothing.Step(FollowSpeed) : 1;
        _place = Vector3.Lerp(_place, place, step);
        _pointing = Vector3.Slerp(_pointing, pointing, step);
    }

    private static (Vector3 Place, Vector3 Pointing) NextTo(HelpTarget target, Vector3 eyes)
    {
        var bounds = target.Bounds;
        var middle = bounds.center - eyes;
        var right = Vector3.Cross(Vector3.up, middle).normalized;
        var up = Vector3.Cross(middle, right).normalized;
        var side = (right * target.Side.x + up * target.Side.y).normalized;

        var size = Mathf.Abs(side.x) * bounds.extents.x + Mathf.Abs(side.y) * bounds.extents.y + Mathf.Abs(side.z) * bounds.extents.z;
        var largest = middle.magnitude * Mathf.Tan(LargestAngle * Mathf.Deg2Rad);
        return (middle + side * (Mathf.Min(size, largest) * target.Side.magnitude), -side);
    }

    /// <summary>Turning goes to the left or right. Only when the player already looks that way, it can also be up or down.</summary>
    private static (Vector3 Place, Vector3 Pointing) TowardsTurn(HelpTarget target, Transform head)
    {
        var gaze = Quaternion.LookRotation(head.forward);
        var toTarget = Quaternion.LookRotation(target.Bounds.center - head.position);
        var turn = Mathf.DeltaAngle(gaze.eulerAngles.y, toTarget.eulerAngles.y);
        var tilt = Mathf.DeltaAngle(gaze.eulerAngles.x, toTarget.eulerAngles.x);
        var way = new Vector2(turn, Mathf.Abs(turn) > LostAngle ? 0 : -tilt).normalized;

        var place = gaze * Quaternion.Euler(-way.y * TurnAngle, way.x * TurnAngle, 0) * Vector3.forward * TurnDistance;
        return (place, gaze * way);
    }

    private void Hang()
    {
        var size = _place.magnitude / RealDistance;
        _time += Time.deltaTime;
        var touch = TouchAt(_time);
        var away = TapLength * (1 - touch) + FloatLength * (1 + Mathf.Sin(_time * FloatSpeed));
        var flat = Squash * Mathf.InverseLerp(.75f, 1, touch);
        transform.SetPositionAndRotation(
            _playerRig.Camera.transform.position + _place - _pointing * ((Gap + away) * size),
            Quaternion.LookRotation(Vector3.ProjectOnPlane(_place, _pointing), -_pointing));
        transform.localScale = new Vector3(1 + flat / 2, 1 - flat, 1 + flat / 2) * size;
    }

    /// <summary>From 0 to 1: how close its tip is to what it points at. Quickly there, slower back.</summary>
    private static float TouchAt(float time)
    {
        if (time < FirstTap)
            return 0;

        time = (time - FirstTap) % TapEvery;
        var tap = Mathf.FloorToInt(time / (TapForward + TapBack));
        if (tap >= Taps)
            return 0;

        time -= tap * (TapForward + TapBack);
        return time < TapForward ? Mathf.SmoothStep(0, 1, time / TapForward) : Mathf.SmoothStep(1, 0, (time - TapForward) / TapBack);
    }
}
