using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.XR.Hands;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The travel suit that the player wears in a photo. They never see it themselves: only the camera does. The headset knows
/// where their head and hands are, and the rest of the suit follows from that. The gloves are their own hands, so a photo
/// also shows how many fingers they hold up.
/// </summary>
[DefaultExecutionOrder(150)]
public class TravelSuitView : MonoBehaviour
{
    // The suit fits somebody with their eyes at this height. All sizes are in metres, for that size
    private const float EyeHeight = 1.36f;
    private const float NeckHeight = 1.17f;
    private const float Smallest = .72f;
    private const float Largest = 1.35f;
    /// <summary>From the eyes to where the helmet turns on the neck.</summary>
    private static readonly Vector3 Neck = new(0, -.19f, -.076f);

    // From the feet, for the right arm. The left one is mirrored
    private static readonly Vector3 Shoulder = new(.168f, 1.05f, -.004f);
    private static readonly Vector3 HangingHand = new(.115f, -.44f, .07f);
    private const float UpperArm = .235f;
    private const float Forearm = .225f;
    /// <summary>An arm is never quite straight.</summary>
    private const float LongestReach = .985f;
    // Where the elbow goes: outwards, down and a bit back
    private static readonly Vector3 Elbow = new(.55f, -.75f, -.35f);
    /// <summary>From the wrist to the place that the headset gives for a controller.</summary>
    private const float ControllerInHand = .09f;

    // The feet stay where they are when the player only leans
    private const float LooseFeet = .16f;
    private const float StepSpeed = 5;
    private const float TurnSpeed = 4;

    [SerializeField]
    private Transform _helmet;

    [SerializeField]
    private Transform _body;

    [SerializeField]
    private Sleeve _left;

    [SerializeField]
    private Sleeve _right;

    [SerializeField, Tooltip("On the hands that the headset sees, in a photo")]
    private Material _gloveSkin;

    private PlayerRig _playerRig;
    private Renderer[] _parts;
    private Vector3 _feet;
    private Quaternion _turn;
    private bool _isWorn;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _parts = GetComponentsInChildren<Renderer>(true);
        _left.Hand = FindHand(Handedness.Left);
        _right.Hand = FindHand(Handedness.Right);
        TakeOff();
    }

    private TrackedHand FindHand(Handedness side)
    {
        var mesh = _playerRig.GetComponentsInChildren<XRHandMeshController>(true)
            .FirstOrDefault(hand => hand.GetComponentInParent<XRHandTrackingEvents>(true).handedness == side);
        return mesh != null ? new TrackedHand(mesh, _gloveSkin) : null;
    }

    public void PutOn()
    {
        _isWorn = true;
        gameObject.SetActive(true);
        var eyes = _playerRig.Camera.transform;
        _feet = OnFloor(NeckOf(eyes, SizeOf(eyes)));
        _turn = Quaternion.LookRotation(_playerRig.FlatForward);
        Show(false);
    }

    public void TakeOff()
    {
        _isWorn = false;
        gameObject.SetActive(false);
    }

    /// <summary>The hands that the headset can see. Empty for a headset that can't do that.</summary>
    public IEnumerable<SkinnedMeshRenderer> Hands => new[] { _left, _right }.Select(sleeve => sleeve.Hand?.Skin).OfType<SkinnedMeshRenderer>();

    /// <summary>A hand that the headset sees. In the photo it wears a glove.</summary>
    public bool IsHand(Renderer thing) => _left.Hand?.Skin == thing || _right.Hand?.Skin == thing;

    /// <summary>Only for the camera, right before and after its picture.</summary>
    public void Show(bool isShown)
    {
        foreach (var part in _parts)
            part.forceRenderingOff = !isShown;

        _left.Hand?.Wear(isShown);
        _right.Hand?.Wear(isShown);
    }

    /// <summary>After the player has moved.</summary>
    private void LateUpdate()
    {
        if (!_isWorn)
            return;

        var eyes = _playerRig.Camera.transform;
        var size = SizeOf(eyes);
        var neck = NeckOf(eyes, size);
        _helmet.SetPositionAndRotation(eyes.position, eyes.rotation);
        _helmet.localScale = Vector3.one * size;

        var feet = OnFloor(neck);
        if (Vector3.Distance(feet, _feet) > LooseFeet)
            _feet = Vector3.Lerp(_feet, feet, Smoothing.Step(StepSpeed));
        _turn = Quaternion.Slerp(_turn, Quaternion.LookRotation(_playerRig.FlatForward), Smoothing.Step(TurnSpeed));

        // It leans along with the player
        var spine = neck - _feet;
        _body.SetPositionAndRotation(_feet, Quaternion.FromToRotation(Vector3.up, spine) * _turn);
        _body.localScale = new Vector3(size, spine.magnitude / NeckHeight, size);
        Move(_left, InteractorHandedness.Left, size);
        Move(_right, InteractorHandedness.Right, size);
    }

    private float SizeOf(Transform eyes)
    {
        return Mathf.Clamp((eyes.position.y - _playerRig.FloorHeight) / EyeHeight, Smallest, Largest);
    }

    private static Vector3 NeckOf(Transform eyes, float size) => eyes.position + eyes.rotation * (Neck * size);

    private Vector3 OnFloor(Vector3 place) => new(place.x, _playerRig.FloorHeight, place.z);

    // --- The arms ---

    private void Move(Sleeve sleeve, InteractorHandedness side, float size)
    {
        var aside = side == InteractorHandedness.Right ? 1 : -1;
        var shoulder = _body.TransformPoint(Mirrored(Shoulder, aside));
        var (wrist, turn, isGloveShown) = WristOf(sleeve, side, shoulder, aside, size);
        sleeve.Glove.gameObject.SetActive(isGloveShown);
        sleeve.Glove.SetPositionAndRotation(wrist, turn);
        sleeve.Glove.localScale = new Vector3(aside, 1, 1) * size;

        var reach = wrist - shoulder;
        var distance = Mathf.Max(reach.magnitude, .01f);
        // The arms of the player can be longer than those of the suit
        var stretch = Mathf.Max(1, distance / ((UpperArm + Forearm) * size * LongestReach));
        var upper = UpperArm * size * stretch;
        var lower = Forearm * size * stretch;
        var along = Mathf.Clamp((upper * upper + distance * distance - lower * lower) / (2 * distance), -upper, upper);
        var bend = Vector3.ProjectOnPlane(_body.rotation * Mirrored(Elbow, aside), reach).normalized;
        var elbow = shoulder + reach / distance * along + bend * Mathf.Sqrt(Mathf.Max(0, upper * upper - along * along));
        Place(sleeve.Upper, shoulder, elbow);
        Place(sleeve.Lower, elbow, wrist);

        void Place(Transform part, Vector3 from, Vector3 to)
        {
            part.SetPositionAndRotation(from, Quaternion.LookRotation(to - from, bend));
            part.localScale = new Vector3(size, size, size * stretch);
        }
    }

    /// <summary>
    /// Where the hand is: the one that the headset sees, or the controller. An arm that nobody knows about hangs down.
    /// </summary>
    private (Vector3 Place, Quaternion Turn, bool IsGloveShown) WristOf(Sleeve sleeve, InteractorHandedness side, Vector3 shoulder,
        float aside, float size)
    {
        if (sleeve.Hand is { IsSeen: true })
            return (sleeve.Hand.Wrist.position, sleeve.Hand.Wrist.rotation, false);

        var pointer = _playerRig.PointerOf(side);
        if (pointer != null)
        {
            var origin = pointer.HandOrigin();
            return (origin.position - origin.forward * (ControllerInHand * size), origin.rotation, true);
        }

        var down = _body.rotation * Mirrored(HangingHand, aside) * size;
        return (shoulder + down, Quaternion.LookRotation(down, _body.rotation * Vector3.right * aside), true);
    }

    private static Vector3 Mirrored(Vector3 place, float aside) => new(place.x * aside, place.y, place.z);

    /// <summary>One arm of the suit. Its parts are as long as they are from their joint to Z.</summary>
    [Serializable]
    private class Sleeve
    {
        public Transform Upper;
        public Transform Lower;
        [Tooltip("Of the right hand. For the left one it is mirrored")]
        public Transform Glove;

        /// <summary>Null when this headset can't see hands.</summary>
        public TrackedHand Hand { get; set; }
    }

    /// <summary>The model of a hand that the headset sees.</summary>
    private class TrackedHand
    {
        private readonly Material[] _bare;
        private readonly Material[] _gloves;

        public TrackedHand(XRHandMeshController mesh, Material glove)
        {
            Skin = mesh.handMeshRenderer;
            Wrist = mesh.GetComponentInParent<XRHandSkeletonDriver>(true).rootTransform;
            _bare = Skin.sharedMaterials;
            _gloves = Enumerable.Repeat(glove, _bare.Length).ToArray();
        }

        public Renderer Skin { get; }
        public Transform Wrist { get; }
        public bool IsSeen => Skin.enabled && Skin.gameObject.activeInHierarchy;

        public void Wear(bool isGlove) => Skin.sharedMaterials = isGlove ? _gloves : _bare;
    }
}
