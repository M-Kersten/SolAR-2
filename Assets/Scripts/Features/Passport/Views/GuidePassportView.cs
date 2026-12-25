using DG.Tweening;
using UnityEngine;

/// <summary>
/// The guide's own passport. It is still empty, because the guide has never travelled before, and the player puts the first
/// stamp in it. When they don't, the guide does it. So the story always goes on.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class GuidePassportView : MonoBehaviour
{
    // The same place as the passport of the player
    private const float Distance = .455f;
    private const float Drop = .165f;
    private const float LeanBack = 19;
    private const float FlightDuration = .85f;
    private const float StowDuration = .3f;

    private const float StampHeight = .062f;
    private const float PointedAtHeight = .036f;
    private const float HoverSpeed = 9;
    private const float PressDuration = .095f;
    private const float RestDuration = .17f;
    private const float LiftDuration = .3f;
    /// <summary>To look at the stamp together.</summary>
    private const float ProudDuration = 3.4f;
    private const float BuzzStrength = .9f;
    private const float BuzzDuration = .08f;
    /// <summary>In seconds, after the question.</summary>
    private const float Patience = 15;

    public Transform Robot;

    [SerializeField]
    private PassportPrints _prints;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private PaperSheet _page;

    [SerializeField, Tooltip("The place on the paper")]
    private Transform _spot;

    [SerializeField]
    private Transform _stamp;

    [SerializeField]
    private PropButton _target;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField]
    private Texture2D _picture;

    [SerializeField, Tooltip("In degrees. Nobody puts a stamp down straight")]
    private float _angle;

    [SerializeField]
    private AudioClip _stampSound;

    private AudioSource _audioSource;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private MinigameModel _minigameModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private Sequence _movement;
    private float _height;
    private float _waited;
    private bool _isHere;
    private bool _isPointedAt;
    private bool _isWaiting;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _minigameModel = App.Get<MinigameModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _minigameModel.OnStampAsked += Bring;
        _landmarkModel.OnTravelled += StayBehind;
        _playerStateModel.OnStateChanged += StayBehind;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _target.OnPointedAtChanged += PointAt;
        _target.OnPressed += Press;
    }

    private void Start() => PutAway();

    private void OnDestroy()
    {
        _minigameModel.OnStampAsked -= Bring;
        _landmarkModel.OnTravelled -= StayBehind;
        _playerStateModel.OnStateChanged -= StayBehind;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void Bring()
    {
        var place = _playerRig.InFront(Distance, Drop);
        place.rotation *= Quaternion.Euler(LeanBack, 0, 0);
        _movement.Kill();
        SetHere(true);
        _page.Show(_prints.Sheet, _prints.PlaceOfGuide);
        _height = StampHeight;
        PutStamp();
        transform.SetPositionAndRotation(Robot.position, place.rotation);
        transform.localScale = Vector3.zero;
        _movement = DOTween.Sequence()
            .Append(transform.DOFly(place, FlightDuration))
            .Join(transform.DOScale(1, FlightDuration * .6f).SetEase(Ease.OutQuad))
            .AppendCallback(() => SetWaiting(true))
            .SetLink(gameObject);
    }

    private void SetWaiting(bool isWaiting)
    {
        _isWaiting = isWaiting;
        _waited = 0;
        _glow.IsWaiting = isWaiting;
        UpdateTarget();
    }

    private void SetHere(bool isHere)
    {
        _isHere = isHere;
        UpdateVisuals();
    }

    /// <summary>The passport of the player opens at the same place, so this one makes room.</summary>
    private void UpdateVisuals() => _visuals.SetActive(_isHere && !_menuModel.IsOpen);

    private void OnMenuChanged(MenuScreen screen)
    {
        UpdateVisuals();
        UpdateTarget();
    }

    private void UpdateTarget() => _target.SetEnabled(_isWaiting && !_menuModel.IsOpen);

    private void PointAt(bool isPointedAt)
    {
        _isPointedAt = isPointedAt;
        _glow.IsPointedAt = isPointedAt;
    }

    private void Update()
    {
        if (!_isWaiting)
            return;

        // The stamp comes down a bit, to show what a press does
        _height = Mathf.Lerp(_height, _isPointedAt ? PointedAtHeight : StampHeight, Smoothing.Step(HoverSpeed));
        PutStamp();

        if (!_menuModel.IsOpen)
            _waited += Time.deltaTime;
        if (_waited > Patience)
            Press();
    }

    private void PutStamp()
    {
        _stamp.SetLocalPositionAndRotation(_spot.localPosition + Vector3.back * _height, Quaternion.Euler(0, 0, _angle));
    }

    private void Press()
    {
        SetWaiting(false);
        _movement = DOTween.Sequence()
            .Append(MoveStamp(0, PressDuration).SetEase(Ease.InCubic))
            .AppendCallback(Stamp)
            .AppendInterval(RestDuration)
            .Append(MoveStamp(StampHeight, LiftDuration).SetEase(Ease.OutCubic))
            .Append(_stamp.DOScale(0, StowDuration).SetEase(Ease.InQuad))
            .AppendInterval(ProudDuration)
            .Append(transform.DOMove(Robot.position, FlightDuration).SetEase(Ease.InOutCubic))
            .Join(transform.DOScale(0, FlightDuration).SetEase(Ease.InCubic))
            .OnComplete(PutAway)
            .SetLink(gameObject);
    }

    private Tween MoveStamp(float height, float duration)
    {
        return DOTween.To(() => _height, value =>
        {
            _height = value;
            PutStamp();
        }, height, duration);
    }

    private void Stamp()
    {
        _audioSource.PlayOneShot(_stampSound);
        _playerRig.Vibrate(BuzzStrength, BuzzDuration);
        _page.Stamp(_picture, _angle, false);
        _minigameController.StampGuidePassport();
    }

    private void StayBehind(Vector3 ground) => PutAway();

    private void StayBehind(PlayerState state) => PutAway();

    private void PutAway()
    {
        _movement.Kill();
        SetWaiting(false);
        PointAt(false);
        _stamp.localScale = Vector3.one;
        SetHere(false);
    }
}
