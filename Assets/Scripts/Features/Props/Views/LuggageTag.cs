using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A paper tag with the name of what the player points at. It drops from it on twine, dangles, and turns a little around its
/// twine. A large tag swings slower than a small one.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class LuggageTag : MonoBehaviour
{
    // Beyond this distance the tag grows, so it stays readable
    private const float ReadableDistance = 1.2f;
    private const float DropDuration = .13f;
    private const float GrowDuration = .16f;
    private const float SmallestSize = .3f;
    private const float DisappearDuration = .12f;

    // From the knot to the middle of the tag, in metres
    private const float Length = .118f;
    private const float Damping = 3.6f;
    /// <summary>In degrees per second. A tag that is twice as large gets less, or it would hang on its side.</summary>
    private const float SwingPush = 200;
    private const float LeastSwingPush = 130;
    private const float PushToPlayer = 40;

    // Twine untwists. In degrees and per second
    private const float Twist = 14;
    private const float TwistSpeed = 2.1f;
    private const float TwistFade = 1.1f;

    /// <summary>In degrees. The words stay readable up to here, and a tag that always turns along looks like a screen.</summary>
    private const float LooksAway = 25;
    private const float TurnSpeed = 3;

    [SerializeField, Tooltip("Everything that the player sees, hanging from this object")]
    private Transform _visuals;

    [SerializeField]
    private Transform _tag;

    [SerializeField]
    private Transform _twine;

    [SerializeField]
    private PropWords _name;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private PlayerRig _playerRig;
    private Component _owner;
    private Func<Vector3> _place;
    private Swing _swing;
    private Tween _drop;
    private Vector3 _tagPlace;
    private Vector3 _twinePlace;
    private Vector3 _twineSize;
    private float _hung;
    private float _out;
    private bool _isTurning;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _playerRig = App.Get<PlayerRig>();
        (_tagPlace, _twinePlace, _twineSize) = (_tag.localPosition, _twine.localPosition, _twine.localScale);
    }

    private void Start() => _visuals.gameObject.SetActive(false);

    /// <summary>Hangs the tag on its owner, in a place that can move.</summary>
    public void Hang(Component owner, Func<Vector3> place, ScriptableObject about)
    {
        _owner = owner;
        _place = place;
        Follow();
        transform.FacePlayerUpright(_playerRig.Camera);
        _name.Show(about);
        _visuals.gameObject.SetActive(true);
        _audioSource.PlayOneShot(_sound);

        var size = transform.localScale.x;
        _swing = new Swing(Length * size, Damping);
        _swing.Push(PushToPlayer, Mathf.Max(LeastSwingPush, SwingPush / Mathf.Sqrt(size)));
        _hung = 0;
        _isTurning = false;

        _drop.Kill();
        ShowDrop(0);
        _drop = DOVirtual.Float(0, GrowDuration, GrowDuration, ShowDrop).SetEase(Ease.Linear).SetLink(gameObject);
    }

    public void Remove()
    {
        if (!_visuals.gameObject.activeSelf)
            return;

        _drop.Kill();
        _drop = DOVirtual.Float(_out, 0, DisappearDuration, PullUp)
            .SetEase(Ease.InQuad)
            .OnComplete(() => _visuals.gameObject.SetActive(false))
            .SetLink(gameObject);
    }

    /// <summary>The tag falls, and pulls the twine along.</summary>
    private void ShowDrop(float time)
    {
        var fall = Mathf.Clamp01(time / DropDuration);
        Put(fall * fall, Mathf.Lerp(SmallestSize, 1, Mathf.Sqrt(time / GrowDuration)));
    }

    private void PullUp(float length) => Put(length, Mathf.Lerp(SmallestSize, 1, length));

    /// <param name="length">Of the twine, from 0 to 1</param>
    /// <param name="size">Of the tag</param>
    private void Put(float length, float size)
    {
        _out = length;
        var twine = 2 * _twineSize.y;
        _twine.localScale = new Vector3(_twineSize.x, _twineSize.y * length, _twineSize.z);
        _twine.localPosition = _twinePlace * length;
        _tag.localScale = Vector3.one * size;
        _tag.localPosition = new Vector3(_tagPlace.x, -twine * length + (_tagPlace.y + twine) * size, _tagPlace.z);
    }

    // After what it hangs on has moved, also while it disappears
    private void LateUpdate()
    {
        if (_owner == null || !_visuals.gameObject.activeSelf)
            return;

        Follow();
        FacePlayer();
        _hung += Time.deltaTime;
        _visuals.localRotation = _swing.Move(transform.position, transform.rotation, Time.deltaTime);
        var twist = Twist * Mathf.Exp(-TwistFade * _hung) * Mathf.Sin(TwistSpeed * _hung);
        _tag.localRotation = Quaternion.AngleAxis(twist, Vector3.up);
    }

    private void Follow()
    {
        transform.position = _place();
        var distance = Vector3.Distance(transform.position, _playerRig.Camera.transform.position);
        transform.localScale = Vector3.one * Mathf.Max(1, distance / ReadableDistance);
    }

    private void FacePlayer()
    {
        var toTag = Vector3.ProjectOnPlane(transform.position - _playerRig.Camera.transform.position, Vector3.up);
        if (toTag == Vector3.zero)
            return;

        var facing = Quaternion.LookRotation(toTag);
        var away = Quaternion.Angle(transform.rotation, facing);
        _isTurning = away > LooksAway || _isTurning && away > 1;
        if (_isTurning)
            transform.rotation = Quaternion.Slerp(transform.rotation, facing, Smoothing.Step(TurnSpeed));
    }
}
