using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The shadow of the player on the ground. They don't see themselves, but on a planet with a low sun they see their long shadow move when
/// they lean or lift an arm, so they really stand there. A few simple shapes are enough for that, and only the sun sees those.
/// </summary>
[DefaultExecutionOrder(150)]
public class PlayerShadowView : MonoBehaviour
{
    // The shapes fit somebody with their eyes at this height. All sizes are in metres, for that size
    private const float EyeHeight = 1.36f;
    private const float Smallest = .72f;
    private const float Largest = 1.35f;
    private const float HipHeight = .68f;
    /// <summary>From the eyes, in the direction of the head.</summary>
    private static readonly Vector3 MiddleOfHead = new(0, .01f, -.07f);
    private static readonly Vector3 Neck = new(0, -.19f, -.08f);

    // For the right side. The left side is mirrored
    private const float ShoulderAside = .165f;
    private const float ShoulderBelowNeck = .06f;
    private const float FootAside = .10f;
    private const float UpperArm = .24f;
    private const float Forearm = .24f;
    // An arm that nobody knows about hangs down, and an elbow goes outwards and down
    private static readonly Vector3 HangingHand = new(.09f, -.44f, .06f);
    private static readonly Vector3 Elbow = new(.55f, -.75f, -.35f);

    // How thick everything is
    private const float Head = .29f;
    private const float Body = .32f;
    private const float Leg = .15f;
    private const float Arm = .10f;

    private const float TurnSpeed = 4;
    /// <summary>Half the height of a capsule of Unity, when its scale is 1.</summary>
    private const float CapsuleHalf = 1;

    [SerializeField]
    private Transform _head;

    [SerializeField]
    private Transform _body;

    [SerializeField]
    private Limbs _left;

    [SerializeField]
    private Limbs _right;

    private PlayerRig _playerRig;
    private Quaternion _turn;

    /// <summary>
    /// Everything that the shadow is made of now, in the world. Each part is as thick as its radius around the line between two places. The head
    /// is a ball, so for that these are the same place.
    /// </summary>
    public IEnumerable<(Vector3 From, Vector3 To, float Radius)> Parts
    {
        get
        {
            yield return (_head.position, _head.position, _head.lossyScale.x / 2);
            yield return LineOf(_body);
            foreach (var limbs in new[] { _left, _right })
            {
                yield return LineOf(limbs.Leg);
                yield return LineOf(limbs.UpperArm);
                yield return LineOf(limbs.Forearm);
            }
        }
    }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _turn = Quaternion.LookRotation(_playerRig.FlatForward);
    }

    /// <summary>After the player has moved.</summary>
    private void LateUpdate()
    {
        var eyes = _playerRig.Camera.transform;
        var floor = _playerRig.FloorHeight;
        var size = Mathf.Clamp((eyes.position.y - floor) / EyeHeight, Smallest, Largest);
        // The body turns later than the head
        _turn = Quaternion.Slerp(_turn, Quaternion.LookRotation(_playerRig.FlatForward), Smoothing.Step(TurnSpeed));

        _head.SetPositionAndRotation(eyes.position + eyes.rotation * (MiddleOfHead * size), eyes.rotation);
        _head.localScale = Vector3.one * (Head * size);

        var neck = eyes.position + eyes.rotation * (Neck * size);
        var hips = new Vector3(neck.x, floor + Mathf.Min(HipHeight * size, (neck.y - floor) * .6f), neck.z);
        Stretch(_body, hips, neck, Body * size);
        Move(_left, InteractorHandedness.Left, -1, hips, neck, floor, size);
        Move(_right, InteractorHandedness.Right, 1, hips, neck, floor, size);
    }

    private void Move(Limbs limbs, InteractorHandedness side, float aside, Vector3 hips, Vector3 neck, float floor, float size)
    {
        var right = _turn * Vector3.right * (aside * size);
        Stretch(limbs.Leg, hips + right * (FootAside * .8f), new Vector3(hips.x, floor, hips.z) + right * FootAside, Leg * size);

        var shoulder = neck + right * ShoulderAside + Vector3.down * (ShoulderBelowNeck * size);
        var pointer = _playerRig.PointerOf(side);
        var hand = pointer != null ? pointer.HandOrigin().position : shoulder + _turn * Mirrored(HangingHand, aside) * size;

        var reach = hand - shoulder;
        var distance = Mathf.Max(reach.magnitude, .01f);
        // The arms of the player can be longer than these
        var stretch = Mathf.Max(1, distance / ((UpperArm + Forearm) * size));
        var upper = UpperArm * size * stretch;
        var lower = Forearm * size * stretch;
        var along = Mathf.Clamp((upper * upper + distance * distance - lower * lower) / (2 * distance), -upper, upper);
        var bend = Vector3.ProjectOnPlane(_turn * Mirrored(Elbow, aside), reach).normalized;
        var elbow = shoulder + reach / distance * along + bend * Mathf.Sqrt(Mathf.Max(0, upper * upper - along * along));
        Stretch(limbs.UpperArm, shoulder, elbow, Arm * size);
        Stretch(limbs.Forearm, elbow, hand, Arm * size);
    }

    private static (Vector3, Vector3, float) LineOf(Transform capsule)
    {
        var radius = capsule.lossyScale.x / 2;
        var half = capsule.up * Mathf.Max(0, capsule.lossyScale.y * CapsuleHalf - radius);
        return (capsule.position - half, capsule.position + half, radius);
    }

    private static Vector3 Mirrored(Vector3 place, float aside) => new(place.x * aside, place.y, place.z);

    /// <summary>Puts a capsule between two places.</summary>
    private static void Stretch(Transform part, Vector3 from, Vector3 to, float thick)
    {
        var way = to - from;
        part.SetPositionAndRotation((from + to) / 2, Quaternion.FromToRotation(Vector3.up, way));
        part.localScale = new Vector3(thick, (way.magnitude + thick * .7f) / 2 / CapsuleHalf, thick);
    }

    /// <summary>One side of the player.</summary>
    [Serializable]
    private class Limbs
    {
        public Transform Leg;
        public Transform UpperArm;
        public Transform Forearm;
    }
}
