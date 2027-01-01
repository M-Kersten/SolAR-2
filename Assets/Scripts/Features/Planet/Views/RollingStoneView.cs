using UnityEngine;

/// <summary>
/// A stone that comes loose from the edge of a crater, a while after the player arrives. It rolls down in silence, because there is no
/// air, and then it lies there. Where it goes was worked out on the slope of the painting (mercury_roll.py), so it only follows that.
/// </summary>
public class RollingStoneView : MonoBehaviour
{
    /// <summary>Seconds between two places of the way</summary>
    private const float Step = .04f;

    // Before it goes, it rocks. In degrees, and how often in a second
    private const float WobbleDuration = 1.3f;
    private const float WobbleAngle = 7;
    private const float WobbleSpeed = 1.6f;

    private static readonly int Passed = Shader.PropertyToID("_Passed");

    [SerializeField, Tooltip("Seconds that the player has been here before it comes loose")]
    private float _delay = 15;

    [SerializeField, Tooltip("Metres")]
    private float _radius = .15f;

    [SerializeField, Tooltip("Where it is every .04 seconds, in the painting")]
    private Vector3[] _way;

    [SerializeField, Tooltip("The dust that it throws up. Off until it rolls")]
    private Renderer _dust;

    [SerializeField, Tooltip("The track that it leaves in the dust. Off until it rolls, and then it stays: there is no wind")]
    private Renderer _track;

    [SerializeField, Tooltip("Seconds after the start when the last dust has landed")]
    private float _dustDuration = 6;

    private MaterialPropertyBlock _block;
    private Quaternion _start;
    private float _time;

    private void Awake()
    {
        _block = new MaterialPropertyBlock();
        _start = transform.localRotation;
        _time = -_delay;
        transform.localPosition = _way[0];
        _dust.enabled = false;
        _track.enabled = false;
    }

    private void Update()
    {
        var before = _time;
        _time += Time.deltaTime;
        if (_time < 0)
        {
            Wobble();
            return;
        }

        var end = (_way.Length - 1) * Step;
        if (before < end)
            Roll(Mathf.Min(_time, end));

        _block.SetFloat(Passed, _time);
        _dust.enabled = _time < _dustDuration;
        _dust.SetPropertyBlock(_block);
        _track.enabled = true;
        _track.SetPropertyBlock(_block);
        if (_time > Mathf.Max(end, _dustDuration))
            enabled = false;
    }

    private void Wobble()
    {
        var progress = 1 + _time / WobbleDuration;
        if (progress <= 0)
            return;

        var angle = progress * WobbleAngle * Mathf.Sin(progress * WobbleDuration * WobbleSpeed * 2 * Mathf.PI);
        transform.localRotation = Quaternion.AngleAxis(angle, SideOf(_way[Mathf.Min(8, _way.Length - 1)] - _way[0])) * _start;
    }

    private void Roll(float time)
    {
        var place = time / Step;
        var index = Mathf.Min((int)place, _way.Length - 2);
        var goal = Vector3.Lerp(_way[index], _way[index + 1], place - index);
        var move = goal - transform.localPosition;
        transform.localPosition = goal;

        var side = SideOf(move);
        if (side == Vector3.zero)
            return;

        move.y = 0;
        transform.localRotation = Quaternion.AngleAxis(move.magnitude / _radius * Mathf.Rad2Deg, side) * transform.localRotation;
    }

    /// <summary>The line that it turns around when it goes in a direction</summary>
    private static Vector3 SideOf(Vector3 direction) => Vector3.Cross(Vector3.up, new Vector3(direction.x, 0, direction.z)).normalized;
}
