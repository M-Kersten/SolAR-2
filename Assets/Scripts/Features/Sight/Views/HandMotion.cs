using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>Where a hand of the player is and how fast it goes, for a push, a throw or flapping like a bird.</summary>
public class HandMotion
{
    private const float SmoothingSpeed = 22;
    /// <summary>In metres per second. Faster than an arm: the headset lost the hand and found it somewhere else.</summary>
    private const float Fastest = 12;

    private readonly HandGrip _grip = new();
    private readonly InteractorHandedness _side;
    private Vector3 _last;
    private bool _wasSeen;

    /// <param name="side">Without one it is the right hand</param>
    public HandMotion(InteractorHandedness side) => _side = side == InteractorHandedness.None ? InteractorHandedness.Right : side;

    /// <summary>The hollow of the hand, see HandGrip.</summary>
    public Pose Palm => _grip.Palm;
    /// <summary>From 0 to 1: how hard it squeezes.</summary>
    public float Strength => _grip.Strength;
    /// <summary>False while the headset doesn't know where it is.</summary>
    public bool IsSeen { get; private set; }
    /// <summary>In the world, in metres per second.</summary>
    public Vector3 Velocity { get; private set; }

    /// <summary>For every frame.</summary>
    public void Read()
    {
        IsSeen = _grip.Read(_side);
        var moved = IsSeen && _wasSeen && Time.deltaTime > 0 ? (Palm.position - _last) / Time.deltaTime : Vector3.zero;
        if (moved.magnitude < Fastest)
            Velocity = Vector3.Lerp(Velocity, moved, Smoothing.Step(SmoothingSpeed));
        _wasSeen = IsSeen;
        _last = Palm.position;
    }
}
