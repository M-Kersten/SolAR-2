using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The clock in the lid of the suitcase. It counts how long Venera 13 works on Venus. It never counts how long the player
/// takes.
/// </summary>
public class WorkClockView : MonoBehaviour
{
    // The face starts at the bottom left and ends at the bottom right, like the one in a car
    private const float FirstAngle = 150;
    private const float DegreesPerMinute = -300f / 130;
    private const int MinutesPerTick = 4;
    private const float RewindDuration = .5f;

    [SerializeField]
    private Transform _hand;

    [SerializeField]
    private AudioSource _tickSound;

    private float _minutes;

    private void Awake() => Show(0);

    public IEnumerator RunTo(float minutes, float duration)
    {
        var start = _minutes;
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var before = (int)_minutes / MinutesPerTick;
            Show(Mathf.Lerp(start, minutes, time / duration));
            if ((int)_minutes / MinutesPerTick != before)
                _tickSound.PlayOneShot(_tickSound.clip);
            yield return null;
        }

        Show(minutes);
    }

    public void Rewind() => DOVirtual.Float(_minutes, 0, RewindDuration, Show).SetEase(Ease.InOutQuad).SetLink(gameObject);

    private void Show(float minutes)
    {
        _minutes = minutes;
        _hand.localRotation = Quaternion.Euler(0, 0, FirstAngle + minutes * DegreesPerMinute);
    }
}
