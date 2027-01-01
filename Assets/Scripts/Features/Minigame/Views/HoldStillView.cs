using System;
using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// The game "Hold still!", in the middle of what Juno tells. The real Juno turns around twice a minute and takes its photos
/// strip by strip, and so does this one: its light goes past the player and the robot, and who moves in it gets stretched.
/// The robot is afraid of thunder, so the first photo goes wrong. For the second one the player holds its hand, and in the
/// last one everybody may wave. There is no wrong photo: a photo with somebody who moved is a funny one.
/// </summary>
public class HoldStillView : StoryGameView
{
    // Names of the lines in the settings of the game
    private const string ThunderLine = "Thunder";
    private const string EyesLine = "Eyes";
    private const string AgainLine = "Again";
    private const string YouMovedLine = "YouMoved";

    // Moods of Juno
    private const string InPhoto = "Photo";
    private const string Proud = "Happy";

    // How fast Juno turns, in degrees per second. The slow one is that of the real spacecraft: twice a minute
    private const float RealSpeed = 12;
    private const float FastSpeed = 150;
    private const float SlowestSpeed = 6;
    private const float Push = 150;
    /// <summary>In degrees before and after the photo in which it already turns slowly, with its light on.</summary>
    private const float Approach = 15;
    private const float Leave = 5;
    private const float FullTurn = 360;

    // Everything as Juno sees it, in degrees
    /// <summary>The robot is beside the player. When it is further away than this, the photo is only about the player.</summary>
    private const float WidestPair = 22;
    private const float HalfPlayer = 4.5f;
    private const float HalfRobot = 3.2f;
    /// <summary>The robot jumps along with the light, a bit slower than that. So it gets this much wider.</summary>
    private const float JumpStretch = 2.2f;
    private const float JumpDuration = 1.15f;
    // In metres, and how often it goes up and down
    private const float JumpHeight = .07f;
    private const float Bounces = 2.5f;
    private const float HopBackDuration = .45f;
    private const float HopBackHeight = .05f;
    /// <summary>When everybody waves, only its arm is in many strips. So it goes along when the light is past its body.</summary>
    private const float WaveStretch = 3.2f;
    private const float WaveDuration = .95f;
    /// <summary>In degrees from the middle of the robot to the shoulder that the light gets to last.</summary>
    private const float Shoulder = .8f;
    /// <summary>In degrees. It takes a moment before its arm is up.</summary>
    private const float BeforeWave = 4.5f;

    /// <summary>To the right of Juno as the player sees it, so to the left. In degrees.</summary>
    private const float RobotBesideGuest = -22;

    // In seconds
    private const float TakeHandDuration = 20;
    private const float LookDuration = 5;
    private const float AfterPhoto = .7f;
    private const float FreePhotoDuration = 4.5f;
    /// <summary>In degrees. Further away the player doesn't see that the light comes.</summary>
    private const float SeenAngle = 40;

    // In metres. The head of the player is never quite still
    private const float MostMoved = .07f;
    /// <summary>Between the hand of the player and that of the robot.</summary>
    private const float HandInHand = .35f;
    /// <summary>After this many, a photo is good enough.</summary>
    private const int MostTries = 3;

    private enum Pose
    {
        /// <summary>The robot gets a fright from the thunder.</summary>
        Startled,
        /// <summary>It thunders again, but the player holds the hand of the robot.</summary>
        HandInHand,
        Waving
    }

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("One after the other")]
    private PhotoMoment[] _album;

    [SerializeField]
    private SlitCameraView _camera;

    [SerializeField]
    private PhotoLightView _light;

    [SerializeField]
    private PhotoLineView _photos;

    [SerializeField, Tooltip("In the order of the photos on the line")]
    private PhotoStripsView[] _cards;

    [SerializeField]
    private ThunderstormView _storm;

    [SerializeField, Tooltip("The number of the lightning that is close by")]
    private int _strike = 3;

    [SerializeField]
    private AudioSource _whirlSound;

    [SerializeField, Tooltip("On the head of Juno")]
    private Transform _eye;

    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private SpacecraftView _guest;
    private StoryReader _story;
    private RenderTexture[] _pictures;
    /// <summary>Where Juno looks at the player.</summary>
    private Quaternion _ahead;
    /// <summary>To the right from there, in degrees.</summary>
    private float _turned;
    private float _speed;
    /// <summary>The middle of the robot, or where that was when it brings the settings box or when the player leaves.</summary>
    private Vector3 _robotPlace;
    /// <summary>The hand of the player that took the one of the robot, or null when they did that from a distance.</summary>
    private Transform _playerHand;
    /// <summary>Where the player was when the light came to them, and how far they moved since then.</summary>
    private Vector3? _playerPlace;
    private float _moved;
    private bool _hasJumped;
    private bool _isPosing;
    private int _freePhotos;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _story = new StoryReader(_game, null);
        _pictures = new RenderTexture[_cards.Length];
        _botModel.OnHeardYes += RememberHand;
    }

    private void OnDisable()
    {
        // For a player who leaves in the middle of a photo
        if (!_playerRig.HasBeams)
            _playerRig.ShowBeams(true);
    }

    private void OnDestroy()
    {
        _botModel.OnHeardYes -= RememberHand;
        foreach (var picture in _pictures.Where(picture => picture != null))
            picture.Release();
    }

    private void RememberHand(Transform playerHand) => _playerHand = playerHand;

    public override IEnumerator Play(SpacecraftView guest)
    {
        Meet(guest);
        _minigameController.PlaceRobot(RobotAngle());
        _photos.Use(true);
        for (var i = 0; i < _album.Length; i++)
        {
            var moment = _album[i];
            if (moment.Pose == Pose.HandInHand)
                yield return AskForHand();
            else
                _botController.LetGoOfHand();
            yield return _story.Tell(guest, moment.Before);
            yield return TakeUntilGood(i, moment.Pose);
            yield return _story.Tell(guest, moment.After);
            _photos.HangUp(i);
        }

        _botController.LetGoOfHand();
        _minigameController.PlaceRobot(0);
    }

    /// <summary>Another photo, for who points at Juno later. The newest one takes the place of the oldest.</summary>
    public override IEnumerator PlayAgain(SpacecraftView guest)
    {
        Meet(guest);
        _photos.Use(true);
        // The robot wants to be in it too, and not with its hand out
        _guideController.AskLater();
        var number = _freePhotos++ % _cards.Length;
        yield return Take(number, Pose.Waving);
        guest.Feel(Proud);
        yield return new WaitForSeconds(FreePhotoDuration);
        _photos.HangUp(number);
        _guideController.GiveTime();
    }

    private void Meet(SpacecraftView guest)
    {
        _guest = guest;
        _ahead = guest.transform.localRotation * Quaternion.Euler(0, -_turned, 0);
        _turned = 0;
    }

    /// <summary>In the photo it is right next to the player. The game knows the angle from the landmark, and not from Juno.</summary>
    private float RobotAngle()
    {
        var toGuest = _playerRig.FlatDirectionTo(_eye.position);
        return Vector3.SignedAngle(_playerRig.FlatDirectionTo(_landmarkModel.Current.Sight), toGuest, Vector3.up) + RobotBesideGuest;
    }

    // --- The hand of the robot ---

    /// <summary>When nobody takes it, that is fine too: the robot closes its eyes.</summary>
    private IEnumerator AskForHand()
    {
        _playerHand = null;
        _botController.AskForHand(_game.DialogOf(ThunderLine));
        for (var time = 0f; !_botModel.IsHoldingHands && time < TakeHandDuration;)
        {
            yield return null;
            if (!_menuModel.IsOpen && !_minigameController.IsTalking)
                time += Time.deltaTime;
        }

        if (_botModel.IsHoldingHands)
            yield break;

        _botController.LetGoOfHand();
        Tell(EyesLine);
        _botController.CloseEyes(true);
        yield return _minigameController.WaitForLine();
    }

    /// <summary>Only a player who really held it can let go.</summary>
    private bool HasLetGo => _botModel.IsHoldingHands && _playerHand != null
        && Vector3.Distance(_playerHand.position, _botModel.OfferedHand.position) > HandInHand;

    // --- Taking a photo ---

    private IEnumerator TakeUntilGood(int number, Pose pose)
    {
        for (var tries = 1; ; tries++)
        {
            yield return Take(number, pose);
            // In the other photos everybody may move
            if (pose != Pose.HandInHand || tries == MostTries)
                yield break;

            if (_hasJumped)
                Tell(AgainLine);
            else if (_moved > MostMoved)
                _minigameController.Say(_game, YouMovedLine, _guest.Mouth);
            else
                yield break;
            yield return _minigameController.WaitForLine();
        }
    }

    /// <summary>Juno turns around once. Where there is something to see it is as slow as the real one, with its light on.</summary>
    private IEnumerator Take(int number, Pose pose)
    {
        yield return WaitUntilWatched();
        _isPosing = true;
        _hasJumped = false;
        _moved = 0;
        _playerPlace = null;
        _guest.Feel(InPhoto);
        _botController.LookAt(_eye);
        // Also when the player moved, and there is another try
        _botController.CloseEyes(pose == Pose.HandInHand && !_botModel.IsHoldingHands);
        _storm.WaitsForSign = true;
        _whirlSound.Play();
        _pictures[number] = _pictures[number] != null ? _pictures[number] : SlitCameraView.MakePhoto();

        // When Juno has turned its back, the robot is in its place
        yield return TurnTo(FullTurn / 2, FastSpeed);
        var isPair = Mathf.Abs(TurnToRobot - TurnToPlayer) < WidestPair;
        var start = (isPair ? (TurnToPlayer + TurnToRobot) / 2 : TurnToPlayer) - SlitCameraView.Field / 2;
        var end = start + SlitCameraView.Field;
        yield return TurnTo(start - Approach, RealSpeed);
        _light.TurnOn(_eye, _guest.transform);
        _camera.Open(_pictures[number], _eye, _guest.transform, _guest.transform.eulerAngles.y + start - _turned);
        var moments = StartCoroutine(Act(pose));
        yield return TurnTo(end + Leave, RealSpeed);
        StopCoroutine(moments);
        _camera.Close();
        _isPosing = false;
        _light.TurnOff();
        _storm.WaitsForSign = false;
        // The picture is ready, so nobody sees in the photo that it goes back
        StartCoroutine(HopBack(_botModel.Jumped));
        _botController.LookAt(null);
        _botController.CloseEyes(false);

        _photos.Take(number, _eye.position);
        _cards[number].Assemble(_pictures[number], _eye);
        _whirlSound.Play();
        yield return TurnTo(2 * FullTurn, 0);
        _turned = 0;
        _guest.transform.localRotation = _ahead;
        _guest.Feel(Proud);
        yield return new WaitUntil(() => _cards[number].IsComplete);
        yield return new WaitForSeconds(AfterPhoto);
    }

    /// <summary>The player has to see that the light comes. But who looks around doesn't have to be told where to look.</summary>
    private IEnumerator WaitUntilWatched()
    {
        for (var time = 0f; time < LookDuration && !IsWatched || _menuModel.IsOpen; time += Time.deltaTime)
            yield return null;
    }

    private bool IsWatched => Vector3.Angle(_playerRig.Camera.transform.forward, _eye.position - _playerRig.Camera.transform.position) < SeenAngle;

    /// <summary>Nothing that turns starts or stops at once.</summary>
    /// <param name="goal">In degrees to the right of the player</param>
    /// <param name="speedThere">How fast it still turns when it gets there</param>
    private IEnumerator TurnTo(float goal, float speedThere)
    {
        while (_turned < goal)
        {
            yield return null;
            // The photo waits while the player has the menu open
            if (_menuModel.IsOpen)
                continue;

            var left = goal - _turned;
            var canStop = Mathf.Sqrt(speedThere * speedThere + 2 * Push * left);
            var isSlow = speedThere > 0 && Mathf.Abs(_speed - speedThere) < 1 && left <= SlitCameraView.Field + Approach + Leave;
            _speed = isSlow ? speedThere : Mathf.Min(FastSpeed, canStop, _speed + Push * Time.deltaTime);
            _turned = Mathf.Min(goal, _turned + Mathf.Max(_speed, SlowestSpeed) * Time.deltaTime);
            _guest.transform.localRotation = _ahead * Quaternion.Euler(0, _turned, 0);
        }

        _speed = speedThere;
    }

    // --- What happens in the light ---

    private IEnumerator Act(Pose pose)
    {
        if (pose == Pose.Waving)
        {
            // First to show the player how, and then for the photo
            _botController.Move(BotAnimation.Do_Wave_Emphatic);
            yield return new WaitUntil(() => _turned > TurnToRobot + Shoulder - BeforeWave);
            _botController.Move(BotAnimation.Do_Wave_Emphatic);
            yield return new WaitUntil(() => _turned > TurnToRobot + Shoulder);
            yield return GoAlong(WaveStretch, WaveDuration, 0);
            yield break;
        }

        yield return new WaitUntil(() => _turned > TurnToPlayer - HalfPlayer);
        _playerPlace = _playerRig.Camera.transform.position;
        // The thunder comes a moment after the lightning, and then the light has just got to the robot
        yield return new WaitUntil(() => _turned > TurnToRobot - HalfRobot - RealSpeed * _storm.DelayOf(_strike));
        _storm.StrikeNow(_strike);
        yield return new WaitUntil(() => _turned > TurnToPlayer + HalfPlayer);
        _playerPlace = null;
        yield return new WaitUntil(() => _turned > TurnToRobot - HalfRobot);
        if (pose != Pose.Startled && !HasLetGo)
            yield break;

        _hasJumped = true;
        _botController.Move(BotAnimation.Do_Shock_And_Awe);
        yield return GoAlong(JumpStretch, JumpDuration, JumpHeight);
    }

    /// <summary>The robot moves almost as fast as the light, so it is in many strips.</summary>
    /// <param name="stretch">How much wider it gets in the photo</param>
    /// <param name="duration">In seconds</param>
    /// <param name="height">How high it jumps on the way, in metres</param>
    private IEnumerator GoAlong(float stretch, float duration, float height)
    {
        var fromGuest = Vector3.ProjectOnPlane(_robotPlace - _guest.transform.position, Vector3.up);
        var speed = fromGuest.magnitude * RealSpeed * Mathf.Deg2Rad * (1 - 1 / stretch);
        var aside = Vector3.Cross(Vector3.up, fromGuest).normalized;
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var jump = height * Mathf.Abs(Mathf.Sin(time / duration * Bounces * Mathf.PI));
            _botController.Jump(aside * (speed * time) + Vector3.up * jump);
            yield return null;
        }
    }

    /// <summary>To where it stood before it went along with the light.</summary>
    private IEnumerator HopBack(Vector3 from)
    {
        for (var time = 0f; time < HopBackDuration && from != Vector3.zero; time += Time.deltaTime)
        {
            var passed = time / HopBackDuration;
            _botController.Jump(from * (1 - Mathf.SmoothStep(0, 1, passed)) + Vector3.up * (HopBackHeight * Mathf.Sin(passed * Mathf.PI)));
            yield return null;
        }

        _botController.Jump(Vector3.zero);
    }

    private void Update()
    {
        if (_botModel.Place != null)
            _robotPlace = _botModel.Place.position + _botModel.Jumped;

        if (_playerPlace is { } place)
            _moved = Mathf.Max(_moved, Vector3.Distance(place, _playerRig.Camera.transform.position));

        if (_playerRig.HasBeams != NeedsBeams)
            _playerRig.ShowBeams(NeedsBeams);
    }

    /// <summary>Who strikes a pose doesn't point at anything, except at the keys of the passport.</summary>
    private bool NeedsBeams => !_isPosing || _menuModel.IsOpen;

    /// <summary>How far Juno has turned when its light gets to them. Both of them can still move.</summary>
    private float TurnToPlayer => FullTurn + AngleTo(_playerRig.Camera.transform.position);
    private float TurnToRobot => FullTurn + AngleTo(_robotPlace);

    /// <summary>How far Juno has to turn to the right to see this, from where it looks at the player.</summary>
    private float AngleTo(Vector3 place)
    {
        var ahead = _guest.transform.parent.rotation * _ahead * Vector3.forward;
        return Vector3.SignedAngle(ahead, Vector3.ProjectOnPlane(place - _guest.transform.position, Vector3.up), Vector3.up);
    }

    private void Tell(string line) => _minigameController.Tell(_game, line);

    [Serializable]
    private class PhotoMoment
    {
        [Tooltip("What they say before Juno turns around")]
        public StoryLine[] Before;
        public Pose Pose;
        [Tooltip("What they say about the photo")]
        public StoryLine[] After;
    }
}
