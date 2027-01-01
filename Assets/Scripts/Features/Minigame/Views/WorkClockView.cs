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
    /// <summary>What the hand shows. It jumps with every tick, and shakes for a moment.</summary>
    private float _shownMinutes;
    private readonly Spring _jump = new(60, .35f);

    private void Awake() => Show(0);

    private void Update()
    {
        var minutes = _jump.Move(Vector3.right * _shownMinutes, Mathf.Min(Time.deltaTime, .05f)).x;
        _hand.localRotation = Quaternion.Euler(0, 0, FirstAngle + minutes * DegreesPerMinute);
    }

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
        _shownMinutes = minutes;
    }

    public void Rewind() => DOVirtual.Float(_minutes, 0, RewindDuration, Show).SetEase(Ease.InOutQuad).SetLink(gameObject);

    private void Show(float minutes)
    {
        _minutes = minutes;
        _shownMinutes = (int)minutes / MinutesPerTick * MinutesPerTick;
    }
}
