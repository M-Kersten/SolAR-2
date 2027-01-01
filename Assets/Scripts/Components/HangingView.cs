using UnityEngine;

/// <summary>An object that hangs from its own origin. After everything that moves its hook.</summary>
[DefaultExecutionOrder(20)]
public class HangingView : MonoBehaviour
{
    [SerializeField, Tooltip("From the hook to the middle of what hangs, in metres")]
    private float _length = .1f;

    [SerializeField, Tooltip("Per second. 5 settles in about a second")]
    private float _damping = 6;

    private Swing _swing;
    private Quaternion _rest;

    private void Awake()
    {
        _swing = new Swing(_length, _damping);
        _rest = transform.localRotation;
    }

    private void OnEnable() => _swing.Rest();

    /// <summary>In degrees per second.</summary>
    public void Push(float toPlayer, float sideways = 0) => _swing.Push(toPlayer, sideways);

    private void LateUpdate()
    {
        var rest = transform.parent != null ? transform.parent.rotation * _rest : _rest;
        transform.localRotation = _rest * _swing.Move(transform.position, rest, Time.deltaTime);
    }
}
