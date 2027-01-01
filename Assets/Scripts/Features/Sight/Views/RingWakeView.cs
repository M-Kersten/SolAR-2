using UnityEngine;

/// <summary>
/// The edge of a ring of Saturn beside a narrow gap, with a small moon in that gap. The moon pulls a wave through the ice, like a speedboat through water.
/// The player stays where they are: the ice streams past them, and the whole ring moves up, down and aside. X goes along the gap, the way everything goes
/// around Saturn, and Z goes across it, to the planet.
/// </summary>
public class RingWakeView : MonoBehaviour
{
    /// <summary>The same as in RingWaves.hlsl. Whatever streams along with the ice is back in its place after this many metres.</summary>
    private const float StreamLength = 600;

    // Of the moon: in degrees per second, in metres and in radians per second
    private const float MoonSpin = 2.4f;
    private const float MoonBob = .15f;
    private const float MoonBobSpeed = .4f;

    // The side of the wave that is as far away as the words in front of the player: from here to there. In metres
    private const float ShellFrom = .3f;
    private const float ShellTo = 1.1f;
    /// <summary>Words are wide, so their middle has to stay further out of the ice than their ends.</summary>
    private const float ShellAboveIce = .1f;

    /// <summary>In metres: so far apart are the two places that say how steep the ice is.</summary>
    private const float SlopeStep = .05f;

    private static readonly int WakeOfMoon = Shader.PropertyToID("_Wake");
    private static readonly int WakeHere = Shader.PropertyToID("_WakeHere");
    private static readonly int HandHere = Shader.PropertyToID("_HandHere");

    [SerializeField]
    private Transform _moon;

    [SerializeField, Tooltip("From the player to the edge of the gap, when the deck is at its place. In metres")]
    private float _edge = 6.5f;

    [SerializeField, Tooltip("From that edge to the middle of the moon. In metres")]
    private float _moonAcross = 14;

    [SerializeField, Tooltip("A thin box that nobody sees. The ice gets its shape on the graphics chip, so without this box the words of the robot hang in the wave")]
    private Collider _shell;

    private Vector3 _home;
    private float _stream;

    public Transform Moon => _moon;
    /// <summary>How far into the ring the player is, when the deck is at its place. In metres.</summary>
    public float DepthOfDeck => _edge;
    /// <summary>How far the ring is away from its place now, in the world.</summary>
    public Vector3 Moved => transform.position - transform.parent.TransformPoint(_home);
    public RingWake Wake { get; private set; }
    public RingTrack Track { get; private set; }

    private void Awake()
    {
        _home = transform.localPosition;
        Track = new RingTrack();
    }

    private void OnDestroy() => Track.Destroy();

    /// <summary>For every frame, before anything else asks where the ice is.</summary>
    public void Pull(RingWake wake)
    {
        Wake = wake;
        _moon.localPosition = new Vector3(wake.MoonAhead, MoonBob * Mathf.Sin(Time.time * MoonBobSpeed), _moonAcross + _edge);
        _moon.localRotation = Quaternion.Euler(0, MoonSpin * Time.time, 0);
        Shader.SetGlobalVector(WakeOfMoon, new Vector4(wake.MoonAhead, wake.Strength, wake.Curl, _stream));
    }

    /// <param name="speed">How fast the ice goes, in metres per second</param>
    public void Flow(float speed) => _stream = Mathf.Repeat(_stream + speed * Time.deltaTime, StreamLength);

    /// <summary>Moves the ring until the player is so far into it, and so high above it when it is flat.</summary>
    /// <param name="shadow">From 0 to 1: how dark the shadow of their board is</param>
    public void MoveUnder(float depth, float height, float shadow)
    {
        var away = Wake.PlaceOf(0, depth).x;
        transform.localPosition = _home + transform.localRotation * new Vector3(0, 0, away - Wake.PlaceOf(0, _edge).x) + Vector3.up * (-height - _home.y);
        Shader.SetGlobalVector(WakeHere, new Vector4(depth, shadow));
    }

    /// <summary>
    /// Whatever hangs in front of the player asks the physics how much room there is, and that knows nothing about the wave. So a box goes along with its side.
    /// </summary>
    /// <param name="player">Where they are, in the world</param>
    /// <param name="isNeeded">False when nobody surfs: from the deck the ice is far down</param>
    public void MoveShell(Vector3 player, bool isNeeded)
    {
        _shell.enabled = isNeeded;
        if (!isNeeded)
            return;

        HeightAbove(player + transform.forward * ShellFrom, out var near);
        HeightAbove(player + transform.forward * ShellTo, out var far);
        var up = Vector3.Cross(far - near, transform.right).normalized;
        _shell.transform.SetPositionAndRotation((near + far) / 2 + up * ShellAboveIce, Quaternion.LookRotation(far - near, up));
    }

    /// <summary>The board leaves a groove in the ice.</summary>
    public void DrawTrack(float depth) => Track.Draw(_stream, depth);

    /// <summary>And a hand draws a line in it.</summary>
    /// <param name="ice">Where the hand touches it, in the world</param>
    /// <param name="strength">From 0 to 1: how far the hand is in the ice</param>
    public void DrawHand(Vector3 ice, float strength)
    {
        var here = transform.InverseTransformPoint(ice);
        var depth = Wake.DepthOf(here.x, _edge - here.z);
        Track.DrawHand(_stream + here.x, depth, strength);
        Shader.SetGlobalVector(HandHere, new Vector4(here.x, depth, strength));
    }

    /// <summary>Nobody has a hand in it.</summary>
    public void LiftHand() => Shader.SetGlobalVector(HandHere, Vector4.zero);

    /// <summary>Where the ice is, in the world.</summary>
    /// <param name="along">The gap, from the player</param>
    /// <param name="depth">How far into the ring, away from the gap</param>
    public Vector3 PlaceOf(float along, float depth)
    {
        var place = Wake.PlaceOf(along, depth);
        return transform.TransformPoint(along, place.y, _edge - place.x);
    }

    /// <summary>How far something is from the ice, in metres. Below 0 it is in it. On the steep side of the wave that is less than how high it is above it.</summary>
    /// <param name="ice">The nearest ice, in the world</param>
    public float DistanceTo(Vector3 place, out Vector3 ice)
    {
        var height = HeightAbove(place, out var under);
        var here = transform.InverseTransformPoint(under);
        var slope = (PlaceOf(here.x, Wake.DepthOf(here.x, _edge - here.z) + SlopeStep) - under).normalized;
        ice = under + slope * Vector3.Dot(place - under, slope);
        return Vector3.Distance(place, ice) * Mathf.Sign(height);
    }

    /// <summary>How far something is above the ice, in metres. Below 0 it is in it.</summary>
    /// <param name="ice">The place of the ice under it, in the world</param>
    public float HeightAbove(Vector3 place, out Vector3 ice)
    {
        var here = transform.InverseTransformPoint(place);
        ice = PlaceOf(here.x, Wake.DepthOf(here.x, _edge - here.z));
        return place.y - ice.y;
    }
}
