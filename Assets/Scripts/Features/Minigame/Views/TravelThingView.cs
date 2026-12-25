using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// Something in the suitcase of Venera 13, with a label. When the player points at it, it flies to Venera and fits by itself.
/// Its empty place in the suitcase stays, and pointing there brings it back.
/// </summary>
public class TravelThingView : MonoBehaviour
{
    private const float FlightDuration = .62f;
    private const float FlightHeight = .34f;
    // In the suitcase it is small. Halfway to Venera it looks as large as what Venera will wear
    private const float SizeAtVenera = 3.2f;
    private const float TurnsOnTheWay = 230;
    private const float FitDuration = .26f;
    private const float LooseFit = .35f;
    private const float PointedAtGlow = .35f;
    private const float ChosenGlow = 1;
    private const float GlowSpeed = 12;

    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int Ink = Shader.PropertyToID("_WordsColor");

    public TravelThing Thing;

    [SerializeField, Tooltip("On its label. One of the strips in the settings of the game")]
    private string _name;

    [SerializeField, Tooltip("On its label when the player knows why it doesn't work here. Empty when it does")]
    private string _learned;

    [Header("In the suitcase")]
    [SerializeField]
    private PatientButton _button;

    [SerializeField, Tooltip("What flies")]
    private Transform _packed;

    [SerializeField]
    private PropWords _label;

    [SerializeField, Tooltip("These light up under the pointer of the player")]
    private Renderer[] _lit;

    [Header("On Venera 13")]
    [SerializeField, Tooltip("On the part of its body that it moves along with")]
    private Transform _worn;

    [SerializeField, Tooltip("Where it flies to")]
    private Transform _goal;

    [SerializeField, Tooltip("Two halves that close around it, first the one at its +X side. Empty for something in one piece")]
    private Transform[] _halves;

    [SerializeField, Tooltip("How far those come from, in the size of the model")]
    private float _halvesApart = .34f;

    [SerializeField, Tooltip("Makes room for something else that it wears. The first one counts")]
    private Layer[] _layers;

    [Tooltip("For something in its hand: the mood in its text file with only that arm")]
    public string Grip;

    [Header("Sound")]
    [SerializeField]
    private AudioSource _flySound;

    [SerializeField]
    private AudioSource _fitSound;

    [SerializeField]
    private AudioSource _backSound;

    [SerializeField]
    private Color _ink = new(.114f, .165f, .161f);

    [SerializeField]
    private Color _learnedInk = new(.612f, .141f, .094f);

    private MaterialPropertyBlock _properties;
    private Vector3 _placeInCase;
    private Quaternion _turnInCase;
    private Vector3 _sizeInCase;
    private bool _isOffered;
    private float _glow;

    public event Action<TravelThingView> OnChosen;

    /// <summary>Also when it is still on its way to Venera.</summary>
    public bool IsWorn { get; private set; }
    public bool IsFlying { get; private set; }

    private void Awake()
    {
        _properties = new MaterialPropertyBlock();
        _placeInCase = _packed.localPosition;
        _turnInCase = _packed.localRotation;
        _sizeInCase = _packed.localScale;
        _worn.gameObject.SetActive(false);
        _button.OnChosen += () => OnChosen?.Invoke(this);
    }

    /// <summary>A hand that already points at it is no answer: it has to come back.</summary>
    public void Offer()
    {
        _isOffered = true;
        if (!IsFlying)
            _button.Offer(true);
    }

    public void Withdraw()
    {
        _isOffered = false;
        _button.Withdraw();
    }

    public void ShowName(MinigameInfo game) => Write(_name, _ink, game);

    public void ShowLearned(MinigameInfo game) => Write(_learned, _learnedInk, game);

    /// <summary>Clothes over clothes: over a thick coat it has to be wider.</summary>
    public void MakeRoom(ICollection<TravelThing> worn)
    {
        var layer = _layers.FirstOrDefault(layer => worn.Contains(layer.Under));
        _worn.localPosition = layer?.Shift ?? Vector3.zero;
    }

    public void PutOn()
    {
        IsWorn = true;
        StartCoroutine(FlyToVenera());
    }

    public void TakeOff()
    {
        IsWorn = false;
        StartCoroutine(FlyBack());
    }

    private void Write(string words, Color ink, MinigameInfo game)
    {
        _label.Show(words, game);
        _label.GetComponent<Renderer>().material.SetColor(Ink, ink);
    }

    private IEnumerator FlyToVenera()
    {
        StartFlight(_flySound);
        yield return Fly(0, 1);
        _packed.gameObject.SetActive(false);
        _worn.gameObject.SetActive(true);
        _fitSound.Play();
        yield return DOVirtual.Float(0, 1, FitDuration, Fit).SetEase(Ease.OutBack).SetLink(gameObject).WaitForCompletion();
        EndFlight();
    }

    private IEnumerator FlyBack()
    {
        StartFlight(_backSound);
        yield return DOVirtual.Float(1, 0, FitDuration, Fit).SetLink(gameObject).WaitForCompletion();
        _worn.gameObject.SetActive(false);
        _packed.gameObject.SetActive(true);
        yield return Fly(1, 0);
        EndFlight();
    }

    private void StartFlight(AudioSource sound)
    {
        IsFlying = true;
        _button.Withdraw();
        sound.Play();
    }

    private void EndFlight()
    {
        IsFlying = false;
        if (_isOffered)
            _button.Offer(true);
    }

    private YieldInstruction Fly(float from, float to)
    {
        return DOVirtual.Float(from, to, FlightDuration, Place).SetEase(Ease.InOutQuad).SetLink(gameObject).WaitForCompletion();
    }

    /// <param name="passed">0 is in the suitcase, and 1 is at Venera</param>
    private void Place(float passed)
    {
        var suitcase = _packed.parent;
        var goal = suitcase.InverseTransformPoint(_goal.position);
        _packed.localPosition = Vector3.Lerp(_placeInCase, goal, passed) + Vector3.up * (FlightHeight * Mathf.Sin(Mathf.PI * passed));
        _packed.localRotation = Quaternion.AngleAxis(TurnsOnTheWay * passed, Vector3.up) * _turnInCase;
        _packed.localScale = _sizeInCase * Mathf.Lerp(1, SizeAtVenera, passed);
    }

    /// <param name="fit">0 is still loose</param>
    private void Fit(float fit)
    {
        if (_halves.Length == 0)
        {
            _worn.localScale = Vector3.one * Mathf.LerpUnclamped(LooseFit, 1, fit);
            return;
        }

        // They don't go through each other when they close
        var apart = _halvesApart * (1 - Mathf.Min(fit, 1));
        _halves[0].localPosition = Vector3.right * apart;
        _halves[1].localPosition = Vector3.left * apart;
    }

    private void Update()
    {
        var goal = _button.Progress > 0 ? Mathf.Lerp(PointedAtGlow, ChosenGlow, _button.Progress) : 0;
        if (Mathf.Abs(_glow - goal) < .002f)
            return;

        _glow = Mathf.Lerp(_glow, goal, Smoothing.Step(GlowSpeed));
        foreach (var lit in _lit)
        {
            lit.GetPropertyBlock(_properties);
            _properties.SetColor(GlowColor, Color.white * _glow);
            lit.SetPropertyBlock(_properties);
        }
    }

    [Serializable]
    private class Layer
    {
        public TravelThing Under;
        [Tooltip("In the size of the model")]
        public Vector3 Shift;
    }
}
