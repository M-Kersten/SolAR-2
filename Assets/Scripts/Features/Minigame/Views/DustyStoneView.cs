using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A stone under a layer of dust. Curiosity blows the dust away with its laser, and then a tag tells what there is to see.
/// Later the player points at it as their answer, and the tag tells what made it.
/// </summary>
public class DustyStoneView : MonoBehaviour
{
    private const float PointedAtGlow = .12f;
    private const float ChosenGlow = .4f;
    private const float GlowSpeed = 12;
    // Further than the stone is large, with its ragged edge
    private const float AllClean = 1.4f;
    private const float TagDuration = .26f;

    private static readonly int Hit = Shader.PropertyToID("_Hit");
    private static readonly int Clean = Shader.PropertyToID("_Clean");
    private static readonly int Glow = Shader.PropertyToID("_Glow");
    private static readonly int Hole = Shader.PropertyToID("_Hole");
    private static readonly int Ink = Shader.PropertyToID("_WordsColor");

    [Header("Labels and names of lines in the settings of the game")]
    [SerializeField, Tooltip("On its tag, when it is clean")]
    private string _look;
    [Tooltip("What Curiosity says when it is clean")]
    public string SayLine;
    [SerializeField, Tooltip("On its tag, after the player chose it")]
    private string _origin;
    [Tooltip("What Curiosity says when the player chose it")]
    public string AnswerLine;
    [Tooltip("It is the answer to the question")]
    public bool IsRight;

    [Header("Parts")]
    [SerializeField]
    private Renderer _stone;

    [SerializeField, Tooltip("On the stone, where the laser hits it")]
    private Vector3 _hit;

    [SerializeField, Tooltip("On the stone, where Curiosity can drill a hole")]
    private Vector3 _hole;

    [SerializeField]
    private PatientButton _button;

    [SerializeField, Tooltip("On the button")]
    private HelpSpot _help;

    [SerializeField]
    private Transform _tag;

    [SerializeField]
    private PropWords _tagWords;

    [SerializeField]
    private AudioSource _tagSound;

    [SerializeField]
    private Color _rightInk = new(.09f, .388f, .416f);

    [SerializeField]
    private Color _wrongInk = new(.612f, .141f, .094f);

    private MaterialPropertyBlock _properties;
    private float _glow;

    public event Action<DustyStoneView> OnChosen;

    public bool IsClean { get; private set; }
    public bool IsAnswered { get; private set; }
    /// <summary>Where the laser hits it, in the world.</summary>
    public Vector3 HitPlace => _stone.transform.TransformPoint(_hit);
    public Vector3 HolePlace => _stone.transform.TransformPoint(_hole);

    private void Awake()
    {
        _properties = new MaterialPropertyBlock();
        _properties.SetVector(Hit, _hit);
        _stone.SetPropertyBlock(_properties);
        _tag.localScale = Vector3.zero;
        _button.OnChosen += () => OnChosen?.Invoke(this);
    }

    /// <param name="handHasToLeave">A hand that still points at it from before is no answer</param>
    public void Offer(bool handHasToLeave = false) => _button.Offer(handHasToLeave);

    public void Withdraw() => _button.Withdraw();

    /// <param name="passed">From 0 to 1: how much of the dust is gone</param>
    public void BlowAway(float passed)
    {
        _properties.SetFloat(Clean, AllClean * passed);
        _stone.SetPropertyBlock(_properties);
    }

    public void ShowClean(MinigameInfo game)
    {
        IsClean = true;
        _help.Step = HelpStep.ChooseStone;
        BlowAway(1);
        ShowTag(_look, game);
    }

    public void ShowAnswer(MinigameInfo game)
    {
        IsAnswered = true;
        ShowTag(_origin, game);
        _tagWords.GetComponent<Renderer>().material.SetColor(Ink, IsRight ? _rightInk : _wrongInk);
    }

    /// <summary>The water takes the paper tags away.</summary>
    public void RemoveTag()
    {
        _tag.DOKill();
        _tag.DOScale(0, TagDuration).SetEase(Ease.InQuad).SetLink(gameObject);
    }

    /// <param name="radius">In metres. 0 is no hole</param>
    public void Drill(float radius)
    {
        _properties.SetVector(Hole, new Vector4(_hole.x, _hole.y, _hole.z, radius));
        _stone.SetPropertyBlock(_properties);
    }

    private void ShowTag(string label, MinigameInfo game)
    {
        _tagWords.Show(label, game);
        _tag.DOKill();
        _tag.localScale = Vector3.zero;
        _tag.DOScale(1, TagDuration).SetEase(Ease.OutBack).SetLink(gameObject);
        _tagSound.Play();
    }

    private void Update()
    {
        var goal = _button.Progress > 0 ? Mathf.Lerp(PointedAtGlow, ChosenGlow, _button.Progress) : 0;
        if (Mathf.Abs(_glow - goal) < .002f)
            return;

        _glow = Mathf.Lerp(_glow, goal, Smoothing.Step(GlowSpeed));
        _properties.SetFloat(Glow, _glow);
        _stone.SetPropertyBlock(_properties);
    }
}
