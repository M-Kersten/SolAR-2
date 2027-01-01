using UnityEngine;

/// <summary>
/// A ring of cloud that flies from the horn to who has to hear it, like the ring that somebody blows with smoke. So the player
/// sees where the sound goes, and that it takes a while.
/// </summary>
public class CloudRingView : MonoBehaviour
{
    private const int Puffs = 46;

    // In metres and seconds
    private const float Speed = 34;
    private const float ShortestFlight = .5f;
    private const float StartRadius = .055f;
    /// <summary>For every metre that it flies.</summary>
    private const float Growth = .062f;
    private const float SmallestPuff = .07f;
    private const float PuffGrowth = .034f;
    /// <summary>It goes on for a bit, past who hears it.</summary>
    private const float Further = 1.25f;
    private const float Unevenness = .09f;
    private const float LargestPuff = 1.6f;

    [SerializeField, Tooltip("Emits nothing by itself. A puff gets larger until it has the size that this gives it")]
    private ParticleSystem _puffs;

    [SerializeField]
    private Color _color = new(.93f, .97f, 1, .5f);

    /// <summary>Gives back how long it takes until it is there, in seconds.</summary>
    public float Blow(Vector3 from, Vector3 to)
    {
        var way = to - from;
        var duration = Mathf.Max(way.magnitude / Speed, ShortestFlight);
        var turn = Quaternion.LookRotation(way);
        var radius = StartRadius + Growth * way.magnitude;
        for (var i = 0; i < Puffs; i++)
        {
            var angle = (i + Random.value * .6f) / Puffs * 2 * Mathf.PI;
            var side = turn * new Vector3(Mathf.Cos(angle), Mathf.Sin(angle));
            var uneven = 1 + Random.Range(-Unevenness, Unevenness);
            _puffs.Emit(new ParticleSystem.EmitParams
            {
                position = from + side * StartRadius,
                velocity = way / duration + side * (uneven * (radius - StartRadius) / duration),
                startLifetime = duration * Further,
                startSize = (SmallestPuff + PuffGrowth * way.magnitude) * Random.Range(1, LargestPuff),
                rotation = Random.Range(0, 360),
                startColor = _color
            }, 1);
        }

        return duration;
    }
}
