using System.Collections;
using UnityEngine;

/// <summary>
/// A school of fish that swims around lazily in front of the player. When it goes on a round, the fish come one after the
/// other, swim once around the deck, and join the school again. The shader moves each fish, so all of them together are as
/// light as one thing.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class FishSchoolView : MonoBehaviour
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

    /// <summary>The same one that lights up when the player points at the fish.</summary>
    private Material _skin;
    private Coroutine _round;
    private bool _goesAgain;
    private float _loudest;
    private float _moved;

    /// <summary>They are on their way around the deck.</summary>
    public bool IsAway => _round != null;

    private void Awake()
    {
        var fish = GetComponent<Renderer>();
        fish.localBounds = Water;
        _skin = fish.material;
        _loudest = _swimSound.volume;
    }

    /// <summary>Once, until the last one is back. When they are away already, they go again right after that.</summary>
    public void SwimAround()
    {
        if (IsAway)
            _goesAgain = true;
        else
            _round = StartCoroutine(Circle());
    }

    /// <summary>After a full round, each fish is where it was before it left. So nobody sees this.</summary>
    public void Regroup()
    {
        if (IsAway)
            StopCoroutine(_round);

        _round = null;
        _goesAgain = false;
        Swim(0, 0);
        _swimSound.Stop();
    }

    private IEnumerator Circle()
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

        var goesAgain = _goesAgain;
        _round = null;
        Regroup();
        if (goesAgain)
            SwimAround();
    }

    private void Swim(float turn, float speed)
    {
        _skin.SetFloat(Turn, turn);
        _skin.SetFloat(TurnSpeed, speed);
    }

    private void Update()
    {
        _moved += Time.deltaTime;
        _skin.SetFloat(Moved, _moved);
    }
}
