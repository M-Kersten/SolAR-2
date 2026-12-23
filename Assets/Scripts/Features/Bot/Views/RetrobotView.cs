using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable))]
public class RetrobotView : MonoBehaviour
{
    private const float SpawnDuration = 2;

    [Tooltip("Where the robot floats when it stays with the player. A child of the headset camera")]
    public Transform PlayerPosition;
    public GameObject Thruster;
    public SkinnedMeshRenderer BotRenderer;
    public Renderer BellyIconRenderer;

    private Animator _animator;
    private Vector3 _velocity;
    private Vector3 _previousPosition;
    private Vector3 _destination;
    private Vector3 _planetPosition;
    private Vector3 _originalScale;
    private bool _stickToPlayer;
    private bool _stickToPlanet;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private GalaxyModel _galaxyModel;
    private PlanetController _planetController;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private static readonly int MotionX = Animator.StringToHash("Motion_X");
    private static readonly int MotionY = Animator.StringToHash("Motion_Y");
    private static readonly int IdlePattern = Animator.StringToHash("Idle_Pattern");
    private static readonly int IsFighting = Animator.StringToHash("Is_Fighting");
    private static readonly int Flip = Animator.StringToHash("Do_Flip_Happy");
    private static readonly int Giggle = Animator.StringToHash("Do_Giggle");

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _galaxyModel = App.Get<GalaxyModel>();
        _planetController = App.Get<PlanetController>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += AnimateTalk;
        _botModel.OnGoToPlanet += FlyToPlanet;
        _botModel.OnBackToPlayer += BackToPlayer;
        _botModel.OnBotStateChanged += UpdateLooks;
        _botModel.OnGoToPosition += GoToPosition;
        _galaxyModel.OnStartGame += Spawn;
        _playerStateModel.OnStateChanged += CheckState;

        _animator = GetComponent<Animator>();
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Select());

        _stickToPlayer = true;
        Thruster.SetActive(false);
        _originalScale = transform.localScale;
        transform.localScale = Vector3.zero;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= AnimateTalk;
        _botModel.OnGoToPlanet -= FlyToPlanet;
        _botModel.OnBackToPlayer -= BackToPlayer;
        _botModel.OnBotStateChanged -= UpdateLooks;
        _botModel.OnGoToPosition -= GoToPosition;
        _galaxyModel.OnStartGame -= Spawn;
        _playerStateModel.OnStateChanged -= CheckState;
    }

    private void CheckState(PlayerState state)
    {
        if (state is PlayerState.Surface or PlayerState.Space)
            _botController.BackToPlayer();
    }

    private void AnimateTalk(DialogItem dialog)
    {
        _animator.SetTrigger(dialog.AnimationId());
    }

    private void UpdateLooks()
    {
        var stateInfo = _botModel.CurrentStateInfo();
        BotRenderer.material.SetColor("_EmissionColor", stateInfo.Color);
        BellyIconRenderer.material.mainTexture = stateInfo.Icon;
        BellyIconRenderer.gameObject.SetActive(stateInfo.Icon != null);
    }

    private void Spawn()
    {
        transform.position = PlayerPosition.position;
        _animator.SetTrigger(Flip);
        transform.DOScale(_originalScale, SpawnDuration)
            .SetEase(Ease.InOutSine)
            .OnComplete(() =>
            {
                Thruster.SetActive(true);
                _dialogController.Greet();
            })
            .SetLink(gameObject);
    }

    private void GoToPosition(Vector3 location, bool immediate)
    {
        _stickToPlanet = false;
        _stickToPlayer = false;
        _destination = location;

        if (immediate)
            transform.position = _destination;
    }

    private void BackToPlayer()
    {
        _stickToPlanet = false;
        _stickToPlayer = true;
    }

    private void FlyToPlanet(Vector3 location, bool immediate)
    {
        _planetPosition = location;
        _stickToPlanet = true;
        _stickToPlayer = false;
    }

    private void Select()
    {
        switch (_botModel.CurrentBotState)
        {
            case BotState.Visit:
                _planetController.LandOnPlanet();
                break;
            case BotState.PlanetIdle:
                _planetController.BackToSpace();
                break;
            default:
                _animator.SetTrigger(Giggle);
                break;
        }
    }

    private void Update()
    {
        AnimateMotion();

        var cameraTransform = _playerRig.Camera.transform;
        var lookRotation = Quaternion.LookRotation(cameraTransform.position - transform.position);
        transform.rotation = Quaternion.Lerp(transform.rotation, lookRotation, .5f);

        if (_stickToPlayer)
            MoveTo(PlayerPosition.position, .1f, 2);
        else if (_stickToPlanet)
            MoveTo(_planetPosition + cameraTransform.right * .2f, .01f, 2);
        else
            MoveTo(_destination, .01f, 7);
    }

    private void AnimateMotion()
    {
        var newVelocity = transform.InverseTransformDirection(transform.position - _previousPosition) / Time.deltaTime;
        _velocity = Vector3.Lerp(_velocity, newVelocity, Time.deltaTime * 5);
        if (_velocity.magnitude < .01f)
            _velocity = Vector3.zero;

        _previousPosition = transform.position;
        _animator.SetFloat(MotionX, Mathf.Lerp(_animator.GetFloat(MotionX), _velocity.x * .75f, .5f));
        _animator.SetFloat(MotionY, Mathf.Lerp(_animator.GetFloat(MotionY), _velocity.z * .75f, .5f));
    }

    private void MoveTo(Vector3 target, float tolerance, float speed)
    {
        if ((transform.position - target).magnitude > tolerance)
            transform.position = Vector3.Lerp(transform.position, target, Time.deltaTime * speed);
    }

    // RetroBot's own demo scene uses these.
    public void SetMotionXState(float value) => _animator.SetFloat(MotionX, value);
    public void SetMotionYState(float value) => _animator.SetFloat(MotionY, value);
    public void SetIdleState(float value) => _animator.SetFloat(IdlePattern, value);
    public void SetFightIdle(bool isFighting) => _animator.SetBool(IsFighting, isFighting);
}
