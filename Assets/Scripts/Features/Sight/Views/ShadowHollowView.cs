using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Ground that slowly turns into gas where the sun shines on it. The player makes a funny shadow, and then a hundred thousand years pass. Around the
/// shadow the ground is gone, and what was in the shadow is still there: a low hill with the shape of the player.
/// </summary>
public class ShadowHollowView : SightView
{
    // The last parts of the names of the lines, in the settings of the game
    private const string PoseMoment = "Pose";
    private const string WaitMoment = "Wait";
    private const string AsideMoment = "Aside";

    // In seconds
    /// <summary>The robot counts down in it: "one" is over at 3.5, and in Dutch at 3.3. Who hears that holds still for a moment, not for long.</summary>
    private const float PoseDuration = 3.7f;
    private const float GrowDuration = 9;
    private const float FillDuration = 1.4f;
    private const float LookTime = 1.5f;

    /// <summary>In the picture of the ground, in metres: how wide it is, and how long as the sun sees it.</summary>
    private static readonly Vector2 Sheet = new(3.2f, 2.4f);
    /// <summary>
    /// In metres, from the middle of what the picture can tell. Further away from the edge of the shadow it doesn't matter how
    /// far.
    /// </summary>
    private const float FurthestFromEdge = .125f;
    /// <summary>So the player doesn't notice the work.</summary>
    private const int RowsPerFrame = 16;
    private const float FreezeBuzz = .5f;
    private const float GrowBuzz = .12f;
    private const float GrainsPerSecond = 60;
    private const int TriesForGrain = 6;

    private static readonly int Grown = Shader.PropertyToID("_Grown");
    private static readonly int Shape = Shader.PropertyToID("_Shape");

    [SerializeField]
    private PlayerShadowView _shadow;

    [SerializeField]
    private Light _sun;

    [SerializeField, Tooltip("The ground that can sink. It has the same shape as the ground around it")]
    private Transform _ground;

    [SerializeField, Tooltip("Red: how far a point is inside the part that can sink. Green: when it starts. Blue: nothing yet. Alpha: lumps")]
    private Texture2D _patch;

    [SerializeField, Tooltip("Grains that lose their hold, jump up, and fall back in a clean curve")]
    private ParticleSystem _grains;

    private readonly List<(Vector2 From, Vector2 To, float Radius)> _parts = new();
    private Texture2D _shape;
    private Color32[] _pixels;
    private bool _isGrown;

    protected override void Awake()
    {
        base.Awake();
        _pixels = _patch.GetPixels32();
        for (var i = 0; i < _pixels.Length; i++)
            _pixels[i].b = byte.MaxValue;
        _shape = new Texture2D(_patch.width, _patch.height, TextureFormat.RGBA32, false, true) { wrapMode = TextureWrapMode.Clamp };
        Print();
        SkinOf(0).SetTexture(Shape, _shape);
        SkinOf(0).SetFloat(Grown, 0);
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        Destroy(_shape);
    }

    public override IEnumerator Show()
    {
        if (_isGrown)
            yield return Grow(1, 0, FillDuration);
        _isGrown = false;

        // He counts down, so nothing else may be in the middle of that
        yield return new WaitUntil(() => CanTalk);
        Remark(PoseMoment);
        yield return new WaitForSeconds(PoseDuration);
        PlayerRig.Vibrate(FreezeBuzz, .08f);
        yield return Freeze();
        Remark(WaitMoment);
        yield return new WaitForSeconds(LookTime);
        // From here on it stays, also when the player leaves before it is ready
        _isGrown = true;
        yield return Grow(0, 1, GrowDuration);
        yield return new WaitForSeconds(LookTime);
        Remark(AsideMoment);
    }

    public override void Restore()
    {
        base.Restore();
        _grains.Clear();
        SkinOf(0).SetFloat(Grown, _isGrown ? 1 : 0);
    }

    private IEnumerator Grow(float from, float to, float duration)
    {
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var passed = time / duration;
            SkinOf(0).SetFloat(Grown, Mathf.Lerp(from, to, passed));
            if (to > from)
                Shake(passed);
            yield return null;
        }

        SkinOf(0).SetFloat(Grown, to);
    }

    private void Shake(float passed)
    {
        PlayerRig.Vibrate(GrowBuzz * Mathf.Sin(passed * Mathf.PI), Time.deltaTime);
        if (Random.value > GrainsPerSecond * Mathf.Sin(passed * Mathf.PI) * Time.deltaTime)
            return;

        for (var i = 0; i < TriesForGrain; i++)
        {
            var (column, row) = (Random.Range(0, _shape.width), Random.Range(0, _shape.height));
            var pixel = _pixels[row * _shape.width + column];
            // Where the ground is just sinking, and not in the shadow
            if (pixel.r < 140 || pixel.b < 140 || Mathf.Abs(pixel.g / 255f - passed) > .2f)
                continue;

            _grains.Emit(new ParticleSystem.EmitParams { position = OnGround(column, row), applyShapeToPosition = true }, 1);
            return;
        }
    }

    /// <summary>Where a point of the picture is, in metres from the middle of the ground that can sink.</summary>
    private Vector3 OnGround(int column, int row)
    {
        var (aside, along, toSun) = Axes();
        var place = PlaceOf(column, row);
        // From a sheet that looks at the sun to flat ground
        var away = -Vector3.ProjectOnPlane(toSun, Vector3.up).normalized;
        return aside * place.x + away * (place.y / Vector3.Dot(away, along)) + Vector3.down * PaintedHeight;
    }

    /// <summary>From the eyes of the player to the ground, in the painting.</summary>
    private float PaintedHeight => ((PaintedSpot)Stop).PainterHeight;

    private Vector2 PlaceOf(int column, int row) => new(((column + .5f) / _shape.width - .5f) * Sheet.x, (row + .5f) / _shape.height * Sheet.y);

    /// <summary>
    /// What the sun sees as right and as up, and where it is, in the painting. A shadow doesn't change when it moves along the
    /// last one.
    /// </summary>
    private (Vector3 Aside, Vector3 Along, Vector3 ToSun) Axes()
    {
        var toSun = _ground.InverseTransformDirection(-_sun.transform.forward);
        var aside = Vector3.Cross(Vector3.up, toSun).normalized;
        return (aside, Vector3.Cross(toSun, aside), toSun);
    }

    /// <summary>
    /// Prints the shadow as it is now. For the sun every part of the player is a thick line, so it is easy to say how far a point on the ground is
    /// from its edge.
    /// </summary>
    private IEnumerator Freeze()
    {
        var (aside, along, _) = Axes();
        _parts.Clear();
        foreach (var (from, to, radius) in _shadow.Parts)
            _parts.Add((Flatten(from), Flatten(to), radius / _ground.lossyScale.x));

        for (var row = 0; row < _shape.height; row++)
        {
            FreezeRow(row);
            if (row % RowsPerFrame == RowsPerFrame - 1)
                yield return null;
        }

        Print();
        yield break;

        Vector2 Flatten(Vector3 place)
        {
            var painted = _ground.InverseTransformPoint(place) + Vector3.up * PaintedHeight;
            return new Vector2(Vector3.Dot(painted, aside), Vector3.Dot(painted, along));
        }
    }

    private void FreezeRow(int row)
    {
        for (var column = 0; column < _shape.width; column++)
        {
            ref var pixel = ref _pixels[row * _shape.width + column];
            // Out there the ground never sinks. The picture has a border of ones, because the graphics chip mixes every point with the next one
            if (pixel.r == 0)
                continue;

            var edge = DistanceToPlayer(PlaceOf(column, row)) / FurthestFromEdge;
            pixel.b = (byte)(Mathf.Clamp01(edge * .5f + .5f) * byte.MaxValue);
        }
    }

    /// <summary>In metres. Less than 0 is in the shadow.</summary>
    private float DistanceToPlayer(Vector2 place)
    {
        var nearest = float.MaxValue;
        foreach (var (from, to, radius) in _parts)
        {
            var line = to - from;
            var passed = Mathf.Clamp01(Vector2.Dot(place - from, line) / Mathf.Max(line.sqrMagnitude, 1e-5f));
            nearest = Mathf.Min(nearest, Vector2.Distance(place, from + line * passed) - radius);
        }

        return nearest;
    }

    private void Print()
    {
        _shape.SetPixels32(_pixels);
        _shape.Apply(false);
    }
}
