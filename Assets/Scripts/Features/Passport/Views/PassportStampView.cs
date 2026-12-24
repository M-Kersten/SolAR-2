using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The guide's wooden stamp. After a trip the guide flies in with it, over the top of the passport, presses it on the paper
/// and flies back.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class PassportStampView : MonoBehaviour
{
    private const float FlightDuration = .8f;
    private const float AppearDuration = .2f;
    private const float HoldDuration = .16f;
    private const float PressDuration = .095f;
    private const float RestDuration = .17f;
    private const float LiftDuration = .2f;
    private const float HeightAbovePage = .045f;
    private const float BuzzStrength = .9f;
    private const float BuzzDuration = .08f;
    /// <summary>The highest point of the flight, from the place on the paper: above the case and a bit behind it.</summary>
    private static readonly Vector3 OverTheTop = new(-.05f, .36f, .10f);

    public MascotFaceView Robot;

    [SerializeField]
    private Transform _stamp;

    [SerializeField, Tooltip("What the robot holds, with its left hand")]
    private Transform _handle;

    [SerializeField, Tooltip("The place on the paper")]
    private Transform _spot;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private BotController _botController;
    private PlayerRig _playerRig;
    private Sequence _movement;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _botController = App.Get<BotController>();
        _playerRig = App.Get<PlayerRig>();
    }

    private void Start() => _stamp.gameObject.SetActive(false);

    /// <summary>The guide comes with the stamp. The angle is how crooked the ink gets on the page.</summary>
    public void Bring(float angle, Action onPressed)
    {
        var start = Robot.transform.position;
        var page = _spot.position;
        var above = page - _spot.forward * HeightAbovePage;
        _stamp.SetPositionAndRotation(start, _spot.rotation * Quaternion.Euler(0, 0, angle));
        _stamp.localScale = Vector3.zero;
        _stamp.gameObject.SetActive(true);
        _botController.Bring(_handle, BotHand.Left);
        Robot.IsHappy = true;

        _movement = DOTween.Sequence()
            .Append(Fly(start, above))
            .Join(_stamp.DOScale(1, AppearDuration))
            .AppendInterval(HoldDuration)
            .Append(_stamp.DOMove(page, PressDuration).SetEase(Ease.InCubic))
            .AppendCallback(() => Press(onPressed))
            .AppendInterval(RestDuration)
            .Append(_stamp.DOMove(above, LiftDuration).SetEase(Ease.OutCubic))
            .Append(Fly(above, start))
            .Append(_stamp.DOScale(0, AppearDuration))
            .OnComplete(PutAway)
            .SetLink(gameObject);
    }

    /// <summary>The player closes the passport while the guide is still busy.</summary>
    public void PutAway()
    {
        _movement.Kill();
        _stamp.gameObject.SetActive(false);
        _botController.PutAway(_handle);
        Robot.IsHappy = false;
    }

    private void Press(Action onPressed)
    {
        _audioSource.PlayOneShot(_sound);
        _playerRig.Vibrate(BuzzStrength, BuzzDuration);
        onPressed();
    }

    /// <summary>Not in a straight line, because the case is between the robot and the paper.</summary>
    private Tween Fly(Vector3 from, Vector3 to)
    {
        var turn = Quaternion.LookRotation(_playerRig.FlatDirectionTo(_spot.position));
        var over = _spot.position + turn * OverTheTop;
        return DOVirtual.Float(0, 1, FlightDuration, time =>
        {
            _stamp.position = Vector3.Lerp(Vector3.Lerp(from, over, time), Vector3.Lerp(over, to, time), time);
        }).SetEase(Ease.InOutCubic);
    }
}
