using System;
using UnityEngine;

/// <summary>
/// Something in and around the kiosk that the guide likes to talk about, such as his posters. The player points at it, and he
/// tells. It is not a key: nothing happens to the journey.
/// </summary>
[RequireComponent(typeof(PropButton))]
public class KioskThingView : MonoBehaviour
{
    // In degrees per second
    private const float PushToPlayer = -14;
    private const float PushSideways = 9;

    [SerializeField]
    private DialogItem _line;

    [SerializeField, Tooltip("Swings when the player points it out. Empty when nothing hangs here")]
    private HangingView _hanging;

    private PropButton _target;

    public event Action OnPointedOut;

    public DialogItem Line => _line;

    private void Awake()
    {
        _target = GetComponent<PropButton>();
        _target.OnPressed += PointOut;
    }

    public void SetEnabled(bool isEnabled) => _target.SetEnabled(isEnabled);

    private void PointOut()
    {
        if (_hanging != null)
            _hanging.Push(PushToPlayer, PushSideways);
        OnPointedOut?.Invoke();
    }
}
