using System.Collections;
using UnityEngine;

/// <summary>
/// The bottom of the sea. Everything that the player can do there shows something about it. The fish breathe oxygen, the
/// seagrass makes it when the sun shines on it, and a lamp brings back the colours that deep water swallows. The robot leads
/// from one to the next, but the player can choose their own way.
/// </summary>
public class SeaFloorView : SightView
{
    // What the player can point at
    private const int TheFish = 0;
    private const int TheGrass = 1;
    private const int TheLamp = 2;

    // The last parts of the names of the lines
    private const string GrassHint = "Fish";
    private const string GrassMoment = "Grass";
    private const string OxygenMoment = "Oxygen";
    private const string LampHint = "Take";
    private const string LampMoment = "Lamp";
    private const string ColorsMoment = "Colors";

    // In seconds
    /// <summary>The fish are on their way, and then the robot thinks of something.</summary>
    private const float FishTime = 3.5f;
    /// <summary>The first bubbles are there.</summary>
    private const float BubblesTime = 2.6f;
    /// <summary>To see how the fish swim through the bubbles.</summary>
    private const float EnjoyTime = 3;
    private const float TakeTime = .7f;
    /// <summary>That the light has to be on the colours.</summary>
    private const float LookTime = 1.4f;
    /// <summary>Who doesn't find them hears it anyway.</summary>
    private const float LongestSearch = 20;

    [SerializeField]
    private FishSchoolView _fish;

    [SerializeField]
    private SeaGrassView _grass;

    [SerializeField]
    private DivingLampView _lamp;

    [SerializeField, Tooltip("Where the sponges are, on the rocks close to the deck")]
    private Transform[] _colors;

    private GuideController _guideController;
    private bool _hasSeenGrass;
    private bool _hasSeenColors;
    private bool _isGrassHinted;
    private bool _isLampHinted;

    public override bool IsFinished => _hasSeenGrass && _hasSeenColors;
    /// <summary>Somebody who looks around with a lamp points at everything.</summary>
    protected override bool KeepsHandsBusy => Chosen == TheLamp;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
    }

    protected override void Update()
    {
        base.Update();
        _lamp.SetWaiting(!_hasSeenColors);
    }

    protected override bool CanChoose(int choice) => choice switch
    {
        TheFish => !_fish.IsAway,
        TheLamp => !_lamp.IsTaken,
        _ => true
    };

    public override IEnumerator Show()
    {
        yield return Chosen switch
        {
            TheFish => ShowFish(),
            TheGrass => ShowGrass(),
            _ => ShowColors()
        };
        yield return LeadOn();
    }

    public override void Restore()
    {
        base.Restore();
        _fish.Regroup();
        _grass.Darken();
        _lamp.Restore();
    }

    private IEnumerator ShowFish()
    {
        _fish.SwimAround();
        yield return new WaitForSeconds(FishTime);
    }

    private IEnumerator ShowGrass()
    {
        _grass.Shine();
        // They need a while to get here, and then there are bubbles to swim through
        _fish.SwimAround();
        yield return new WaitForSeconds(BubblesTime);
        yield return Say(GrassMoment);
        yield return Say(OxygenMoment);
        _hasSeenGrass = true;
        yield return new WaitForSeconds(EnjoyTime);
        _grass.Calm();
    }

    private IEnumerator ShowColors()
    {
        _lamp.Take();
        yield return new WaitForSeconds(TakeTime);
        yield return new WaitUntil(() => CanTalk);
        Remark(LampMoment);
        // Some players find the colours while the robot still talks. That counts, but it lets itself finish first
        var (looked, searched) = (0f, 0f);
        while (DialogController.IsTalking || (searched < LongestSearch && looked < LookTime))
        {
            if (IsLampOnColors())
                looked += Time.deltaTime;
            if (!DialogController.IsTalking)
                searched += Time.deltaTime;
            // Somebody who looks around with a lamp is not waiting for the robot
            _guideController.GiveTime();
            if (!_lamp.IsTaken)
                FreeHands();
            yield return null;
        }

        yield return Say(ColorsMoment);
        _hasSeenColors = true;
    }

    /// <summary>By hand and not with a query, because this happens in every frame and must leave nothing to clean up.</summary>
    private bool IsLampOnColors()
    {
        foreach (var place in _colors)
            if (_lamp.ShinesOn(place.position))
                return true;

        return false;
    }

    /// <summary>To what the player has not seen yet. The robot says that only once.</summary>
    private IEnumerator LeadOn()
    {
        if (!_hasSeenGrass)
        {
            if (!_isGrassHinted)
                yield return Say(GrassHint);
            _isGrassHinted = true;
        }
        else if (!_hasSeenColors)
        {
            if (!_isLampHinted)
                yield return Say(LampHint);
            _isLampHinted = true;
        }
    }
}
