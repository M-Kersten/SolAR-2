using System.Linq;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>The robot in space and on the planets. Moves its arm before MascotShoulderView puts the shoulder in place.</summary>
[DefaultExecutionOrder(-10)]
[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable), typeof(AudioSource))]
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
    // Between the robot and the planet that comes next, in degrees. It stops the beam from a hand, and a hand is far beside
    // the eyes
    private const float RoomForBeam = 21;

    // Where the left arm goes, when the robot faces along Z. For the right arm it is mirrored
    private static readonly Vector3 HoldDirection = new(-.9f, .42f, .16f);
    /// <summary>An arm that has nothing to do hangs down while the other one points, or it seems to point too.</summary>
    private static readonly Vector3 RestDirection = new(-.42f, -.9f, .1f);
    // To the player, with the palm up. The arm gets a bit larger, because this is what it is about now
    private static readonly Vector3 OfferDirection = new(-.12f, -.12f, 1);
    private const float PalmUp = 90;
    private const float OfferedSize = 1.4f;
    /// <summary>From its shoulder, in metres. When the hand that it holds is further away, it waits until that comes back.</summary>
    private const float LongestReach = .5f;

    // The middle of the backpack in metres, from the bone of the body
    private static readonly Vector3 PackOnBody = new(0, .048f, -.052f);

    public GameObject Thruster;
    public SkinnedMeshRenderer BotRenderer;
    public Renderer BellyIconRenderer;

    [SerializeField]
    private AudioClip _appearSound;

    [SerializeField]
    private AudioClip _giggleSound;

    private Animator _animator;
    private AudioSource _audioSource;
    private Vector3 _velocity;
    private Vector3 _previousPosition;
    private Vector3 _originalScale;
    private Vector3 _companionSpot;
    private Transform _backpack;
    /// <summary>Where the hand is that it holds out.</summary>
    private Transform _offeredHand;
    private RobotArm _left;
    private RobotArm _right;
    private Transform _handle;
    private Transform _place;
    /// <summary>What it points at. Null when it points at nothing.</summary>
    private Transform _target;
    /// <summary>The hand that holds the handle, or points at the target.</summary>
    private BotHand _hand;
    /// <summary>The hand that it holds out to the player.</summary>
    private RobotArm _offering;
    /// <summary>The hand of the player that took it, or null.</summary>
    private Transform _playerHand;
    private Tween _pointing;
    /// <summary>From 0 to 1: the robot goes to its place.</summary>
    private float _closeness;
    /// <summary>1 when it is to the right of what the player looks at, and -1 on the left.</summary>
    private float _side = 1;
    private bool _isPresent;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private GuideController _guideController;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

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
        _guideController = App.Get<GuideController>();
        _planetController = App.Get<PlanetController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _dialogModel.OnTalk += AnimateTalk;
        _botModel.OnHold += Hold;
        _botModel.OnStand += Stand;
        _botModel.OnBackToPlayer += BackToPlayer;
        _botModel.OnBotStateChanged += UpdateLooks;
        _botModel.OnBotStateChanged += ChooseHand;
        _botModel.OnHeardYes += ShakeHand;
        _botModel.OnPointedAt += PointAt;
        _playerStateModel.OnStateChanged += CheckState;

        _animator = GetComponent<Animator>();
        _audioSource = GetComponent<AudioSource>();
        _left = new RobotArm(BotRenderer.bones.Single(bone => bone.name == "Arm_L"), BotHand.Left);
        _right = new RobotArm(BotRenderer.bones.Single(bone => bone.name == "Arm_R"), BotHand.Right);
        _offering = _right;
        _offeredHand = new GameObject("OfferedHand").transform;
        _offeredHand.SetParent(transform, false);
        _backpack = MakeBackpack(BotRenderer.bones.Single(bone => bone.name == "Body"));
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Select());

        Thruster.SetActive(false);
        _originalScale = transform.localScale;
        transform.localScale = Vector3.zero;
    }

    private void Start() => _botController.ShowBody(_backpack, _offeredHand);

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= AnimateTalk;
        _botModel.OnHold -= Hold;
        _botModel.OnStand -= Stand;
        _botModel.OnBackToPlayer -= BackToPlayer;
        _botModel.OnBotStateChanged -= UpdateLooks;
        _botModel.OnBotStateChanged -= ChooseHand;
        _botModel.OnHeardYes -= ShakeHand;
        _botModel.OnPointedAt -= PointAt;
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
        _audioSource.PlayOneShot(_appearSound);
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
        _target = null;
        _pointing.Kill();
    }

    private void Hold(Transform handle, BotHand hand, bool immediate)
    {
        if (_handle != handle)
            ArmOf(hand).Reach = immediate ? 1 : 0;

        LetGo();
        _handle = handle;
        _hand = hand;
        if (immediate)
            transform.rotation = LookAtPlayer();
    }

    private void Stand(Transform place, bool immediate)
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

        if (_botModel.Pointing is { } pointing)
            (_target, _hand) = pointing;
    }

    /// <summary>With the hand on that side.</summary>
    private void PointAt(Transform target, float duration)
    {
        _target = target;
        _hand = transform.InverseTransformPoint(target.position).x < 0 ? BotHand.Left : BotHand.Right;
        _pointing.Kill();
        _pointing = DOVirtual.DelayedCall(duration, () => _target = null).SetLink(gameObject);
    }

    private RobotArm ArmOf(BotHand hand) => hand == BotHand.Left ? _left : _right;

    /// <summary>It holds out the hand that doesn't point, or else the one that is closest to what the player looks at.</summary>
    private void ChooseHand()
    {
        if (!_botModel.IsAsking)
            return;

        _playerHand = null;
        if (_botModel.Pointing is { } pointing)
        {
            _offering = pointing.Hand == BotHand.Left ? _right : _left;
            return;
        }

        // It faces the player, so its right hand is on their left
        var eyes = _playerRig.Camera.transform;
        _offering = Vector3.Dot(transform.position - eyes.position, eyes.right) > 0 ? _right : _left;
    }

    private void ShakeHand(Transform playerHand) => _playerHand = playerHand;

    private void Select()
    {
        switch (_botModel.CurrentBotState)
        {
            case BotState.Visit:
                _planetController.Land();
                break;
            case BotState.OfferTrip or BotState.OfferFlight or BotState.OfferHand:
                _botController.SayYes();
                break;
            case BotState.Listen when _guideController.TryAnswer():
                break;
            default:
                Laugh();
                break;
        }
    }

    private void Laugh()
    {
        _animator.SetTrigger(Giggle);
        _audioSource.PlayOneShot(_giggleSound);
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

        _left.Move(GoalOf(_left));
        _right.Move(GoalOf(_right));
        _offeredHand.position = _offering.Hand;
        if (_handle != null)
            transform.position += (_handle.position - ArmOf(_hand).Hand) * ArmOf(_hand).Reach;
    }

    /// <summary>Null when the arm does what the animation does.</summary>
    private ArmGoal? GoalOf(RobotArm arm)
    {
        if (_handle != null)
            return arm.Side == _hand ? new ArmGoal(DirectionOf(arm, HoldDirection)) : null;
        if ((_botModel.IsAsking || _botModel.IsHoldingHands) && arm == _offering)
            return new ArmGoal(CanReachPlayer(arm) ? _playerHand.position - arm.Shoulder : DirectionOf(arm, OfferDirection), PalmUp, OfferedSize);
        if (_target == null)
            return null;

        return new ArmGoal(arm.Side == _hand ? _target.position - arm.Shoulder : DirectionOf(arm, RestDirection));
    }

    private bool CanReachPlayer(RobotArm arm)
    {
        return _playerHand != null && Vector3.Distance(_playerHand.position, arm.Shoulder) < LongestReach;
    }

    private Vector3 DirectionOf(RobotArm arm, Vector3 direction) => transform.TransformDirection(arm.Mirror(direction));

    private Quaternion LookAtPlayer() => LookAtPlayer(transform.position);

    private Quaternion LookAtPlayer(Vector3 from) => Quaternion.LookRotation(_playerRig.Camera.transform.position - from);

    private void FollowPlayer()
    {
        var spot = CompanionSpot();
        if (Vector3.Distance(spot, _companionSpot) > MaxCompanionOffset || IsBeforeNextPlanet(_companionSpot))
            _companionSpot = spot;

        MoveTo(_companionSpot, FollowSpeed);
    }

    /// <summary>It stays on the same side, until the planet that comes next is behind it there.</summary>
    private Vector3 CompanionSpot()
    {
        var spot = SpotOn(_side);
        if (!IsBeforeNextPlanet(spot))
            return spot;

        var other = SpotOn(-_side);
        if (IsBeforeNextPlanet(other))
            return spot;

        _side = -_side;
        return other;
    }

    private Vector3 SpotOn(float side) => _playerRig.InFront(CompanionDistance, CompanionDrop, side * CompanionAngle).position;

    private bool IsBeforeNextPlanet(Vector3 spot)
    {
        if (_playerStateModel.CurrentPlayerState != PlayerState.Space || _tourModel.NextStop is not { } next)
            return false;

        // The first time that the player comes in space, the robot is there before the planets
        var planet = _planetModel.ViewOf(next.Planet);
        if (planet == null)
            return false;

        var eyes = _playerRig.Camera.transform.position;
        return Vector3.Angle(spot - eyes, planet.transform.position - eyes) < RoomForBeam;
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
