using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable))]
public class RetrobotView : MonoBehaviour
{
    private const float SpawnDuration = 1.5f;
    private const float TurnSpeed = 12;
    private const float FollowSpeed = 2.5f;
    private const float MoveSpeed = 7;

    // Its spot next to the player: beside whatever the player looks at, not in front of it.
    private const float CompanionDistance = 1.1f;
    private const float CompanionDrop = .25f;
    private const float CompanionAngle = 26;
    // The robot waits until the player has clearly turned or walked away, so it doesn't stick to every head movement.
    private const float MaxCompanionOffset = .45f;

    public GameObject Thruster;
    public SkinnedMeshRenderer BotRenderer;
    public Renderer BellyIconRenderer;

    private Animator _animator;
    private Vector3 _velocity;
    private Vector3 _previousPosition;
    private Vector3 _destination;
    private Vector3 _planetPosition;
    private Vector3 _originalScale;
    private Vector3 _companionSpot;
    private bool _stickToPlayer;
    private bool _stickToPlanet;
    private bool _isPresent;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private PlanetController _planetController;
    private PlayerRig _playerRig;
    private PlayerStateController _playerStateController;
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
        _planetController = App.Get<PlanetController>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += AnimateTalk;
        _botModel.OnGoToPlanet += FlyToPlanet;
        _botModel.OnBackToPlayer += BackToPlayer;
        _botModel.OnBotStateChanged += UpdateLooks;
        _botModel.OnGoToPosition += GoToPosition;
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
        _playerStateModel.OnStateChanged -= CheckState;
    }

    private void CheckState(PlayerState state)
    {
        if (state is PlayerState.Intro or PlayerState.Tutorial)
        {
            Disappear();
            return;
        }

        if (!_isPresent)
            Appear();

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

    private void Appear()
    {
        _isPresent = true;
        _companionSpot = CompanionSpot();
        transform.position = _companionSpot;
        _previousPosition = _companionSpot;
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

    private void Disappear()
    {
        _isPresent = false;
        transform.DOKill();
        transform.localScale = Vector3.zero;
        Thruster.SetActive(false);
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
        _companionSpot = CompanionSpot();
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
                _planetController.Land();
                break;
            case BotState.PlanetIdle:
                _playerStateController.BackToSpace();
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
        transform.rotation = Quaternion.Slerp(transform.rotation, lookRotation, Smoothing.Step(TurnSpeed));

        if (_stickToPlayer)
            FollowPlayer();
        else if (_stickToPlanet)
            MoveTo(_planetPosition + cameraTransform.right * .2f, FollowSpeed);
        else
            MoveTo(_destination, MoveSpeed);
    }

    private void FollowPlayer()
    {
        var spot = CompanionSpot();
        if (Vector3.Distance(spot, _companionSpot) > MaxCompanionOffset)
            _companionSpot = spot;

        MoveTo(_companionSpot, FollowSpeed);
    }

    private Vector3 CompanionSpot() => _playerRig.InFront(CompanionDistance, CompanionDrop, CompanionAngle).position;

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

    private void MoveTo(Vector3 target, float speed)
    {
        transform.position = Vector3.Lerp(transform.position, target, Smoothing.Step(speed));
    }

    // RetroBot's own demo scene uses these.
    public void SetMotionXState(float value) => _animator.SetFloat(MotionX, value);
    public void SetMotionYState(float value) => _animator.SetFloat(MotionY, value);
    public void SetIdleState(float value) => _animator.SetFloat(IdlePattern, value);
    public void SetFightIdle(bool isFighting) => _animator.SetBool(IsFighting, isFighting);
}
