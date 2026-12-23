using DG.Tweening;
using Unity.XR.CoreUtils;
using UnityEngine;

/// <summary>
/// The robot brings the travel poster of the planet that the player selected. It rolls down from a rod, and below it hangs
/// a box with two keys: one that prints a ticket and lands on the planet, and one that sends the robot back.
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
    private const float FlightHeight = .07f;
    private const float UnrollDuration = .42f;
    private const float RollUpDuration = .26f;
    private const float StowDuration = .14f;

    private const float PaperHeight = .52f;
    // As much paper as goes around the roll at the end
    private const float ShortestPaper = .012f;
    private const float EmptyRoll = .5f;

    private const float SwingDuration = .7f;
    private const float UnrollSwing = 4;
    private const float PressSwing = -2.6f;

    private const float TicketInBox = .058f;
    private const float TicketOut = -.045f;
    private const int TicketPulls = 4;
    private const float TicketPullDuration = .105f;

    private static readonly int BaseMap = Shader.PropertyToID("_BaseMap");
    private static readonly int DarkInk = Shader.PropertyToID("_DarkInk");
    private static readonly int LightInk = Shader.PropertyToID("_LightInk");
    private static readonly int Open = Shader.PropertyToID("_Open");
    private static readonly int Picture = Shader.PropertyToID("_Picture");

    public Transform Robot;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("The end of the rod on the player's left. The robot holds it with its left hand")]
    private Transform _leftHandle;

    [SerializeField]
    private Transform _rightHandle;

    [SerializeField]
    private Renderer _paper;

    [SerializeField]
    private Transform _roll;

    [SerializeField]
    private Transform _bar;

    [SerializeField]
    private Transform _box;

    [SerializeField]
    private Transform _ticket;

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
    private PropWords _ticketWords;

    [SerializeField]
    private AudioClip _unrollSound;

    [SerializeField]
    private AudioClip _rollUpSound;

    [SerializeField]
    private AudioClip _ticketSound;

    private AudioSource _audioSource;
    private Material _paperMaterial;
    private Sequence _movement;
    private Tween _swing;
    private float _open;

    private BotController _botController;
    private MenuModel _menuModel;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _paperMaterial = _paper.material;
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _planetController = App.Get<PlanetController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnVisitChanged += UpdatePoster;
        _planetModel.OnDeparting += PrintTicket;
        _playerStateModel.OnStateChanged += PutAway;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _landKey.OnPressed += _planetController.Land;
        _backKey.OnPressed += _planetController.Leave;
    }

    private void Start() => PutAway();

    private void OnDestroy()
    {
        _planetModel.OnVisitChanged -= UpdatePoster;
        _planetModel.OnDeparting -= PrintTicket;
        _playerStateModel.OnStateChanged -= PutAway;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        Destroy(_paperMaterial);
    }

    private void UpdatePoster()
    {
        // When the player goes somewhere else, PutAway takes care of the poster
        var isStowed = _planetModel.Visited == null && !_visuals.activeSelf;
        if (_playerStateModel.CurrentPlayerState != PlayerState.Space || isStowed)
            return;

        SetKeysEnabled(false);
        _movement.Kill();
        _movement = DOTween.Sequence().SetLink(gameObject);

        if (_open > 0)
            _movement.AppendCallback(() => _audioSource.PlayOneShot(_rollUpSound))
                .Append(Unroll(0, RollUpDuration).SetEase(Ease.InOutQuad));

        if (_planetModel.Visited != null)
            Bring(_planetModel.Visited);
        else
            _movement.AppendCallback(_botController.BackToPlayer)
                .Append(transform.DOScale(0, StowDuration).SetEase(Ease.InQuad))
                .AppendCallback(PutAway);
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
            transform.localScale = Vector3.zero;
            transform.SetPositionAndRotation(Robot.position, place.rotation);
        }

        // From here on the robot goes with the poster
        Pose start = default;
        _movement.AppendCallback(() =>
        {
            start = transform.GetWorldPose();
            Print(_planetModel.CurrentPlanetInfo);
            _visuals.SetActive(!_menuModel.IsOpen);
            _botController.HoldPoster(handle, isRight ? BotHand.Left : BotHand.Right);
        });
        _movement.Append(DOVirtual.Float(0, 1, FlightDuration, time => Fly(start, place, time)).SetEase(Ease.InOutQuad));
        _movement.Join(transform.DOScale(1, FlightDuration * .6f).SetEase(Ease.OutQuad));
        _movement.AppendCallback(() =>
        {
            _planetModel.HangPoster(transform);
            _audioSource.PlayOneShot(_unrollSound);
        });
        _movement.Append(Unroll(1, UnrollDuration).SetEase(Ease.OutCubic));
        _movement.AppendCallback(() =>
        {
            Swing(UnrollSwing);
            SetKeysEnabled(!_menuModel.IsOpen);
        });
    }

    private void Fly(Pose start, Pose end, float time)
    {
        var arc = Vector3.up * (FlightHeight * Mathf.Sin(time * Mathf.PI));
        transform.SetPositionAndRotation(
            Vector3.Lerp(start.position, end.position, time) + arc,
            Quaternion.Slerp(start.rotation, end.rotation, time));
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
        _ticketWords.Show(planet);
        _backWords.Show();
        _landWords.Show(planet.CanLand ? "land" : "soon");

        _paperMaterial.SetTexture(BaseMap, planet.Poster);
        _paperMaterial.SetColor(LightInk, planet.LightInk);
        _paperMaterial.SetColor(DarkInk, planet.DarkInk);
        _paperMaterial.SetVector(Picture, planet.Picture switch
        {
            PosterPicture.Rock => new Vector4(1, 0, 0),
            PosterPicture.Gas => new Vector4(0, 1, 0),
            PosterPicture.Ringed => new Vector4(0, 0, 1),
            _ => Vector4.zero
        });

        _landKey.Prepare(planet.CanLand);
        _backKey.Prepare(true);
        _ticket.gameObject.SetActive(false);
    }

    private Tween Unroll(float open, float duration) => DOTween.To(() => _open, SetOpen, open, duration);

    private void SetOpen(float open)
    {
        _open = open;
        _paperMaterial.SetFloat(Open, open);
        _bar.localPosition = Vector3.down * Mathf.Max(ShortestPaper, PaperHeight * open);
        var thickness = Mathf.Lerp(1, EmptyRoll, open);
        _roll.localScale = new Vector3(1, thickness, thickness);
    }

    /// <summary>The box hangs from the bar, so it gives way and settles.</summary>
    private void Swing(float degrees)
    {
        _swing.Kill();
        _swing = DOVirtual.Float(0, 1, SwingDuration, time =>
        {
            var angle = degrees * Mathf.Sin(time * 13) * (1 - time) * (1 - time);
            _box.localRotation = Quaternion.AngleAxis(angle, Vector3.right);
        }).SetEase(Ease.Linear).SetLink(gameObject);
    }

    private void PrintTicket()
    {
        SetKeysEnabled(false);
        Swing(PressSwing);

        _ticket.gameObject.SetActive(true);
        SetTicket(TicketInBox);
        _audioSource.PlayOneShot(_ticketSound);
        var ticket = DOTween.Sequence().SetLink(gameObject);
        for (var pull = 1; pull <= TicketPulls; pull++)
            ticket.Append(_ticket.DOLocalMoveY(Mathf.Lerp(TicketInBox, TicketOut, (float)pull / TicketPulls), TicketPullDuration)
                .SetEase(Ease.OutCubic));
    }

    private void SetTicket(float height)
    {
        var position = _ticket.localPosition;
        position.y = height;
        _ticket.localPosition = position;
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
        SetKeysEnabled(false);
        SetOpen(0);
        _visuals.SetActive(false);
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        if (_planetModel.Visited == null)
            return;

        _visuals.SetActive(!_menuModel.IsOpen);
        SetKeysEnabled(!_menuModel.IsOpen && _open >= 1 && !_planetModel.IsDeparting);
    }
}
