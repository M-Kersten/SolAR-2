using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>An arm of the player that goes up and down like the wing of a bird.</summary>
public class FlappingArm
{
    // Of the hand, in metres per second
    private const float StrokeSpeed = .7f;
    private const float StrongStroke = 2.4f;
    /// <summary>Slower than this it isn't going down any more, and the next stroke can come.</summary>
    private const float EndOfStroke = .15f;

    // Under the eyes, in metres
    private const float Shoulder = .28f;
    private const float Hanging = .5f;
    /// <summary>From the shoulder up and down, in metres, for somebody who sits too.</summary>
    private const float Reach = .36f;

    private readonly HandMotion _hand;
    private bool _isGoingDown;

    public FlappingArm(InteractorHandedness side) => _hand = new HandMotion(side);

    /// <summary>From -1 to 1. At 0 the arm is straight aside.</summary>
    public float Height { get; private set; }
    /// <summary>From 0 to 1: how hard it presses down on the air.</summary>
    public float Force { get; private set; }
    /// <summary>It doesn't just hang beside the player.</summary>
    public bool IsRaised { get; private set; }

    /// <summary>For every frame.</summary>
    /// <returns>True when a stroke begins</returns>
    public bool Read(Vector3 eyes)
    {
        _hand.Read();
        var height = _hand.Palm.position.y - eyes.y;
        IsRaised = _hand.IsSeen && height > -Hanging;
        Height = Mathf.Clamp((height + Shoulder) / Reach, -1, 1);
        var down = _hand.IsSeen ? -_hand.Velocity.y : 0;
        Force = Mathf.InverseLerp(StrokeSpeed, StrongStroke, down);
        if (down < EndOfStroke)
            _isGoingDown = false;
        if (_isGoingDown || Force == 0 || !IsRaised)
            return false;

        _isGoingDown = true;
        return true;
    }
}
