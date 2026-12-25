using UnityEngine;

/// <summary>The stars. They turn around the Pole Star, because the Earth turns: once in a day, against the clock.</summary>
public class TurningStarsView : MonoBehaviour
{
    private const float MinutesInDay = 1436;

    [SerializeField, Tooltip("Where the Pole Star is: degrees to the right of straight ahead, and above the horizon")]
    private Vector2 _pole = new(51, 45.7f);

    /// <param name="minutes">After the evening that is on the painting</param>
    public void Show(float minutes)
    {
        var pole = Quaternion.Euler(-_pole.y, _pole.x, 0) * Vector3.forward;
        transform.localRotation = Quaternion.AngleAxis(minutes / MinutesInDay * 360, pole);
    }
}
