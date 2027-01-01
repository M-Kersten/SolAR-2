using System.Collections;
using UnityEngine;

/// <summary>
/// The plain on the Moon where astronauts once worked. What they left behind still works: a feather that falls like a hammer, an
/// ear on the ground that hears a stone from space, and mirrors that send a laser back to Earth. The robot leads from one to
/// the next, but the player can choose their own way.
/// </summary>
public class MoonPlainView : SightView
{
    // What the player can point at
    private const int TheHammer = 0;
    private const int TheEar = 1;

    // The last parts of the names of the lines
    private const string FeatherMoment = "Fact";
    private const string EarHint = "Ear";
    private const string StoneMoment = "Stone";
    private const string QuakeMoment = "Quake";
    private const string MirrorsHint = "Mirrors";
    private const string LaserMoment = "Laser";
    private const string BackMoment = "Back";
    private const string DistanceMoment = "Distance";

    /// <summary>To see the stone hit, before the robot says anything. In seconds</summary>
    private const float HitTime = 1.1f;

    [SerializeField]
    private HammerFeatherView _hammerFeather;

    [SerializeField]
    private MoonEarView _ear;

    [SerializeField]
    private LaserMirrorsView _mirrors;

    private bool _hasSeenQuake;
    private bool _hasSeenLaser;
    private bool _isEarHinted;
    private bool _isMirrorsHinted;

    /// <summary>The hammer doesn't count: the robot already points it out on arrival, so it would have no other way to ask.</summary>
    public override bool IsFinished => _hasSeenQuake && _hasSeenLaser;
    public override string FirstMoment => "Rise";
    /// <summary>They feel how the ground shakes, wherever they happen to point.</summary>
    protected override bool KeepsHandsBusy => Chosen == TheEar;
    /// <summary>There is nothing in their hands.</summary>
    protected override bool NeedsBeams => true;

    public override IEnumerator Show()
    {
        yield return Chosen switch
        {
            TheHammer => ShowFall(),
            TheEar => ShowQuake(),
            _ => ShowLaser()
        };
        yield return LeadOn();
    }

    public override void Restore()
    {
        base.Restore();
        _hammerFeather.Restore();
        _ear.Restore();
        _mirrors.Restore();
    }

    private IEnumerator ShowFall()
    {
        yield return _hammerFeather.Drop();
        yield return Say(FeatherMoment);
    }

    private IEnumerator ShowQuake()
    {
        yield return _ear.DropStone();
        yield return new WaitForSeconds(HitTime);
        yield return Say(StoneMoment);
        yield return new WaitUntil(() => _ear.IsShaking);
        yield return Say(QuakeMoment);
        _hasSeenQuake = true;
    }

    private IEnumerator ShowLaser()
    {
        yield return Say(LaserMoment);
        _mirrors.Shine();
        yield return new WaitUntil(() => _mirrors.IsLightBack);
        yield return Say(BackMoment);
        yield return Say(DistanceMoment);
        _hasSeenLaser = true;
        _mirrors.Finish();
    }

    /// <summary>To what the player has not seen yet. The robot says that only once.</summary>
    private IEnumerator LeadOn()
    {
        if (!_hasSeenQuake)
        {
            if (!_isEarHinted)
                yield return Say(EarHint);
            _isEarHinted = true;
        }
        else if (!_hasSeenLaser)
        {
            if (!_isMirrorsHinted)
                yield return Say(MirrorsHint);
            _isMirrorsHinted = true;
        }
    }
}
