using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// Venera 14, the twin of Venera 13. It fell asleep with its hand on the ground. When the player points at it, it wakes up and
/// wants to feel how hard the ground is. But just as in 1982, its own cap lies exactly there.
/// </summary>
public class TwinView : SightView
{
    private const string Fright = "Surprised";
    private const string Greeting = "Hello";
    private const string LiftHand = "Lift";
    private const string PushDown = "Push";
    private const string LookAtCap = "Look";
    private const string Laugh = "Happy";
    private const string Watching = "Curious";

    private const float FrightTime = 1.2f;
    private const float GreetingTime = 2.4f;
    private const int Knocks = 3;
    private const float LiftTime = .5f;
    /// <summary>From the moment that the hand goes down until it is there.</summary>
    private const float FallTime = .17f;
    private const float RestTime = .22f;
    private const float LookTime = 1.7f;
    private const float LaughTime = 2.6f;

    private const float CapJump = .035f;
    private const float CapTurn = 7;
    private const float CapDuration = .3f;
    private const float BuzzStrength = .3f;
    private const float BuzzDuration = .05f;

    [SerializeField]
    private SpacecraftView _twin;

    [SerializeField, Tooltip("Its cap, right under its hand")]
    private Transform _cap;

    [SerializeField]
    private AudioSource _knockSound;

    public override IEnumerator Show()
    {
        yield return Feel(Fright, FrightTime);
        yield return Feel(Greeting, GreetingTime);
        for (var knock = 0; knock < Knocks; knock++)
        {
            yield return Feel(LiftHand, LiftTime);
            yield return Feel(PushDown, FallTime);
            Knock();
            yield return new WaitForSeconds(RestTime);
        }

        yield return Feel(LookAtCap, LookTime);
        yield return Feel(Laugh, LaughTime);
        _twin.Feel(Watching);
    }

    /// <summary>It falls asleep again when the player is gone.</summary>
    public override void Restore()
    {
        base.Restore();
        _cap.DOComplete();
        if (IsSeen)
            _twin.Relax();
    }

    private WaitForSeconds Feel(string mood, float duration)
    {
        _twin.Feel(mood);
        return new WaitForSeconds(duration);
    }

    private void Knock()
    {
        _knockSound.Play();
        _cap.DOComplete();
        _cap.DOPunchPosition(Vector3.up * CapJump, CapDuration, 1, 0).SetLink(gameObject);
        _cap.DOPunchRotation(new Vector3(CapTurn, 0, CapTurn / 2), CapDuration, 2, .5f).SetLink(gameObject);
        PlayerRig.Vibrate(BuzzStrength, BuzzDuration);
    }
}
