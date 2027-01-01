using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// A ship's wheel on the rail, at the pole of Uranus. One turn of it is one year here, 84 of ours, and the Sun goes along with it. The player turns
/// back the time: to the night in which Voyager came by, and to the day of Sputnik. Everybody that they met is on this one wheel, and there is
/// room left for who comes next.
/// </summary>
public class YearWheelView : SightView
{
    // The last part of the names of the lines, in the settings of the game
    private const string TurnMoment = "Turn";
    private const string BlinkMoment = "Blink";
    private const string YesterdayMoment = "Yesterday";
    private const string FutureMoment = "Future";
    private const string BirthdayMoment = "Birthday";
    private const string SunsetMoment = "Sunset";

    // In years, and years per second. It is a heavy wheel, so the Sun never shoots through the sky
    private const float FirstYear = UranusYear.Sputnik;
    private const float Birthday = UranusYear.Sputnik + UranusYear.Length;
    private const float LastYear = UranusYear.Sunset + .7f;
    private const float Fastest = 14;
    private const float FastestAlone = 9;
    /// <summary>Close to the night of Voyager it turns slower, or nobody sees that light.</summary>
    private const float SlowestAtVoyager = 4;
    private const float SlowAround = 4;
    /// <summary>A hand that goes round faster than the wheel can slips over it.</summary>
    private const float FurthestAhead = 9;
    private const float Heaviness = 7;
    private const float LongAfterToday = 1.5f;
    // What the robot says about a year is only for somebody who is still so close to it
    private const float CloseToSputnik = 6;
    private const float CloseToBirthday = 5;
    private const float CloseToSunset = 4;

    // In seconds
    /// <summary>Who doesn't turn it gets an example.</summary>
    private const float ExampleAfter = 7;
    private const float RestTime = 6;
    private const float TouchingTime = .25f;
    private const float PassingTime = 2.4f;
    /// <summary>After the visit. "Did you see that?" is not a question for later.</summary>
    private const float JustNow = 4;

    /// <summary>In years. A hand that only trembles doesn't turn it.</summary>
    private const float RealTurn = .7f;

    // Of the wheel, in metres
    private const float TouchDepth = .13f;
    private static readonly Vector2 Touchable = new(.07f, .31f);
    private static readonly Vector2 Pointable = new(.05f, .42f);
    private static readonly Vector2 Size = new(.48f, .62f);

    /// <summary>In degrees from the axle, for the beam of a hand.</summary>
    private const float Reach = 24;
    /// <summary>In degrees, in one frame. More than this is another hand.</summary>
    private const float LongestStep = 50;
    private const float Steadiness = 14;
    private const float DegreesPerDigit = 36;
    /// <summary>The digits stand still for most of a year.</summary>
    private const float DigitRolls = .8f;

    private const float TickBuzz = .16f;
    private const float FriendBuzz = .5f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private LongDayView _day;

    [SerializeField, Tooltip("Its origin is the middle of the wheel. The player is on the side of -Z")]
    private Transform _axle;

    [SerializeField, Tooltip("What turns. At the top is the day on which the Sun came up")]
    private Transform _wheel;

    [SerializeField, Tooltip("On the wheel, at today")]
    private Transform _marker;

    [SerializeField, Tooltip("The digits of the year, from the first one to the last one")]
    private Transform[] _drums;

    [SerializeField, Tooltip("The years on the wheel with a picture of somebody")]
    private float[] _friends;

    [SerializeField, Tooltip("For every year")]
    private AudioSource _tickSound;

    [SerializeField, Tooltip("For every friend")]
    private AudioSource _friendSound;

    [SerializeField, Tooltip("It can't go any further")]
    private AudioSource _stopSound;

    [SerializeField, Tooltip("A loop. It gets louder when the time goes faster")]
    private AudioSource _windSound;

    [SerializeField, Tooltip("When Voyager comes by")]
    private AudioSource _visitorSound;

    private readonly HandGrip[] _grips = new HandGrip[Hands.Length];
    private readonly List<string> _toSay = new();
    private readonly HashSet<string> _said = new();
    private GuideController _guideController;
    private SkyPointer _pointer;
    private NearFarInteractor _hand;
    private Coroutine _visitor;
    private float _visitedAt = float.NegativeInfinity;
    private float _today;
    private float _year;
    /// <summary>Where the hand wants the wheel to be.</summary>
    private float _goal;
    private float _speed;
    /// <summary>Of the hand around the axle, in degrees, and which hand that is. A touch and a beam are not the same.</summary>
    private (int Source, float Angle)? _held;
    private Vector2 _spot;
    private float _touched;
    private float _loudest;

    /// <summary>
    /// The player went all the way back, and heard who is there. For somebody who was gone again too soon the wheel goes back once more.
    /// </summary>
    public override bool IsFinished => _said.Contains(YesterdayMoment) && !_toSay.Contains(YesterdayMoment);

    public float Year => _year;

    protected override bool KeepsHandsBusy => true;
    protected override bool NeedsBeams => true;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _pointer = new SkyPointer();
        for (var i = 0; i < _grips.Length; i++)
            _grips[i] = new HandGrip();
        _loudest = _windSound.volume;
        _windSound.volume = 0;
        _today = _year = _goal = UranusYear.Today;
        _marker.localRotation = Quaternion.Euler(0, 0, UranusYear.TurnOn(_today));
        ShowYear();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        PlayerRig.InUse = null;
    }

    public override IEnumerator Show()
    {
        PlayerRig.InUse = (_axle.position, Size);
        _windSound.Play();
        SayOnce(TurnMoment);
        var patience = ExampleAfter;
        do
        {
            yield return UntilLeftAlone(patience);
            patience = RestTime;
            yield return TurnAlone(IsFinished ? _today : FirstYear);
        } while (!IsFinished || Mathf.Abs(_year - _today) > .1f);

        PlayerRig.InUse = null;
        _windSound.Stop();
    }

    public override void Restore()
    {
        base.Restore();
        if (_visitor != null)
            StopCoroutine(_visitor);
        _visitor = null;
        // What the player didn't hear yet can still come when they are back
        _said.ExceptWith(_toSay);
        _toSay.Clear();
        PlayerRig.InUse = null;
        _windSound.Stop();
        _day.ShowVisitor(Vector3.up, 0);
        _year = _goal = _today;
        _speed = 0;
        ShowYear();
        _day.Year = _year;
    }

    /// <summary>The player turns it, until they leave it alone for so many seconds.</summary>
    private IEnumerator UntilLeftAlone(float patience)
    {
        var rest = _year;
        for (var still = 0f; still < patience; still += Time.deltaTime)
        {
            yield return null;
            FollowHand();
            if (Mathf.Abs(_year - rest) < RealTurn && CanTalk)
                continue;

            rest = _year;
            still = 0;
        }
    }

    /// <summary>It turns by itself, until it is there or the player takes it over.</summary>
    private IEnumerator TurnAlone(float goal)
    {
        while (Mathf.Abs(_year - goal) > .03f)
        {
            if (IsReading)
            {
                yield return null;
                continue;
            }

            _goal = Mathf.MoveTowards(_goal, goal, FastestAlone * Time.deltaTime);
            yield return null;
            var before = _goal;
            FollowHand();
            if (Mathf.Abs(_goal - before) / Mathf.Max(Time.deltaTime, .001f) > FastestAlone * .5f)
                yield break;
        }
    }

    // --- The hand of the player ---

    private void FollowHand()
    {
        // Somebody who turns back the time is not waiting for the robot
        _guideController.GiveTime();
        var held = IsReading ? null : Touched() ?? PointedAt();
        if (held is { } now && _held is { } last && now.Source == last.Source)
        {
            var step = Mathf.DeltaAngle(last.Angle, now.Angle);
            // With the clock is forward
            if (Mathf.Abs(step) < LongestStep)
                _goal -= step / 360 * UranusYear.Length;
        }

        _held = held;
        _goal = Mathf.Clamp(Mathf.Clamp(_goal, _year - FurthestAhead, _year + FurthestAhead), FirstYear, LastYear);
    }

    /// <summary>A hand that is on the wheel itself.</summary>
    private (int Source, float Angle)? Touched()
    {
        for (var i = 0; i < Hands.Length; i++)
        {
            if (!_grips[i].Read(Hands[i]))
                continue;

            var place = _axle.InverseTransformPoint(_grips[i].Palm.position);
            if (Mathf.Abs(place.z) > TouchDepth || !IsWithin(place, Touchable))
                continue;

            _hand = PlayerRig.PointerOf(Hands[i]);
            return (i, AngleOf(place));
        }

        return null;
    }

    /// <summary>Where the beam of a hand meets the wheel. A player who only looks doesn't turn it.</summary>
    private (int Source, float Angle)? PointedAt()
    {
        _pointer.AimAt(_axle.position, Reach);
        if (_pointer.Hand == null || !_pointer.Direction.HasValue)
            return null;

        var from = _axle.InverseTransformPoint(_pointer.Origin);
        var way = _axle.InverseTransformDirection(_pointer.Direction.Value);
        if (way.z < .1f)
            return null;

        Vector2 spot = from - way * (from.z / way.z);
        var source = Hands.Length + (int)_pointer.Hand.handedness;
        _spot = _held is { } last && last.Source == source ? Vector2.Lerp(_spot, spot, Smoothing.Step(Steadiness)) : spot;
        if (!IsWithin(_spot, Pointable))
            return null;

        _hand = _pointer.Hand;
        return (source, AngleOf(_spot));
    }

    private static bool IsWithin(Vector2 place, Vector2 ring) => place.magnitude > ring.x && place.magnitude < ring.y;

    private static float AngleOf(Vector2 place) => Mathf.Atan2(place.y, place.x) * Mathf.Rad2Deg;

    private void Buzz(float strength, float duration)
    {
        if (_held.HasValue && _hand != null)
            _hand.Vibrate(strength, duration);
    }

    // --- The time ---

    protected override void Update()
    {
        base.Update();
        ChooseByTouch();
        SayNext();

        var before = _year;
        var most = Mathf.Lerp(SlowestAtVoyager, Fastest, Mathf.Abs(_year - UranusYear.Voyager) / SlowAround);
        _speed = Mathf.Clamp(Mathf.Lerp(_speed, (_goal - _year) * Heaviness, Smoothing.Step(Heaviness * 2)), -most, most);
        _year = Mathf.Clamp(_year + _speed * Time.deltaTime, FirstYear, LastYear);
        _windSound.volume = Mathf.Lerp(_windSound.volume, _loudest * Mathf.Clamp01(Mathf.Abs(_speed) / Fastest), Smoothing.Step(4));
        _windSound.pitch = Mathf.Lerp(.8f, 1.25f, Mathf.Abs(_speed) / Fastest);
        if (Mathf.Abs(_year - before) < .0001f)
            return;

        _day.Year = _year;
        ShowYear();
        Pass(before, _year);
    }

    /// <summary>A hand on the wheel is as clear as pointing at it.</summary>
    private void ChooseByTouch()
    {
        _touched = ButtonOf(0).IsOffered && !IsReading && Touched() != null ? _touched + Time.deltaTime : 0;
        if (_touched > TouchingTime)
            ButtonOf(0).Choose();
    }

    private void Pass(float before, float now)
    {
        if (Mathf.Floor(before) != Mathf.Floor(now))
        {
            _tickSound.pitch = Random.Range(.94f, 1.06f);
            _tickSound.PlayOneShot(_tickSound.clip);
            Buzz(TickBuzz, .02f);
        }

        foreach (var friend in _friends)
        {
            if (!Passed(friend))
                continue;

            _friendSound.PlayOneShot(_friendSound.clip);
            Buzz(FriendBuzz, .05f);
        }

        if (Passed(UranusYear.Voyager))
        {
            if (_visitor != null)
                StopCoroutine(_visitor);
            _visitor = StartCoroutine(PassBy());
        }

        if (now <= FirstYear || now >= LastYear)
        {
            _stopSound.Play();
            Buzz(FriendBuzz, .12f);
        }

        if (now <= FirstYear)
            SayOnce(YesterdayMoment);
        if (now > _today + LongAfterToday)
            SayOnce(FutureMoment);
        if (Passed(Birthday))
            SayOnce(BirthdayMoment);
        if (Passed(UranusYear.Sunset))
            SayOnce(SunsetMoment);

        bool Passed(float year) => before < year != now < year;
    }

    private void SayOnce(string moment)
    {
        if (_said.Add(moment))
            _toSay.Add(moment);
    }

    /// <summary>One after the other. While Voyager comes by there is only something to see.</summary>
    private void SayNext()
    {
        if (_toSay.Count == 0 || _visitor != null || !CanTalk)
            return;

        for (var i = 0; i < _toSay.Count; i++)
        {
            if (!IsNow(_toSay[i]))
                continue;

            Remark(_toSay[i]);
            _toSay.RemoveAt(i);
            return;
        }
    }

    /// <summary>A player who turns fast has left that year already. They hear it when they come back there.</summary>
    private bool IsNow(string moment) => moment switch
    {
        BlinkMoment => Time.time - _visitedAt < JustNow,
        YesterdayMoment => _year < UranusYear.Sputnik + CloseToSputnik,
        // "Who comes before it gets dark?" In the night he waits until the Sun is back
        FutureMoment => _year > _today + LongAfterToday / 2 && _year < UranusYear.Sunset,
        BirthdayMoment => Mathf.Abs(_year - Birthday) < CloseToBirthday,
        SunsetMoment => _year > UranusYear.Sunset - CloseToSunset,
        _ => true
    };

    /// <summary>In all those years there was one visitor, for one day.</summary>
    private IEnumerator PassBy()
    {
        _visitorSound.Play();
        for (var time = 0f; time < PassingTime; time += Time.deltaTime)
        {
            // Fast when it comes and when it goes. In between it takes its pictures
            var passed = 2 * time / PassingTime - 1;
            var along = Mathf.Lerp(passed, passed * passed * passed, .45f);
            _day.ShowVisitor(Quaternion.Euler(-10 - 7 * along, 14 + 62 * along, 0) * Vector3.forward, Mathf.Sqrt(1 - passed * passed));
            yield return null;
        }

        _day.ShowVisitor(Vector3.up, 0);
        _visitor = null;
        _visitedAt = Time.time;
        // Before what the player passed in the meantime. Only Sputnik comes first for somebody who is there already
        if (_said.Add(BlinkMoment) || _toSay.Remove(BlinkMoment))
            _toSay.Insert(IsNow(YesterdayMoment) ? _toSay.Count : 0, BlinkMoment);
    }

    private void ShowYear()
    {
        _wheel.localRotation = Quaternion.Euler(0, 0, -UranusYear.TurnOn(_year));
        // A drum only goes on when the one behind it goes from 9 to 0
        var number = Mathf.FloorToInt(_year);
        // In December the year is nearly over, but on a wheel that stands still the player has to see one year
        var rolled = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(DigitRolls, 1, _year - number)) * Mathf.Clamp01(Mathf.Abs(_speed));
        for (var i = _drums.Length - 1; i >= 0; i--)
        {
            var digit = number % 10;
            _drums[i].localRotation = Quaternion.Euler((digit + rolled) * DegreesPerDigit, 0, 0);
            rolled = digit == 9 ? rolled : 0;
            number /= 10;
        }
    }
}
