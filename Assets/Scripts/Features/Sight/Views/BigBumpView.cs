using System.Collections;
using UnityEngine;

/// <summary>
/// Why Uranus lies on its side. Another world comes flying, and the player points at the place where it has to hit young Uranus. The world goes
/// right over their head. A hit at the side only makes the planet turn faster or slower, and then a next world comes. High or low, and it falls over.
/// </summary>
public class BigBumpView : SightView
{
    // The last part of the names of the lines, in the settings of the game
    private const string AimMoment = "Aim";
    private const string DuckMoment = "Duck";
    private const string StandingMoment = "Standing";
    private const string FallsMoment = "Falls";

    // In seconds
    private const float ComingDuration = 3.2f;
    private const float HoldDuration = 1.1f;
    /// <summary>Who doesn't aim gets a hit in the middle, and the next one from above.</summary>
    private const float Patience = 9;
    private const float FlyDuration = 5.6f;
    private const float SinkDuration = 1.1f;
    private const float FlashRise = .25f;
    private const float FlashFade = 2.2f;
    private const float BeforeStanding = 3.4f;
    private const float BeforeFalls = 1.1f;
    /// <summary>In parts of the flight: just before the world is above the deck.</summary>
    private const float DuckAt = .28f;

    // In degrees
    private const float AimReach = 30;
    private const float RingSize = 3.6f;

    // In radii of the planet
    private const float FurthestAim = .78f;
    /// <summary>High or low enough to make it fall over.</summary>
    private const float SurelyHigh = .55f;
    private const float StillSpeed = .55f;
    private const float WorldEnds = .42f;
    private static readonly Vector2 AimForThem = new(.05f, .10f);
    private static readonly Vector2 HighForThem = new(.08f, .62f);
    /// <summary>After so many hits in the middle the next world goes high or low, wherever the player points.</summary>
    private const int EnoughStanding = 2;

    // From the eyes, in metres. It comes from behind on the right
    private static readonly Vector3 FirstPlace = new(120, 105, -230);
    private static readonly Vector3 WaitingPlace = new(38, 31, -62);
    private static readonly Vector3 OverPlayer = new(24, 25, -18);
    private static readonly Vector3 PastPlayer = new(16, 21, 24);

    private const float Steadiness = 12;
    private const float RumbleDistance = 3;
    private const float NearestForRumble = 24;
    private const float LongestBuzz = .5f;

    private static readonly int Heat = Shader.PropertyToID("_Heat");
    private static readonly int Ahead = Shader.PropertyToID("_Ahead");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField]
    private YoungUranusView _planet;

    [SerializeField, Tooltip("The world that comes flying. It has the size of a ball with a radius of 1")]
    private Renderer _world;

    [SerializeField, Tooltip("Where the player aims")]
    private DrawnRingView _ring;

    [SerializeField, Tooltip("The light of the hit")]
    private Renderer _flash;

    [SerializeField, Tooltip("Of the hit, on the deck")]
    private Color _flashOnDeck = new(.42f, .25f, .11f);

    [SerializeField, Tooltip("A loop. It comes from where the world is")]
    private AudioSource _rumble;

    [SerializeField]
    private AudioSource _bump;

    [SerializeField, Tooltip("While the planet falls over")]
    private AudioSource _fallSound;

    private GuideController _guideController;
    private MaterialPropertyBlock _look;
    private SkyPointer _pointer;
    private Vector2 _aim;
    private float _loudest;
    private float _flashAge = float.PositiveInfinity;
    private bool _hasAsked;
    private bool _hasToFall;

    public override bool IsFinished => _planet.HasFallen && _planet.IsSettled;

    protected override bool KeepsHandsBusy => true;
    protected override bool NeedsBeams => true;

    private Vector3 Eyes => _planet.transform.parent.position;
    private float Radius => _planet.transform.lossyScale.x;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _look = new MaterialPropertyBlock();
        _pointer = new SkyPointer();
        _loudest = _rumble.volume;
        Hide();
    }

    private void OnDisable() => Shader.SetGlobalVector(PassingLight, Vector4.zero);

    public override IEnumerator Show()
    {
        if (_planet.HasFallen)
        {
            _planet.Rewind();
            yield return new WaitWhile(() => _planet.IsRewinding);
        }

        for (var attempt = 0; !_planet.HasFallen; attempt++)
        {
            _hasToFall = attempt >= EnoughStanding;
            yield return Come();
            yield return Aim(attempt == 0 ? AimForThem : HighForThem);
            yield return Fly();
            if (_planet.HasFallen)
                break;

            yield return new WaitForSeconds(BeforeStanding);
            yield return Say(StandingMoment);
        }

        _fallSound.Play();
        yield return new WaitForSeconds(BeforeFalls);
        Remark(FallsMoment);
        yield return new WaitUntil(() => _planet.IsSettled);
    }

    public override void Restore()
    {
        base.Restore();
        _planet.Restart();
        Hide();
    }

    private void Hide()
    {
        _ring.Hide();
        _world.enabled = false;
        _rumble.Stop();
        _flashAge = float.PositiveInfinity;
        ShowFlash();
    }

    /// <summary>It is still far away, behind the player.</summary>
    private IEnumerator Come()
    {
        _world.enabled = true;
        _rumble.Play();
        ShowHeat(0);
        if (!_hasAsked)
            StartCoroutine(Ask());
        _aim = AimedAt() ?? Vector2.zero;
        for (var time = 0f; time < ComingDuration; time += Time.deltaTime)
        {
            // The player can aim already
            PlaceWorld(Vector3.Lerp(FirstPlace, WaitingPlace, 1 - Mathf.Pow(1 - time / ComingDuration, 3)));
            FollowAim(0);
            yield return null;
        }
    }

    private IEnumerator Ask()
    {
        _hasAsked = true;
        yield return Say(AimMoment);
    }

    /// <summary>Until the player holds still.</summary>
    private IEnumerator Aim(Vector2 forThem)
    {
        var (held, waited) = (0f, 0f);
        while (held < HoldDuration)
        {
            // Somebody who aims is not waiting for the robot
            _guideController.GiveTime();
            PlaceWorld(WaitingPlace);
            if (IsReading)
            {
                yield return null;
                continue;
            }

            var speed = FollowAim(held / HoldDuration);
            waited = speed.HasValue ? 0 : waited + Time.deltaTime;
            // Not before they heard what this is for
            held = speed < StillSpeed && !DialogController.IsTalking ? held + Time.deltaTime : Mathf.Max(0, held - 2 * Time.deltaTime);
            if (waited > Patience)
            {
                _aim = forThem;
                break;
            }

            yield return null;
        }

        _ring.Hide();
    }

    /// <summary>The circle goes to where the player points.</summary>
    /// <returns>How fast it moves, or null when they point somewhere else</returns>
    private float? FollowAim(float held)
    {
        var place = AimedAt();
        var before = _aim;
        if (place.HasValue)
            _aim = Vector2.Lerp(_aim, place.Value, Smoothing.Step(Steadiness));
        _ring.Show(_planet.transform.position + DirectionOf(_aim) * Radius, RingSize, place.HasValue ? 1 : .45f, 1, held);
        return place.HasValue ? (_aim - before).magnitude / Mathf.Max(Time.deltaTime, .001f) : null;
    }

    /// <summary>In radii of the planet, as the player sees it.</summary>
    private Vector2? AimedAt()
    {
        var middle = _planet.transform.position;
        _pointer.AimAt(middle, AimReach);
        if (IsReading || _pointer.Direction is not { } way)
            return null;

        // On a flat plate through the middle of the planet
        var (right, up, ahead) = Sides();
        var arm = _pointer.Origin + way * (Vector3.Dot(middle - _pointer.Origin, ahead) / Mathf.Max(.2f, Vector3.Dot(way, ahead))) - middle;
        var aim = new Vector2(Vector3.Dot(arm, right), Vector3.Dot(arm, up)) / Radius;
        if (_hasToFall && Mathf.Abs(aim.y) < SurelyHigh)
            aim = new Vector2(Mathf.Clamp(aim.x, -SurelyHigh, SurelyHigh), aim.y < 0 ? -SurelyHigh : SurelyHigh);
        return Vector2.ClampMagnitude(aim, FurthestAim);
    }

    /// <summary>From the middle of the planet to that place on the side of the player.</summary>
    private Vector3 DirectionOf(Vector2 aim)
    {
        var (right, up, ahead) = Sides();
        return right * aim.x + up * aim.y - ahead * Mathf.Sqrt(1 - aim.sqrMagnitude);
    }

    private (Vector3 Right, Vector3 Up, Vector3 Ahead) Sides()
    {
        var ahead = (_planet.transform.position - Eyes).normalized;
        var right = Vector3.Cross(Vector3.up, ahead).normalized;
        return (right, Vector3.Cross(ahead, right), ahead);
    }

    private IEnumerator Fly()
    {
        var root = _planet.transform.parent;
        var direction = DirectionOf(_aim);
        var hasSaid = false;
        // Its middle ends deep inside the planet. It hits a bit earlier, and from then on it goes slower
        var goal = root.InverseTransformPoint(_planet.transform.position + direction * (Radius * WorldEnds));
        var middle = _planet.transform.localPosition;
        var touching = Radius + _world.transform.lossyScale.x * .9f;
        var time = 0f;
        Vector3 place;
        do
        {
            yield return null;
            time += Time.deltaTime;
            var passed = time / FlyDuration;
            place = OnWay(goal, passed * Mathf.Lerp(.55f, 1, passed));
            PlaceWorld(place);
            if (!hasSaid && passed > DuckAt)
            {
                hasSaid = true;
                Remark(DuckMoment);
            }

            var near = Mathf.Clamp01(1 - (Vector3.Distance(place, middle) - touching) / Radius);
            ShowHeat(near * .5f);
            PlayerRig.Vibrate(LongestBuzz * Mathf.Clamp01(1 - (place.magnitude - 14) / 30), Time.deltaTime);
        } while (Vector3.Distance(place, middle) > touching && time < FlyDuration);

        _planet.Hit(direction, _aim);
        _bump.Play();
        _flash.transform.position = _planet.transform.position + direction * (Radius * 1.04f);
        _flashAge = 0;
        var from = place;
        for (time = 0; time < SinkDuration; time += Time.deltaTime)
        {
            var passed = time / SinkDuration;
            PlaceWorld(Vector3.Lerp(from, goal, 1 - (1 - passed) * (1 - passed)));
            ShowHeat(Mathf.Lerp(.5f, 1.1f, passed * 2));
            yield return null;
        }

        _world.enabled = false;
        _rumble.Stop();
    }

    private static Vector3 OnWay(Vector3 goal, float passed)
    {
        var left = 1 - passed;
        return WaitingPlace * (left * left * left) + OverPlayer * (3 * left * left * passed)
            + PastPlayer * (3 * left * passed * passed) + goal * (passed * passed * passed);
    }

    /// <param name="place">From the eyes</param>
    private void PlaceWorld(Vector3 place)
    {
        _world.transform.localPosition = place;
        // So far away nobody would hear it, so the sound comes from close by in that direction
        _rumble.transform.localPosition = place.normalized * RumbleDistance;
        _rumble.volume = _loudest * Mathf.Clamp01(NearestForRumble / place.magnitude);
    }

    private void ShowHeat(float heat)
    {
        _look.Clear();
        _look.SetFloat(Heat, heat);
        _look.SetVector(Ahead, (_planet.transform.localPosition - _world.transform.localPosition).normalized);
        _world.SetPropertyBlock(_look);
    }

    protected override void Update()
    {
        base.Update();
        if (_flashAge > FlashRise + FlashFade)
            return;

        _flashAge += Time.deltaTime;
        ShowFlash();
    }

    /// <summary>One time, and softly. A sharp flash is not nice in a headset.</summary>
    private void ShowFlash()
    {
        var fading = 1 - Mathf.Clamp01((_flashAge - FlashRise) / FlashFade);
        var strength = Mathf.SmoothStep(0, 1, _flashAge / FlashRise) * fading * fading;
        _flash.enabled = strength > .002f;
        _flash.transform.rotation = Quaternion.LookRotation(_flash.transform.position - Eyes);
        _look.Clear();
        _look.SetFloat(Strength, strength);
        _flash.SetPropertyBlock(_look);
        Shader.SetGlobalVector(PassingLight, _flashOnDeck * strength);
    }
}
