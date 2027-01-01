using System.Collections;
using UnityEngine;

/// <summary>
/// The rocket of Sputnik 1. Four arms hold it by its waist, and when it gets lighter they fall back like the petals of a flower.
/// It climbs slowly at first, and high in the sky the four rockets at its sides are empty and fall off in a cross. After
/// <see cref="Ignite"/> it does all of that on its own. Everything is in the metres of the painting that it stands in.
/// </summary>
public class RocketView : MonoBehaviour
{
    // In seconds. The real one burned for much longer before it left. Its engines came up in steps too, and every step is louder
    private const float LiftOffAfter = 6.2f;
    private const float SmallFireDuration = .4f;
    private const float HalfFireAfter = 1.7f;
    private const float HalfFireDuration = .8f;
    private const float FullFireAfter = 3.8f;
    private const float FullFireDuration = 1;
    private const float ArmsBeforeLiftOff = .55f;
    private const float SidesOffAfter = 14.5f;
    private const float BurnsUntil = 27;
    private const float FadeDuration = 1.6f;

    // How strong the fire is, from 0 to 1
    private const float SmallFire = .2f;
    private const float HalfFire = .52f;
    private const float FireWithoutSides = .6f;
    private const float SidesDieDuration = .7f;

    // The arms and the mast fall back, in degrees and seconds
    private const float ArmAngle = 43;
    private const float ArmDuration = 1.7f;
    private const float MastAngle = 29;
    private const float MastDuration = 3.6f;

    // The four at its sides, in metres and degrees for every second
    private const float SideSpeed = 7.5f;
    private const float SideFallsBehind = 2.4f;
    private const float SideTumble = 21;
    private const float SideTumbleFaster = 9;
    private const float SidesGoneAfter = 7;

    private const float VelocityStep = .1f;

    [SerializeField, Tooltip("Zero is its lowest point. Everything that flies hangs on it")]
    private Transform _rocket;

    [SerializeField, Tooltip("The four at its sides. Zero is their top")]
    private Transform[] _sides;

    [SerializeField, Tooltip("Zero is where they turn, and their front points away from the rocket")]
    private Transform[] _arms;

    [SerializeField, Tooltip("With the cables and the hoses. The same as an arm")]
    private Transform _mast;

    [SerializeField, Tooltip("Where the rocket flies to in the end, in degrees to the right of straight ahead")]
    private float _heading = 51;

    [SerializeField]
    private AudioSource _armsSound;

    [SerializeField]
    private AudioSource _mastSound;

    private RocketPath _path;
    private Vector3 _start;
    private Vector3[] _sidePlaces;
    private Quaternion[] _sideTurns;
    private Quaternion[] _armTurns;
    private Quaternion _mastTurn;
    private bool _isBurning;
    private bool _areArmsOpen;

    /// <summary>In seconds after it left the ground. Below zero it still stands there.</summary>
    public float Time { get; private set; } = float.NegativeInfinity;
    public bool HasSides => HasSidesAt(Time);
    /// <summary>For how long the four at its sides are already on their own, in seconds.</summary>
    public float SidesOffFor => Time - SidesOffAfter;
    public Transform Rocket => _rocket;
    /// <summary>Where it stands on its pad.</summary>
    public Vector3 Rest => _start;
    public Transform[] Sides => _sides;
    /// <summary>In metres of the painting, for every second.</summary>
    public Vector3 Velocity => (_path.PlaceAt(Time) - _path.PlaceAt(Time - VelocityStep)) / VelocityStep;
    /// <summary>Its fire is out, or so far away that nobody sees it any more.</summary>
    public bool IsGone => Time > BurnsUntil + FadeDuration;

    private void Awake()
    {
        _path = new RocketPath(_heading);
        _start = _rocket.localPosition;
        _sidePlaces = System.Array.ConvertAll(_sides, side => side.localPosition);
        _sideTurns = System.Array.ConvertAll(_sides, side => side.localRotation);
        _armTurns = System.Array.ConvertAll(_arms, arm => arm.localRotation);
        _mastTurn = _mast.localRotation;
    }

    /// <summary>There is no way back.</summary>
    public void Ignite()
    {
        _isBurning = true;
        Time = -LiftOffAfter;
    }

    public void DropMast()
    {
        _mastSound.Play();
        StartCoroutine(Drop());
    }

    /// <summary>From 0 to 1: how strong the fire is.</summary>
    /// <param name="time">In seconds after it left the ground</param>
    public float FireAt(float time)
    {
        var burning = time + LiftOffAfter;
        if (burning <= 0)
            return 0;

        var start = SmallFire * Mathf.SmoothStep(0, 1, burning / SmallFireDuration);
        var half = Mathf.Lerp(start, HalfFire, Mathf.SmoothStep(0, 1, (burning - HalfFireAfter) / HalfFireDuration));
        var full = Mathf.Lerp(half, 1, Mathf.SmoothStep(0, 1, (burning - FullFireAfter) / FullFireDuration));
        var alone = Mathf.Lerp(full, FireWithoutSides, (time - SidesOffAfter) / SidesDieDuration);
        return alone * Mathf.SmoothStep(1, 0, (time - BurnsUntil) / FadeDuration);
    }

    /// <summary>The four at its sides are still there.</summary>
    /// <param name="time">In seconds after it left the ground</param>
    public bool HasSidesAt(float time) => time < SidesOffAfter;

    /// <summary>The place in the world where its fire comes out.</summary>
    /// <param name="time">In seconds after it left the ground</param>
    public Vector3 TailAt(float time) => _rocket.parent.TransformPoint(_start + _path.PlaceAt(time));

    private void Update()
    {
        if (!_isBurning)
            return;

        Time += UnityEngine.Time.deltaTime;
        _rocket.localPosition = _start + _path.PlaceAt(Time);
        _rocket.localRotation = Quaternion.FromToRotation(Vector3.up, _path.DirectionAt(Time));
        if (Time > -ArmsBeforeLiftOff && !_areArmsOpen)
            OpenArms();
        if (!HasSides)
            MoveSides(SidesOffFor);
    }

    private void OpenArms()
    {
        _areArmsOpen = true;
        _armsSound.Play();
        StartCoroutine(FallBack());
    }

    /// <summary>They fall faster and faster, and bounce a bit when they lie in their beds.</summary>
    private IEnumerator FallBack()
    {
        for (var time = 0f; time < ArmDuration; time += UnityEngine.Time.deltaTime)
        {
            Show(time / ArmDuration);
            yield return null;
        }

        Show(1);

        void Show(float passed)
        {
            for (var i = 0; i < _arms.Length; i++)
                _arms[i].localRotation = _armTurns[i] * Quaternion.Euler(ArmAngle * Bounce(passed), 0, 0);
        }
    }

    private IEnumerator Drop()
    {
        for (var time = 0f; time < MastDuration; time += UnityEngine.Time.deltaTime)
        {
            _mast.localRotation = _mastTurn * Quaternion.Euler(MastAngle * Bounce(time / MastDuration), 0, 0);
            yield return null;
        }

        _mast.localRotation = _mastTurn * Quaternion.Euler(MastAngle, 0, 0);
    }

    private static float Bounce(float passed)
    {
        const float landsAt = .82f;
        const float height = .05f;
        if (passed < landsAt)
            return Mathf.Pow(passed / landsAt, 2.4f);

        return 1 - height * Mathf.Sin((passed - landsAt) / (1 - landsAt) * Mathf.PI);
    }

    /// <summary>What is left in their tanks blows out at the top. So they swing away, and the rocket flies on without them.</summary>
    private void MoveSides(float time)
    {
        for (var i = 0; i < _sides.Length; i++)
        {
            var side = _sides[i];
            if (time > SidesGoneAfter)
            {
                side.gameObject.SetActive(false);
                continue;
            }

            var away = Vector3.ProjectOnPlane(_sidePlaces[i], Vector3.up).normalized;
            side.localPosition = _sidePlaces[i] + away * (SideSpeed * time) + Vector3.down * (SideFallsBehind * time * time);
            var tumble = (SideTumble + SideTumbleFaster * time) * time;
            side.localRotation = Quaternion.AngleAxis(tumble, Vector3.Cross(Vector3.up, away)) * _sideTurns[i];
        }
    }
}
