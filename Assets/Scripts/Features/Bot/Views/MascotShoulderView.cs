using UnityEngine;

/// <summary>
/// Keeps the rubber hose between the body and an arm of the mascot attached. Some clips move the arm away from the body.
/// The end of the hose goes with the arm, but only turns towards it, so the hose stretches and is not wrung out.
/// It sits on the Shoulder bone, its parent is the Socket bone in the body. Both are made in build_mascot.py.
/// </summary>
public class MascotShoulderView : MonoBehaviour
{
    [SerializeField] private Transform Arm;

    private Vector3 _restDirection;
    private Quaternion _restRotation;

    private void Awake()
    {
        _restDirection = transform.localPosition;
        _restRotation = transform.localRotation;
    }

    // After the Animator
    private void LateUpdate()
    {
        var socket = transform.parent;
        var direction = socket.InverseTransformPoint(Arm.position);
        transform.localPosition = direction;
        transform.localRotation = Quaternion.FromToRotation(_restDirection, direction) * _restRotation;
    }
}
