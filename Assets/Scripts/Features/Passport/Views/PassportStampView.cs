using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The guide's wooden stamp. After a trip the guide takes it out of its backpack, flies with it over the top of the passport,
/// presses it on the paper and flies back. After PassportView, because the passport gives way under it.
/// </summary>
[DefaultExecutionOrder(10)]
[RequireComponent(typeof(AudioSource))]
public class PassportStampView : MonoBehaviour
{
    /// <summary>It comes within half a metre of the player, so it takes its time.</summary>
    private const float FlightDuration = 1.1f;
    private const float HoldDuration = .08f;
    private const float PackDuration = .3f;
    private const float HeightAbovePage = .045f;
    private const float BuzzStrength = .9f;
    private const float BuzzDuration = .08f;
    // The hand is on the handle, so the heavy end stays behind. In degrees, for a metre per second
    private const float Lean = 13;
    private const float MostLean = 14;
    private const float LeanSpeed = 14;
    /// <summary>The highest point of the flight, from the place on the paper: above the case and a bit behind it.</summary>
    private static readonly Vector3 OverTheTop = new(-.05f, .36f, .10f);

    public MascotFaceView Robot;

    [SerializeField]
    private Transform _stamp;

    [SerializeField, Tooltip("What the robot holds, with its left hand")]
    private Transform _handle;

    [SerializeField, Tooltip("The place on the paper")]
    private Transform _spot;

    [SerializeField, Tooltip("The page on top")]
    private PaperSheet _page;

    [SerializeField]
    private AudioClip _sound;

    private AudioSource _audioSource;
    private BotController _botController;
    private BotModel _botModel;
    private PlayerRig _playerRig;
    private StampStroke _stroke;
    private Sequence _movement;
    private Vector3 _start;
    private Vector3 _lastPlace;
    private Vector3 _speed;
    private float _angle;
    /// <summary>From 0 at the start of its flight to 1 above the page.</summary>
    private float _way;
    private bool _isCarried;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _playerRig = App.Get<PlayerRig>();
        _stroke = new StampStroke(_page);
    }

    private void Start() => _stamp.gameObject.SetActive(false);

    /// <summary>The guide still has the stamp in his hand.</summary>
    public bool IsBusy => _movement.IsActive();

    /// <summary>The guide comes with the stamp. The angle is how crooked the ink gets on the page.</summary>
    public void Bring(float angle, Action onPressed)
    {
        _angle = angle;
        _start = _botModel.Backpack.position;
        _way = 0;
        _stroke.Height = HeightAbovePage;
        _stamp.PutIn(_botModel.Backpack, _spot.rotation);
        _lastPlace = _start;
        _speed = Vector3.zero;
        _isCarried = true;
        _stamp.gameObject.SetActive(true);
        _botController.Bring(_handle, BotHand.Left);
        Robot.IsHappy = true;

        _movement = DOTween.Sequence()
            .Append(Fly(1))
            .Join(_stamp.DOUnpack(FlightDuration))
            .AppendInterval(HoldDuration)
            .Append(_stroke.Press(HeightAbovePage, () => Press(onPressed)))
            .Append(Fly(0))
            // It lets go, or it would fly after its own backpack
            .AppendCallback(LetGo)
            .Append(_stamp.DOPack(_botModel.Backpack, PackDuration))
            .OnComplete(PutAway)
            .SetLink(gameObject);
    }

    /// <summary>The player closes the passport while the guide is still busy.</summary>
    public void PutAway()
    {
        _movement.Kill();
        LetGo();
        _stamp.gameObject.SetActive(false);
    }

    private void LetGo()
    {
        if (_isCarried)
            _stroke.Stop();

        _isCarried = false;
        _botController.PutAway(_handle);
        Robot.IsHappy = false;
    }

    private void Press(Action onPressed)
    {
        _audioSource.PlayOneShot(_sound);
        _playerRig.Vibrate(BuzzStrength, BuzzDuration);
        onPressed();
    }

    private Tween Fly(float way) => DOTween.To(() => _way, value => _way = value, way, FlightDuration).SetEase(Ease.InOutSine);

    private void LateUpdate()
    {
        if (!_isCarried)
            return;

        // Not in a straight line, because the case is between the robot and the paper
        var rotation = _spot.rotation * Quaternion.Euler(0, 0, _angle);
        var above = _stroke.PoseOn(_spot.position, rotation);
        var turn = Quaternion.LookRotation(_playerRig.FlatDirectionTo(_spot.position));
        var over = _spot.position + turn * OverTheTop;
        var place = Vector3.Lerp(Vector3.Lerp(_start, over, _way), Vector3.Lerp(over, above.position, _way), _way);

        if (Time.deltaTime > 0)
            _speed = Vector3.Lerp(_speed, (place - _lastPlace) / Time.deltaTime, Smoothing.Step(LeanSpeed));
        _lastPlace = place;
        // Close to the paper it comes down straight
        var isFree = Mathf.InverseLerp(1, .8f, _way);
        var lean = Quaternion.AngleAxis(Mathf.Min(MostLean, Lean * _speed.magnitude) * isFree, Vector3.Cross(-_spot.forward, _speed));
        _stamp.SetPositionAndRotation(place, lean * above.rotation);
        _page.ShadeStamp(_stamp.position);
    }
}
