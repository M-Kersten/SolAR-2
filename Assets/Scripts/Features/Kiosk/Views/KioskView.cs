using DG.Tweening;
using UnityEngine;

/// <summary>
/// The travel agency: a small kiosk that stands on the real floor of the player's room, in its real size. This is the main
/// menu. On the first visit nobody is there, and a card over the keys asks the player to ring the bell.
/// </summary>
[RequireComponent(typeof(AudioSource), typeof(KioskDepartureView))]
public class KioskView : MonoBehaviour
{
    // The rig puts the player's eyes at the origin of the scene when they arrive
    private const float Distance = 1.2f;
    private const float CounterBelowEyes = .31f;

    // The legs hang from the counter. The model has a fixed length, and they are stretched to the real floor.
    private const float LegsBelowCounter = .345f;
    private const float FeetHeight = .02f;
    private const float ModelLegs = .6f;
    private const float ShortestLegs = .25f;

    private const float GuideDelay = .26f;
    /// <summary>Somebody behind the counter looks for something to stand on.</summary>
    private const float KnockDelay = .08f;
    private const float KnockVolume = .15f;
    /// <summary>Time to see the kiosk again, after the view has faded in.</summary>
    private const float FarewellDelay = 1.6f;
    /// <summary>For a guide who is already there. The player first sees where they are.</summary>
    private const float GreetDelay = 1.5f;
    private const float CardDuration = .62f;

    // What hangs in the kiosk: from its hook to its middle in metres, and how fast it comes to rest, per second
    private const float KeysLength = .093f;
    private const float KeysDamping = 6;
    private const float LampLength = .09f;
    private const float LampDamping = 2.6f;
    private const float CardLength = .06f;
    private const float CardDamping = 6;

    // Pushes, in degrees per second
    private const float PressOnKeys = -42;
    private const float PressOnLamp = 12;
    private const float TicketOnKeys = 7;
    private const float BellOnLamp = 19;
    private const float GuideOnLamp = 41;
    private const float GuideOnCard = 45;
    private const float SettingsOnLamp = 25;
    private const float CardOnHooks = 80;
    // A lamp never hangs quite still in a room
    private const float Draught = 6;
    private const float DraughtEvery = 5;

    // The wood gives way when the guide lands on it: 1.5 millimetres, for a moment
    private const float WoodSpeed = 44;
    private const float WoodDamping = .2f;
    private const float GuideOnWood = -.088f;
    private const float LandingBuzz = .12f;
    private const float LandingBuzzDuration = .03f;
    /// <summary>The card comes up behind the counter, and drops on its hooks at this part of its way.</summary>
    private const float CardAboveHooks = .84f;
    private const float CardLift = .03f;
    // Where the card lands: this far in front of its hooks, and a little crooked
    private const float CardForward = .14f;
    private const float CardTurn = -7;
    private const float CardThickness = .006f;
    private const float CardLandVolume = .4f;
    // Of the light from the lamp on the back wall, compared to the sun in space
    private const float LampPower = .1f;
    /// <summary>When the light has left the lamp and flies in front of the kiosk.</summary>
    private const float FlyingPower = .45f;
    private const float PowerSpeed = .5f;

    private const string ExplorePrint = "explore";
    private const string ContinuePrint = "continue";

    private static readonly int ModelSun = Shader.PropertyToID("_ModelSun");

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private Transform _legs;

    [SerializeField, Tooltip("With the soft shadows under them")]
    private Transform _feet;

    [SerializeField, Tooltip("Turns with the lamp that hangs from it")]
    private Transform _lampHook;

    [SerializeField]
    private Transform _bulb;

    [SerializeField, Tooltip("The box with the keys")]
    private Transform _keys;

    [SerializeField]
    private MachineKey _exploreKey;

    [SerializeField]
    private MachineKey _settingsKey;

    [SerializeField]
    private LanguageKeysView _languageKeys;

    [SerializeField]
    private AgeQuestionView _ageQuestion;

    [SerializeField, Tooltip("On the first key")]
    private PropWords _exploreWords;

    [SerializeField]
    private PassportRackView _passports;

    [SerializeField]
    private PaperTicket _ticket;

    [SerializeField]
    private KioskBellView _bell;

    [SerializeField]
    private KioskGuideView _guide;

    [SerializeField, Tooltip("What the guide tells about when the player points at it")]
    private KioskThingView[] _things;

    [SerializeField, Tooltip("Hangs over the keys until the guide is there")]
    private Transform _card;

    [SerializeField]
    private AudioClip _jumpSound;

    [SerializeField]
    private AudioClip _landSound;

    [SerializeField]
    private AudioClip _cardSound;

    [SerializeField]
    private AudioClip _knockSound;

    private AudioSource _audioSource;
    private KioskDepartureView _departure;
    private float _power;
    private Vector3 _cardPlace;
    private Sequence _welcome;
    private readonly Swing _keysSwing = new(KeysLength, KeysDamping);
    private readonly Swing _lampSwing = new(LampLength, LampDamping);
    private readonly Swing _cardSwing = new(CardLength, CardDamping);
    private readonly Spring _wood = new(WoodSpeed, WoodDamping);
    private float _nextDraught;
    private bool _cardHangs;
    /// <summary>On the floor, out of the way. It leaves together with the kiosk.</summary>
    private bool _cardLies;

    private KioskController _kioskController;
    private KioskModel _kioskModel;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _departure = GetComponent<KioskDepartureView>();
        _cardPlace = _card.localPosition;
        _kioskController = App.Get<KioskController>();
        _kioskModel = App.Get<KioskModel>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _kioskModel.Guide = _guide.Mouth;
        _kioskModel.Lamp = _bulb;

        _playerStateModel.OnStateChanged += OnStateChanged;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _kioskModel.OnGuideCalled += Welcome;
        _kioskModel.OnDeparting += SayGoodbye;
        _kioskModel.OnTicketPrinted += PrintTicket;
        _kioskModel.OnSunrise += SwitchOffKey;
        _kioskModel.OnFarewell += SayFarewell;
        _passportModel.OnTaken += FollowPassport;
        _passportModel.OnAudienceChosen += HearAge;
        _settingsModel = App.Get<SettingsModel>();
        _settingsModel.OnLanguageChanged += GreetAgain;
    }

    private void Start()
    {
        _exploreKey.OnPressed += _kioskController.Explore;
        _settingsKey.OnPressed += App.Get<MenuController>().ToggleSettings;
        _settingsKey.OnPressed += () => PushKeys(PressOnKeys);
        _bell.OnRung += AnswerBell;
        _ticket.OnPulled += () => _keysSwing.Push(TicketOnKeys);
        _guide.OnIntroduced += UpdateKeys;
        _guide.OnAskedAge += _ageQuestion.Drop;
        foreach (var thing in _things)
            thing.OnPointedOut += () => _guide.TellAbout(thing);

        UpdateKeys();
        _visuals.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _kioskModel.OnGuideCalled -= Welcome;
        _kioskModel.OnDeparting -= SayGoodbye;
        _kioskModel.OnTicketPrinted -= PrintTicket;
        _kioskModel.OnSunrise -= SwitchOffKey;
        _kioskModel.OnFarewell -= SayFarewell;
        _passportModel.OnTaken -= FollowPassport;
        _passportModel.OnAudienceChosen -= HearAge;
        _settingsModel.OnLanguageChanged -= GreetAgain;
    }

    private bool IsHere => _playerStateModel.CurrentPlayerState == PlayerState.Intro;

    private void OnStateChanged(PlayerState state)
    {
        if (IsHere)
            SetUp();
        else if (_visuals.activeSelf)
            Leave();
    }

    private void Leave()
    {
        _welcome.Kill();
        _guide.StopTalking();
        _ageQuestion.Hide();
        _visuals.SetActive(false);
        UpdateKeys();
        Shader.SetGlobalVector(ModelSun, Vector4.zero);
    }

    private void SetUp()
    {
        _welcome.Kill();
        _power = LampPower;
        _visuals.SetActive(true);
        _ticket.PutBack();
        _exploreKey.Prepare(true);
        _settingsKey.Prepare(true);
        _languageKeys.Prepare();
        _ageQuestion.Hide();
        _passports.Prepare();
        NameExploreKey();

        var isGuideThere = _kioskModel.IsGuideThere;
        _card.SetLocalPositionAndRotation(_cardPlace, Quaternion.identity);
        _cardHangs = true;
        _cardLies = false;
        _keysSwing.Rest();
        _lampSwing.Rest();
        _cardSwing.Rest();
        _wood.Jump(Vector3.zero);
        _card.gameObject.SetActive(!isGuideThere);
        _bell.SetWaiting(!isGuideThere);
        if (isGuideThere)
        {
            _guide.Stand();
            _welcome = DOTween.Sequence().AppendInterval(GreetDelay).AppendCallback(Greet).SetLink(gameObject);
        }
        else
            _guide.Hide();

        UpdateKeys();
    }

    /// <summary>Unless the player has already pressed Explore.</summary>
    private void Greet()
    {
        if (!_kioskModel.IsDeparting)
            Introduce();
    }

    private void LateUpdate()
    {
        if (!IsHere)
            return;

        _wood.Move(Vector3.zero, Time.deltaTime);
        StandOnFloor();
        LetHang();

        // The props have no real lights. They know one glowing thing at a time: here the lamp, in space the sun.
        var light = _placementModel.Light;
        Vector4 glow = light != null ? light.position : _bulb.position;
        _power = Mathf.MoveTowards(_power, light != null ? FlyingPower : LampPower, PowerSpeed * Time.deltaTime);
        glow.w = _power;
        Shader.SetGlobalVector(ModelSun, glow);
    }

    /// <summary>After the kiosk has moved, because everything hangs on that.</summary>
    private void LetHang()
    {
        if (Time.time > _nextDraught)
        {
            _nextDraught = Time.time + DraughtEvery * Random.Range(.8f, 1.4f);
            var direction = Random.insideUnitCircle.normalized * Draught;
            _lampSwing.Push(direction.x, direction.y);
        }

        var rest = transform.rotation;
        _lampHook.localRotation = _lampSwing.Move(_lampHook.position, rest, Time.deltaTime);
        _keys.localRotation = _keysSwing.Move(_keys.position, rest, Time.deltaTime);
        _languageKeys.Hang(rest);
        if (_cardHangs)
            _card.localRotation = _cardSwing.Move(_card.position, rest, Time.deltaTime);
        else if (_cardLies)
            _card.localPosition = CardOnFloor;
    }

    /// <summary>The height of the floor changes when the player looks for a new place for the kiosk with the Meta button.</summary>
    private void StandOnFloor()
    {
        var floor = _playerRig.FloorHeight;
        var lowest = floor + FeetHeight + ShortestLegs + LegsBelowCounter;
        var counter = Mathf.Max(-CounterBelowEyes, lowest);
        var place = new Vector3(_departure.Shake, counter - _departure.Depth + _wood.Value.y, Distance);
        transform.SetPositionAndRotation(place, Quaternion.AngleAxis(_departure.Tilt, Vector3.forward));
        _legs.localScale = new Vector3(1, (counter - LegsBelowCounter - FeetHeight - floor) / ModelLegs, 1);
        _feet.localPosition = Vector3.up * (floor - counter);
    }

    /// <summary>So the player hears at once that the guide speaks their language.</summary>
    private void GreetAgain()
    {
        if (IsHere && _kioskModel.IsGuideThere && !_welcome.IsActive())
            Introduce();
    }

    private void Introduce()
    {
        // The demo is short, and every question takes time
        var asksAge = !Edition.IsDemo && !_passportModel.IsStarted && !_passportModel.HasChosenAudience;
        _guide.Introduce(_passportModel.IsStarted, asksAge);
        UpdateKeys();
    }

    /// <summary>On the board of the question, or on the one under the settings box.</summary>
    private void HearAge()
    {
        if (IsHere && _kioskModel.IsGuideThere && !_kioskModel.IsDeparting && !_welcome.IsActive())
            _guide.HearAge(_passportModel.Audience);
    }

    /// <summary>The player took another passport, so the guide greets who that is. Or it is empty again, and nobody is there.</summary>
    private void FollowPassport()
    {
        NameExploreKey();
        _ageQuestion.PullUp();
        GreetAgain();
    }

    private void NameExploreKey() => _exploreWords.Show(_passportModel.IsStarted ? ContinuePrint : ExplorePrint);

    private void AnswerBell()
    {
        _lampSwing.Push(0, BellOnLamp);
        if (_kioskModel.IsGuideThere)
            _guide.AnswerBell();
        else
            _kioskController.RingBell();
    }

    private void Welcome()
    {
        _bell.SetWaiting(false);
        UpdateKeys();
        _welcome = DOTween.Sequence()
            .AppendInterval(KnockDelay)
            .AppendCallback(() => _audioSource.PlayOneShot(_knockSound, KnockVolume))
            .AppendInterval(GuideDelay - KnockDelay)
            .AppendCallback(() => _audioSource.PlayOneShot(_jumpSound))
            .Append(_guide.JumpUp())
            .AppendCallback(FeelGuide)
            .AppendCallback(() =>
            {
                Introduce();
                _audioSource.PlayOneShot(_landSound);
                _audioSource.PlayOneShot(_cardSound);
                _cardHangs = false;
            })
            .Append(DOVirtual.Float(0, 1, CardFallDuration, DropCard).SetEase(Ease.Linear))
            .AppendCallback(() =>
            {
                _cardLies = true;
                _audioSource.PlayOneShot(_cardSound, CardLandVolume);
                UpdateKeys();
            })
            .SetLink(gameObject);
    }

    /// <summary>The guide lands, and everything on and around the counter notices.</summary>
    private void FeelGuide()
    {
        _wood.Push(Vector3.up * GuideOnWood);
        _bell.Shake();
        _lampSwing.Push(GuideOnLamp);
        _cardSwing.Push(GuideOnCard);
        _keysSwing.Push(GuideOnCard / 2);
        _languageKeys.Push(GuideOnCard / 2);
        _playerRig.Vibrate(LandingBuzz, LandingBuzzDuration);
    }

    /// <summary>The card comes off its hooks, falls in front of the kiosk and lands flat on the floor, with its words up.</summary>
    private void DropCard(float time)
    {
        var fallen = time * time;
        _card.localPosition = Vector3.Lerp(_cardPlace, CardOnFloor, fallen) + Vector3.back * (CardForward * (time - fallen));
        _card.localRotation = Quaternion.Euler(90 * fallen, 0, CardTurn * time);
    }

    private Vector3 CardOnFloor => new(_cardPlace.x, _feet.localPosition.y + CardThickness, _cardPlace.z - CardForward);

    /// <summary>As long as a real card needs to fall that far.</summary>
    private float CardFallDuration => Mathf.Sqrt(2 * (_cardPlace.y - CardOnFloor.y) / -Physics.gravity.y);

    /// <summary>It comes up behind the counter, goes over the edge and drops on its hooks.</summary>
    private void HangCard(float time)
    {
        const float over = .3f;
        const float height = .2f;
        var way = Mathf.InverseLerp(0, CardAboveHooks, time);
        var up = DOVirtual.EasedValue(-.22f, height, Mathf.InverseLerp(0, .5f, way), Ease.OutQuad);
        var down = DOVirtual.EasedValue(0, height - CardLift, Mathf.InverseLerp(.45f, 1, way), Ease.InOutSine);
        var drop = Mathf.InverseLerp(CardAboveHooks, 1, time);
        var forward = Mathf.SmoothStep(.36f, 0, Mathf.InverseLerp(over, 1, way));
        // In front of the hooks, or it would go through the edge of the counter
        var around = .025f * Mathf.Sin(Mathf.PI * Mathf.InverseLerp(.6f, 1, way));
        _card.localPosition = _cardPlace + new Vector3(0, up - down - CardLift * drop * drop, forward - around);
        _card.localRotation = Quaternion.AngleAxis(25 * (1 - Mathf.InverseLerp(over, 1, way)), Vector3.right);
    }

    private void CatchCard()
    {
        _card.localPosition = _cardPlace;
        _cardSwing.Rest();
        _cardSwing.Push(CardOnHooks);
        _cardHangs = true;
        _audioSource.PlayOneShot(_knockSound, KnockVolume);
    }

    /// <summary>The end of the demo: the guide goes back behind the counter, and the card comes up again.</summary>
    private void SayFarewell()
    {
        _welcome.Kill();
        UpdateKeys();
        _welcome = DOTween.Sequence()
            .AppendInterval(FarewellDelay)
            .Append(_guide.SayFarewell())
            .AppendCallback(() => _audioSource.PlayOneShot(_jumpSound))
            .Append(_guide.JumpDown())
            .AppendCallback(() =>
            {
                _guide.Hide();
                _cardHangs = _cardLies = false;
                HangCard(0);
                _card.gameObject.SetActive(true);
                _audioSource.PlayOneShot(_cardSound);
            })
            .Append(DOVirtual.Float(0, 1, CardDuration, HangCard).SetEase(Ease.Linear))
            .AppendCallback(CatchCard)
            .AppendCallback(() =>
            {
                _kioskController.WaitForNextPlayer();
                _bell.SetWaiting(true);
                UpdateKeys();
            })
            .SetLink(gameObject);
    }

    private void SayGoodbye()
    {
        _guide.StopTalking();
        _ageQuestion.PullUp();
        _exploreKey.Rest(false, true);
        _guide.Play(BotAnimation.Do_Wave_Simple);
        UpdateKeys();
    }

    private void PrintTicket()
    {
        _ticket.Print();
        PushKeys(PressOnKeys);
    }

    private void SwitchOffKey() => _exploreKey.Rest(false, false);

    private void PushKeys(float push)
    {
        _keysSwing.Push(push);
        _lampSwing.Push(PressOnLamp);
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        // The box with the settings falls down under the same roof
        if (IsHere && screen == MenuScreen.Settings)
        {
            _lampSwing.Push(SettingsOnLamp);
            // It hangs at the same rail, and has the same two keys under it
            _ageQuestion.PullUp();
        }

        UpdateKeys();
    }

    private void UpdateKeys()
    {
        var isOpen = IsHere && !_kioskModel.IsDeparting && !_kioskModel.IsClosing && _menuModel.IsOpen;
        var isSettingsOpen = _menuModel.CurrentScreen == MenuScreen.Settings;
        var hasCard = _card.gameObject.activeSelf && !_cardLies;
        _exploreKey.SetEnabled(isOpen && !hasCard);
        _settingsKey.SetEnabled(isOpen && !hasCard);
        _languageKeys.SetEnabled(isOpen);
        _ageQuestion.SetEnabled(isOpen && !isSettingsOpen);
        _settingsKey.Rest(IsHere && isSettingsOpen, IsHere && isSettingsOpen);
        // The settings box hangs in front of the bell and the passports
        _bell.SetEnabled(isOpen && !isSettingsOpen);
        _passports.SetEnabled(isOpen && !isSettingsOpen && !hasCard);
        foreach (var thing in _things)
            thing.SetEnabled(isOpen && !isSettingsOpen && !hasCard && !_guide.IsIntroducing);
    }
}
