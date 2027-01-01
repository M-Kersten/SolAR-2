using DG.Tweening;
using UnityEngine;

/// <summary>
/// The robot takes the travel poster of the planet that the player selected out of its backpack. It falls open from a rod, and
/// below it hangs a box with two keys: one that prints a ticket and lands on the planet, and one that sends the robot back.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class PlanetPosterView : MonoBehaviour
{
    private const float Distance = 1.15f;
    private const float RodAboveEyes = .235f;
    // Between the edge of the planet and the middle of the poster, seen by the player: the robot and half the poster
    private const float AngleFromPlanet = 25;
    private const float HalfWidth = .31f;
    private const float Length = .75f;

    private const float FlightDuration = .85f;
    /// <summary>When it has to pass what the player looks at, it goes well below that. In metres, for a turn of LargeTurn.</summary>
    private const float LowestDip = .7f;
    private const float LargeTurn = 70;
    /// <summary>Into the backpack of the robot, that already flies off then.</summary>
    private const float PackDuration = .32f;
    /// <summary>Rolled up and in the hand of the robot, to make room for the passport or the settings box.</summary>
    private const float HideDuration = .12f;

    // Two things hang on each other: the paper on its rod, and the box on the bar of the paper. In metres and per second
    private const float PaperLength = .35f;
    private const float PaperDamping = 5;
    private const float BoxLength = .093f;
    private const float BoxDamping = 6;
    // In degrees per second
    private const float KnockOnPaper = 32;
    private const float KnockOnBox = 73;
    private const float PressPush = -42;
    private const float TicketPush = 7;
    private const float KnockVolume = .25f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("The end of the rod on the player's left. The robot holds it with its left hand")]
    private Transform _leftHandle;

    [SerializeField]
    private Transform _rightHandle;

    [SerializeField, Tooltip("The paper, its roll and its bar. Turns around the rod")]
    private Transform _hanging;

    [SerializeField]
    private Renderer _paper;

    [SerializeField]
    private Transform _roll;

    [SerializeField]
    private Transform _bar;

    [SerializeField]
    private Transform _box;

    [SerializeField]
    private PaperTicket _ticket;

    [SerializeField]
    private MachineKey _landKey;

    [SerializeField]
    private MachineKey _backKey;

    [SerializeField]
    private PropWords _posterWords;

    [SerializeField]
    private PropWords _landWords;

    [SerializeField]
    private PropWords _backWords;

    [SerializeField]
    private AudioClip _unrollSound;

    [SerializeField]
    private AudioClip _rollUpSound;

    [SerializeField, Tooltip("The bar at the end of the paper, when that has fallen open")]
    private AudioClip _knockSound;

    private AudioSource _audioSource;
    private PosterPaper _sheet;
    private Sequence _movement;
    /// <summary>For the menu, that opens and closes at the same place.</summary>
    private Sequence _hiding;
    private bool _isAway;
    /// <summary>It hangs beside its planet, and does not fly there any more.</summary>
    private bool _hasArrived;
    private Tween _ripple;
    private readonly Swing _paperSwing = new(PaperLength, PaperDamping);
    private readonly Swing _boxSwing = new(BoxLength, BoxDamping);

    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _sheet = new PosterPaper(_paper, _roll, _bar);
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _planetController = App.Get<PlanetController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _planetModel.OnVisitChanged += UpdatePoster;
        _planetModel.OnDeparting += PrintTicket;
        _planetModel.OnLeaving += PackUp;
        _playerStateModel.OnStateChanged += PutAway;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _landKey.OnPressed += _planetController.Land;
        _backKey.OnPressed += _planetController.Leave;
        _backKey.OnPressed += () => _boxSwing.Push(PressPush);
        _ticket.OnPulled += () => _boxSwing.Push(TicketPush);
    }

    private void Start() => PutAway();

    private void OnDestroy()
    {
        _planetModel.OnVisitChanged -= UpdatePoster;
        _planetModel.OnDeparting -= PrintTicket;
        _planetModel.OnLeaving -= PackUp;
        _playerStateModel.OnStateChanged -= PutAway;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _sheet.Release();
    }

    private void UpdatePoster()
    {
        // When the player goes somewhere else, PutAway takes care of the poster
        var isStowed = _planetModel.Visited == null && !_visuals.activeSelf;
        if (_playerStateModel.CurrentPlayerState != PlayerState.Space || isStowed)
            return;

        SetKeysEnabled(false);
        StartMovement();
        _hasArrived = false;
        if (_sheet.Open > 0)
            RollUp();

        if (_planetModel.Visited != null)
            Bring(_planetModel.Visited);
        else
            _movement.AppendCallback(_botController.BackToPlayer)
                .Append(transform.DOPack(_botModel.Backpack, PackDuration))
                .AppendCallback(PutAway);
    }

    private void StartMovement()
    {
        _movement.Kill();
        // It moves the same paper, and would switch on the keys at its end
        if (_hiding.IsActive())
        {
            _hiding.Kill();
            ShowVisuals(_isAway ? 0 : 1);
            if (_isAway)
                _sheet.SetOpen(0);
        }

        _movement = DOTween.Sequence().SetLink(gameObject);
    }

    private void RollUp()
    {
        _movement.AppendCallback(() => _audioSource.PlayOneShot(_rollUpSound)).Append(_sheet.RollUp());
    }

    /// <summary>The paper falls until it is all out, and knocks: against its rod, and the box against its hooks.</summary>
    private void FallOpen(Sequence movement)
    {
        movement.AppendCallback(() => _audioSource.PlayOneShot(_unrollSound))
            .Append(_sheet.FallOpen())
            .AppendCallback(() =>
            {
                _audioSource.PlayOneShot(_knockSound, KnockVolume);
                _paperSwing.Push(KnockOnPaper);
                _boxSwing.Push(KnockOnBox);
                _ripple.Kill();
                _ripple = _sheet.Ripple().SetLink(gameObject);
                SetKeysEnabled(!_menuModel.IsOpen && !_planetModel.IsDeparting);
            });
    }

    private void Bring(PlanetView planet)
    {
        var side = ChooseSide(planet);
        var place = PlaceBeside(planet, side);
        var isRight = side > 0;
        // The robot is between the planet and the poster
        var handle = isRight ? _leftHandle : _rightHandle;

        if (!_visuals.activeSelf)
        {
            transform.PutIn(_botModel.Backpack, place.rotation);
            _paperSwing.Rest();
            _boxSwing.Rest();
        }

        // From here on the robot goes with the poster
        _movement.AppendCallback(() =>
        {
            Print(_planetModel.CurrentPlanetInfo);
            _isAway = _menuModel.IsOpen;
            ShowVisuals(_isAway ? 0 : 1);
            _botController.HoldPoster(handle, isRight ? BotHand.Left : BotHand.Right);
        });
        var eyes = _playerRig.Camera.transform.position;
        _movement.Append(transform.DOFlyCalmly(
            place, eyes, FlightDuration, PropTweenExtensions.LittleSwing, DipBelowSight(place.position, eyes)));
        _movement.Join(transform.DOUnpack(FlightDuration));
        _movement.AppendCallback(Hang);
    }

    /// <summary>Out of sight it stays rolled up. It falls open when the player has closed the menu.</summary>
    private void Hang()
    {
        _hasArrived = true;
        _planetModel.HangPoster(transform);
        if (_isAway)
            return;

        StartMovement();
        FallOpen(_movement);
    }

    private float DipBelowSight(Vector3 place, Vector3 eyes)
    {
        var turn = PropTweenExtensions.TurnBetween(transform.position - eyes, place - eyes);
        var toSight = PropTweenExtensions.TurnBetween(transform.position - eyes, _playerRig.FlatForward);
        var passesSight = toSight * turn > 0 && Mathf.Abs(toSight) < Mathf.Abs(turn);
        return passesSight ? LowestDip * Mathf.InverseLerp(0, LargeTurn, Mathf.Abs(turn)) : 0;
    }

    /// <summary>After the tweens, because they move what everything hangs on.</summary>
    private void LateUpdate()
    {
        if (!_visuals.activeSelf)
            return;

        _hanging.localRotation = _paperSwing.Move(_hanging.position, transform.rotation, Time.deltaTime);
        _box.rotation = transform.rotation * _boxSwing.Move(_box.position, transform.rotation, Time.deltaTime);
    }

    /// <summary>To the right or left of the planet: 1 or -1. On the side where the player looks, if no planet is in the way.</summary>
    private int ChooseSide(PlanetView planet)
    {
        var toPlanet = Vector3.ProjectOnPlane(planet.transform.position - _playerRig.Camera.transform.position, Vector3.up);
        var preferred = Vector3.SignedAngle(toPlanet, _playerRig.FlatForward, Vector3.up) < 0 ? -1 : 1;
        return IsFree(PlaceBeside(planet, preferred)) || !IsFree(PlaceBeside(planet, -preferred)) ? preferred : -preferred;
    }

    private Pose PlaceBeside(PlanetView planet, int side)
    {
        var eyes = _playerRig.Camera.transform.position;
        var toPlanet = Vector3.ProjectOnPlane(planet.transform.position - eyes, Vector3.up);
        var planetAngle = Mathf.Atan2(planet.Radius, toPlanet.magnitude) * Mathf.Rad2Deg;
        var direction = Quaternion.AngleAxis((planetAngle + AngleFromPlanet) * side, Vector3.up) * toPlanet.normalized;
        return new Pose(eyes + direction * Distance + Vector3.up * RodAboveEyes, Quaternion.LookRotation(direction));
    }

    /// <summary>A planet between the player and the poster hides the words, and catches the pointer.</summary>
    private bool IsFree(Pose place)
    {
        var eyes = _playerRig.Camera.transform.position;
        var forward = place.rotation * Vector3.forward;
        foreach (var planet in FindObjectsByType<PlanetView>())
        {
            var toPlanet = planet.transform.position - eyes;
            var depth = Vector3.Dot(toPlanet, forward);
            if (depth <= 0 || depth > Distance)
                continue;

            var onPoster = Quaternion.Inverse(place.rotation) * (eyes + toPlanet * (Distance / depth) - place.position);
            var margin = planet.Radius * Distance / depth;
            if (Mathf.Abs(onPoster.x) < HalfWidth + margin && onPoster.y < margin && onPoster.y > -Length - margin)
                return false;
        }

        return true;
    }

    private void Print(PlanetInfo planet)
    {
        _posterWords.Show(planet);
        _backWords.Show();
        ShowLandWords(planet);

        _sheet.Print(planet, PictureOf(planet));

        _landKey.Prepare(_tourModel.IsOpen(planet));
        _backKey.Prepare(true);
        _ticket.PutBack();
    }

    /// <summary>Of some planets the robot has no picture yet: they make that together when they are there.</summary>
    private Texture PictureOf(PlanetInfo planet)
    {
        return planet.PosterBefore != null && !_passportModel.HasAnswer(planet.Name) ? planet.PosterBefore : planet.Poster;
    }

    private void ShowLandWords(PlanetInfo planet)
    {
        if (_tourModel.IsOpen(planet))
            _landWords.Show("land");
        else if (_tourModel.Includes(planet))
            _landWords.Show("first", _tourModel.NextStop.Planet);
        else
            _landWords.Show("soon");
    }

    private void PrintTicket()
    {
        SetKeysEnabled(false);
        _landKey.Rest(false, true);
        _boxSwing.Push(PressPush);
        _ticket.Print(_planetModel.CurrentPlanetInfo);
    }

    /// <summary>
    /// The robot needs its hands to fly ahead, so the poster rolls up and goes into its backpack. The robot has to let go of it
    /// after FlyAheadTime.
    /// </summary>
    public void PackUp()
    {
        // It made room for the passport or the settings box, and must not come back when the player closes those now
        if (!_visuals.activeSelf || _isAway)
        {
            PutAway();
            return;
        }

        SetKeysEnabled(false);
        StartMovement();
        RollUp();
        _movement.AppendInterval(Mathf.Max(0, PlanetModel.FlyAheadTime - PosterPaper.RollUpDuration))
            .Append(transform.DOPack(_botModel.Backpack, PackDuration))
            .AppendCallback(PutAway);
    }

    private void SetKeysEnabled(bool isEnabled)
    {
        _landKey.SetEnabled(isEnabled);
        _backKey.SetEnabled(isEnabled);
    }

    private void PutAway(PlayerState state) => PutAway();

    private void PutAway()
    {
        _movement.Kill();
        _hiding.Kill();
        _ripple.Kill();
        SetKeysEnabled(false);
        _isAway = false;
        _hasArrived = false;
        _sheet.SetOpen(0);
        ShowVisuals(0);
    }

    /// <param name="size">Only what the player sees. The robot goes on holding the handle, and that stays where it is</param>
    private void ShowVisuals(float size)
    {
        _visuals.SetActive(size > 0);
        _visuals.transform.localScale = Vector3.one * size;
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        // From one menu to another the poster stays away
        var isAway = _menuModel.IsOpen;
        if (_planetModel.Visited == null || isAway == _isAway)
            return;
        // It is already in the backpack, because the robot flies ahead. Then there is nothing to hide, and nothing to bring back
        if (isAway && !_visuals.activeSelf && !_hiding.IsActive())
            return;

        _isAway = isAway;
        _hiding.Kill();
        _hiding = DOTween.Sequence().SetLink(gameObject);
        // While it still flies it only gets out of sight: it falls open when it is there. And while the robot says goodbye it
        // stays as it is, because the ticket is already out of the machine
        var rolls = _hasArrived && !_planetModel.IsDeparting;
        if (rolls)
        {
            _movement.Kill();
            SetKeysEnabled(false);
        }

        if (!isAway && _hasArrived)
            _sheet.SetOpen(rolls ? 0 : 1);
        if (isAway && rolls && _sheet.Open > 0)
            _hiding.AppendCallback(() => _audioSource.PlayOneShot(_rollUpSound)).Append(_sheet.RollUp());

        var size = _visuals.activeSelf ? _visuals.transform.localScale.x : 0;
        _hiding.Append(DOVirtual.Float(size, isAway ? 0 : 1, HideDuration, ShowVisuals).SetEase(Ease.InOutSine));
        if (!isAway && rolls)
            FallOpen(_hiding);
    }
}
