using DG.Tweening;
using UnityEngine;

/// <summary>
/// The way back to space while the player stands on a planet: a signpost in the ground. Its arrow is a button. It stands behind
/// the player, because the robot asks when it is time to go, and in front of them it is in the way.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class SignpostView : MonoBehaviour
{
    private const float Distance = 1.04f;
    private const float ArrowBelowEyes = .24f;
    // How far the pole of the model reaches below the arrow, and how much of it is in the ground
    private const float PoleLength = 1.45f;
    private const float PoleInGround = .1f;
    /// <summary>And how far the model reaches above the arrow.</summary>
    private const float PoleAboveArrow = .35f;

    // The arrow is nailed to the pole. In degrees, and how fast and how long it rattles
    private const float LooseAngle = -1.3f;
    private const float RattleAngle = -4.3f;
    private const float RattleDuration = .09f;
    private const float ArrowSpeed = 22;
    private const float ArrowDamping = .35f;

    // The post was put in the ground a moment ago, so it still trembles. In degrees per second, for the post and for its plate
    private const float PostSpeed = 20;
    private const float PostDamping = .15f;
    private const float PostPush = 34;
    private const float PlatePush = 55;
    private const float PlateRattle = 28;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private PropButton _button;

    [SerializeField]
    private Transform _arrow;

    [SerializeField]
    private Transform _pole;

    [SerializeField, Tooltip("Hangs on two hooks under the arrow")]
    private HangingView _plate;

    [SerializeField, Tooltip("The heap of sand around the pole, only on a terrain")]
    private Transform _ground;

    [SerializeField]
    private PropWords _arrowWords;

    [SerializeField]
    private PropWords _planetName;

    [SerializeField]
    private AudioClip _looseSound;

    [SerializeField]
    private AudioClip _pressSound;

    /// <summary>In degrees: X is the post, Y is the arrow.</summary>
    private readonly Spring _post = new(PostSpeed, PostDamping);
    private readonly Spring _arrowTurn = new(ArrowSpeed, ArrowDamping);
    private float _arrowGoal;
    private float _foot;
    /// <summary>From 0 to 1: how far it is in the floor of the deck.</summary>
    private float _sunk;
    private AudioSource _audioSource;
    private FaderModel _faderModel;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    /// <summary>The arrow rattles because of a press. Pointing somewhere else must not stop that.</summary>
    private bool _isLeaving;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _faderModel = App.Get<FaderModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += PlaceBehindPlayer;
        _landmarkModel.OnArrived += PlaceAtLandmark;
        _playerStateModel.OnStateChanged += OnStateChanged;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _faderModel.OnReveal += Tremble;
        _button.OnPointedAtChanged += Loosen;
        _button.OnPressed += GoBack;
    }

    private void Start() => UpdateVisibility();

    private void OnDestroy()
    {
        _planetModel.OnLanded -= PlaceBehindPlayer;
        _landmarkModel.OnArrived -= PlaceAtLandmark;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _faderModel.OnReveal -= Tremble;
    }

    private void Update()
    {
        if (_sunk != _landmarkModel.OpenDeck)
            Sink(_landmarkModel.OpenDeck);
        if (!_visuals.activeSelf)
            return;

        var time = Mathf.Min(Time.deltaTime, Time.maximumDeltaTime);
        if (!IsStill(_arrowTurn, _arrowGoal))
            _arrow.localRotation = Quaternion.AngleAxis(_arrowTurn.Move(Vector3.right * _arrowGoal, time).x, Vector3.forward);

        if (IsStill(_post, 0))
            return;

        _post.Move(Vector3.zero, time);
        Stand();
    }

    /// <summary>It turns around its foot in the ground.</summary>
    private void Stand()
    {
        var turn = Quaternion.AngleAxis(_post.Value.x, Vector3.right);
        var foot = Vector3.up * _foot;
        var down = Vector3.down * (_sunk * (PoleAboveArrow - _foot));
        _visuals.transform.SetLocalPositionAndRotation(foot - turn * foot + down, turn);
    }

    /// <summary>When the player leaves the deck for a while, it goes into the floor together with the rail.</summary>
    private void Sink(float amount)
    {
        _sunk = amount;
        UpdateVisibility();
        Stand();
    }

    private static bool IsStill(Spring spring, float goal)
    {
        return spring.Speed.sqrMagnitude < .001f && Mathf.Abs(spring.Value.x - goal) < .001f;
    }

    private void Tremble()
    {
        if (!_visuals.activeInHierarchy)
            return;

        _post.Push(Vector3.right * PostPush);
        _plate.Push(0, PlatePush);
    }

    private void PlaceBehindPlayer() => PlaceBehind(_playerRig.FlatForward);

    private void PlaceAtLandmark() => PlaceBehind(_playerRig.FlatDirectionTo(_landmarkModel.Current.Sight));

    /// <param name="ahead">What the player looks at</param>
    private void PlaceBehind(Vector3 ahead)
    {
        transform.position = _playerRig.Behind(ahead, Distance, ArrowBelowEyes).position;
        transform.FacePlayerUpright(_playerRig.Camera);

        // Without a terrain the ground is flat, so it is as high as where the player stands
        var terrain = Terrain.activeTerrain;
        var ground = terrain == null
            ? _playerRig.FloorHeight
            : terrain.transform.position.y + terrain.SampleHeight(transform.position);
        _ground.gameObject.SetActive(terrain != null);
        _ground.position = new Vector3(transform.position.x, ground, transform.position.z);
        // The arrow is at the height of the player's eyes, so for a tall player the pole has to be longer
        var height = transform.position.y - ground + PoleInGround;
        _pole.localScale = new Vector3(1, Mathf.Max(1, height / PoleLength), 1);
        _foot = -height;

        _arrowWords.Show();
        _planetName.Show(_planetModel.CurrentPlanetInfo);
    }

    private void OnStateChanged(PlayerState state) => UpdateVisibility();

    private void OnMenuChanged(MenuScreen screen) => UpdateVisibility();

    private void UpdateVisibility()
    {
        var isOnSurface = _playerStateModel.CurrentPlayerState == PlayerState.Surface;
        // In the floor it would stick out under the deck
        _visuals.SetActive(isOnSurface && _sunk < 1);
        // The post stands in the ground, so it stays when the menu opens in front of it
        _button.SetEnabled(isOnSurface && _sunk <= 0 && !_menuModel.IsOpen);
    }

    private void Loosen(bool isPointedAt)
    {
        if (_isLeaving)
            return;

        if (isPointedAt)
            _audioSource.PlayOneShot(_looseSound);

        _arrowGoal = isPointedAt ? LooseAngle : 0;
    }

    private void GoBack()
    {
        if (_isLeaving)
            return;

        _isLeaving = true;
        _audioSource.PlayOneShot(_pressSound);
        _arrowGoal = RattleAngle;
        _plate.Push(0, PlateRattle);
        DOVirtual.DelayedCall(RattleDuration, () =>
        {
            _isLeaving = false;
            _arrowGoal = 0;
            _playerStateController.BackToSpace();
        }, false).SetLink(gameObject);
    }
}
