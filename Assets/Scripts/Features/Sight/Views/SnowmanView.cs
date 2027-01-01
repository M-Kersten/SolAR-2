using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// Snow of metal on top of a mountain. The player points at a small ball. It rolls around, gets bigger, and becomes a part of
/// a snowman. After three balls it is ready, with a face of nuts and bolts. It never melts, so it is still there the next time.
/// </summary>
public class SnowmanView : SightView
{
    // What the player can point at
    private const int TheBall = 0;
    private const int TheSnowman = 1;

    private const float RollDuration = 2.5f;
    private const float HopDuration = .55f;
    private const float HopHeight = .35f;
    // The ball goes around the snowman, in degrees and in metres
    private const float WayAround = 300;
    private const float FurthestAway = 1.35f;
    private const float NearestBy = .85f;
    private const float ReadySize = .34f;
    private const float AppearDuration = .4f;
    private const float RollBuzz = .10f;
    private const float LandBuzz = .55f;
    private const int GlitterCount = 26;

    private const float GreetDuration = 1.3f;
    private static readonly Vector3 GreetTurn = new(0, 0, 9);
    private static readonly Vector3 LandSquash = new(.10f, -.14f, .10f);

    /// <summary>For the painted ground, which gets darker right under a ball: its middle, and its radius in w.</summary>
    private static readonly int FirstBall = Shader.PropertyToID("_FirstBall");
    private static readonly int SecondBall = Shader.PropertyToID("_SecondBall");
    // How high the middle of the lowest ball of the snowman is, compared to its radius
    private const float MiddleOfBase = .79f;

    [SerializeField, Tooltip("Rolls over the ground. Its middle is its origin")]
    private Transform _ball;

    [SerializeField, Tooltip("When the ball is not there yet, how far from its middle to its edge, in metres")]
    private float _ballRadius = .36f;

    [SerializeField, Tooltip("From the ground up. The origin of each one is its underside")]
    private Transform[] _parts;

    [SerializeField, Tooltip("How big the ball is when it becomes that part")]
    private float[] _sizes = { 1, .73f, .5f };

    [SerializeField, Tooltip("Metal dust, where a ball lands")]
    private ParticleSystem _glitter;

    [SerializeField]
    private AudioSource _rollSound;

    [SerializeField]
    private AudioSource _landSound;

    [SerializeField]
    private AudioSource _greetSound;

    private Quaternion _turn;
    private int _built;

    public override bool IsFinished => _built == _parts.Length;

    protected override void Awake()
    {
        base.Awake();
        ShowSnowman();
    }

    private void OnDisable()
    {
        Shader.SetGlobalVector(FirstBall, Vector4.zero);
        Shader.SetGlobalVector(SecondBall, Vector4.zero);
    }

    protected override void Update()
    {
        base.Update();
        var lowest = _parts[0];
        Shade(FirstBall, lowest.gameObject.activeSelf, lowest.position + Vector3.up * (MiddleOfBase * _ballRadius), _ballRadius);
        Shade(SecondBall, _ball.gameObject.activeSelf, _ball.position, _ballRadius * _ball.localScale.y);
    }

    private static void Shade(int ball, bool isThere, Vector3 middle, float radius) =>
        Shader.SetGlobalVector(ball, isThere ? new Vector4(middle.x, middle.y, middle.z, radius) : Vector4.zero);

    public override IEnumerator Show()
    {
        if (Chosen == TheSnowman)
        {
            yield return Greet();
            yield break;
        }

        yield return Roll(_sizes[_built]);
        yield return HopOn(_parts[_built]);
        _built++;
        ShowSnowman();
        if (!IsFinished)
            _ball.DOScale(0, AppearDuration).From().SetEase(Ease.OutBack).SetLink(gameObject);
        yield return new WaitForSeconds(AppearDuration);
    }

    protected override bool CanChoose(int choice) => choice == (IsFinished ? TheSnowman : TheBall);

    /// <summary>A ball that was on its way lies where it started.</summary>
    public override void Restore()
    {
        base.Restore();
        _rollSound.Stop();
        ShowSnowman();
    }

    private void ShowSnowman()
    {
        for (var i = 0; i < _parts.Length; i++)
        {
            _parts[i].DOKill(true);
            _parts[i].gameObject.SetActive(i < _built);
        }

        _ball.DOKill();
        _ball.gameObject.SetActive(!IsFinished);
        _ball.localScale = Vector3.one * ReadySize;
        PlaceBall(0, ReadySize);
    }

    private IEnumerator Roll(float size)
    {
        _rollSound.Play();
        var last = PlaceBall(0, ReadySize);
        for (var time = 0f; time < RollDuration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / RollDuration);
            var grown = Mathf.Lerp(ReadySize, size, passed);
            _ball.localScale = Vector3.one * grown;
            var place = PlaceBall(passed, grown);
            var way = Vector3.ProjectOnPlane(place - last, Vector3.up);
            if (way.sqrMagnitude > 0)
                _ball.rotation = Quaternion.AngleAxis(way.magnitude / (_ballRadius * grown) * Mathf.Rad2Deg, Vector3.Cross(Vector3.up, way)) * _ball.rotation;
            last = place;
            PlayerRig.Vibrate(RollBuzz * passed, Time.deltaTime);
            yield return null;
        }

        _rollSound.Stop();
    }

    /// <summary>Where the ball is on its way around, from 0 to 1. It lies on the ground with its underside.</summary>
    private Vector3 PlaceBall(float passed, float size)
    {
        var outwards = Quaternion.AngleAxis(-WayAround * passed, Vector3.up) * Vector3.back;
        var place = Quaternion.AngleAxis(-38, Vector3.up) * outwards * Mathf.Lerp(FurthestAway, NearestBy, passed);
        _ball.localPosition = place + Vector3.up * (_ballRadius * size);
        return _ball.position;
    }

    private IEnumerator HopOn(Transform part)
    {
        var start = _ball.position;
        var end = part.position + Vector3.up * (_ballRadius * _ball.localScale.y);
        for (var time = 0f; time < HopDuration; time += Time.deltaTime)
        {
            var passed = time / HopDuration;
            _ball.position = Vector3.Lerp(start, end, passed) + Vector3.up * (HopHeight * Mathf.Sin(passed * Mathf.PI));
            yield return null;
        }

        _ball.gameObject.SetActive(false);
        part.gameObject.SetActive(true);
        part.DOPunchScale(LandSquash, .5f, 2, .4f).SetLink(gameObject);
        _glitter.transform.position = part.position;
        _glitter.Emit(GlitterCount);
        // The thud is .44 seconds into its clip
        _landSound.PlayFrom(.44f);
        PlayerRig.Vibrate(LandBuzz, .1f);
        yield return new WaitForSeconds(.3f);
    }

    /// <summary>A snowman who is ready says hello.</summary>
    private IEnumerator Greet()
    {
        _greetSound.Play();
        for (var i = 1; i < _parts.Length; i++)
            _parts[i].DOPunchRotation(GreetTurn * (i % 2 == 0 ? -1 : 1), GreetDuration, 3, .6f).SetLink(gameObject);
        yield return new WaitForSeconds(GreetDuration);
    }
}
