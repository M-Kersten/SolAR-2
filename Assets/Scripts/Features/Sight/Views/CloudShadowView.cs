using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The shadow of the player and of the robot on clouds far away. In every frame this draws a small picture of what a lamp behind them sees of them, and
/// GiantSky.shader throws that on the clouds. The player is an astronaut there, with a round helmet and a thick suit, because somebody thin is scary when
/// they are that large. Their fingers are in it too, in thick gloves.
/// </summary>
[DefaultExecutionOrder(210)]
public class CloudShadowView : MonoBehaviour
{
    private const int PictureSize = 1024;
    /// <summary>So far from their middle a player reaches with their arms, in metres. The picture is not larger than that, or a lamp far away sees too little of them.</summary>
    private const float Reach = 1.35f;
    private const float Narrowest = .22f;
    private const float Widest = 1.6f;
    /// <summary>Of the edges, in points of the picture.</summary>
    private const float Smooth = 1.3f;
    /// <summary>The same number as in CloudShadow.shader.</summary>
    private const int MostParts = 80;
    private const int PassOfPlayer = 0;
    private const int PassOfRobot = 1;

    // The first ones in the list of the other shadow. After them each side has a leg, an upper arm and a forearm
    private const int Head = 0;
    private const int Body = 1;
    private const int Left = 2;
    private const int Right = 5;

    // How thick the suit is, from one end of a part to the other. In metres, for somebody with a head as large as this
    private const float UsualHead = .145f;
    // Parts have to be in each other further than their edges are soft, or a lighter line shows between them
    private static readonly Vector2 Helmet = new(.200f, .194f);
    private static readonly Vector2 Headset = new(.042f, .042f);
    private static readonly Vector2 Collar = new(.120f, .130f);
    private static readonly Vector2 Shoulder = new(.085f, .088f);
    private static readonly Vector2 Chest = new(.120f, .120f);
    private static readonly Vector2 Middle = new(.150f, .150f);
    private static readonly Vector2 Side = new(.100f, .108f);
    private static readonly Vector2 Backpack = new(.062f, .062f);
    private static readonly Vector2 Antenna = new(.010f, .008f);
    private static readonly Vector2 Knob = new(.027f, .027f);
    private static readonly Vector2 Thigh = new(.108f, .096f);
    private static readonly Vector2 Shin = new(.094f, .086f);
    private static readonly Vector2 Boot = new(.078f, .066f);
    private static readonly Vector2 UpperArm = new(.082f, .074f);
    private static readonly Vector2 Forearm = new(.074f, .062f);

    // Where those parts are, for the same somebody. Aside and up from the middle of the head, from the hips or from an ankle
    private static readonly Vector2 Crown = new(0, .035f);
    private static readonly Vector2 Chin = new(0, -.015f);
    private static readonly Vector2 HeadsetTop = new(.190f, .035f);
    private static readonly Vector2 HeadsetBottom = new(.190f, -.015f);
    private static readonly Vector2 Breast = new(.085f, .345f);
    private static readonly Vector2 Armpit = new(.100f, .300f);
    private static readonly Vector2 Hip = new(.085f, .010f);
    // The backpack is wider than they are, and higher than their shoulders. On its right corner is the antenna
    private static readonly Vector2 TopOfPack = new(.160f, .470f);
    private static readonly Vector2 BottomOfPack = new(.160f, .110f);
    private static readonly Vector2 TopOfAntenna = new(.236f, .800f);
    // Aside, up and ahead. With their feet apart there is light between those thick legs
    private static readonly Vector3 Ankle = new(.030f, .085f, 0);
    private static readonly Vector3 Toes = new(.050f, -.020f, .07f);
    private const float AboveNeck = .043f;
    private const float ThighAboveLeg = .05f;

    // An arm of somebody without a controller. The elbow goes outwards, down and a bit back
    private const float HalfArm = .24f;
    private static readonly Vector3 Elbow = new(.55f, -.75f, -.35f);

    // A suit is wider than who is in it, so its arms are further apart. Otherwise a hand that waves close to their face is lost behind the helmet. In
    // metres: for an arm that hangs, for a hand as high as their shoulders, and how far from their middle it has to be for that
    private const float ArmsApart = .035f;
    private const float HandsApart = .170f;
    private const float FromMiddle = .10f;

    // A bare hand, in a thick glove
    private const float Palm = .033f;
    private const float Finger = .0165f;

    // A hand that nobody knows about, or that hangs down with a controller in it. Aside and along the arm, from the wrist
    private static readonly Vector2 RelaxedKnuckles = new(0, .070f);
    private static readonly Vector2 RelaxedTips = new(-.014f, .150f);
    private static readonly Vector2 RelaxedThumb = new(0, .025f);
    private static readonly Vector2 RelaxedThumbTip = new(-.042f, .080f);
    private static readonly Vector2 RelaxedPalm = new(.050f, .046f);
    private static readonly Vector2 RelaxedFingers = new(.044f, .030f);
    private static readonly Vector2 ThickThumb = new(.024f, .020f);
    /// <summary>An arm hangs when it goes down more than this.</summary>
    private const float HangsBelow = -.55f;

    // A hand with a controller in it, from the index finger to the little one, and then the thumb. Aside and along the hand from its middle, in
    // degrees and in metres
    private static readonly Vector2[] Knuckles = { new(-.027f, .039f), new(-.009f, .044f), new(.009f, .044f), new(.026f, .040f), new(-.026f, -.012f) };
    private static readonly float[] FingerTurns = { -10, -1, 8, 18, -37 };
    private static readonly float[] FingerLengths = { .084f, .093f, .087f, .068f, .070f };
    private static readonly Vector2 ThickKnuckle = new(.036f, .022f);
    private const float ThickFinger = .0180f;
    private const float ThickTip = .0170f;
    /// <summary>Somebody who lifts a hand has their fingers up, although their arm leans forward.</summary>
    private const float FingersUp = 2.2f;
    private const float OpenSpread = 1.35f;
    private const float ClawSpread = .65f;

    private static readonly int Picture = Shader.PropertyToID("_GiantShadow");
    private static readonly int ToLamp = Shader.PropertyToID("_GiantToLamp");
    private static readonly int WideOfPicture = Shader.PropertyToID("_GiantWide");
    private static readonly int LampPlace = Shader.PropertyToID("_GiantLamp");
    private static readonly int LampLight = Shader.PropertyToID("_GiantLight");
    private static readonly int LampSize = Shader.PropertyToID("_GiantLampSize");
    private static readonly int From = Shader.PropertyToID("_GiantFrom");
    private static readonly int To = Shader.PropertyToID("_GiantTo");

    [SerializeField]
    private Material _skin;

    [SerializeField, Tooltip("Knows where the arms and legs of the player are")]
    private PlayerShadowView _player;

    private readonly Vector4[] _from = new Vector4[MostParts];
    private readonly Vector4[] _to = new Vector4[MostParts];
    private readonly Vector3[] _joints = new Vector3[HandJoints.Count];
    private PlayerRig _playerRig;
    private BotModel _botModel;
    private HandJoints _handJoints;
    private Dictionary<InteractorHandedness, HandGrip> _grips;
    private SkinnedMeshRenderer[] _robot;
    private RenderTexture _picture;
    private CommandBuffer _commands;
    private MaterialPropertyBlock _parts;
    private Mesh _corners;
    private int _count;
    private float _size;

    /// <summary>In the world. Whatever is between this and the clouds has a shadow.</summary>
    public Vector3 Lamp { get; set; }
    /// <summary>In metres. Lightning is a large lamp, so its shadows are softer.</summary>
    public float Size { get; set; } = .02f;
    /// <summary>How bright the lamp is on the clouds: red, green and blue, where 1 is a white wall in the sun.</summary>
    public Vector3 Light { get; set; }
    /// <summary>From 0 to 1: how much there is of the colors around the shadow of their head.</summary>
    public float Ring { get; set; }
    /// <summary>False while the robot holds the lamp, or it would be in its own light.</summary>
    public bool HasRobot { get; set; } = true;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _botModel = App.Get<BotModel>();
        _handJoints = new HandJoints();
        _grips = new[] { InteractorHandedness.Left, InteractorHandedness.Right }.ToDictionary(side => side, _ => new HandGrip());
        _picture = new RenderTexture(PictureSize, PictureSize, 0, RenderTextureFormat.R8, RenderTextureReadWrite.Linear) { name = "Shadow on the clouds", wrapMode = TextureWrapMode.Clamp };
        _commands = new CommandBuffer { name = "Shadow on the clouds" };
        _parts = new MaterialPropertyBlock();
        _corners = CornersOfParts();
        Shader.SetGlobalTexture(Picture, _picture);
        Shader.SetGlobalVector(LampLight, Vector4.zero);
    }

    private void OnDestroy()
    {
        Shader.SetGlobalVector(LampLight, Vector4.zero);
        Shader.SetGlobalTexture(Picture, Texture2D.blackTexture);
        _commands.Release();
        _picture.Release();
        Destroy(_picture);
        Destroy(_corners);
    }

    /// <summary>One square for every part. The shader puts it where the lamp sees that.</summary>
    private static Mesh CornersOfParts()
    {
        var corners = new List<Vector3>();
        var faces = new List<int>();
        for (var part = 0; part < MostParts; part++)
        {
            var first = corners.Count;
            corners.AddRange(new Vector3[] { new(-1, -1, part), new(1, -1, part), new(1, 1, part), new(-1, 1, part) });
            faces.AddRange(new[] { first, first + 1, first + 2, first, first + 2, first + 3 });
        }

        var mesh = new Mesh { name = "Parts of the player" };
        mesh.SetVertices(corners);
        mesh.SetTriangles(faces, 0);
        return mesh;
    }

    /// <summary>After the player, their hands and the robot have moved.</summary>
    private void LateUpdate()
    {
        Shader.SetGlobalVector(LampLight, new Vector4(Light.x, Light.y, Light.z, Ring));
        if (Light == Vector3.zero)
            return;

        var away = Vector3.Dot(_playerRig.Camera.transform.position - Lamp, transform.forward);
        Shader.SetGlobalFloat(WideOfPicture, Mathf.Clamp(Reach / Mathf.Max(away, .1f), Narrowest, Widest));
        Shader.SetGlobalVector(LampPlace, new Vector4(Lamp.x, Lamp.y, Lamp.z, Smooth / PictureSize));
        Shader.SetGlobalMatrix(ToLamp, Matrix4x4.TRS(Lamp, transform.rotation, Vector3.one).inverse);
        FindParts();
        Draw();
    }

    private void Draw()
    {
        _parts.SetVectorArray(From, _from);
        _parts.SetVectorArray(To, _to);
        _parts.SetFloat(LampSize, Size);
        _commands.Clear();
        _commands.SetRenderTarget(_picture);
        _commands.ClearRenderTarget(false, true, Color.clear);
        _commands.DrawMesh(_corners, Matrix4x4.identity, _skin, 0, PassOfPlayer, _parts);
        if (HasRobot)
            DrawRobot();

        Graphics.ExecuteCommandBuffer(_commands);
    }

    private void DrawRobot()
    {
        _robot ??= _botModel.Backpack.GetComponentInParent<RetrobotView>().GetComponentsInChildren<SkinnedMeshRenderer>();
        foreach (var part in _robot)
        {
            for (var i = 0; i < part.sharedMesh.subMeshCount; i++)
                _commands.DrawRenderer(part, _skin, i, PassOfRobot);
        }
    }

    // --- The player ---

    /// <summary>The other shadow is made of a few sticks, and that is enough on the ground. This one wears a suit.</summary>
    private void FindParts()
    {
        _count = 0;
        var parts = _player.Parts.ToArray();
        _size = parts[Head].Radius / UsualHead;
        AddHead(parts[Head].From, parts[Body].To + Vector3.up * (AboveNeck * _size));
        Add(parts[Body].To + Vector3.down * (.08f * _size), parts[Body].From + Vector3.up * (.03f * _size), Middle);
        Add(OnBody(parts, Breast, -1), OnBody(parts, Breast, 1), Chest);
        AddBackpack(parts);
        AddSide(parts, Left, InteractorHandedness.Left, -1);
        AddSide(parts, Right, InteractorHandedness.Right, 1);
        for (var i = _count; i < MostParts; i++)
            _from[i] = Vector4.zero;
    }

    private void AddHead(Vector3 middle, Vector3 neck)
    {
        var head = _playerRig.Camera.transform;
        Vector3 At(Vector2 place, int side = 0) => middle + (head.right * (place.x * side) + head.up * place.y) * _size;
        Add(At(Crown), At(Chin), Helmet);
        Add(At(HeadsetTop, -1), At(HeadsetBottom, -1), Headset);
        Add(At(HeadsetTop, 1), At(HeadsetBottom, 1), Headset);
        Add(At(Chin), neck, Collar);
    }

    private void AddBackpack((Vector3 From, Vector3 To, float Radius)[] parts)
    {
        Add(OnBody(parts, TopOfPack, -1), OnBody(parts, BottomOfPack, -1), Backpack);
        Add(OnBody(parts, TopOfPack, 1), OnBody(parts, BottomOfPack, 1), Backpack);
        Add(OnBody(parts, TopOfPack, -1), OnBody(parts, TopOfPack, 1), Backpack);
        var top = OnBody(parts, TopOfAntenna, 1);
        Add(OnBody(parts, TopOfPack, 1), top, Antenna);
        Add(top, top, Knob);
    }

    private void AddSide((Vector3 From, Vector3 To, float Radius)[] parts, int first, InteractorHandedness hand, int side)
    {
        var (leg, upperArm, forearm) = (parts[first], parts[first + 1], parts[first + 2]);
        Add(parts[Body].To + Vector3.up * (AboveNeck * _size), upperArm.From, Shoulder);
        Add(OnBody(parts, Armpit, side), OnBody(parts, Hip, side), Side);

        var thigh = leg.From + Vector3.up * (ThighAboveLeg * _size);
        var ankle = leg.To + Along(Ankle, side);
        var knee = (thigh + ankle) / 2;
        Add(thigh, knee, Thigh);
        Add(knee, ankle, Shin);
        Add(ankle, ankle + Along(Toes, side), Boot);

        if (_handJoints.TryRead(hand, _joints))
        {
            var apart = Apart(parts, _joints[0], side);
            for (var i = 0; i < _joints.Length; i++)
                _joints[i] += apart;
            AddArm(upperArm.From, _joints[0], side);
            AddFingers();
            return;
        }

        var aside = Apart(parts, forearm.To, side);
        var wrist = forearm.To + aside;
        var elbow = (upperArm.To + forearm.From) / 2 + aside * .7f;
        Add(upperArm.From, elbow, UpperArm);
        Add(elbow, wrist, Forearm);
        var hangs = (wrist - elbow).normalized.y < HangsBelow;
        var grip = _grips[hand];
        if (!grip.Read(hand) || hangs && grip.Strength < .5f)
            AddRelaxedHand(elbow, wrist, side);
        else
            AddClaw(grip, elbow, wrist, aside, side);
    }

    /// <summary>How far the suit moves a hand outwards.</summary>
    private Vector3 Apart((Vector3 From, Vector3 To, float Radius)[] parts, Vector3 hand, int side)
    {
        var (hips, neck) = (parts[Body].From, parts[Body].To);
        var lifted = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(hips.y, neck.y, hand.y));
        var isAside = Mathf.Clamp01(Vector3.Dot(hand - neck, transform.right * side) / (FromMiddle * _size));
        return transform.right * (side * _size * isAside * Mathf.Lerp(ArmsApart, HandsApart, lifted));
    }

    private Vector3 Along(Vector3 way, int side) => transform.rotation * new Vector3(way.x * side, way.y, way.z) * _size;

    /// <summary>Leaning over takes the ribs along, and the hips stay above the feet.</summary>
    private Vector3 OnBody((Vector3 From, Vector3 To, float Radius)[] parts, Vector2 place, int side)
    {
        var (hips, neck) = (parts[Body].From, parts[Body].To);
        var up = (neck - hips) / Mathf.Max((neck - hips).magnitude, .01f);
        return hips + (transform.right * (place.x * side) + up * place.y) * _size;
    }

    /// <summary>From the shoulder to a bare hand.</summary>
    private void AddArm(Vector3 shoulder, Vector3 wrist, int side)
    {
        var reach = wrist - shoulder;
        var distance = Mathf.Max(reach.magnitude, .01f);
        var half = Mathf.Max(HalfArm * _size, distance / 2);
        var bend = Vector3.ProjectOnPlane(transform.rotation * new Vector3(Elbow.x * side, Elbow.y, Elbow.z), reach).normalized;
        var elbow = shoulder + reach / 2 + bend * Mathf.Sqrt(Mathf.Max(0, half * half - distance * distance / 4));
        Add(shoulder, elbow, UpperArm);
        Add(elbow, wrist, Forearm);
    }

    /// <param name="thick">At both ends, for a player of the usual size</param>
    private void Add(Vector3 from, Vector3 to, Vector2 thick) => Add(from, to, thick.x * _size, thick.y * _size);

    private void Add(Vector3 from, Vector3 to, float thickFrom, float thickTo)
    {
        if (_count == MostParts)
            return;

        _from[_count] = new Vector4(from.x, from.y, from.z, thickFrom);
        _to[_count++] = new Vector4(to.x, to.y, to.z, thickTo);
    }

    private void AddFingers()
    {
        var wrist = _joints[0];
        // The wrist, and then four for each finger
        for (var first = 1; first < HandJoints.Count; first += 4)
        {
            Add(wrist, _joints[first], Palm, Palm);
            for (var i = first; i < first + 3; i++)
                Add(_joints[i], _joints[i + 1], Finger, Finger);
        }
    }

    private void AddRelaxedHand(Vector3 elbow, Vector3 wrist, int side)
    {
        var along = (wrist - elbow).normalized;
        var aside = Vector3.ProjectOnPlane(transform.right * side, along).normalized;
        Vector3 At(Vector2 place) => wrist + (aside * place.x + along * place.y) * _size;
        Add(wrist, At(RelaxedKnuckles), RelaxedPalm);
        Add(At(RelaxedKnuckles), At(RelaxedTips), RelaxedFingers);
        Add(At(RelaxedThumb), At(RelaxedThumbTip), ThickThumb);
    }

    /// <summary>For a controller. The fingers open and bend with its keys.</summary>
    private void AddClaw(HandGrip grip, Vector3 elbow, Vector3 wrist, Vector3 apart, int side)
    {
        var (palm, turn) = (grip.Palm.position + apart, grip.Palm.rotation);
        var along = (palm - elbow).normalized;
        var up = turn * Vector3.up;
        along = (along + up * (FingersUp * Mathf.Max(0, Vector3.Dot(up, along)))).normalized;
        var aside = Vector3.ProjectOnPlane(turn * Vector3.right * side, along).normalized;
        // Where they bend to: out of the hand
        var inward = Vector3.Cross(aside, along) * side;
        var spread = Mathf.Lerp(OpenSpread, ClawSpread, grip.Strength);
        Add(wrist, palm, new Vector2(Forearm.y, RelaxedPalm.x));
        for (var i = 0; i < Knuckles.Length; i++)
        {
            var angle = FingerTurns[i] * spread * Mathf.Deg2Rad;
            var way = along * Mathf.Cos(angle) + aside * Mathf.Sin(angle);
            var bent = (way * (1 - .55f * grip.Strength) + inward * (.25f + 1.3f * grip.Strength) - along * (.35f * grip.Strength)).normalized;
            var knuckle = palm + (aside * Knuckles[i].x + along * Knuckles[i].y) * _size;
            var middle = knuckle + way * (FingerLengths[i] * .55f * _size);
            var tip = middle + bent * (FingerLengths[i] * .5f * _size);
            Add(palm - along * (.01f * _size), knuckle, ThickKnuckle);
            Add(knuckle, middle, new Vector2(ThickFinger, ThickFinger));
            Add(middle, tip, new Vector2(ThickFinger, ThickTip));
        }
    }
}
