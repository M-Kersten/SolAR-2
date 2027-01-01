using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The end of the visit to Voyager 2. The player takes a greeting home, and Voyager takes their hand along: they hold it in
/// front of the back of the golden record, and the line around it is cut into the gold. It is their own hand, with the
/// fingers as they hold them. Who has a controller puts down a drawn hand, and when nobody does anything, that hand comes on
/// its own. Then the robot puts its hand next to it. The shape of somebody's hand is personal, so it is never saved, and it
/// is gone when they leave this place.
/// </summary>
public class GiveHandView : StoryGameView
{
    // Numbers of the hands on the record
    private const int PlayerHand = 0;
    private const int RobotHand = 1;

    // In seconds
    private const float FrontDuration = 3.6f;
    private const float HoldDuration = 1.1f;
    private const float FadeDuration = .5f;
    private const float PulseDuration = 2.4f;
    /// <summary>A hand on its way to the record points at it too, so for a hand it only counts after this.</summary>
    private const float HandsPointAfter = 6;
    /// <summary>For a controller too, or the hand is on it before Voyager has asked for it.</summary>
    private const float ControllersPointAfter = 2.5f;
    private const float LongestWait = 9;
    private const float CutDuration = 1.5f;
    private const float RobotCutDuration = .9f;
    private const float CoolDuration = 1.6f;
    private const float GrainInterval = .055f;
    private const float RobotFlight = .75f;
    private const float RobotTap = .2f;
    private const float AfterHand = .8f;
    /// <summary>The click of the record comes this late in its clip, and has to come when the record is on the chest.</summary>
    private const float ClickInClip = .45f;

    /// <summary>How hard the record pushes Voyager then.</summary>
    private const float RecordKnock = .6f;

    // In metres
    private const float NearRecord = .3f;
    /// <summary>It takes more to leave than to come, or the line would jump at the edge.</summary>
    private const float StillNearRecord = .38f;
    /// <summary>A hand is never quite still.</summary>
    private const float Trembling = .02f;
    /// <summary>Of a drawn hand, from the wrist to the knuckles.</summary>
    private const float DrawnLength = .082f;
    /// <summary>A drawn hand has to stay on the record.</summary>
    private const float DrawnReach = .04f;
    /// <summary>Who points a bit beside the record means the record.</summary>
    private const float BesideRecord = .06f;
    /// <summary>Only when the other hand is clearly closer, the drawn hand turns into that one.</summary>
    private const float ClearlyCloser = .08f;

    // How fast the line goes to a hand
    private const float DrawSpeed = 9;
    private const float FollowSpeed = 26;

    // How far the line is cut: 0 is at the wrist, and 1 at the knuckles
    private const float NotCut = -1;
    private const float CutStart = -.2f;
    private const float Cold = 5;

    // The hand of the robot. It comes from the left, with its fingers to the right and a bit up, as it holds its arm
    private const float RobotAngle = 25;
    /// <summary>Compared with its 3D model.</summary>
    private const float RobotSize = .303f;
    private const float RobotFromMiddle = .108f;
    private const float RobotSpotStep = 8;
    private const float FirstRobotSpot = 132;
    private const float LastRobotSpot = 236;
    /// <summary>In metres between the two hands.</summary>
    private const float EnoughRoom = .012f;
    private const float RobotAbove = .07f;
    private const float RobotOnRecord = .008f;

    private const float CutStrength = .5f;
    // In metres per second. They fly to the player and fall soon, so they never come at the face
    private const float GrainSpeed = .16f;
    private const float GrainSpread = .09f;
    /// <summary>Half as wide as a hand, compared with the way from the wrist to the knuckles.</summary>
    private const float GrainAside = .45f;

    private static readonly InteractorHandedness[] Sides = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField]
    private GoldenRecordView _record;

    [SerializeField, Tooltip("When the player sees the back of the record. They can already lay their hand on it")]
    private StoryLine[] _onBack;

    [SerializeField, Tooltip("When the hand of the player is on it")]
    private StoryLine[] _afterPlayer;

    [SerializeField, Tooltip("When the record is on the chest of Voyager again")]
    private StoryLine[] _afterReturn;

    [SerializeField, Tooltip("What the hand of the robot goes to")]
    private Transform _grip;

    [SerializeField, Tooltip("Grains of gold that jump out of the line while it is cut")]
    private ParticleSystem _grains;

    [SerializeField]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioSource _flightSound;

    [SerializeField]
    private AudioClip _turnSound;

    [SerializeField]
    private AudioClip _cutSound;

    [SerializeField, Tooltip("When the whole hand of the player is in the gold")]
    private AudioClip _readySound;

    [SerializeField]
    private AudioClip _tapSound;

    [SerializeField]
    private AudioClip _clickSound;

    private readonly Vector3[] _joints = new Vector3[HandJoints.Count];
    private readonly Vector3[] _otherJoints = new Vector3[HandJoints.Count];
    private readonly Vector2[] _drawn = new Vector2[HandJoints.Count];
    private readonly Vector2[] _wanted = new Vector2[HandJoints.Count];
    private readonly HandOutline _playerOutline = new();
    private readonly HandOutline _robotOutline = new();
    private BotController _botController;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private XRInputModalityManager _modality;
    private PlayerRig _playerRig;
    private HandJoints _hands;
    private StoryReader _story;
    private bool _isPlaying;

    private float _length;
    private bool _isLeft;
    private bool _hasHand;
    /// <summary>Where the hand of the player came to rest.</summary>
    private Vector3 _rested;
    /// <summary>From 0 to 1: how long it is already still.</summary>
    private float _held;
    private bool _hidesBeams;
    private Vector2 _robotSpot;
    /// <summary>In metres from the record to the hand of the robot.</summary>
    private float _robotHeight;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _modality = App.Get<XRInputModalityManager>();
        _playerRig = App.Get<PlayerRig>();
        _hands = new HandJoints();
        _story = new StoryReader(_game, null);
    }

    /// <summary>For a player who leaves in the middle of it.</summary>
    private void OnDisable()
    {
        _record.Clear();
        if (!_isPlaying)
            return;

        _botController.PutAway(_grip);
        Stop();
    }

    public override IEnumerator Play(SpacecraftView guest)
    {
        _isPlaying = true;
        _flightSound.Play();
        _record.ComeToPlayer();
        yield return new WaitForSeconds(FrontDuration);
        _audioSource.PlayOneShot(_turnSound);
        _record.TurnAround();
        yield return new WaitWhile(() => _record.IsTurning);
        // They don't have to wait until Voyager has said it
        StartCoroutine(_story.Tell(guest, _onBack));
        yield return TakeHand();
        yield return Cut(PlayerHand, _playerOutline, CutDuration);
        _audioSource.PlayOneShot(_readySound);
        yield return _minigameController.WaitForLine(AfterHand);
        yield return _story.Tell(guest, _afterPlayer);
        yield return TakeRobotHand();
        _flightSound.Play();
        _record.GoBack();
        yield return new WaitForSeconds(GoldenRecordView.FlightDuration - ClickInClip);
        _audioSource.PlayOneShot(_clickSound);
        yield return new WaitWhile(() => _record.IsFlying);
        guest.Nudge(guest.transform.position - _playerRig.Camera.transform.position, RecordKnock);
        Stop();
        yield return _story.Tell(guest, _afterReturn);
    }

    private void Stop()
    {
        _isPlaying = _hidesBeams = false;
        if (!_playerRig.HasBeams)
            _playerRig.ShowBeams(true);
    }

    // --- The hand of the player ---

    private IEnumerator TakeHand()
    {
        var (asked, quiet, chalk) = (0f, 0f, 0f);
        _held = 0;
        _hasHand = false;
        _length = DrawnLength;
        PlaceDrawnHand(Vector2.zero);
        _wanted.CopyTo(_drawn, 0);
        _hidesBeams = true;
        while (_held < 1)
        {
            yield return null;
            if (_menuModel.IsOpen)
            {
                _held = 0;
                continue;
            }

            asked += Time.deltaTime;
            chalk = Mathf.MoveTowards(chalk, 1, Time.deltaTime / FadeDuration);
            _hasHand = TryFindHand();
            var isPointing = !_hasHand && TryPoint(asked);
            quiet = _hasHand || isPointing || _minigameController.IsTalking ? 0 : quiet + Time.deltaTime;
            if (!_hasHand)
                _record.LetGo();
            if (!_hasHand && !isPointing)
                Wait(quiet > LongestWait);

            var pulse = _held > 0 || _hasHand ? 1 : .72f + .28f * Mathf.Cos(asked / PulseDuration * 2 * Mathf.PI);
            Follow(_hasHand ? FollowSpeed : DrawSpeed);
            _record.Draw(PlayerHand, _playerOutline, chalk * pulse, _held, NotCut);
        }
    }

    /// <summary>A hand that the headset sees, in front of the record. When there are two of them, it is the closest one.</summary>
    private bool TryFindHand()
    {
        var closest = _hasHand ? StillNearRecord : NearRecord;
        var isFound = false;
        foreach (var side in Sides)
        {
            if (!_hands.TryRead(side, _otherJoints))
                continue;

            var distance = _record.DistanceTo(MiddleOf(_otherJoints));
            if (distance > closest)
                continue;

            closest = distance;
            isFound = true;
            _otherJoints.CopyTo(_joints, 0);
        }

        if (!isFound)
            return false;

        _record.Follow(_joints);
        for (var i = 0; i < _joints.Length; i++)
            _wanted[i] = _record.PlaceBehind(_joints[i]);

        // The record is a bit further away than the hand, so the line around it is a bit larger too
        var eyes = _playerRig.Camera.transform.position;
        var further = Vector3.Distance(eyes, _record.transform.position) / Vector3.Distance(eyes, MiddleOf(_joints));
        Hold(MiddleOf(_joints), HandOutline.LengthOf(_joints) * further);
        return true;
    }

    /// <summary>Who has a controller puts down a drawn hand where they point, or where they hold it.</summary>
    /// <param name="asked">For how long the player already knows that they can do that, in seconds</param>
    private bool TryPoint(float asked)
    {
        foreach (var side in Sides)
        {
            var pointer = _playerRig.PointerOf(side);
            if (pointer == null || !IsController(side) && asked < HandsPointAfter)
                continue;

            var hand = pointer.HandOrigin().position;
            var beam = pointer.BeamOrigin();
            var isNear = _record.DistanceTo(hand) < NearRecord;
            var place = isNear ? _record.PlaceBehind(hand) : _record.PlaceAt(beam.position, beam.forward);
            if (place is not { } middle || middle.magnitude > GoldenRecordView.Radius + BesideRecord)
                continue;

            _isLeft = side == InteractorHandedness.Left;
            PlaceDrawnHand(Vector2.ClampMagnitude(middle, DrawnReach));
            Hold(_record.PointAt(middle, 0), DrawnLength);
            if (asked < ControllersPointAfter)
                _held = 0;
            return true;
        }

        return false;
    }

    private bool IsController(InteractorHandedness side)
    {
        var controller = side == InteractorHandedness.Left ? _modality.leftController : _modality.rightController;
        return controller != null && controller.activeInHierarchy;
    }

    /// <summary>A drawn hand in the middle shows what to do.</summary>
    /// <param name="isAlone">Nobody has done anything for a while, so it stays there</param>
    private void Wait(bool isAlone)
    {
        _isLeft = IsLeftCloser();
        PlaceDrawnHand(Vector2.zero);
        _length = Mathf.Lerp(_length, DrawnLength, Smoothing.Step(DrawSpeed));
        _held = isAlone ? _held + Time.deltaTime / HoldDuration : 0;
    }

    private bool IsLeftCloser()
    {
        var left = _playerRig.PointerOf(InteractorHandedness.Left);
        var right = _playerRig.PointerOf(InteractorHandedness.Right);
        if (left == null || right == null)
            return right == null && (left != null || _isLeft);

        var closer = _record.DistanceTo(right.HandOrigin().position) - _record.DistanceTo(left.HandOrigin().position);
        return Mathf.Abs(closer) < ClearlyCloser ? _isLeft : closer > 0;
    }

    private void PlaceDrawnHand(Vector2 middle) => HandOutline.PlaceOpenHand(_wanted, middle, DrawnLength, _isLeft);

    /// <param name="place">In the world</param>
    /// <param name="length">Of the hand, in metres</param>
    private void Hold(Vector3 place, float length)
    {
        _length = Mathf.Lerp(_length, length, Smoothing.Step(FollowSpeed));
        if (Vector3.Distance(place, _rested) > Trembling)
        {
            _rested = place;
            _held = 0;
        }

        _held += Time.deltaTime / HoldDuration;
    }

    private void Follow(float speed)
    {
        var step = Smoothing.Step(speed);
        for (var i = 0; i < _drawn.Length; i++)
            _drawn[i] = Vector2.Lerp(_drawn[i], _wanted[i], step);
        _playerOutline.Set(_drawn, _length);
    }

    private static Vector3 MiddleOf(Vector3[] joints)
    {
        var middle = Vector3.zero;
        foreach (var joint in joints)
            middle += joint / joints.Length;
        return middle;
    }

    /// <summary>Beams would go straight through the record. In the menu they need them, and that can open at any moment.</summary>
    private void ShowBeams()
    {
        var isNeeded = !_hidesBeams || _menuModel.IsOpen;
        if (_playerRig.HasBeams != isNeeded)
            _playerRig.ShowBeams(isNeeded);
    }

    // --- Into the gold ---

    /// <summary>From the wrist to the fingertips. It goes on while the last bit is still warm.</summary>
    private IEnumerator Cut(int hand, HandOutline outline, float duration)
    {
        _audioSource.PlayOneShot(_cutSound);
        _playerRig.Vibrate(CutStrength, duration);
        var nextGrain = 0f;
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var cut = Mathf.Lerp(CutStart, outline.End, time / duration);
            _record.Draw(hand, outline, 1, 1, cut);
            for (; nextGrain <= time; nextGrain += GrainInterval)
                ThrowGrain(outline, cut);
            yield return null;
        }

        StartCoroutine(Cool(hand, outline));
    }

    /// <summary>From one of both sides of the hand, as far as it is cut.</summary>
    private void ThrowGrain(HandOutline outline, float cut)
    {
        var wrist = new Vector2(outline.Wrist.x, outline.Wrist.y);
        var direction = new Vector2(outline.Wrist.z, outline.Wrist.w);
        var toKnuckles = direction / Mathf.Max(direction.sqrMagnitude, 1e-6f);
        var aside = Vector2.Perpendicular(toKnuckles) * (GrainAside * (UnityEngine.Random.value < .5f ? -1 : 1));
        var place = wrist + toKnuckles * cut + aside;
        var start = _record.PointAt(place, 0);
        var up = (_record.PointAt(place, 1) - start).normalized;
        _grains.Emit(new ParticleSystem.EmitParams
        {
            position = start,
            velocity = up * GrainSpeed + UnityEngine.Random.insideUnitSphere * GrainSpread
        }, 1);
    }

    private IEnumerator Cool(int hand, HandOutline outline)
    {
        for (var time = 0f; time < CoolDuration; time += Time.deltaTime)
        {
            _record.Draw(hand, outline, 0, 0, Mathf.Lerp(outline.End, Cold, time / CoolDuration));
            yield return null;
        }

        _record.Draw(hand, outline, 0, 0, Cold);
    }

    // --- The hand of the robot ---

    private IEnumerator TakeRobotHand()
    {
        _record.LetGo();
        FindRobotSpot();
        _robotHeight = RobotAbove;
        // The robot looks in this same frame how far it has to go
        PutGrip();
        _botController.Bring(_grip, BotHand.Left);
        yield return new WaitForSeconds(RobotFlight);
        yield return MoveRobotHand(RobotOnRecord);
        _audioSource.PlayOneShot(_tapSound);
        _record.Tap();
        yield return Cut(RobotHand, _robotOutline, RobotCutDuration);
        yield return MoveRobotHand(RobotAbove);
        _botController.PutAway(_grip);
        yield return new WaitForSeconds(AfterHand);
    }

    private IEnumerator MoveRobotHand(float height)
    {
        var start = _robotHeight;
        for (var time = 0f; time < RobotTap; time += Time.deltaTime)
        {
            _robotHeight = Mathf.SmoothStep(start, height, time / RobotTap);
            yield return null;
        }

        _robotHeight = height;
    }

    /// <summary>On its own side of the record, where there is room beside the hand of the player.</summary>
    private void FindRobotSpot()
    {
        var mostRoom = float.MinValue;
        var best = Vector2.zero;
        // From below, because there is most room under the thumb
        for (var angle = LastRobotSpot; angle >= FirstRobotSpot && mostRoom < EnoughRoom; angle -= RobotSpotStep)
        {
            var spot = (Vector2)(Quaternion.Euler(0, 0, angle) * Vector3.right) * RobotFromMiddle;
            _robotOutline.SetRobot(spot, RobotAngle, RobotSize);
            var room = _robotOutline.DistanceTo(_playerOutline);
            if (room > mostRoom)
                (best, mostRoom) = (spot, room);
        }

        _robotSpot = best;
        _robotOutline.SetRobot(best, RobotAngle, RobotSize);
    }

    private void PutGrip() => _grip.position = _record.PointAt(_robotSpot, _robotHeight);

    /// <summary>The robot follows it after this.</summary>
    private void Update()
    {
        PutGrip();
        if (_isPlaying)
            ShowBeams();
    }
}
