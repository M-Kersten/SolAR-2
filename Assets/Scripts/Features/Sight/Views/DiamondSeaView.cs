using System.Collections;
using UnityEngine;

/// <summary>
/// Deep in Uranus it may rain diamonds. The player holds out a hand and catches one. When they hold it up to a lantern, its light falls through the
/// diamond, and spots of all colors slide over the whole world.
/// </summary>
public class DiamondSeaView : SightView
{
    /// <summary>The last part of the name of the line, in the settings of the game.</summary>
    private const string CaughtMoment = "Caught";

    // In degrees, between the diamond and the lantern as the player sees them
    private const float FullLight = 7;
    private const float NoLight = 17;
    // In metres, for a player who walks to the lantern
    private const float CloseToLantern = .28f;
    private const float FarFromLantern = .5f;
    private const float LightSpeed = 5;

    /// <summary>In seconds of light, before the player saw enough of it.</summary>
    private const float EnoughLight = 5;

    // In seconds, for a player who has the diamond but doesn't hold it up
    private const float PointAgainAfter = 6;
    private const float FloatAfter = 13;
    private const float PointDuration = 3;
    private const float LittleLight = .3f;

    private const float LongestBuzz = .12f;
    private const float LightOnDeck = .10f;

    // Of the small diamonds that touch each other somewhere in the rain. In seconds and metres
    private static readonly Vector2 TinkleTime = new(.25f, 1.6f);
    private static readonly Vector2 TinkleAway = new(2.5f, 6);
    private static readonly Vector2 TinklePitch = new(2.1f, 3);

    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField]
    private CaughtDiamondView _diamond;

    [SerializeField]
    private PrismLightView _prism;

    [SerializeField, Tooltip("A loop. It sounds while the colors are there")]
    private AudioSource _lightSound;

    [SerializeField, Tooltip("They take turns, because a sound that still rings can't get another pitch")]
    private AudioSource[] _tinkles;

    private BotController _botController;
    private GuideController _guideController;
    private float _loudest;
    private float _light;
    private float _seen;
    private float _untilTinkle;
    private int _tinkle;
    private bool _hasSaid;

    public override bool IsFinished => _seen >= EnoughLight;
    /// <summary>From 0 to 1.</summary>
    public float Light => _light;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _guideController = App.Get<GuideController>();
        _loudest = _lightSound.volume;
        _lightSound.volume = 0;
    }

    private void OnDisable() => Shader.SetGlobalVector(PassingLight, Vector4.zero);

    protected override bool KeepsHandsBusy => true;

    protected override bool CanChoose(int choice) => !_diamond.IsShown;

    public override IEnumerator Show()
    {
        _guideController.GiveTime();
        _diamond.Fall();
        _lightSound.Play();
        yield return new WaitUntil(() => _diamond.IsCaught);
        if (!_hasSaid)
        {
            _hasSaid = true;
            PointAtLantern();
            StartCoroutine(Say(CaughtMoment));
        }

        yield return WaitForLight();
    }

    /// <summary>Until the player saw enough of it.</summary>
    private IEnumerator WaitForLight()
    {
        var dark = 0f;
        while (!IsFinished)
        {
            // Somebody with a diamond in their hand is not waiting for the robot
            _guideController.GiveTime();
            var before = dark;
            if (_light > LittleLight)
                dark = 0;
            else if (_diamond.IsInHand && CanTalk)
                dark += Time.deltaTime;

            if (before < PointAgainAfter && dark >= PointAgainAfter)
                PointAtLantern();
            if (before < FloatAfter && dark >= FloatAfter)
                _diamond.FloatToLantern();
            yield return null;
        }
    }

    private void PointAtLantern() => _botController.PointAt(_diamond.NearestLantern(_diamond.Diamond.position), PointDuration);

    public override void Restore()
    {
        base.Restore();
        _diamond.Restore();
        _lightSound.Stop();
        _light = 0;
        _seen = 0;
    }

    protected override void Update()
    {
        base.Update();
        // Holding out a hand is as clear as pointing at the dish
        if (ButtonOf(0).IsOffered && _diamond.IsHandHeldOut)
            ButtonOf(0).Choose();
        Tinkle();
    }

    /// <summary>After the diamond has moved.</summary>
    private void LateUpdate()
    {
        var goal = 0f;
        var lantern = _diamond.NearestLantern(_diamond.Diamond.position);
        if (_diamond.IsShown && _diamond.IsCaught)
        {
            var eyes = PlayerRig.Camera.transform.position;
            var place = _diamond.Diamond.position;
            goal = Mathf.InverseLerp(NoLight, FullLight, Vector3.Angle(place - eyes, lantern.position - eyes));
            goal = Mathf.Max(goal, Mathf.InverseLerp(FarFromLantern, CloseToLantern, Vector3.Distance(place, lantern.position)));
        }

        _light = Mathf.Lerp(_light, goal, Smoothing.Step(LightSpeed));
        _seen += _light > .6f && !IsReading ? Time.deltaTime : 0;
        _lightSound.volume = _loudest * _light;
        _prism.Shine(_diamond.Diamond, _light);
        ShowOnDeck();
        if (_light > .3f && _diamond.IsInHand)
            PlayerRig.Vibrate(LongestBuzz * _light, Time.deltaTime);
    }

    /// <summary>The colors slide over the wood and the robot too, too small to see them one by one.</summary>
    private void ShowOnDeck()
    {
        var turn = _diamond.Diamond.eulerAngles;
        var hue = Mathf.Repeat((turn.x + turn.y + turn.z) / 120, 1);
        Shader.SetGlobalVector(PassingLight, Color.HSVToRGB(hue, .45f, 1) * (LightOnDeck * _light));
    }

    private void Tinkle()
    {
        _untilTinkle -= Time.deltaTime;
        if (_untilTinkle > 0)
            return;

        _untilTinkle = Random.Range(TinkleTime.x, TinkleTime.y);
        var source = _tinkles[_tinkle];
        _tinkle = (_tinkle + 1) % _tinkles.Length;
        var way = Quaternion.Euler(Random.Range(-40, 10), Random.Range(0, 360), 0) * Vector3.forward;
        source.transform.localPosition = Vector3.up * 1.4f + way * Random.Range(TinkleAway.x, TinkleAway.y);
        source.pitch = Random.Range(TinklePitch.x, TinklePitch.y);
        source.Play();
    }
}
