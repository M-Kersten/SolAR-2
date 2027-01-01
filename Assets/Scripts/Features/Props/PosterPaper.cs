using DG.Tweening;
using UnityEngine;

/// <summary>
/// The paper of a travel poster. It falls open from its rod: the bar at the bottom goes along, and the roll at the top gets
/// thinner. The knock at the end runs through the paper as a ripple.
/// </summary>
public class PosterPaper
{
    /// <summary>As much paper as goes around the roll at the end, in metres.</summary>
    private const float Shortest = .012f;
    private const float EmptyRoll = .5f;

    /// <summary>As long as the paper needs to fall this far.</summary>
    public const float FallDuration = .33f;
    /// <summary>Somebody pulls it down a bit, and then the spring in the rod takes it up.</summary>
    public const float RollUpDuration = PullDuration + .22f;
    private const float PullDuration = .06f;
    private const float PullLength = .012f;

    // The ripple goes down, and dies out. In metres and seconds. The shader has the same wave
    private const float RippleDuration = 1.1f;
    private const float RippleHeight = .009f;
    private const float RippleFade = 3.5f;
    private const float RippleStart = 9;
    private const float RippleSpeed = 2.2f;
    private const float WavesOnPaper = 1.3f;
    /// <summary>The bar is heavy, so there the wave is lower.</summary>
    private const float RippleAtBar = .6f;

    private static readonly int BaseMap = Shader.PropertyToID("_BaseMap");
    private static readonly int DarkInk = Shader.PropertyToID("_DarkInk");
    private static readonly int HeightProperty = Shader.PropertyToID("_Height");
    private static readonly int LightInk = Shader.PropertyToID("_LightInk");
    private static readonly int OpenProperty = Shader.PropertyToID("_Open");
    private static readonly int Picture = Shader.PropertyToID("_Picture");
    private static readonly int RippleProperty = Shader.PropertyToID("_Ripple");

    private readonly Material _material;
    private readonly Transform _roll;
    private readonly Transform _bar;
    private readonly float _height;
    private float _barDepth;

    public PosterPaper(Renderer paper, Transform roll, Transform bar)
    {
        // This makes a copy, because every poster has its own picture
        _material = paper.material;
        _height = _material.GetFloat(HeightProperty);
        _roll = roll;
        _bar = bar;
    }

    /// <summary>From 0 to 1: how far it is rolled down.</summary>
    public float Open { get; private set; }

    public void Release() => Object.Destroy(_material);

    public void Print(PlanetInfo planet, Texture picture)
    {
        _material.SetTexture(BaseMap, picture);
        _material.SetColor(LightInk, planet.LightInk);
        _material.SetColor(DarkInk, planet.DarkInk);
        _material.SetVector(Picture, planet.Picture switch
        {
            PosterPicture.Rock => new Vector4(1, 0, 0),
            PosterPicture.Gas => new Vector4(0, 1, 0),
            PosterPicture.Ringed => new Vector4(0, 0, 1),
            _ => Vector4.zero
        });
    }

    public Tween Unroll(float open, float duration) => DOTween.To(() => Open, SetOpen, open, duration);

    /// <summary>It falls, so it is fastest at the end. Knock then, and let it ripple.</summary>
    public Tween FallOpen() => Unroll(1, FallDuration).SetEase(Ease.InQuad);

    public Tween Ripple()
    {
        return DOVirtual.Float(0, RippleDuration, RippleDuration, ShowRipple).SetEase(Ease.Linear).OnKill(() => ShowRipple(RippleDuration));
    }

    public Tween RollUp()
    {
        return DOTween.Sequence()
            .Append(Unroll(1 + PullLength, PullDuration).SetEase(Ease.OutQuad))
            .Append(Unroll(0, RollUpDuration - PullDuration).SetEase(Ease.InCubic));
    }

    private void ShowRipple(float age)
    {
        var isOver = age >= RippleDuration;
        var height = isOver ? 0 : RippleHeight * Mathf.Exp(-RippleFade * age) * Mathf.Min(1, RippleStart * age);
        var phase = RippleSpeed * age;
        if (_bar == null || _material == null)
            return;

        _material.SetVector(RippleProperty, new Vector4(height, phase));
        _barDepth = height * RippleAtBar * Mathf.Sin(2 * Mathf.PI * (WavesOnPaper - phase));
        SetOpen(Open);
    }

    public void SetOpen(float open)
    {
        // A ripple can end after the poster is gone
        if (_bar == null)
            return;

        Open = open;
        _material.SetFloat(OpenProperty, open);

        _bar.localPosition = new Vector3(0, -Mathf.Max(Shortest, _height * open), _barDepth);
        var thickness = Mathf.Lerp(1, EmptyRoll, open);
        _roll.localScale = new Vector3(1, thickness, thickness);
    }
}
