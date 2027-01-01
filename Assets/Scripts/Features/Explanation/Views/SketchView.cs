using System.Collections;
using UnityEngine;

/// <summary>
/// A drawing in the air that belongs to an explanation: thin lines with depth, that somebody draws while the player listens. It
/// has one step for every line. What has to move in it, moves.
/// </summary>
public abstract class SketchView : MonoBehaviour
{
    /// <summary>As large as all of them may be, in metres.</summary>
    public static readonly Vector3 Size = new(1.15f, .8f, .5f);

    // In seconds
    private const float FadeDuration = .3f;

    private static readonly int StepProperty = Shader.PropertyToID("_Step");
    private static readonly int StepTime = Shader.PropertyToID("_StepTime");
    private static readonly int Clock = Shader.PropertyToID("_Clock");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField]
    private Material _lineMaterial;

    [SerializeField]
    private Material _washMaterial;

    private SketchPen _pen;
    // Of its own, because another sketch can still fade
    private Material _lines;
    private Material _washes;
    private int _step;
    private float _inStep;
    private float _time;
    private float _strength = 1;
    private bool _isReady;
    private bool _isLeaving;

    /// <summary>The pen is on the paper now.</summary>
    public bool IsDrawing => _isReady && !_isLeaving && _inStep < _pen.EndOf(_step);

    private void Start() => StartCoroutine(Prepare());

    /// <summary>
    /// Draws all steps, and after that the player sees the one that it is at. It does a bit in every frame, or the picture would stop
    /// for a moment.
    /// </summary>
    private IEnumerator Prepare()
    {
        _lines = new Material(_lineMaterial);
        _washes = new Material(_washMaterial);
        _pen = new SketchPen(transform, _lines, _washes);
        // Nobody sees what is not ready
        _lines.SetFloat(Strength, 0);
        _washes.SetFloat(Strength, 0);
        yield return Draw(_pen);
        yield return _pen.Finish();
        _isReady = true;
        Show(0);
    }

    private void OnDestroy()
    {
        _pen?.Destroy();
        Destroy(_lines);
        Destroy(_washes);
    }

    public void GoTo(int step)
    {
        _step = step;
        _inStep = 0;
        if (_isReady)
            Show(0);
    }

    /// <summary>It fades, and then it is gone.</summary>
    public void Leave()
    {
        _isLeaving = true;
        if (!_isReady)
            Destroy(gameObject);
    }

    private void Update()
    {
        if (!_isReady)
            return;

        Show(Time.deltaTime);
        if (_strength <= 0)
            Destroy(gameObject);
    }

    /// <param name="passed">In seconds</param>
    private void Show(float passed)
    {
        _time += passed;
        _inStep += passed;
        if (_isLeaving)
            _strength -= passed / FadeDuration;

        Move(_step, _inStep, _time);
        foreach (var material in new[] { _lines, _washes })
        {
            material.SetFloat(StepProperty, _step);
            material.SetFloat(StepTime, _inStep);
            material.SetFloat(Clock, _time);
            material.SetFloat(Strength, Mathf.Clamp01(_strength));
        }
    }

    /// <summary>All steps, one after the other. It makes a pause where the rest can wait for the next frame.</summary>
    protected abstract IEnumerator Draw(SketchPen pen);

    /// <summary>In every frame, for what moves.</summary>
    /// <param name="inStep">How long this step already takes, in seconds</param>
    /// <param name="time">The same for the whole drawing</param>
    protected abstract void Move(int step, float inStep, float time);

    // --- For all drawings ---

    /// <summary>From 0 to 1 between two moments, and it starts and stops softly.</summary>
    protected static float Between(float time, float from, float to) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(from, to, time));

    protected static Vector3 At(float x, float y, float z = 0) => new(x, y, z);

    /// <summary>A straight line, seen from above it in a slant, so the player sees that something is round.</summary>
    protected static Quaternion Lying(float tilt) => Quaternion.Euler(90 - tilt, 0, 0);
}
