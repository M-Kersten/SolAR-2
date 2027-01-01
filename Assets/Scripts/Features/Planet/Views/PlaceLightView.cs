using UnityEngine;

/// <summary>The light from all sides in a place that is not a painting, for everybody who is there.</summary>
public class PlaceLightView : MonoBehaviour
{
    [SerializeField]
    private PlaceLight _light;

    [SerializeField, Tooltip("Only for a place where evening falls")]
    private PlaceLight _evening;

    private float _passed;

    private void OnEnable() => Shine();

    private void OnDisable() => PlaceLight.TurnOff();

    /// <summary>Evening falls.</summary>
    /// <param name="passed">0 = by day, 1 = in the evening</param>
    public void ShowEvening(float passed)
    {
        _passed = passed;
        if (isActiveAndEnabled)
            Shine();
    }

    private void Shine() => PlaceLight.Lerp(_light, _evening, _passed).Shine(transform.rotation);
}
