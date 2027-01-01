using System.Collections;
using UnityEngine;

/// <summary>
/// The game "Ring rain", in the middle of what Cassini and Huygens tell. Ice really falls out of the rings of Saturn, and the
/// real Cassini flew through the rings with its dish in front, as a shield. Here that dish is the roof of an umbrella, and the
/// player holds the pole. First they keep everybody dry, then they catch the large pieces, and one is as large as a house.
/// Nobody can lose: when it doesn't work, the robot turns white. And when nobody takes the pole, Cassini does it on its own.
/// </summary>
public class RingRainView : StoryGameView
{
    // Names of the lines in the settings of the game
    private const string HandleLine = "Handle";
    private const string MyselfLine = "Myself";
    private const string PerfectLine = "Perfect";
    private const string PointLine = "Point";
    private const string SingsLine = "Sings";
    private const string BigLine = "Big";
    private const string KeeperLine = "Keeper";
    private const string HeadLine = "Head";
    private const string SnowmanLine = "Snowman";
    private const string HouseLine = "House";
    private const string MissesLine = "Misses";
    private const string DryLine = "Dry";
    private const string SnowyLine = "Snowy";
    private const string ScusiLine = "Scusi";

    // Moods of Cassini. On the pole its back is to the player, so there it needs its own
    private const string OnPole = "Umbrella";
    private const string Hit = "UmbrellaHit";
    private const string Bow = "Bow";
    private const string Sorry = "Surprised";
    private const string Proud = "Happy";

    // In seconds
    private const float AskAgainDelay = 12;
    private const float AskDuration = 30;
    private const float FlightToPole = 2.3f;
    private const float FlightBackToPole = .7f;
    private const float FlightToRobot = 1.9f;
    private const float FlightHome = 2.6f;
    private const float DryDuration = 8;
    private const float SingsAfter = 2.2f;
    private const float LongestShower = 26;
    private const float HintDelay = 5;
    private const float NextHintDelay = 9;
    private const float PauseAfterLump = .8f;
    private const float ShortPause = .15f;
    private const float HitDuration = .45f;
    private const float BowDuration = .55f;
    private const float SilentDuration = .9f;
    private const float SnowyDuration = 1.6f;
    private const float ShakeDuration = .7f;
    /// <summary>The crack of the ice is .4 seconds into its clip.</summary>
    private const float CrackInClip = .4f;

    // In metres per second: what falls on the robot pushes it 6 or 14 centimetres down
    private const float LumpBump = 1.13f;
    private const float SlabBump = 2.64f;

    // From 0 to 1
    private const float Drizzle = .3f;
    private const float Shower = 1;
    /// <summary>While the large pieces come, because those are what counts then.</summary>
    private const float LightRain = .45f;
    private const float FirstHelp = .15f;
    private const float HelpAfterHint = .3f;
    private const float HelpAfterMiss = .3f;

    // Of the snow on the robot, from 0 to 1. Of the rain alone it only gets a bit white, and that blows off where it is dry
    private const float SnowInRain = .06f;
    private const float MostSnowOfRain = .4f;
    private const float SnowBlowsOff = .07f;
    private const float SnowOfLump = .3f;
    private const float FullDish = .9f;
    /// <summary>It flies off in a few times. Which part is left every time</summary>
    private static readonly float[] SnowAfterShake = { .65f, .4f, 0 };

    /// <summary>How far the dish tips over when a large piece hits it, in degrees for every metre that the pole gives way.</summary>
    private const float TipPerMetre = 60;

    // In metres
    private const float PoleLength = 1.365f;
    private const float DishDistance = 2.05f;
    private const float RingDistance = 26;
    private const float BendDistance = 11;
    /// <summary>Where the player would have the umbrella, when nobody holds it.</summary>
    private static readonly Vector3 ChestBelowEyes = new(.12f, -.38f, .3f);
    private const float BehindRobot = .78f;
    private const float AboveRobot = .2f;

    // In degrees. A piece comes from the bright ring, a bit to the left of where it comes down
    private const float RingHeight = 58;
    private const float RingAside = -11;
    private const float BendHeight = 13;

    /// <summary>The dish is a bit larger for the game than for the eyes. With help even more.</summary>
    private const float CatchMargin = 1.25f;
    private const float CatchMarginWithHelp = 1.9f;
    // For the last part of its way a piece bends to the middle of the dish, when the player points this close to it in degrees
    private const float BendsFrom = .72f;
    private const float BendsWithin = 17;
    private const float BendsWithinWithHelp = 34;
    private const float OwnAimTime = .35f;

    // Of the piece as large as a house, in degrees from its nearest place
    private const float HouseSeen = -58;
    private const float HousePassed = 34;

    /// <summary>In half tones above the clip: every piece that falls in the dish is the next note.</summary>
    private static readonly int[] Melody = { 0, 4, 7, 9, 7, 12, 16 };

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("Before the robot takes out the handle")]
    private StoryLine[] _before;

    [SerializeField, Tooltip("When everybody is dry again")]
    private StoryLine[] _after;

    [SerializeField]
    private UmbrellaView _umbrella;

    [SerializeField]
    private DishShelterView _shelter;

    [SerializeField]
    private IceRainView _rain;

    [SerializeField]
    private IceLumpView _lump;

    [SerializeField]
    private DriftingIceView _house;

    [SerializeField, Tooltip("Who rides along with Cassini. It looks back at the player, so it says most of it")]
    private Mouth _rider;

    [SerializeField, Tooltip("Where the robot stays, in degrees to the right of the place itself")]
    private float _robotAngle = -6;

    [SerializeField, Tooltip("Where the rain comes from: to the right and up, in degrees")]
    private Vector2 _rainFrom = new(-62, 30);

    [SerializeField, Tooltip("And where it comes from at the end of the shower")]
    private Vector2 _rainTo = new(-26, 36);

    [SerializeField, Tooltip("The large pieces, one after the other: where the player catches them, to the right and up in degrees, and how long it takes until they are there in seconds")]
    private Vector3[] _pieces;

    [SerializeField, Tooltip("For who wants to do it again")]
    private Vector3[] _piecesAgain;

    [SerializeField]
    private AudioSource _noteSound;

    [SerializeField]
    private AudioSource _iceSound;

    [SerializeField, Tooltip("Snow that falls on the robot")]
    private AudioSource _snowSound;

    [SerializeField, Tooltip("When snow falls on the robot, or when it shakes that off")]
    private ParticleSystem _powder;

    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private SpacecraftView _guest;
    private StoryReader _story;
    // The robot, or where that was when it brings the settings box
    private Transform _robotHead;
    private Vector3 _robotPlace;
    /// <summary>Where the rain comes from.</summary>
    private Transform _cloud;
    private Pose _roof;
    /// <summary>What it tips around after a hit.</summary>
    private Vector3 _tipAxis = Vector3.right;
    /// <summary>Where the dish is turned to when nobody holds the pole, or where the game draws it to.</summary>
    private Vector3 _aim;
    private Vector3 _ownDirection;
    private Vector3 _ownTurnSpeed;
    private bool _isRaining;
    private bool _isOnPole;
    private bool _wasMenuOpen;
    // On the robot, from 0 to 1
    private float _snowOfRain;
    private float _snowOfLumps;
    private int _misses;
    private bool _wasDry;
    private bool _hasCaught;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _story = new StoryReader(_game, null);
        _robotHead = new GameObject("RobotHead").transform;
        _robotHead.SetParent(transform, false);
        _cloud = new GameObject("Cloud").transform;
        _cloud.SetParent(transform, false);
    }

    private float SnowOnRobot => Mathf.Min(1, _snowOfRain + _snowOfLumps);
    /// <summary>Where the player points, or Cassini when nobody holds it.</summary>
    private Vector3 AimedAt => _umbrella.IsTaken ? _umbrella.AimedAt : _ownDirection;

    /// <summary>For a player who leaves in the middle of the rain.</summary>
    private void OnDisable()
    {
        _isRaining = false;
        _isOnPole = false;
        _botController.CoverWithSnow(0);
    }

    public override IEnumerator Play(SpacecraftView guest)
    {
        Meet(guest);
        yield return _story.Tell(guest, _before);
        yield return GiveHandle();
        if (!_umbrella.IsTaken)
            yield return Speak(MyselfLine, _guest.Mouth);
        yield return Open();
        yield return KeepDry();
        if (_umbrella.IsTaken)
            Speak(BigLine, _guest.Mouth);
        yield return CatchAll(_pieces);
        yield return WatchHouse();
        yield return Fold();
        yield return TipOver();
        _shelter.FlyHome(FlightHome);
        yield return _story.Tell(guest, _after);
        yield return GoHome();
    }

    /// <summary>Only the large pieces, for who points at Cassini later. When they don't take the handle, that was it.</summary>
    public override IEnumerator PlayAgain(SpacecraftView guest)
    {
        // Who holds the umbrella points at a lot of things, and none of those may ask for attention
        _minigameController.Begin(_game);
        Meet(guest);
        yield return GiveHandle();
        if (_umbrella.IsTaken)
        {
            yield return Open();
            yield return CatchAll(_piecesAgain);
            _rain.Amount = 0;
            yield return Fold();
            yield return TipOver();
            _shelter.FlyHome(FlightHome);
        }

        yield return GoHome();
        _minigameController.End();
    }

    private void Meet(SpacecraftView guest)
    {
        _guest = guest;
        _snowOfRain = _snowOfLumps = 0;
        _misses = 0;
        _wasDry = true;
        _hasCaught = false;
        _isRaining = true;
        _aim = _ownDirection = DirectionAt(_rainFrom);
        _minigameController.PlaceRobot(_robotAngle);
        _rain.Begin(_playerRig.Camera.transform.position + DirectionAt(new Vector2(_robotAngle, 0)) * .5f, _aim);
        _rain.Amount = Drizzle;
    }

    private IEnumerator GoHome()
    {
        yield return new WaitUntil(() => _shelter.IsHome);
        _rain.Amount = 0;
        _guest.LookAt(null);
        _isRaining = false;
        _minigameController.PlaceRobot(0);
    }

    // --- The umbrella ---

    /// <summary>The robot asks a few times. When the player doesn't take it, that is fine too.</summary>
    private IEnumerator GiveHandle()
    {
        _umbrella.Offer();
        Tell(HandleLine);
        var askAt = AskAgainDelay;
        for (var quiet = 0f; !_umbrella.IsTaken && quiet < AskDuration;)
        {
            yield return null;
            if (_menuModel.IsOpen || _minigameController.IsTalking || _umbrella.IsTaken)
                continue;

            quiet += Time.deltaTime;
            if (quiet < askAt)
                continue;

            askAt += AskAgainDelay;
            Tell(HandleLine);
        }

        if (!_umbrella.IsTaken)
            _umbrella.PutAway();
    }

    private IEnumerator Open()
    {
        _umbrella.Help = FirstHelp;
        if (_umbrella.IsTaken)
        {
            _umbrella.SlideOut(true);
            _minigameController.Remember(PointLine);
            yield return new WaitUntil(() => _umbrella.IsOpen);
        }

        _guest.Feel(OnPole);
        _isOnPole = true;
        _shelter.FlyTo(Roof, FlightToPole);
        _rain.ShelterUnder(_shelter);
        yield return new WaitUntil(() => _shelter.IsThere);
        _umbrella.Dock();
    }

    /// <summary>While the player has the menu open the handle is away, and Cassini stays where it is.</summary>
    private Pose Roof()
    {
        if (_menuModel.IsOpen)
            return _roof;

        var pole = _umbrella.IsTaken ? _umbrella.Direction : UmbrellaView.PoleFor(_ownDirection);
        var end = _umbrella.IsTaken ? _umbrella.End : Hand + pole * PoleLength;
        // The player looks along the pole, so they don't see it give way. They do see the dish tip over to where it was hit
        _roof = _shelter.PoseOnPole(end, Quaternion.AngleAxis(_umbrella.Given * TipPerMetre, _tipAxis) * pole);
        return _roof;
    }

    private IEnumerator Fold()
    {
        _isOnPole = false;
        _umbrella.DrawTo(null);
        _shelter.FlyTo(BehindTheRobot, FlightToRobot);
        _rain.ShelterUnder(null);
        _guest.Feel(Proud);
        if (_umbrella.IsTaken)
        {
            _umbrella.SlideOut(false);
            yield return new WaitUntil(() => _umbrella.IsShut);
            _umbrella.PutAway();
        }

        Tell(_wasDry && _misses == 0 ? DryLine : SnowyLine);
        yield return _minigameController.WaitForLine();
    }

    /// <summary>Right above the robot, with the face to the player.</summary>
    private Pose BehindTheRobot()
    {
        var ahead = _playerRig.FlatDirectionTo(_robotHead.position);
        return new Pose(_robotPlace + ahead * BehindRobot + Vector3.up * AboveRobot, Quaternion.LookRotation(-ahead));
    }

    // --- Rain ---

    private IEnumerator KeepDry()
    {
        _rain.Amount = Shower;
        if (_umbrella.IsTaken)
            Speak(PerfectLine, _guest.Mouth);
        var (dry, wet, hint, sang) = (0f, 0f, HintDelay, false);
        for (var time = 0f; time < LongestShower && dry < DryDuration;)
        {
            yield return null;
            if (_menuModel.IsOpen)
                continue;

            time += Time.deltaTime;
            _rain.ComeFrom(DirectionAt(Vector2.Lerp(_rainFrom, _rainTo, dry / DryDuration)));
            _aim = -_rain.Direction;
            if (_rain.IsDry(_robotHead.position))
                dry += Time.deltaTime;
            else if (!_minigameController.IsTalking)
                wet += Time.deltaTime;

            if (!sang && dry > SingsAfter && !_minigameController.IsTalking)
            {
                sang = true;
                Speak(SingsLine, _rider);
            }
            else if (wet > hint)
            {
                (wet, hint) = (0, NextHintDelay);
                _umbrella.Help += HelpAfterHint;
                Tell(PointLine);
                _cloud.position = _robotHead.position - _rain.Direction * RingDistance;
                _botController.PointAt(_cloud, _game.DialogOf(PointLine).Duration);
            }
        }

        _wasDry = dry >= DryDuration;
        yield return _minigameController.WaitForLine();
    }

    // --- The large pieces ---

    private IEnumerator CatchAll(Vector3[] pieces)
    {
        _rain.Amount = LightRain;
        for (var i = 0; i < pieces.Length; i++)
        {
            yield return Fall(pieces[i], i, pieces.Length);
            // The last two come quickly after each other
            if (i == pieces.Length - 2)
                yield return new WaitForSeconds(ShortPause);
            else
                yield return _minigameController.WaitForLine(PauseAfterLump);
        }

        _guest.LookAt(null);
    }

    private IEnumerator Fall(Vector3 piece, int number, int count)
    {
        var hand = Hand;
        var dish = hand + UmbrellaView.PoleFor(DirectionAt(piece)) * DishDistance;
        var start = hand + DirectionAt(new Vector2(piece.x + RingAside, RingHeight)) * RingDistance;
        var bend = hand + DirectionAt(new Vector2(piece.x + RingAside / 2, piece.y + BendHeight)) * BendDistance;
        // High in the ring it already sings the note that comes when they catch it
        _lump.Fall(start, bend, dish, _robotHead, piece.z, number, PitchOf(number));
        var isComing = false;
        while (_lump.IsFalling)
        {
            yield return null;
            if (_menuModel.IsOpen)
                continue;

            _lump.Move();
            _aim = UmbrellaView.AimFor(dish - Hand);
            // From then on nothing can go wrong any more
            isComing |= _lump.Fallen > BendsFrom && Vector3.Angle(AimedAt, _aim) < Mathf.Lerp(BendsWithin, BendsWithinWithHelp, _umbrella.Help);
            _umbrella.IsSteady = isComing;
            if (isComing)
                _lump.DrawTo(_shelter.Place);
            if (_shelter.Catches(_lump.LastPlace, _lump.Place, Mathf.Lerp(CatchMargin, CatchMarginWithHelp, _umbrella.Help)))
                Catch(number, count);
            else if (_lump.IsOver)
                Miss();
        }

        _umbrella.IsSteady = false;
    }

    private void Catch(int number, int count)
    {
        _lump.Vanish();
        _shelter.Burst(_lump.Place);
        _shelter.Fill(FullDish / count);
        _tipAxis = Vector3.Cross(_shelter.Direction, _lump.Place - _shelter.Place).normalized;
        _umbrella.Hit();
        _noteSound.pitch = PitchOf(number);
        _noteSound.Play();
        // The ice cracks when it hits, and not .4 seconds later
        _iceSound.PlayFrom(CrackInClip);
        StartCoroutine(Blink());
        if (_hasCaught)
            return;

        _hasCaught = true;
        Speak(KeeperLine, _rider);
    }

    private static float PitchOf(int number) => Mathf.Pow(2, Melody[number % Melody.Length] / 12f);

    /// <summary>Cassini shuts its eyes for a moment.</summary>
    private IEnumerator Blink()
    {
        _guest.Feel(Hit);
        yield return new WaitForSeconds(HitDuration);
        if (_isOnPole)
            _guest.Feel(OnPole);
    }

    /// <summary>It is only snow. The robot says something about it twice, and after that it is a bit too often.</summary>
    private void Miss()
    {
        _lump.Vanish();
        _misses++;
        _umbrella.Help += HelpAfterMiss;
        PutSnowOnRobot(_snowOfLumps + SnowOfLump);
        _botController.Bump(LumpBump);
        if (_misses <= 2)
            Tell(_misses == 1 ? HeadLine : SnowmanLine);
        else
            _botController.Move(BotAnimation.Do_Huh);
        _minigameController.Remember(PointLine);
    }

    // --- As large as a house ---

    private IEnumerator WatchHouse()
    {
        _rain.Amount = 0;
        _umbrella.DrawTo(null);
        StartCoroutine(_house.Drift(_playerRig.Camera.transform.position));
        yield return WaitForHouse(HouseSeen);
        yield return Speak(HouseLine, _rider);
        yield return Speak(MissesLine, _guest.Mouth);
        yield return WaitForHouse(HousePassed);
        _guest.LookAt(null);
    }

    private IEnumerator WaitForHouse(float angle)
    {
        while (_house.Angle < angle)
        {
            _aim = (_house.Place - Hand).normalized;
            yield return null;
        }
    }

    // --- Snow on the robot ---

    /// <summary>
    /// Cassini bows, and has forgotten what is in its dish. The robot doesn't move at all then, that is funnier. In the end
    /// it shakes everything off.
    /// </summary>
    private IEnumerator TipOver()
    {
        yield return new WaitUntil(() => _shelter.IsThere && !_menuModel.IsOpen);
        if (_shelter.Snow > 0)
        {
            _guest.Feel(Bow);
            yield return new WaitForSeconds(BowDuration);
            yield return _shelter.TipOver(_robotHead);
            PutSnowOnRobot(1);
            // It is still again before the silence is over
            _botController.Bump(SlabBump);
            yield return new WaitForSeconds(SilentDuration);
            _guest.Feel(Sorry);
            Speak(ScusiLine, _guest.Mouth);
            yield return _minigameController.WaitForLine(SnowyDuration);
        }

        if (SnowOnRobot > 0)
        {
            _botController.Move(BotAnimation.Do_Spin);
            _snowOfRain = 0;
            foreach (var left in SnowAfterShake)
            {
                yield return new WaitForSeconds(ShakeDuration / SnowAfterShake.Length);
                PutSnowOnRobot(SnowOnRobot * left);
            }
        }

        _guest.Feel(Proud);
    }

    private void PutSnowOnRobot(float amount)
    {
        _snowOfLumps = Mathf.Min(1, amount);
        _powder.transform.position = _robotHead.position;
        _powder.Play();
        _snowSound.transform.position = _robotHead.position;
        _snowSound.Play();
    }

    private void Update()
    {
        if (_botModel.Place != null)
            (_robotPlace, _robotHead.position) = (_botModel.Place.position, _botModel.HeadTop.position);
        if (!_isRaining)
            return;

        if (!_menuModel.IsOpen)
        {
            var isInRain = _rain.Amount > 0 && !_rain.IsDry(_robotHead.position);
            var change = isInRain ? SnowInRain * _rain.Amount : -SnowBlowsOff;
            _snowOfRain = Mathf.Clamp(_snowOfRain + change * Time.deltaTime, 0, MostSnowOfRain);
        }

        _botController.CoverWithSnow(SnowOnRobot);
        if (!_isOnPole)
            return;

        _umbrella.DrawTo(_aim);
        _ownDirection = Vector3.SmoothDamp(_ownDirection, _aim, ref _ownTurnSpeed, OwnAimTime).normalized;
        _guest.LookAt(_lump.IsFalling ? _lump.Place : Hand + _aim * RingDistance);
        // The hand has moved while the menu was open
        if (_wasMenuOpen && !_menuModel.IsOpen)
            _shelter.FlyTo(Roof, FlightBackToPole);
        _wasMenuOpen = _menuModel.IsOpen;
    }

    private Vector3 Hand
    {
        get
        {
            if (_umbrella.IsTaken)
                return _umbrella.transform.position;

            return _playerRig.Camera.transform.position + transform.rotation * ChestBelowEyes;
        }
    }

    /// <param name="angles">To the right of this place, and up. In degrees</param>
    private Vector3 DirectionAt(Vector2 angles) => transform.rotation * Quaternion.Euler(-angles.y, angles.x, 0) * Vector3.forward;

    private void Tell(string line) => _minigameController.Tell(_game, line);

    /// <summary>Cassini or Huygens says it. Gives back when the next one can say something.</summary>
    private WaitForSeconds Speak(string line, Mouth speaker) => new(_minigameController.Say(_game, line, speaker));
}
