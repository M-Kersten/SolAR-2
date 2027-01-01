using System.Linq;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>The robot in space and on the planets. Moves its arm before MascotShoulderView puts the shoulder in place.</summary>
[DefaultExecutionOrder(-10)]
[RequireComponent(typeof(Animator), typeof(XRSimpleInteractable), typeof(AudioSource))]
public class RetrobotView : MonoBehaviour
{
    private const float SpawnDuration = 1.5f;
    // It comes in from below and behind its place, in metres, and pops up a bit too large
    private const float SpawnBelow = .4f;
    private const float SpawnBehind = .5f;
    private const float GrowDuration = .8f;
    private const float GrowPast = 1.3f;
    /// <summary>A place that is further away than this is somewhere else, and there it is at once. In metres</summary>
    private const float FarAway = 1.6f;

    // How much of its speed the clips show. In metres per second they fly much faster than the robot ever does
    private const float ShownAside = .3f;
    private const float ShownAhead = .27f;
    private const float MostShown = .45f;

    // Its spot next to the player: beside whatever the player looks at, not in front of it.
    private const float CompanionDistance = 1.1f;
    private const float CompanionDrop = .25f;
    private const float CompanionAngle = 26;
    /// <summary>The open passport is wide, and the robot has to stay in sight beside it.</summary>
    private const float BesidePassportAngle = 35;
    /// <summary>When it asks something the player can take its hand.</summary>
    private const float AskingDistance = .73f;
    private const float AskingDrop = .06f;
    // The robot waits until the player has clearly turned or walked away, so it doesn't stick to every head movement.
    // And until they are done with that, or it would start and stop a few times on its way. In metres, metres per second
    // and seconds
    private const float MaxCompanionOffset = .45f;
    private const float SteadyPlayer = .35f;
    private const float LongestWait = .8f;
    /// <summary>It flies around the player, not close past their face. So its goal is never further around them, in degrees</summary>
    private const float FarthestTurn = 40;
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
    // When it points, its arm stretches a few times: "There, there!" Then it waits a while
    private const float Stretch = .16f;
    private const float StretchSpeed = 8.5f;
    private const int Stretches = 2;
    private const float StretchPause = 3.4f;
    private const float LongestStep = .05f;

    /// <summary>From its shoulder, in metres. When the hand that it holds is further away, it waits until that comes back.</summary>
    private const float LongestReach = .5f;

    // Which clip it hangs in the air with, and how fast that changes
    private const float LargestIdle = .5f;
    private const float IdleChange = .13f;
    // A face that comes closer than this is too close for it, in metres
    private const float CloseFace = .45f;
    private const float LongestStepBack = .12f;

    // The player took its hand: it makes a small hop, and holds its head aside for a while. In metres per second, degrees and seconds. Its own
    // hand stays in that of the player
    private const float GladHop = .24f;
    private const float GladTilt = 11;
    private const float GladDuration = 1.8f;
    /// <summary>And whoever listens to somebody else, holds their head a bit aside too.</summary>
    private const float ListenTilt = 6;

    /// <summary>An arm that does nothing hangs loose.</summary>
    private const float RestSway = .07f;

    // From the hand of the player to that of the robot, in metres: from where the robot sees it coming, and when it is there
    private const float SeesHand = .34f;
    private const float HasHand = .12f;
    private static readonly InteractorHandedness[] Sides = { InteractorHandedness.Left, InteractorHandedness.Right };

    // The middle of the backpack in metres, from the bone of the body
    private static readonly Vector3 PackOnBody = new(0, .048f, -.052f);

    public GameObject Thruster;
    public SkinnedMeshRenderer BotRenderer;
    public Renderer BellyIconRenderer;

    [SerializeField]
    private AudioClip _appearSound;

    private Animator _animator;
    private MascotFaceView _face;
    private AudioSource _audioSource;
    private Vector3 _originalScale;
    private Vector3 _companionSpot;
    private bool _isBesidePassport;
    /// <summary>Where that would be now.</summary>
    private Vector3 _nextSpot;
    private float _waited;
    private Transform _backpack;
    /// <summary>Where the hand is that it holds out.</summary>
    private Transform _offeredHand;
    private RobotArm _left;
    private RobotArm _right;
    private RobotFlight _flight;
    /// <summary>How far something on its head pushes it down.</summary>
    private readonly Spring _bump = new(12, .35f);
    private RobotHead _head;
    private RobotVoice _voice;
    private readonly RobotAttention _attention = new();
    private readonly RobotGestures _gestures = new();
    /// <summary>The clip of the line that has just begun. Null when it already plays.</summary>
    private BotAnimation? _asked;
    private float _idle = LargestIdle;
    private RobotFlame _flame;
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
    private float _startOfPointing;
    /// <summary>It has just taken something, and is still on the way to it.</summary>
    private bool _isTaking;
    /// <summary>1 when it is to the right of what the player looks at, and -1 on the left.</summary>
    private float _side = 1;
    private bool _isPresent;
    /// <summary>It comes back from a planet, and it is still black.</summary>
    private bool _isBack;

    private BotController _botController;
    private BotModel _botModel;
    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private FaderModel _faderModel;
    private GuideController _guideController;
    private MenuModel _menuModel;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

    private static readonly int MotionX = Animator.StringToHash("Motion_X");
    private static readonly int MotionY = Animator.StringToHash("Motion_Y");
    private static readonly int IdlePattern = Animator.StringToHash("Idle_Pattern");
    private static readonly int IsFighting = Animator.StringToHash("Is_Fighting");
    private static readonly int Hanging = Animator.StringToHash("Blend Tree");
    private static readonly int Flip = Animator.StringToHash("Do_Flip_Happy");
    private static readonly int Giggle = Animator.StringToHash("Do_Giggle");

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _faderModel = App.Get<FaderModel>();
        _guideController = App.Get<GuideController>();
        _menuModel = App.Get<MenuModel>();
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
        _botModel.OnBotStateChanged += ComeCloser;
        _botModel.OnHeardYes += ShakeHand;
        _botModel.OnPointedAt += PointAt;
        _botModel.OnMove += Animate;
        _botModel.OnBumped += GiveWay;
        _playerStateModel.OnStateChanged += CheckState;
        _faderModel.OnReveal += ComeAlong;
        _menuModel.OnScreenChanged += MakeRoom;

        _animator = GetComponent<Animator>();
        _face = GetComponent<MascotFaceView>();
        _audioSource = GetComponent<AudioSource>();
        _left = new RobotArm(BotRenderer.bones.Single(bone => bone.name == "Arm_L"), BotHand.Left);
        _right = new RobotArm(BotRenderer.bones.Single(bone => bone.name == "Arm_R"), BotHand.Right);
        _offering = _right;
        _flight = new RobotFlight();
        var body = BotRenderer.bones.Single(bone => bone.name == "Body");
        _head = new RobotHead(transform, body, BotRenderer.bones.Single(bone => bone.name == "Head"));
        _voice = new RobotVoice(_dialogModel);
        _flame = new RobotFlame(Thruster);
        _offeredHand = new GameObject("OfferedHand").transform;
        _offeredHand.SetParent(transform, false);
        _backpack = MakeBackpack(body);
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(args => Select(args.interactorObject.handedness));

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
        _botModel.OnBotStateChanged -= ComeCloser;
        _botModel.OnHeardYes -= ShakeHand;
        _botModel.OnPointedAt -= PointAt;
        _botModel.OnMove -= Animate;
        _botModel.OnBumped -= GiveWay;
        _playerStateModel.OnStateChanged -= CheckState;
        _faderModel.OnReveal -= ComeAlong;
        _menuModel.OnScreenChanged -= MakeRoom;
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

        // Between two places everything is black. When it only gets another goal, it still falls out of the sky when it gets light
        _isBack = _isPresent && state == PlayerState.Space && _faderModel.IsFading;
        if (!_isPresent)
            Appear();

        _botController.BackToPlayer();
    }

    /// <summary>The player is in space again and has their place there, so the robot is there too.</summary>
    private void ComeAlong()
    {
        if (_isBack && _handle == null && _place == null)
        {
            _companionSpot = CompanionSpot();
            Jump(_companionSpot);
        }

        _isBack = false;
    }

    private void AnimateTalk(DialogItem dialog)
    {
        // In this same frame it can still hear what it has to point at, and that matters for what its arms do
        _asked = _dialogModel.Speaker == null ? dialog.Animation : null;
    }

    /// <summary>The clip that belongs to the line, and when that is over something else for the rest of the line.</summary>
    private void Gesture()
    {
        if (_asked is { } asked)
        {
            Animate(_gestures.Begin(asked, HasBusyHands));
            _asked = null;
        }
        else if (IsTalking && IsHanging && _gestures.GoOn(_dialogController.VoiceLeft, HasBusyHands) is { } next)
            Animate(next);
    }

    private bool IsTalking => _dialogModel.Speaker == null && _dialogModel.IsVoiceHeard;

    /// <summary>It does nothing special.</summary>
    private bool IsHanging => !_animator.IsInTransition(0) && _animator.GetCurrentAnimatorStateInfo(0).shortNameHash == Hanging;

    private bool HasBusyHands => _handle != null || _target != null || _botModel.IsAsking || _botModel.IsHoldingHands;

    private void Animate(BotAnimation animation) => _animator.SetTrigger(animation.ToString());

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
        var away = Vector3.ProjectOnPlane(_companionSpot - _playerRig.Camera.transform.position, Vector3.up).normalized;
        Jump(_companionSpot + away * SpawnBehind + Vector3.down * SpawnBelow);
        Thruster.SetActive(true);
        _animator.SetTrigger(Flip);
        _audioSource.PlayOneShot(_appearSound);
        DOTween.Sequence()
            .Append(transform.DOScale(_originalScale, GrowDuration).SetEase(Ease.OutBack, GrowPast))
            .AppendInterval(SpawnDuration - GrowDuration)
            .AppendCallback(_dialogController.Greet)
            .SetTarget(transform)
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
        {
            ArmOf(hand).Jump(immediate);
            _isTaking = !immediate;
        }

        LetGo();
        _handle = handle;
        _hand = hand;
        if (immediate)
            Jump(transform.position);
    }

    private void Stand(Transform place, bool immediate)
    {
        var isElsewhere = _place != place || Vector3.Distance(transform.position, place.position) > FarAway;
        LetGo();
        _place = place;
        if (immediate && isElsewhere)
            Jump(place.position);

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

    /// <summary>On a planet it has its own place, and then nobody looks at this one.</summary>
    private void ComeCloser() => _companionSpot = CompanionSpot();

    /// <summary>The passport stays where it opened, also behind the settings or a lesson, and so does the robot.</summary>
    private void MakeRoom(MenuScreen screen)
    {
        if (screen == MenuScreen.None)
            _isBesidePassport = false;
        if (screen != MenuScreen.Pause || _isBesidePassport)
            return;

        _isBesidePassport = true;
        _companionSpot = CompanionSpot();
    }

    private void ShakeHand(Transform playerHand)
    {
        _playerHand = playerHand;
        _face.Cheer();
        _head.Tilt(GladTilt, GladDuration);
        _flight.Hop(GladHop);
    }

    private void Select(InteractorHandedness hand)
    {
        switch (_botModel.CurrentBotState)
        {
            case BotState.Visit:
                _planetController.Land();
                break;
            case BotState.OfferTrip or BotState.OfferFlight or BotState.OfferHand or BotState.OfferPlace or BotState.OfferThing:
                _botController.SayYes(hand);
                break;
            case BotState.Listen when !_playerRig.HasBusyHands && _guideController.TryAnswer():
                break;
            default:
                _animator.SetTrigger(Giggle);
                break;
        }
    }

    private void Update()
    {
        AnimateMotion();
        _face.HasClosedEyes = _botModel.HasClosedEyes;
        transform.rotation = _botModel.Tilt * _flight.Turn;
        if (_handle == null && _place == null)
            FollowPlayer();
    }

    /// <summary>
    /// After the Animator. What the robot holds stays where it is, so the robot itself moves until its hand is on it.
    /// </summary>
    private void LateUpdate()
    {
        if (_handle == null)
        {
            var goal = _place != null ? _place.position : AroundPlayer(_companionSpot);
            transform.position = _flight.FlyTo(goal + StepBack(goal), IsStill) + _botModel.Jumped
                + _bump.Move(Vector3.zero, Mathf.Min(Time.deltaTime, LongestStep));
        }

        Gesture();
        if (_dialogModel.IsVoiceHeard && _dialogModel.Speaker != null && _botModel.Sight == null)
            _head.Tilt(ListenTilt * _side, 0);
        _face.Ahead = _head.LookAt(Attention(), _voice.Move(IsTalking));
        _left.Move(GoalOf(_left));
        _right.Move(GoalOf(_right));
        _offeredHand.position = _offering.Hand;
        if (_handle != null)
            FlyWithHandle();

        _flight.Lean(transform.position, Sight);
        _flame.Burn(_flight.Effort, SurroundingsView.Current, _botModel.IsMotorOff);
    }

    private void FlyWithHandle()
    {
        var arm = ArmOf(_hand).Hand - transform.position;
        var withHandOnIt = _handle.position - arm;
        if (_isTaking)
            _flight.Take(transform.position, withHandOnIt);

        _isTaking = false;
        transform.position = _flight.FlyWith(withHandOnIt, arm);
    }

    private void GiveWay(float speed) => _bump.Push(Vector3.down * speed);

    /// <summary>The robot is there at once.</summary>
    private void Jump(Vector3 place)
    {
        _flight.Jump(place, Sight);
        _flame.Jump();
        transform.SetPositionAndRotation(place, _flight.Turn);
    }

    /// <summary>When the player bends over to it, it makes a bit of room. Not while they reach for its hand: that stays where it is.</summary>
    private Vector3 StepBack(Vector3 goal)
    {
        if (IsStill)
            return Vector3.zero;

        var away = goal - _playerRig.Camera.transform.position;
        var near = Mathf.InverseLerp(CloseFace, CloseFace / 2, away.magnitude);
        return Vector3.ProjectOnPlane(away, Vector3.up).normalized * (LongestStepBack * near);
    }

    /// <summary>In a photo, and when the player reaches for its hand or already has that.</summary>
    private bool IsStill => _botModel.Sight != null || _botModel.IsAsking || _botModel.IsHoldingHands;

    /// <summary>Where its eyes and its head go. The body stays turned to the player.</summary>
    private Vector3 Attention()
    {
        var sight = Sight;
        if (_botModel.Sight != null || _botModel.HasClosedEyes)
            return sight;

        var speaker = _dialogModel.IsVoiceHeard && _dialogModel.Speaker != null ? _dialogModel.Speaker.transform.position : (Vector3?)null;
        return _attention.Choose(sight, HandOnItsWay(), _target != null ? _target.position : speaker, _botModel.IsAsking);
    }

    /// <summary>A hand of the player that comes for the hand of the robot. When it is there, the robot looks up at the player again.</summary>
    private Vector3? HandOnItsWay()
    {
        if (!_botModel.IsAsking)
            return null;

        foreach (var side in Sides)
        {
            var pointer = _playerRig.PointerOf(side);
            if (pointer == null)
                continue;

            var hand = pointer.HandOrigin().position;
            if (Vector3.Distance(hand, _offering.Hand) is > HasHand and < SeesHand)
                return hand;
        }

        return null;
    }

    /// <summary>What it looks at: most of the time that is the player.</summary>
    private Vector3 Sight => (_botModel.Sight != null ? _botModel.Sight : _playerRig.Camera.transform).position;

    /// <summary>Null when the arm does what the animation does.</summary>
    private ArmGoal? GoalOf(RobotArm arm)
    {
        if (_handle != null)
            return arm.Side == _hand ? new ArmGoal(DirectionOf(arm, HoldDirection)) : null;
        if ((_botModel.IsAsking || _botModel.IsHoldingHands) && arm == _offering)
        {
            var direction = CanReachPlayer(arm) ? _playerHand.position - arm.Shoulder : DirectionOf(arm, OfferDirection);
            return new ArmGoal(direction, PalmUp, OfferedSize);
        }

        // It can't look at something else and point too: in a photo that would be a strange pose
        if (_target == null || _botModel.Sight != null)
        {
            _startOfPointing = Time.time;
            return null;
        }

        return arm.Side == _hand
            ? new ArmGoal(_target.position - arm.Shoulder, size: 1 + Stretch * Stretching())
            : new ArmGoal(DirectionOf(arm, RestDirection + RestSway * new Vector3(Mathf.Sin(Time.time * 1.4f), 0, Mathf.Sin(Time.time * 1.1f + 1))));
    }

    /// <summary>From 0 to 1.</summary>
    private float Stretching()
    {
        var phase = Mathf.Repeat(Time.time - _startOfPointing, StretchPause) * StretchSpeed;
        return phase < Stretches * Mathf.PI ? Mathf.Pow(Mathf.Sin(phase), 2) : 0;
    }

    private bool CanReachPlayer(RobotArm arm)
    {
        return _playerHand != null && Vector3.Distance(_playerHand.position, arm.Shoulder) < LongestReach;
    }

    private Vector3 DirectionOf(RobotArm arm, Vector3 direction) => transform.TransformDirection(arm.Mirror(direction));

    private void FollowPlayer()
    {
        if (_isBesidePassport)
            return;

        var spot = CompanionSpot();
        var isSteady = Vector3.Distance(spot, _nextSpot) < SteadyPlayer * Time.deltaTime;
        _nextSpot = spot;
        if (Vector3.Distance(spot, _companionSpot) < MaxCompanionOffset && !IsBeforeNextPlanet(_companionSpot))
        {
            _waited = 0;
            return;
        }

        _waited += Time.deltaTime;
        if (isSteady || _waited > LongestWait)
            _companionSpot = spot;
    }

    /// <summary>The next point on its way around the player.</summary>
    private Vector3 AroundPlayer(Vector3 spot)
    {
        var eyes = _playerRig.Camera.transform.position;
        var robot = Vector3.ProjectOnPlane(transform.position - eyes, Vector3.up);
        var turn = Vector3.SignedAngle(robot, Vector3.ProjectOnPlane(spot - eyes, Vector3.up), Vector3.up);
        return eyes + Quaternion.AngleAxis(Mathf.Clamp(turn, -FarthestTurn, FarthestTurn) - turn, Vector3.up) * (spot - eyes);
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

    private Vector3 SpotOn(float side)
    {
        return _botModel.IsAsking
            ? _playerRig.InFront(AskingDistance, AskingDrop, side * CompanionAngle).position
            : _playerRig.InFront(CompanionDistance, CompanionDrop, side * (_isBesidePassport ? BesidePassportAngle : CompanionAngle)).position;
    }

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

    /// <summary>The clips bend its body and let its arms trail.</summary>
    private void AnimateMotion()
    {
        var speed = transform.InverseTransformDirection(_flight.Speed);
        _animator.SetFloat(MotionX, Mathf.Clamp(speed.x * ShownAside, -MostShown, MostShown));
        _animator.SetFloat(MotionY, Mathf.Clamp(speed.z * ShownAhead, -MostShown, MostShown));

        // Between a small and a large bob. The clip at 1 goes up and down twice as fast, and looks nervous
        var idle = IsStill ? 0 : LargestIdle * Mathf.PerlinNoise1D(Time.time * IdleChange);
        _idle = Mathf.MoveTowards(_idle, idle, Time.deltaTime * LargestIdle);
        _animator.SetFloat(IdlePattern, _idle);
    }

    // RetroBot's own demo scene uses these.
    public void SetMotionXState(float value) => _animator.SetFloat(MotionX, value);
    public void SetMotionYState(float value) => _animator.SetFloat(MotionY, value);
    public void SetIdleState(float value) => _animator.SetFloat(IdlePattern, value);
    public void SetFightIdle(bool isFighting) => _animator.SetBool(IsFighting, isFighting);
}
