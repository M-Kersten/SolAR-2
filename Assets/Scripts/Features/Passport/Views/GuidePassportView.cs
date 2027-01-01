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
    private const float PackDuration = .4f;

    private const float StampHeight = .062f;
    private const float PointedAtHeight = .036f;
    private const float HoverSpeed = 9;
    // The passport gives way under the stamp, and swings back. In metres, degrees and seconds
    private const float GiveSpeed = 20;
    private const float GiveDamping = .35f;
    private const float PushAway = .3f;
    private const float Length = .1f;
    private const float Damping = 7;
    private const float PushSwing = -45;
    /// <summary>To look at the stamp together.</summary>
    private const float ProudDuration = 3.4f;
    private const float BuzzStrength = .9f;
    private const float BuzzDuration = .08f;
    /// <summary>In seconds, after the question.</summary>
    private const float Patience = 15;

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
    private BotModel _botModel;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private MinigameModel _minigameModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private Sequence _movement;
    private readonly Spring _give = new(GiveSpeed, GiveDamping);
    private readonly Swing _swing = new(Length, Damping);
    private StampStroke _stroke;
    private bool _isStampHere;
    private float _waited;
    private bool _isHere;
    private bool _isPointedAt;
    private bool _isWaiting;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _botModel = App.Get<BotModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _minigameModel = App.Get<MinigameModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _stroke = new StampStroke(_page);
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
        _stroke.Height = StampHeight;
        _isStampHere = true;
        _give.Jump(Vector3.zero);
        _swing.Rest();
        transform.PutIn(_botModel.Backpack, place.rotation);
        PutStamp();
        _movement = DOTween.Sequence()
            .Append(transform.DOFly(place, _playerRig.Camera.transform.position, FlightDuration))
            .Join(transform.DOUnpack(FlightDuration))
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
        _stroke.Height = Mathf.Lerp(_stroke.Height, _isPointedAt ? PointedAtHeight : StampHeight, Smoothing.Step(HoverSpeed));

        if (!_menuModel.IsOpen)
            _waited += Time.deltaTime;
        if (_waited > Patience)
            Press();
    }

    private void LateUpdate()
    {
        if (!_visuals.activeSelf)
            return;

        var visuals = _visuals.transform;
        _give.Move(Vector3.zero, Time.deltaTime);
        visuals.localPosition = Vector3.forward * _give.Value.z;
        visuals.localRotation = _swing.Move(transform.position, transform.rotation, Time.deltaTime);
        if (_isStampHere)
            PutStamp();
    }

    private void PutStamp()
    {
        var pose = _stroke.PoseOn(_spot.position, _spot.rotation * Quaternion.Euler(0, 0, _angle), transform.localScale.x);
        _stamp.SetPositionAndRotation(pose.position, pose.rotation);
        _page.ShadeStamp(pose.position);
    }

    private void Press()
    {
        SetWaiting(false);
        _movement = DOTween.Sequence()
            .Append(_stroke.Press(StampHeight, Stamp))
            .AppendCallback(TakeStamp)
            .Append(_stamp.DOPack(_botModel.Backpack, PackDuration))
            .AppendCallback(() => _stamp.gameObject.SetActive(false))
            .AppendInterval(ProudDuration)
            .Append(transform.DOPack(_botModel.Backpack, PackDuration))
            .OnComplete(PutAway)
            .SetLink(gameObject);
    }

    private void TakeStamp()
    {
        _isStampHere = false;
        _page.HideStampShade();
    }

    private void Stamp()
    {
        _audioSource.PlayOneShot(_stampSound);
        _playerRig.Vibrate(BuzzStrength, BuzzDuration);
        _give.Push(Vector3.forward * PushAway);
        _swing.Push(PushSwing);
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
        if (_isStampHere)
            _stroke.Stop();
        _isStampHere = false;
        _stamp.localScale = Vector3.one;
        _stamp.gameObject.SetActive(true);
        SetHere(false);
    }
}
