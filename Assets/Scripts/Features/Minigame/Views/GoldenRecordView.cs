using UnityEngine;

/// <summary>
/// The golden record of Voyager. Most of the time it is on its chest. It can come to the player with its front to them, and
/// turn around, because on the back there is still room. A hand in front of it draws it along like a magnet, so it is always
/// right behind that hand and never goes through it.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class GoldenRecordView : MonoBehaviour
{
    /// <summary>In metres, and so is everything below that has no other unit.</summary>
    public const float Radius = .15f;
    private const float Back = .0025f;

    /// <summary>On the chest it is smaller. In front of the player it is as large as the real one.</summary>
    private const float SizeOnChest = .787f;

    // In seconds
    public const float FlightDuration = 1.5f;
    private const float TurnDuration = 1.3f;

    // From the eyes of the player
    private const float Distance = .52f;
    private const float Drop = .12f;

    private const float BehindHand = .03f;
    /// <summary>So far it goes along with a hand.</summary>
    private const float Leash = .25f;
    /// <summary>In degrees: so far it leans back when the hand does that.</summary>
    private const float MostLean = 40;
    private const float FollowSpeed = 11;
    private const float BackSpeed = 4;

    // When somebody taps it, it gives way 4 millimetres and leans back 1.5 degrees
    private const float TapSpeed = .1f;
    private const float LeanPerMetre = 375;

    private const float HalfTurn = 180;
    private const int Hands = 2;

    private static readonly int HandEnds = Shader.PropertyToID("_HandEnds");
    private static readonly int HandWidths = Shader.PropertyToID("_HandWidths");
    private static readonly int HandWrists = Shader.PropertyToID("_HandWrists");
    private static readonly int HandLooks = Shader.PropertyToID("_HandLooks");

    [SerializeField, Tooltip("On the chest of Voyager. The front of the record is on the side of -Z")]
    private Transform _holder;

    private readonly Vector4[] _ends = new Vector4[Hands * HandOutline.MostBones];
    private readonly Vector4[] _widths = new Vector4[Hands * HandOutline.MostBones];
    private readonly Vector4[] _wrists = new Vector4[Hands];
    private readonly Vector4[] _looks = new Vector4[Hands];
    private PlayerRig _playerRig;
    private Renderer _renderer;
    private MaterialPropertyBlock _look;
    private Flight _flight;
    /// <summary>How far it gives way, away from the player.</summary>
    private readonly Spring _give = new(14, .5f);
    private bool _isWithPlayer;
    /// <summary>In front of the player, when there is no hand.</summary>
    private Pose _home;
    private Pose _goal;
    private Pose _now;
    private float _speed;
    private bool _showsBack;
    /// <summary>From 0 to 1.</summary>
    private float _turned;

    public bool IsFlying => !_flight.IsOver;
    public bool IsTurning => _turned < 1 && _showsBack;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _renderer = GetComponent<Renderer>();
        _look = new MaterialPropertyBlock();
        _flight = new Flight(transform, FlightDuration);
    }

    // --- Where it is ---

    /// <summary>It flies from the chest of Voyager to the player, and stays between the two.</summary>
    public void ComeToPlayer()
    {
        var eyes = _playerRig.Camera.transform.position;
        var place = eyes + _playerRig.FlatDirectionTo(_holder.position) * Distance + Vector3.down * Drop;
        _home = _goal = _now = new Pose(place, Quaternion.LookRotation(place - eyes));
        _isWithPlayer = true;
        _showsBack = false;
        _turned = 0;
        _flight.Begin();
    }

    public void TurnAround() => _showsBack = true;

    /// <summary>A hand touches it.</summary>
    public void Tap() => _give.Push(Vector3.forward * TapSpeed);

    public void GoBack()
    {
        _isWithPlayer = false;
        _playerRig.InUse = null;
        _flight.Begin();
    }

    /// <summary>The player left in the middle of it. Nobody has drawn on it yet when they come back.</summary>
    public void Clear()
    {
        if (_isWithPlayer)
            _playerRig.InUse = null;
        _isWithPlayer = false;
        for (var i = 0; i < Hands; i++)
            Wipe(i);
    }

    /// <summary>For every frame in which there is a hand in front of it: it goes to that hand.</summary>
    /// <param name="joints">In the order of <see cref="HandJoints"/>, in the world</param>
    public void Follow(Vector3[] joints)
    {
        var middle = Vector3.zero;
        foreach (var joint in joints)
            middle += joint / joints.Length;

        var away = (middle - _playerRig.Camera.transform.position).normalized;
        var side = HandOutline.SideOf(joints);
        var ahead = Vector3.RotateTowards(away, Vector3.Dot(side, away) < 0 ? -side : side, MostLean * Mathf.Deg2Rad, 0);
        var furthest = 0f;
        foreach (var joint in joints)
            furthest = Mathf.Max(furthest, Vector3.Dot(joint - middle, ahead));

        var place = middle + ahead * (furthest + BehindHand);
        _goal = new Pose(_home.position + Vector3.ClampMagnitude(place - _home.position, Leash), Quaternion.LookRotation(ahead));
        _speed = FollowSpeed;
    }

    /// <summary>There is no hand any more.</summary>
    public void LetGo()
    {
        _goal = _home;
        _speed = BackSpeed;
    }

    /// <summary>In metres from the middle of the place where it waits for a hand.</summary>
    public float DistanceTo(Vector3 place) => Vector3.Distance(place, _home.position);

    private void LateUpdate()
    {
        if (!_isWithPlayer)
        {
            _flight.Move(_holder.position, _holder.rotation, SizeOnChest);
            return;
        }

        var step = Smoothing.Step(_speed);
        _now = new Pose(Vector3.Lerp(_now.position, _goal.position, step), Quaternion.Slerp(_now.rotation, _goal.rotation, step));
        _turned = Mathf.MoveTowards(_turned, _showsBack ? 1 : 0, Time.deltaTime / TurnDuration);
        var turn = Quaternion.AngleAxis(HalfTurn * Mathf.SmoothStep(0, 1, _turned), Vector3.up);
        var give = _give.Move(Vector3.zero, Time.deltaTime).z;
        var lean = Quaternion.Euler(-give * LeanPerMetre, 0, 0);
        _flight.Move(_now.position + _now.rotation * Vector3.forward * give, _now.rotation * lean * turn, 1);
        _playerRig.InUse = (_now.position, 2 * Radius * Vector2.one);
    }

    // --- Places on the back. For who looks at it: to the right and up, in metres from the middle ---

    /// <summary>What the player sees behind something: the place on the back where its shadow would be.</summary>
    public Vector2 PlaceBehind(Vector3 thing)
    {
        var eyes = _playerRig.Camera.transform.position;
        return PlaceAt(eyes, thing - eyes) ?? Vector2.zero;
    }

    /// <summary>Null for who looks or points the other way.</summary>
    public Vector2? PlaceAt(Vector3 origin, Vector3 direction)
    {
        var from = transform.InverseTransformPoint(origin);
        var along = transform.InverseTransformDirection(direction);
        if (from.z <= Back || along.z >= 0)
            return null;

        var place = from + along * ((Back - from.z) / along.z);
        return new Vector2(-place.x, place.y);
    }

    /// <summary>In the world.</summary>
    /// <param name="above">In metres from the gold</param>
    public Vector3 PointAt(Vector2 place, float above) => transform.TransformPoint(new Vector3(-place.x, place.y, Back + above));

    // --- What is drawn on it ---

    /// <param name="hand">There is room for two of them</param>
    /// <param name="chalk">From 0 to 1: how clear the line of chalk is</param>
    /// <param name="warmth">From 0 to 1: that line gets warmer</param>
    /// <param name="cut">How far the line is cut: 0 is at the wrist and 1 at the knuckles. Negative when it isn't cut</param>
    public void Draw(int hand, HandOutline outline, float chalk, float warmth, float cut)
    {
        outline.Write(_ends, _widths, hand * HandOutline.MostBones);
        _wrists[hand] = outline.Wrist;
        _looks[hand] = new Vector4(chalk, warmth, cut, outline.Bones);
        Show();
    }

    private void Wipe(int hand)
    {
        _looks[hand] = Vector4.zero;
        Show();
    }

    private void Show()
    {
        _look.SetVectorArray(HandEnds, _ends);
        _look.SetVectorArray(HandWidths, _widths);
        _look.SetVectorArray(HandWrists, _wrists);
        _look.SetVectorArray(HandLooks, _looks);
        _renderer.SetPropertyBlock(_look);
    }
}
