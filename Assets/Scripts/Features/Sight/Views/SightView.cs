using System;
using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// Something to see at a place on the side, that has nothing to do with the game of the planet. The player points at it, and
/// then it shows what it can do. They can do that as often as they like.
/// </summary>
public abstract class SightView : MonoBehaviour
{
    private const float PointedAtGlow = .12f;
    private const float ChosenGlow = .4f;
    private const float GlowSpeed = 12;

    private static readonly int Glow = Shader.PropertyToID("_Glow");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    /// <summary>For a wooden or metal thing: the light of the lamp behind it, for a glow of 1.</summary>
    private static readonly Color Lamp = new(2.6f, 1.9f, 1.1f);

    [SerializeField, Tooltip("Where the player stands to see it")]
    private PlaceStop _stop;

    [SerializeField, Tooltip("What the player can point at")]
    private SightChoice[] _choices;

    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private bool _areHandsBusy;

    public event Action OnChosen;
    /// <summary>The robot says something in the middle of the show. Passes the last part of the name of the line.</summary>
    public event Action<string> OnRemark;

    public PlaceStop Stop => _stop;
    /// <summary>The last part of the name of what the robot says when the player saw enough of it.</summary>
    public virtual string FirstMoment => "Fact";
    /// <summary>The last part of the name of the second thing that the robot says here.</summary>
    public virtual string SecondMoment => "More";
    /// <summary>The player saw what it can do, at least once.</summary>
    public bool IsSeen { get; private set; }
    /// <summary>The player saw enough of it, so the robot can tell what it is.</summary>
    public virtual bool IsFinished => true;
    /// <summary>During the show the player does more with their hands than pointing. Until it is over, nothing else reacts to those.</summary>
    protected virtual bool KeepsHandsBusy => false;
    /// <summary>In the meantime the player still has to see where they point. A beam out of a snowball only looks strange.</summary>
    protected virtual bool NeedsBeams => false;
    /// <summary>Which of the things the player pointed at.</summary>
    protected int Chosen { get; private set; }
    protected PlayerRig PlayerRig { get; private set; }
    protected PlanetSurfaceView Surface { get; private set; }
    protected DialogController DialogController { get; private set; }
    /// <summary>The player reads in the passport or in a lesson, so their hands do something else.</summary>
    protected bool IsReading => _menuModel.IsOpen;
    /// <summary>Nobody says anything, and the player doesn't read.</summary>
    protected bool CanTalk => !DialogController.IsTalking && !IsReading;

    protected virtual void Awake()
    {
        PlayerRig = App.Get<PlayerRig>();
        DialogController = App.Get<DialogController>();
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        Surface = GetComponentInParent<PlanetSurfaceView>();
        for (var i = 0; i < _choices.Length; i++)
        {
            var choice = i;
            if (_choices[i].Renderer != null)
                _choices[i].Skin = _choices[i].Renderer.material;
            _choices[i].Button.OnChosen += () => Choose(choice);
        }
    }

    protected virtual void OnDestroy()
    {
        SetHandsBusy(false);
        HushMusic(false);
        foreach (var choice in _choices)
            Destroy(choice.Skin);
    }

    /// <summary>What happens. It can stop at every yield, when the player leaves.</summary>
    public abstract IEnumerator Show();

    /// <summary>For something that the player sees while the robot tells about it.</summary>
    /// <param name="moment">The last part of the name of the line that it just started with</param>
    public virtual void Illustrate(string moment) { }

    /// <summary>Everything as it was, also in the middle of the show.</summary>
    public virtual void Restore()
    {
        Withdraw();
        HushMusic(false);
    }

    protected virtual bool CanChoose(int choice) => true;

    protected Material SkinOf(int choice) => _choices[choice].Skin;

    protected Renderer RendererOf(int choice) => _choices[choice].Renderer;

    protected PatientButton ButtonOf(int choice) => _choices[choice].Button;

    /// <summary>The player can point at it, until they choose it.</summary>
    public void Offer()
    {
        SetHandsBusy(false);
        for (var i = 0; i < _choices.Length; i++)
        {
            if (CanChoose(i))
                _choices[i].Button.Offer(true);
        }
    }

    public void Withdraw()
    {
        SetHandsBusy(false);
        foreach (var choice in _choices)
            choice.Button.Withdraw();
    }

    /// <summary>The player put it back before the show was over, so they can point at everything again.</summary>
    protected void FreeHands() => SetHandsBusy(false);

    protected void Remark(string moment) => OnRemark?.Invoke(moment);

    /// <summary>After what somebody else still says. It goes on when the robot has said it.</summary>
    protected IEnumerator Say(string moment)
    {
        yield return new WaitUntil(() => CanTalk);
        Remark(moment);
        yield return new WaitUntil(() => !DialogController.IsTalking);
    }

    /// <summary>The music holds its breath when it gets scary, until everything turns out well. Or until the player leaves.</summary>
    protected void HushMusic(bool isHushed) => _minigameController.HushMusic(this, isHushed);

    private void Choose(int choice)
    {
        Withdraw();
        Chosen = choice;
        IsSeen = true;
        // From now on the player knows how it works
        foreach (var help in _choices.Select(other => other.Help))
            help.Step = HelpStep.None;
        SetHandsBusy(KeepsHandsBusy);
        OnChosen?.Invoke();
    }

    private void SetHandsBusy(bool areBusy)
    {
        if (_areHandsBusy == areBusy)
            return;

        _areHandsBusy = PlayerRig.HasBusyHands = areBusy;
        ShowBeams();
    }

    private void ShowBeams()
    {
        // The passport needs them too, also in the middle of the show
        var areNeeded = !_areHandsBusy || NeedsBeams || IsReading;
        if (PlayerRig.HasBeams != areNeeded)
            PlayerRig.ShowBeams(areNeeded);
    }

    protected virtual void Update()
    {
        if (_areHandsBusy)
            ShowBeams();

        foreach (var choice in _choices)
        {
            var progress = choice.Button.Progress;
            var goal = progress > 0 ? Mathf.Lerp(PointedAtGlow, ChosenGlow, progress) : 0;
            if (choice.Skin == null || Mathf.Abs(choice.Glow - goal) < .002f)
                continue;

            choice.Glow = Mathf.Lerp(choice.Glow, goal, Smoothing.Step(GlowSpeed));
            Light(choice.Skin, choice.Glow);
        }
    }

    private static void Light(Material skin, float glow)
    {
        if (skin.HasFloat(Glow))
            skin.SetFloat(Glow, glow);
        else if (skin.HasColor(GlowColor))
            skin.SetColor(GlowColor, Lamp * glow);
        else
            skin.color = Color.white * (1 + glow);
    }

    /// <summary>One thing that the player can point at. It lights up while they do.</summary>
    [Serializable]
    private class SightChoice
    {
        [Tooltip("Not further away than the pointer reaches. It can float in front of the thing itself")]
        public PatientButton Button;
        [Tooltip("On the button")]
        public HelpSpot Help;
        [Tooltip("What lights up. Empty for something without an edge, like a whole plain")]
        public Renderer Renderer;

        [NonSerialized]
        public Material Skin;
        [NonSerialized]
        public float Glow;
    }
}
