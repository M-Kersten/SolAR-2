using UnityEngine;

/// <summary>An old alarm clock. Its hands show the real time of the evening, and whirl when the time flies.</summary>
public class AlarmClockView : MonoBehaviour
{
    private const float MinutesInHour = 60;

    [SerializeField]
    private Transform _hourHand;

    [SerializeField]
    private Transform _minuteHand;

    [SerializeField, Tooltip("When the player lands, in minutes after noon")]
    private float _start = 6 * MinutesInHour + 40;

    /// <param name="minutes">After the player landed</param>
    public void Show(float minutes)
    {
        var time = _start + minutes;
        // The front is -Z, so for the player a positive turn is against the clock
        _hourHand.localRotation = Quaternion.Euler(0, 0, -time / MinutesInHour * 30);
        _minuteHand.localRotation = Quaternion.Euler(0, 0, -time % MinutesInHour * 6);
    }
}
