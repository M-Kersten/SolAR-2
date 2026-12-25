using System.Collections;
using UnityEngine;

/// <summary>
/// A school of fish that swims around lazily in front of the player. When the player points at it, the fish come one after
/// the other, swim once around the deck, and join the school again. The shader moves each fish, so all of them together are
/// as light as one thing.
/// </summary>
public class FishSchoolView : SightView
{
    private const float FullRound = 2 * Mathf.PI;
    /// <summary>How far the last fish is behind the first, in radians. The same as in the shader.</summary>
    private const float QueueLength = 4.4f;
    /// <summary>In radians per second.</summary>
    private const float CirclingSpeed = .72f;
    private const float SpeedUpDuration = 1.5f;
    private const float FadeDuration = 2;
    /// <summary>
    /// Everywhere that the fish swim, in metres. The shader puts them there, so without this Unity thinks that they are all in
    /// the middle of the deck, and doesn't draw them when the player looks at the sea.
    /// </summary>
    private static readonly Bounds Water = new(Vector3.up * 2, new Vector3(20, 8, 20));

    private static readonly int Moved = Shader.PropertyToID("_Moved");
    private static readonly int Turn = Shader.PropertyToID("_Turn");
    private static readonly int TurnSpeed = Shader.PropertyToID("_TurnSpeed");

    [SerializeField]
    private AudioSource _swimSound;

    private float _loudest;
    private float _moved;

    protected override void Awake()
    {
        base.Awake();
        _loudest = _swimSound.volume;
        GetComponent<Renderer>().localBounds = Water;
    }

    public override IEnumerator Show()
    {
        const float end = FullRound + QueueLength;
        _swimSound.Play();
        var time = 0f;
        for (var turn = 0f; turn < end; time += Time.deltaTime)
        {
            var speed = CirclingSpeed * Mathf.SmoothStep(.2f, 1, time / SpeedUpDuration);
            turn += speed * Time.deltaTime;
            Swim(turn, speed);
            _swimSound.volume = _loudest * Mathf.Clamp01(time / FadeDuration) * Mathf.Clamp01((end - turn) / CirclingSpeed / FadeDuration);
            yield return null;
        }

        Regroup();
    }

    public override void Restore()
    {
        base.Restore();
        Regroup();
    }

    /// <summary>After a full round, each fish is where it was before it left. So nobody sees this.</summary>
    private void Regroup()
    {
        Swim(0, 0);
        _swimSound.Stop();
    }

    private void Swim(float turn, float speed)
    {
        SkinOf(0).SetFloat(Turn, turn);
        SkinOf(0).SetFloat(TurnSpeed, speed);
    }

    protected override void Update()
    {
        base.Update();
        _moved += Time.deltaTime;
        SkinOf(0).SetFloat(Moved, _moved);
    }
}
