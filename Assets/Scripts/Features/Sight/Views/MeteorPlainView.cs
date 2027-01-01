using System.Collections;
using UnityEngine;

/// <summary>
/// The floor of an old crater. Where the player points, a stone from space comes down. There is no air that slows it down or makes it glow, so
/// nobody sees it come: only a flash, dust that flies up in clean curves, and a new crater. A hole like that is what is left of MESSENGER.
/// </summary>
public class MeteorPlainView : SightView
{
    /// <summary>The last part of the name of a line, in the settings of the game.</summary>
    private const string FlashMoment = "Flash";

    // In seconds
    private const float ShortestWait = .7f;
    private const float LongestWait = 1.3f;
    /// <summary>The crater is there before the dust shows it.</summary>
    private const float BirthDuration = .3f;
    private const float FadeDuration = 1;
    private const float LookTime = 1;
    /// <summary>Not more flashes than one in so many seconds, so nobody gets dizzy.</summary>
    private const float RestTime = 2.6f;

    /// <summary>In metres.</summary>
    private const float Furthest = 400;
    private const float SmallestCrater = 1.9f;
    private const float LargestCrater = 3.4f;
    /// <summary>Further away than this a larger stone comes down. Otherwise nobody would see the crater they made.</summary>
    private const float CloseBy = 55;
    private const float LargestGrowth = 2.2f;
    // A crater of so many metres, from its middle to its edge, throws the dust as far as in the picture of it
    private const float CraterOfFan = 4.6f;
    private const float FanDuration = 6;
    private const float BuzzStrength = .75f;
    private const float BuzzDuration = .28f;

    private static readonly int Passed = Shader.PropertyToID("_Passed");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Shape = Shader.PropertyToID("_Shape");
    private static readonly int ToPainterX = Shader.PropertyToID("_ToPainterX");
    private static readonly int ToPainterY = Shader.PropertyToID("_ToPainterY");
    private static readonly int ToPainterZ = Shader.PropertyToID("_ToPainterZ");

    [SerializeField, Tooltip("The shape of the plain, only to find out where the player points. Its origin is where the eyes of the painter were")]
    private MeshCollider _plain;

    [SerializeField, Tooltip("Dust that flies up, with a flash. More of them, because they fly longer than the player waits")]
    private Renderer[] _fans;

    [SerializeField, Tooltip("New craters, still invisible. When all of them are used, the oldest one makes room")]
    private Renderer[] _craters;

    [SerializeField, Tooltip("Where a stone comes down when the player points past the plain")]
    private Transform _middle;

    private MaterialPropertyBlock _look;
    private float[] _fanTimes;
    private int _count;

    protected override void Awake()
    {
        base.Awake();
        _look = new MaterialPropertyBlock();
        _fanTimes = new float[_fans.Length];
        foreach (var crater in _craters)
            crater.enabled = false;
        ClearDust();
    }

    public override IEnumerator Show()
    {
        var (place, up) = FindSpot();
        var far = Vector3.Distance(place, _plain.transform.position);
        var size = Random.Range(SmallestCrater, LargestCrater) * Mathf.Clamp(far / CloseBy, 1, LargestGrowth);
        var crater = _craters[_count % _craters.Length];
        if (crater.enabled)
            yield return Fade(crater);
        yield return new WaitForSeconds(Random.Range(ShortestWait, LongestWait));

        // From here on this crater is used, also when the player leaves at once
        var number = _count++;
        Throw(number % _fans.Length, place, size);
        PlayerRig.Vibrate(BuzzStrength, BuzzDuration);
        yield return Grow(crater, place, up, size);
        yield return new WaitForSeconds(LookTime);
        if (number == 0)
            Remark(FlashMoment);
        yield return new WaitForSeconds(RestTime);
    }

    /// <summary>The craters stay. Nothing here wipes them out.</summary>
    public override void Restore()
    {
        base.Restore();
        ClearDust();
    }

    /// <summary>Where the hand points, or did when it was last seen.</summary>
    private (Vector3, Vector3) FindSpot()
    {
        var pointer = PlayerRig.PointerOf(ButtonOf(0).UsedBy);
        if (pointer != null)
        {
            var origin = pointer.BeamOrigin();
            if (_plain.Raycast(new Ray(origin.position, origin.forward), out var hit, Furthest))
                return (hit.point, hit.normal);
        }

        return (_middle.position, Vector3.up);
    }

    private IEnumerator Grow(Renderer crater, Vector3 place, Vector3 up, float size)
    {
        var turn = Quaternion.FromToRotation(Vector3.up, up);
        crater.transform.SetPositionAndRotation(place, turn);
        crater.enabled = true;
        var shape = Random.value;
        for (var time = Time.deltaTime; time < BirthDuration; time += Time.deltaTime)
        {
            crater.transform.localScale = Vector3.one * (size * Mathf.Sqrt(time / BirthDuration));
            ShowCrater(crater, 1, shape);
            yield return null;
        }

        crater.transform.localScale = Vector3.one * size;
        ShowCrater(crater, 1, shape);
    }

    private IEnumerator Fade(Renderer crater)
    {
        crater.GetPropertyBlock(_look);
        var shape = _look.GetFloat(Shape);
        for (var time = 0f; time < FadeDuration; time += Time.deltaTime)
        {
            ShowCrater(crater, 1 - time / FadeDuration, shape);
            yield return null;
        }

        crater.enabled = false;
    }

    /// <summary>The shadows on the plain are only paint, so a crater has to know where it is in the painting.</summary>
    private void ShowCrater(Renderer crater, float strength, float shape)
    {
        _look.Clear();
        _look.SetFloat(Strength, strength);
        _look.SetFloat(Shape, shape);
        var toPainter = _plain.transform.worldToLocalMatrix * crater.transform.localToWorldMatrix;
        _look.SetVector(ToPainterX, toPainter.GetRow(0));
        _look.SetVector(ToPainterY, toPainter.GetRow(1));
        _look.SetVector(ToPainterZ, toPainter.GetRow(2));
        crater.SetPropertyBlock(_look);
    }

    private void Throw(int fan, Vector3 place, float size)
    {
        _fans[fan].transform.position = place;
        _fans[fan].transform.localScale = Vector3.one * (size / CraterOfFan);
        _fanTimes[fan] = 0;
        ShowFan(fan);
        _fans[fan].enabled = true;
    }

    protected override void Update()
    {
        base.Update();
        for (var i = 0; i < _fans.Length; i++)
        {
            if (!_fans[i].enabled)
                continue;

            // Smaller curves take less time: everything falls equally fast
            _fanTimes[i] += Time.deltaTime / Mathf.Sqrt(_fans[i].transform.localScale.y);
            _fans[i].enabled = _fanTimes[i] < FanDuration;
            ShowFan(i);
        }
    }

    private void ShowFan(int fan)
    {
        _look.Clear();
        _look.SetFloat(Passed, _fanTimes[fan]);
        _fans[fan].SetPropertyBlock(_look);
    }

    private void ClearDust()
    {
        foreach (var fan in _fans)
            fan.enabled = false;
    }
}
