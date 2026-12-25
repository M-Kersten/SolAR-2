using System.Collections;
using UnityEngine;

/// <summary>The travel balloon comes up through the last clouds, and then the player sees how high they are.</summary>
public class BalloonRiseView : MonoBehaviour
{
    private const float HiddenTime = 1.6f;
    private const float OpeningTime = 4;

    [SerializeField]
    private CloudBankView _clouds;

    [SerializeField]
    private Color _lightClouds = Color.white;

    [SerializeField]
    private Color _darkClouds = Color.grey;

    [SerializeField, Tooltip("A loop. It is loudest in the clouds")]
    private AudioSource _wind;

    [SerializeField, Range(0, 1), Tooltip("What is left of the wind above the clouds")]
    private float _quietWind = .3f;

    private float _loudestWind;

    private void Awake() => _loudestWind = _wind.volume;

    /// <summary>Every time that the player gets here.</summary>
    private void OnEnable() => StartCoroutine(Rise());

    private IEnumerator Rise()
    {
        // The clouds may still have to wake up. It is dark, so nobody sees that they come one frame later
        yield return null;
        _clouds.SetColors(_lightClouds, _darkClouds);
        for (var time = 0f; time < HiddenTime + OpeningTime; time += Time.deltaTime)
        {
            Show(Mathf.SmoothStep(1, 0, (time - HiddenTime) / OpeningTime));
            yield return null;
        }

        Show(0);
    }

    private void Show(float cover)
    {
        _clouds.Sail(cover, Vector3.up, true);
        _wind.volume = _loudestWind * Mathf.Lerp(_quietWind, 1, cover);
    }
}
