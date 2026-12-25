using DG.Tweening;
using UnityEngine;

/// <summary>The way back to space while the player stands on a planet: a signpost in the ground. Its arrow is a button.</summary>
[RequireComponent(typeof(AudioSource))]
public class SignpostView : MonoBehaviour
{
    private const float Distance = 1.04f;
    private const float Angle = 16;
    private const float ArrowBelowEyes = .24f;
    // How far the pole of the model reaches below the arrow, and how much of it is in the ground
    private const float PoleLength = 1.45f;
    private const float PoleInGround = .1f;

    private const float LooseAngle = -1.3f;
    private const float LooseDuration = .14f;
    private const float RattleAngle = -4.3f;
    private const float RattleDuration = .09f;
    private const float SettleDuration = .4f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private PropButton _button;

    [SerializeField]
    private Transform _arrow;

    [SerializeField]
    private Transform _pole;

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

    private AudioSource _audioSource;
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
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += PlaceNearPlayer;
        _landmarkModel.OnArrived += PlaceNearLandmark;
        _playerStateModel.OnStateChanged += OnStateChanged;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _button.OnPointedAtChanged += Loosen;
        _button.OnPressed += GoBack;
    }

    private void Start() => UpdateVisibility();

    private void OnDestroy()
    {
        _planetModel.OnLanded -= PlaceNearPlayer;
        _landmarkModel.OnArrived -= PlaceNearLandmark;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    /// <summary>
    /// In sight of the player, but not where they land between so many landmarks that it would always be in front of one.
    /// There it stands beside them.
    /// </summary>
    private void PlaceNearPlayer()
    {
        var start = _landmarkModel.Current;
        var isBesideThem = start != null && Mathf.Abs(start.SignpostAngle) > PlayerRig.FurthestAside;
        Place(_playerRig.FlatForward, isBesideThem ? start.SignpostAngle : Angle);
    }

    private void PlaceNearLandmark()
    {
        var landmark = _landmarkModel.Current;
        Place(_playerRig.FlatDirectionTo(landmark.Sight), landmark.SignpostAngle);
    }

    private void Place(Vector3 ahead, float angle)
    {
        transform.position = _playerRig.Beside(ahead, Distance, ArrowBelowEyes, angle).position;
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

        _arrowWords.Show();
        _planetName.Show(_planetModel.CurrentPlanetInfo);
    }

    private void OnStateChanged(PlayerState state) => UpdateVisibility();

    private void OnMenuChanged(MenuScreen screen) => UpdateVisibility();

    private void UpdateVisibility()
    {
        var isOnSurface = _playerStateModel.CurrentPlayerState == PlayerState.Surface;
        _visuals.SetActive(isOnSurface);
        // The post stands in the ground, so it stays when the menu opens in front of it
        _button.SetEnabled(isOnSurface && !_menuModel.IsOpen);
    }

    private void Loosen(bool isPointedAt)
    {
        if (_isLeaving)
            return;

        if (isPointedAt)
            _audioSource.PlayOneShot(_looseSound);

        TurnArrow(isPointedAt ? LooseAngle : 0, LooseDuration);
    }

    private void GoBack()
    {
        if (_isLeaving)
            return;

        _isLeaving = true;
        _audioSource.PlayOneShot(_pressSound);
        TurnArrow(RattleAngle, RattleDuration).OnComplete(() =>
        {
            _isLeaving = false;
            TurnArrow(0, SettleDuration).SetEase(Ease.OutBack);
            _playerStateController.BackToSpace();
        });
    }

    private Tween TurnArrow(float angle, float duration)
    {
        _arrow.DOKill();
        return _arrow.DOLocalRotate(Vector3.forward * angle, duration).SetEase(Ease.OutQuad).SetLink(gameObject);
    }
}
