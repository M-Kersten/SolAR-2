using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The rope of somebody who hangs in the wind: from their belt through a ring on the rail, past the player, to a reel behind them that winds up what
/// they pull in. The player takes it with one hand or with both.
/// </summary>
[DefaultExecutionOrder(200)]
public class KiteRopeView : MonoBehaviour
{
    // In metres
    private const float Radius = .0085f;
    /// <summary>From the hollow of the hand to the rope.</summary>
    private const float Reach = .19f;
    /// <summary>A hand that the headset lost for a moment can come back somewhere else.</summary>
    private const float LongestPull = .25f;
    private const float DeepestSlack = .30f;
    private const float Tremble = .0045f;
    private const float WideWave = .045f;
    private const float DrumRadius = .0465f;

    // How hard a hand squeezes, from 0 to 1. Not the same, or it would let go and take it again all the time
    private const float Takes = .55f;
    private const float LetsGo = .32f;
    private const float FollowSpeed = 18;

    // Points on the rope: up to the ring, and between everything that holds it from there
    private const int OutsidePoints = 26;
    private const int InsidePoints = 7;
    private const int Sides = 8;

    [SerializeField, Tooltip("Around the one who hangs on it. It looks along Z")]
    private Transform _belt;

    [SerializeField, Tooltip("On the belt: where the rope is tied")]
    private Transform _knot;

    [SerializeField, Tooltip("The middle of the ring on the rail")]
    private Transform _ring;

    [SerializeField, Tooltip("What the rope is wound on. It turns around its X axis")]
    private Transform _drum;

    [SerializeField]
    private MeshFilter _rope;

    [SerializeField, Tooltip("When a hand takes it")]
    private AudioSource _gripSound;

    [SerializeField, Tooltip("While it runs through the ring")]
    private AudioSource _runSound;

    private readonly Vector3[] _points = new Vector3[OutsidePoints + 3 * InsidePoints];
    private readonly float[] _marks = new float[OutsidePoints + 3 * InsidePoints];
    private PlayerRig _playerRig;
    private RopeShape _shape;
    private Hand[] _hands;
    private Transform _wearer;
    private float _run;
    private float _loudestRun;

    /// <summary>The rope outside comes in so much faster than the hands move. A robot is light, and arms are short.</summary>
    public float Gain { get; set; } = 1;
    /// <summary>From 0 to 1: how loose it hangs outside.</summary>
    public float Slack { get; set; }
    /// <summary>From 0 to 1: how much the wind pulls at it.</summary>
    public float Wind { get; set; }
    public bool IsTied => _wearer != null;
    public bool IsHeld => _hands[0].Holds || _hands[1].Holds;
    /// <summary>In metres, in this frame: how far the hands pulled it towards the player.</summary>
    public float Pulled { get; private set; }
    /// <summary>A hand squeezed in this frame, but there was no rope there.</summary>
    public bool WasMissed { get; private set; }
    public Vector3 Ring => _ring.position;

    private Vector3 Winder => _drum.position + _drum.parent.up * DrumRadius;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _hands = new[] { new Hand(InteractorHandedness.Left), new Hand(InteractorHandedness.Right) };
        _shape = new RopeShape(_points.Length, Sides);
        _rope.sharedMesh = _shape.Mesh;
        _loudestRun = _runSound.volume;
        _runSound.volume = 0;
        _rope.gameObject.SetActive(false);
        _belt.gameObject.SetActive(false);
    }

    private void OnDisable() => _playerRig.HeldUp = null;

    private void OnDestroy()
    {
        Destroy(_shape.Mesh);
        // It hangs on the robot, and that travels on
        if (_belt != null)
            Destroy(_belt.gameObject);
    }

    /// <summary>Around somebody, until it is untied again.</summary>
    /// <param name="place">Seen from the wearer, in metres</param>
    public void Tie(Transform wearer, Vector3 place)
    {
        _wearer = wearer;
        // A bone of a model can have any size
        var size = wearer.lossyScale.x;
        _belt.SetParent(wearer, false);
        _belt.SetLocalPositionAndRotation(place / size, Quaternion.identity);
        _belt.localScale = Vector3.one / size;
        _belt.gameObject.SetActive(true);
        _rope.gameObject.SetActive(true);
        _runSound.Play();
    }

    public void Untie()
    {
        _wearer = null;
        _playerRig.HeldUp = null;
        _belt.gameObject.SetActive(false);
        _rope.gameObject.SetActive(false);
        _runSound.Stop();
        foreach (var hand in _hands)
            hand.Holds = false;
    }

    /// <summary>For every frame, by the one who wants to know how far the player pulls.</summary>
    /// <param name="isFree">False while their hands do something else, like turning a page</param>
    public void Read(bool isFree)
    {
        (Pulled, WasMissed) = (0, false);
        var along = (Winder - Ring).normalized;
        foreach (var hand in _hands)
        {
            var before = hand.Motion.Strength;
            hand.Motion.Read();
            var strength = hand.Motion.IsSeen && isFree ? hand.Motion.Strength : 0;
            var palm = hand.Motion.Palm.position;
            if (hand.Holds)
            {
                var place = Vector3.Dot(palm - Ring, along);
                var pull = place - hand.Place;
                hand.Place = place;
                if (strength < LetsGo)
                    hand.Holds = false;
                else if (pull is > 0 and < LongestPull)
                    Pulled = Mathf.Max(Pulled, pull);
            }
            else if (strength >= Takes && before < Takes)
            {
                Take(hand, palm, along);
            }

            hand.Share = Mathf.Lerp(hand.Share, hand.Holds ? 1 : 0, Smoothing.Step(FollowSpeed));
        }
    }

    private void Take(Hand hand, Vector3 palm, Vector3 along)
    {
        var length = Vector3.Distance(Winder, Ring);
        var place = Vector3.Dot(palm - Ring, along);
        var onRope = Ring + along * Mathf.Clamp(place, 0, length);
        if (_wearer == null || Vector3.Distance(palm, onRope) > Reach)
        {
            WasMissed = true;
            return;
        }

        hand.Holds = true;
        hand.Place = place;
        _gripSound.transform.position = palm;
        _gripSound.Play();
    }

    /// <summary>Only in the hands that hold it.</summary>
    public void Vibrate(float strength, float duration)
    {
        foreach (var hand in _hands)
        {
            var pointer = hand.Holds ? _playerRig.PointerOf(hand.Side) : null;
            if (pointer != null)
                pointer.Vibrate(strength, duration);
        }
    }

    /// <summary>After the robot and the hands have moved.</summary>
    private void LateUpdate()
    {
        if (_wearer == null)
            return;

        // Straight through the view of the player, so what the robot shouts has to hang in front of it
        _playerRig.HeldUp = (Ring, Winder);
        var from = _knot.position;
        var outside = Vector3.Distance(from, Ring);
        DrawOutside(from);
        DrawInside(outside / Gain);
        _shape.Draw(_points, _marks, Radius);

        // It is as loud as it runs fast
        var speed = Mathf.Abs(outside - _run) / Mathf.Max(Time.deltaTime, .001f);
        _drum.localRotation *= Quaternion.Euler((outside - _run) / Gain / DrumRadius * Mathf.Rad2Deg, 0, 0);
        _run = outside;
        _runSound.volume = Mathf.Lerp(_runSound.volume, _loudestRun * Mathf.Clamp01(speed / 3), Smoothing.Step(10));
    }

    private void DrawOutside(Vector3 from)
    {
        var way = Ring - from;
        var aside = Vector3.Cross(way, Vector3.up).normalized;
        for (var i = 0; i < OutsidePoints; i++)
        {
            var part = i / (OutsidePoints - 1f);
            var bow = Mathf.Sin(part * Mathf.PI);
            var wave = Mathf.Sin(part * 9 - Time.time * 6.3f) * WideWave * Mathf.Min(1, way.magnitude / 4) + Mathf.Sin(part * 41 + Time.time * 57) * Tremble;
            var hang = 4 * part * (1 - part) * DeepestSlack * Slack;
            Place(i, from + way * part + aside * (wave * bow * Wind) + Vector3.up * (wave * bow * Wind * .6f - hang), way.magnitude * part / Gain);
        }
    }

    /// <summary>From the ring to the reel, by way of the hands.</summary>
    /// <param name="mark">What is at the ring now, in metres along the rope</param>
    private void DrawInside(float mark)
    {
        var (one, other) = (_hands[0], _hands[1]);
        if (one.Place > other.Place)
            (one, other) = (other, one);
        var start = Ring;
        var number = OutsidePoints;
        foreach (var end in new[] { PlaceOf(one), PlaceOf(other), Winder })
        {
            var length = Vector3.Distance(start, end);
            var aside = Vector3.Cross(end - start, Vector3.up).normalized;
            for (var i = 1; i <= InsidePoints; i++)
            {
                var part = i / (float)InsidePoints;
                var tremble = Mathf.Sin(part * Mathf.PI) * Mathf.Sin(Time.time * 49 + number) * Tremble * .5f * Wind;
                Place(number++, Vector3.Lerp(start, end, part) + aside * tremble, mark + length * part);
            }

            mark += length;
            start = end;
        }
    }

    /// <summary>In the hand, or where the rope goes when nobody holds it there.</summary>
    private Vector3 PlaceOf(Hand hand)
    {
        var length = Vector3.Distance(Winder, Ring);
        var straight = Vector3.Lerp(Ring, Winder, Mathf.Clamp(hand.Place / length, .05f, .95f));
        return Vector3.Lerp(straight, hand.Motion.Palm.position, hand.Share);
    }

    private void Place(int number, Vector3 place, float mark)
    {
        _points[number] = _rope.transform.InverseTransformPoint(place);
        _marks[number] = mark;
    }

    private class Hand
    {
        public readonly InteractorHandedness Side;
        public readonly HandMotion Motion;
        public bool Holds;
        /// <summary>From the ring towards the reel, in metres.</summary>
        public float Place;
        /// <summary>From 0 to 1: how much the rope goes along with it.</summary>
        public float Share;

        public Hand(InteractorHandedness side)
        {
            Side = side;
            Motion = new HandMotion(side);
            Place = side == InteractorHandedness.Left ? .6f : .9f;
        }
    }
}
