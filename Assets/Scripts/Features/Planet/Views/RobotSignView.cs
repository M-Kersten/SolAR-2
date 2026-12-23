using UnityEngine;

/// <summary>An enamel sign that the robot holds up on a planet. It says what the robot tells about the planet.</summary>
public class RobotSignView : MonoBehaviour
{
    private const float Distance = 1.05f;
    // The robot is at the left of the player and holds the sign in its right hand, so the sign is further to the left
    private const float Angle = -22;
    private const float GripBelowEyes = .2f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private PropWords _words;

    private BotController _botController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += Show;
        _playerStateModel.OnStateChanged += Hide;
    }

    private void Start() => _visuals.SetActive(false);

    private void OnDestroy()
    {
        _planetModel.OnLanded -= Show;
        _playerStateModel.OnStateChanged -= Hide;
    }

    private void Show()
    {
        transform.position = _playerRig.InFront(Distance, GripBelowEyes, Angle).position;
        transform.FacePlayerUpright(_playerRig.Camera);
        _words.Show(_planetModel.CurrentPlanetInfo);
        _visuals.SetActive(true);
        _botController.WaitOnSurface(transform, BotHand.Right);
    }

    private void Hide(PlayerState state) => _visuals.SetActive(false);
}
