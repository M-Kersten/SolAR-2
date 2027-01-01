using DG.Tweening;
using UnityEngine;

/// <summary>
/// The guide asks a new player how old they are, and a small board with two keys falls down from the roof of the kiosk. When
/// they have answered, it goes up again. Nobody has to answer: it stays there until the player leaves.
/// Wakes up after its keys.
/// </summary>
[DefaultExecutionOrder(10)]
public class AgeQuestionView : MonoBehaviour
{
    // It lies flat under the roof, where nobody sees it. In degrees, and the length of its cords in metres
    private const float StoredAngle = -86;
    private const float StoredLength = .012f;
    // It falls like a real board, and its cords stop it
    private const float FallDuration = .2f;
    private const float FallCurve = 1.8f;
    private const float PullUpDuration = .34f;
    /// <summary>So the player sees which key stays down.</summary>
    private const float AnsweredDelay = .9f;

    // In degrees per second
    private const float LandingPush = 110;
    private const float PressPush = -46;
    /// <summary>From the rail to the middle of the board in metres is how it swings, and per second how fast that stops.</summary>
    private const float Damping = 4.5f;

    /// <summary>In metres. What the guide asks hangs above it.</summary>
    private static readonly Vector2 Size = new(.384f, .089f);

    [SerializeField, Tooltip("Everything that the player sees. It hangs on the cords")]
    private Transform _board;

    [SerializeField, Tooltip("One metre long, down from the rail")]
    private Transform _cords;

    [SerializeField, Tooltip("When it hangs, in metres")]
    private float _cordLength = .245f;

    [SerializeField]
    private AgeKeysView _keys;

    [SerializeField]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _downSound;

    [SerializeField]
    private AudioClip _upSound;

    private PlayerRig _playerRig;
    private Swing _swing;
    private Tween _movement;
    /// <summary>From 0 to 1: how far it has come down.</summary>
    private float _down;
    private bool _isAsked;
    private bool _isEnabled;
    private (Vector3, Vector2)? _used;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _swing = new Swing(_cordLength, Damping);
        _keys.OnPressed += Answer;
        Hide();
    }

    /// <summary>At once, without a sound: the kiosk is set up again, or the player has left.</summary>
    public void Hide()
    {
        _movement.Kill();
        _isAsked = false;
        _down = 0;
        SetVisible(false);
        LetGo();
        UpdateKeys();
    }

    /// <summary>The board comes down for a new answer.</summary>
    public void Drop()
    {
        if (_isAsked)
            return;

        _movement.Kill();
        _isAsked = true;
        _down = 0;
        _swing.Rest();
        SetVisible(true);
        _keys.Prepare();
        _audioSource.PlayOneShot(_downSound);
        _movement = DOTween.Sequence()
            .Append(Move(1, FallDuration).SetEase((time, duration, _, _) => Mathf.Pow(time / duration, FallCurve)))
            .AppendCallback(() => _swing.Push(LandingPush))
            .SetLink(gameObject);
        UpdateKeys();
    }

    /// <summary>The player doesn't have to answer any more.</summary>
    public void PullUp() => PullUp(0);

    /// <summary>The guide can't be asked anything now, so the keys don't work either.</summary>
    public void SetEnabled(bool isEnabled)
    {
        _isEnabled = isEnabled;
        UpdateKeys();
    }

    private void Answer()
    {
        _swing.Push(PressPush);
        PullUp(AnsweredDelay);
    }

    private void PullUp(float delay)
    {
        if (!_isAsked)
            return;

        _isAsked = false;
        UpdateKeys();
        _movement.Kill();
        _movement = DOTween.Sequence()
            .AppendInterval(delay)
            .AppendCallback(() => _audioSource.PlayOneShot(_upSound))
            .AppendCallback(LetGo)
            .Append(Move(0, PullUpDuration).SetEase(Ease.InQuad))
            .AppendCallback(() => SetVisible(false))
            .SetLink(gameObject);
    }

    private Tween Move(float down, float duration) => DOTween.To(() => _down, value => _down = value, down, duration);

    private void UpdateKeys() => _keys.SetEnabled(_isAsked && _isEnabled);

    private void SetVisible(bool isVisible)
    {
        _board.gameObject.SetActive(isVisible);
        _cords.gameObject.SetActive(isVisible);
    }

    /// <summary>After the kiosk, because it hangs on that.</summary>
    private void LateUpdate()
    {
        if (!_board.gameObject.activeSelf)
            return;

        var swing = Quaternion.Slerp(Quaternion.identity, _swing.Move(transform.position, transform.parent.rotation, Time.deltaTime), _down);
        var length = Mathf.Lerp(StoredLength, _cordLength, _down);
        transform.localRotation = swing;
        _cords.localScale = new Vector3(1, length, 1);
        _board.SetLocalPositionAndRotation(Vector3.down * length, Quaternion.AngleAxis(StoredAngle * (1 - _down), Vector3.right));
        if (_isAsked)
            KeepReadable();
    }

    /// <summary>The player has to see the keys, so nothing that somebody says may hang in front of them.</summary>
    private void KeepReadable()
    {
        _used = (transform.position + Vector3.down * (_cordLength + Size.y / 2), Size);
        _playerRig.InUse = _used;
    }

    private void LetGo()
    {
        if (_used != null && _playerRig.InUse == _used)
            _playerRig.InUse = null;
        _used = null;
    }
}
