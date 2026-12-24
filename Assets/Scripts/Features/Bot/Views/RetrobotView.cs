using System.Linq;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>The robot in space and on the planets. Moves its arm before MascotShoulderView puts the shoulder in place.</summary>
[DefaultExecutionOrder(-10)]
[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable))]
public class RetrobotView : MonoBehaviour
{
    private const float SpawnDuration = 1.5f;
    private const float TurnSpeed = 12;
    private const float FollowSpeed = 2.5f;
    private const float ReachDuration = .3f;

    // Its spot next to the player: beside whatever the player looks at, not in front of it.
    private const float CompanionDistance = 1.1f;
    private const float CompanionDrop = .25f;
    private const float CompanionAngle = 26;
    // The robot waits until the player has clearly turned or walked away, so it doesn't stick to every head movement.
    private const float MaxCompanionOffset = .45f;

    // How the robot holds something with its left hand: where the arm points when the robot faces along Z, and where the
    // hand is on the bone of the arm. For the right hand it is mirrored.
    private static readonly Vector3 HoldDirection = new(-.9f, .42f, .16f);
    private static readonly Vector3 HandOnArm = new(-.0004f, .0027f, .0006f);
    // To the side and a little away from the player, where the landmarks are
    private static readonly Vector3 PointDirection = new(-.9f, .22f, -.34f);
    // The middle of the backpack in metres, from the bone of the body
    private static readonly Vector3 PackOnBody = new(0, .048f, -.052f);

    public GameObject Thruster;
    public SkinnedMeshRenderer BotRenderer;
    public Renderer BellyIconRenderer;

    private Animator _animator;
    private Vector3 _velocity;
    private Vector3 _previousPosition;
    private Vector3 _originalScale;
    private Vector3 _companionSpot;
    private Transform _backpack;
    private Transform _leftArm;
    private Transform _rightArm;
    private Transform _handle;
    private Transform _place;
    private BotHand _hand;
    private Vector3 _armDirection = HoldDirection;
    private bool _isPointing;
    /// <summary>From 0 to 1: the arm goes from what the animation does to the handle.</summary>
    private float _reach;
    /// <summary>From 0 to 1: the robot goes to its place.</summary>
    private float _closeness;
    private bool _isPresent;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private LandmarkController _landmarkController;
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
        _landmarkController = App.Get<LandmarkController>();
        _planetController = App.Get<PlanetController>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += AnimateTalk;
        _botModel.OnHold += Hold;
        _botModel.OnStand += Stand;
        _botModel.OnBackToPlayer += BackToPlayer;
        _botModel.OnBotStateChanged += UpdateLooks;
        _playerStateModel.OnStateChanged += CheckState;

        _animator = GetComponent<Animator>();
        _leftArm = BotRenderer.bones.Single(bone => bone.name == "Arm_L");
        _rightArm = BotRenderer.bones.Single(bone => bone.name == "Arm_R");
        _backpack = MakeBackpack(BotRenderer.bones.Single(bone => bone.name == "Body"));
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Select());

        Thruster.SetActive(false);
        _originalScale = transform.localScale;
        transform.localScale = Vector3.zero;
    }

    private void Start() => _botController.PutOnBackpack(_backpack);

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= AnimateTalk;
        _botModel.OnHold -= Hold;
        _botModel.OnStand -= Stand;
        _botModel.OnBackToPlayer -= BackToPlayer;
        _botModel.OnBotStateChanged -= UpdateLooks;
        _playerStateModel.OnStateChanged -= CheckState;
    }

    private static Transform MakeBackpack(Transform body)
    {
        var backpack = new GameObject("Backpack").transform;
        backpack.SetParent(body, false);
        // The bones of the old skeleton are 20 times as large as what they move
        backpack.localScale = Vector3.one / body.lossyScale.x;
        backpack.localPosition = PackOnBody / body.lossyScale.x;
        return backpack;
    }

    private void CheckState(PlayerState state)
    {
        if (state == PlayerState.Intro)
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
        if (_dialogModel.Speaker != null)
            return;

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
        LetGo();
        transform.DOKill();
        transform.localScale = Vector3.zero;
        Thruster.SetActive(false);
    }

    private void BackToPlayer()
    {
        LetGo();
        _companionSpot = CompanionSpot();
    }

    private void LetGo()
    {
        _handle = null;
        _place = null;
        _isPointing = false;
    }

    private void Hold(Transform handle, BotHand hand, bool immediate)
    {
        if (_handle != handle)
            _reach = immediate ? 1 : 0;

        LetGo();
        _handle = handle;
        _hand = hand;
        _armDirection = HoldDirection;
        if (immediate)
            transform.rotation = LookAtPlayer();
    }

    private void Stand(Transform place, BotHand? pointingHand, bool immediate)
    {
        if (_place != place)
            _closeness = 0;

        LetGo();
        _place = place;
        if (immediate)
        {
            _closeness = 1;
            transform.rotation = LookAtPlayer(place.position);
        }

        if (pointingHand is not { } hand)
            return;

        _isPointing = true;
        _hand = hand;
        _armDirection = PointDirection;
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
            case BotState.OfferTrip:
                _landmarkController.Travel();
                break;
            default:
                _animator.SetTrigger(Giggle);
                break;
        }
    }

    private void Update()
    {
        AnimateMotion();

        transform.rotation = Quaternion.Slerp(transform.rotation, LookAtPlayer(), Smoothing.Step(TurnSpeed));

        if (_handle == null && _place == null)
            FollowPlayer();
    }

    /// <summary>
    /// After the Animator. What the robot holds stays where it is, so the robot itself moves until its hand is on it.
    /// </summary>
    private void LateUpdate()
    {
        if (_place != null)
        {
            _closeness = Mathf.MoveTowards(_closeness, 1, Time.deltaTime / ReachDuration);
            transform.position = Vector3.Lerp(transform.position, _place.position, Mathf.SmoothStep(0, 1, _closeness));
        }

        _reach = Mathf.MoveTowards(_reach, _handle != null || _isPointing ? 1 : 0, Time.deltaTime / ReachDuration);
        if (_reach == 0)
            return;

        var isLeft = _hand == BotHand.Left;
        var arm = isLeft ? _leftArm : _rightArm;
        var mirror = new Vector3(isLeft ? 1 : -1, 1, 1);
        var turn = Quaternion.FromToRotation(arm.up, transform.TransformDirection(Vector3.Scale(_armDirection, mirror)));
        arm.rotation = Quaternion.Slerp(Quaternion.identity, turn, Mathf.SmoothStep(0, 1, _reach)) * arm.rotation;

        if (_handle != null)
            transform.position += (_handle.position - arm.TransformPoint(Vector3.Scale(HandOnArm, mirror))) * _reach;
    }

    private Quaternion LookAtPlayer() => LookAtPlayer(transform.position);

    private Quaternion LookAtPlayer(Vector3 from) => Quaternion.LookRotation(_playerRig.Camera.transform.position - from);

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
