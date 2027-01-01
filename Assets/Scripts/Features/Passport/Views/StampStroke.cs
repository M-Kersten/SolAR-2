using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// How somebody presses a wooden stamp on a page: a little up first, down with a blow, a roll around its edge so that all ink
/// gets on the paper, and up again. The page sticks to the ink for a moment and then falls back.
/// </summary>
public class StampStroke
{
    // In metres and seconds
    private const float RaiseHeight = .009f;
    private const float RaiseDuration = .09f;
    private const float PressDuration = .095f;
    private const float RollDuration = .24f;
    private const float LiftDuration = .22f;
    private const float Radius = .027f;
    /// <summary>In degrees. More than this and the edge would leave the paper too far.</summary>
    private const float RollAngle = 4;
    /// <summary>The page comes along up to here, and falls back.</summary>
    private const float StickHeight = .007f;
    private const float FallDuration = .13f;

    private readonly PaperSheet _page;
    private Vector2 _roll;
    private Tween _falling;
    private bool _sticks;

    public StampStroke(PaperSheet page) => _page = page;

    /// <summary>From the paper to the rubber, in metres.</summary>
    public float Height { get; set; }

    /// <summary>Where the rubber is and how it is turned, for a stamp that belongs on this place on the paper.</summary>
    /// <param name="size">Of the passport, that can be on its way out of the backpack</param>
    public Pose PoseOn(Vector3 place, Quaternion rotation, float size = 1)
    {
        var turn = Quaternion.Euler(_roll.x, _roll.y, 0);
        // It turns around its edge, so its middle comes up
        var lift = Radius * Mathf.Sin(_roll.magnitude * Mathf.Deg2Rad);
        return new Pose(place + rotation * Vector3.back * (size * (Height + lift)), rotation * turn);
    }

    /// <param name="height">Where it starts and ends</param>
    /// <param name="onInk">The ink is on the paper</param>
    public Sequence Press(float height, Action onInk)
    {
        return DOTween.Sequence()
            .Append(Move(height + RaiseHeight, RaiseDuration).SetEase(Ease.OutQuad))
            .Append(Move(0, PressDuration).SetEase(Ease.InCubic))
            .AppendCallback(() => onInk())
            .Append(DOVirtual.Float(0, 1, RollDuration, Roll).SetEase(Ease.InOutSine))
            .AppendCallback(() => _sticks = true)
            .Append(Move(height, LiftDuration).SetEase(Ease.InOutQuad));
    }

    /// <summary>The page lies flat, and nothing hangs above it.</summary>
    public void Stop()
    {
        _falling.Kill();
        _sticks = false;
        _roll = Vector2.zero;
        _page.HideStampShade();
        _page.Bend(0);
    }

    private Tween Move(float height, float duration) => DOTween.To(() => Height, MoveTo, height, duration);

    private void MoveTo(float height)
    {
        Height = height;
        if (!_sticks)
            return;

        _page.Bend(0, 0, 1, Mathf.Min(height, StickHeight));
        if (height < StickHeight)
            return;

        _sticks = false;
        _falling = DOVirtual.Float(StickHeight, 0, FallDuration, lift => _page.Bend(0, 0, 1, lift))
            .SetEase(Ease.InQuad).SetLink(_page.gameObject);
    }

    private void Roll(float time)
    {
        var around = time * 2 * Mathf.PI;
        _roll = new Vector2(Mathf.Cos(around), Mathf.Sin(around)) * (RollAngle * Mathf.Sin(time * Mathf.PI));
    }
}
