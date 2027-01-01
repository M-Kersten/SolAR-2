using UnityEngine;

/// <summary>An old alarm clock. Its hands show the real time of the evening, and whirl when the time flies.</summary>
public class AlarmClockView : MonoBehaviour
{
    private const float MinutesInHour = 60;
    // When the time flies it rattles on its feet
    private const float RattleAngle = 2.2f;
    private const float RattleSpeed = 47;
    private const float HopHeight = .003f;
    private const float HopSpeed = 31;

    [SerializeField]
    private Transform _hourHand;

    [SerializeField]
    private Transform _minuteHand;

    [SerializeField, Tooltip("When the player lands, in minutes after noon")]
    private float _start = 6 * MinutesInHour + 40;

    private Vector3 _place;
    private Quaternion _turn;

    private void Awake() => transform.GetLocalPositionAndRotation(out _place, out _turn);

    /// <param name="strength">From 0 to 1. At 0 it stands still again</param>
    public void Rattle(float strength)
    {
        var hop = HopHeight * strength * Mathf.Abs(Mathf.Sin(Time.time * HopSpeed));
        transform.localPosition = _place + Vector3.up * hop;
        transform.localRotation = _turn * Quaternion.Euler(0, 0, RattleAngle * strength * Mathf.Sin(Time.time * RattleSpeed));
    }

    /// <param name="minutes">After the player landed</param>
    public void Show(float minutes)
    {
        var time = _start + minutes;
        // The front is -Z, so for the player a positive turn is against the clock
        _hourHand.localRotation = Quaternion.Euler(0, 0, -time / MinutesInHour * 30);
        _minuteHand.localRotation = Quaternion.Euler(0, 0, -time % MinutesInHour * 6);
    }
}
