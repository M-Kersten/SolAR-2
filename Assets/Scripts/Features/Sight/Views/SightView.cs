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

    public event Action OnChosen;
    /// <summary>The robot says something in the middle of the show. Passes the last part of the name of the line.</summary>
    public event Action<string> OnRemark;

    public PlaceStop Stop => _stop;
    /// <summary>The last part of the name of the second thing that the robot says here.</summary>
    public virtual string SecondMoment => "More";
    /// <summary>The player saw what it can do, at least once.</summary>
    public bool IsSeen { get; private set; }
    /// <summary>The player saw enough of it, so the robot can tell what it is.</summary>
    public virtual bool IsFinished => true;
    /// <summary>Which of the things the player pointed at.</summary>
    protected int Chosen { get; private set; }
    protected PlayerRig PlayerRig { get; private set; }
    protected PlanetSurfaceView Surface { get; private set; }

    protected virtual void Awake()
    {
        PlayerRig = App.Get<PlayerRig>();
        Surface = GetComponentInParent<PlanetSurfaceView>();
        for (var i = 0; i < _choices.Length; i++)
        {
            var choice = i;
            _choices[i].Skin = _choices[i].Renderer.material;
            _choices[i].Button.OnChosen += () => Choose(choice);
        }
    }

    protected virtual void OnDestroy()
    {
        foreach (var choice in _choices)
            Destroy(choice.Skin);
    }

    /// <summary>What happens. It can stop at every yield, when the player leaves.</summary>
    public abstract IEnumerator Show();

    /// <summary>Everything as it was, also in the middle of the show.</summary>
    public virtual void Restore() => Withdraw();

    protected virtual bool CanChoose(int choice) => true;

    protected Material SkinOf(int choice) => _choices[choice].Skin;

    protected PatientButton ButtonOf(int choice) => _choices[choice].Button;

    /// <summary>The player can point at it, until they choose it.</summary>
    public void Offer()
    {
        for (var i = 0; i < _choices.Length; i++)
        {
            if (CanChoose(i))
                _choices[i].Button.Offer(true);
        }
    }

    public void Withdraw()
    {
        foreach (var choice in _choices)
            choice.Button.Withdraw();
    }

    protected void Remark(string moment) => OnRemark?.Invoke(moment);

    private void Choose(int choice)
    {
        Withdraw();
        Chosen = choice;
        IsSeen = true;
        // From now on the player knows how it works
        foreach (var help in _choices.Select(other => other.Help))
            help.Step = HelpStep.None;
        OnChosen?.Invoke();
    }

    protected virtual void Update()
    {
        foreach (var choice in _choices)
        {
            var progress = choice.Button.Progress;
            var goal = progress > 0 ? Mathf.Lerp(PointedAtGlow, ChosenGlow, progress) : 0;
            if (Mathf.Abs(choice.Glow - goal) < .002f)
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
        public Renderer Renderer;

        [NonSerialized]
        public Material Skin;
        [NonSerialized]
        public float Glow;
    }
}
