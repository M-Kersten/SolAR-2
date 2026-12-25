using UnityEngine;

/// <summary>The blades of the fan that Venera 13 wears. They turn all the time, but on Venus that doesn't help.</summary>
public class FanBladesView : MonoBehaviour
{
    private const float DegreesPerSecond = 540;

    private void Update() => transform.Rotate(0, 0, DegreesPerSecond * Time.deltaTime);
}
