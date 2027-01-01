using UnityEngine;

/// <summary>
/// One thread of light behind everybody in the sky, because they all answered the same question. It begins at the first one that the
/// player met, goes from one to the next, and ends at the player.
/// </summary>
[DefaultExecutionOrder(190)]
public class SkyThreadView : MonoBehaviour
{
    private const int PartsBetween = 16;
    // In degrees
    private const float Width = .24f;
    private const float KnotSize = .62f;
    private const float HeadSize = 2.6f;
    private const float PulseSize = 1.9f;

    private const float LineLight = .3f;
    private const float KnotLight = .5f;
    private const float PulseLight = .8f;

    /// <summary>In parts of the way per second: the question goes along the thread once more.</summary>
    private const float PulseSpeed = 1.5f;
    /// <summary>The light on the thread is not everywhere the same, and this is how fast that changes.</summary>
    private const float ShimmerSpeed = .9f;

    [SerializeField]
    private StarPenView _pen;

    [SerializeField, Tooltip("From the first one to the player. The thread goes smoothly along all of these, further away than everybody")]
    private Transform[] _way;

    [SerializeField]
    private Color _ink = new(1, .93f, .78f);

    private float _goal;
    private float _speed;
    private float _reached;
    private float _pulse;

    /// <summary>The thread is complete, up to the player.</summary>
    public bool IsComplete => _reached >= End;

    private int End => _way.Length - 1;

    /// <param name="place">The number of who it goes to, in the way. The last one is the player</param>
    /// <param name="duration">In seconds</param>
    public void RunTo(int place, float duration)
    {
        _goal = place;
        _speed = (_goal - _reached) / duration;
    }

    /// <summary>To the player, who is at the end of it.</summary>
    public void RunToEnd(float duration) => RunTo(End, duration);

    private void LateUpdate()
    {
        _reached = Mathf.MoveTowards(_reached, _goal, _speed * Time.deltaTime);
        if (_reached <= 0)
            return;

        var parts = Mathf.CeilToInt(_reached * PartsBetween);
        var from = PlaceAt(0);
        for (var i = 1; i <= parts; i++)
        {
            var place = Mathf.Min((float)i / PartsBetween, _reached);
            var to = PlaceAt(place);
            var shimmer = 1 + .35f * Mathf.Sin(place * 5 - Time.time * ShimmerSpeed * 2 * Mathf.PI);
            _pen.Line(from, to, Width, _ink * (LineLight * shimmer));
            if (i % 2 == 0)
                _pen.Dot(to, KnotSize, _ink * (KnotLight * shimmer));
            from = to;
        }

        if (_reached < _goal)
            _pen.Dot(from, HeadSize, _ink);
        else if (IsComplete)
            DrawPulse();
    }

    private void DrawPulse()
    {
        _pulse = (_pulse + PulseSpeed * Time.deltaTime) % (End * 1.6f);
        if (_pulse < End)
            _pen.Dot(PlaceAt(_pulse), PulseSize, _ink * (PulseLight * Mathf.Clamp01(Mathf.Min(_pulse, End - _pulse) * 2)));
    }

    /// <summary>A smooth curve through all places.</summary>
    private Vector3 PlaceAt(float place)
    {
        var index = Mathf.Clamp((int)place, 0, End - 1);
        var part = place - index;
        var (before, from, to, after) = (At(index - 1), At(index), At(index + 1), At(index + 2));
        return .5f * (2 * from + (to - before) * part + (2 * before - 5 * from + 4 * to - after) * (part * part)
            + (3 * from - before - 3 * to + after) * (part * part * part));
    }

    private Vector3 At(int index) => _way[Mathf.Clamp(index, 0, End)].position;
}
