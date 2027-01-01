using UnityEngine;

/// <summary>The blades of the fan that Venera 13 wears. They turn all the time, but on Venus that doesn't help.</summary>
public class FanBladesView : MonoBehaviour
{
    private const float DegreesPerSecond = 540;
    /// <summary>In seconds. In that thick air it takes a while.</summary>
    private const float StartDuration = 1.2f;

    private float _speed;

    private void OnEnable() => _speed = 0;

    private void Update()
    {
        _speed = Mathf.MoveTowards(_speed, DegreesPerSecond, DegreesPerSecond / StartDuration * Time.deltaTime);
        transform.Rotate(0, 0, _speed * Time.deltaTime);
    }
}
