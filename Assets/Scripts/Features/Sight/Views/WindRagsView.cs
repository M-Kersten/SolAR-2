using UnityEngine;

/// <summary>Blows rags of cloud and streaks of ice past the player, see WindRags.shader.</summary>
[RequireComponent(typeof(Renderer))]
public class WindRagsView : MonoBehaviour
{
    private const float FasterInGust = .8f;
    /// <summary>The speeds of the rags go in steps of an eighth. After eight times the way everything is back where it was, so the number never gets too large.</summary>
    private const float Rounds = 8;
    /// <summary>In seconds.</summary>
    private const float FadeTime = .9f;

    private static readonly int Travelled = Shader.PropertyToID("_Travelled");
    private static readonly int GustStrength = Shader.PropertyToID("_Gust");
    private static readonly int Length = Shader.PropertyToID("_Length");
    private static readonly int Amount = Shader.PropertyToID("_Amount");

    [SerializeField, Tooltip("In metres per second")]
    private float _speed = 34;

    private Renderer _renderer;
    private Material _air;
    private float _amount;
    private float _round;
    private float _travelled;

    /// <summary>From 0 to 1.</summary>
    public float Gust { get; set; }

    /// <summary>Not while there are clouds around the deck: both at once is a lot to draw.</summary>
    public bool IsBlowing { get; set; }

    private void Awake()
    {
        _renderer = GetComponent<Renderer>();
        _renderer.enabled = false;
        _air = _renderer.material;
        _round = _air.GetFloat(Length) * Rounds;
    }

    private void OnDestroy() => Destroy(_air);

    private void Update()
    {
        _amount = Mathf.MoveTowards(_amount, IsBlowing ? 1 : 0, Time.deltaTime / FadeTime);
        _renderer.enabled = _amount > 0;
        _travelled = Mathf.Repeat(_travelled + _speed * (1 + FasterInGust * Gust) * Time.deltaTime, _round);
        _air.SetFloat(Travelled, _travelled);
        _air.SetFloat(GustStrength, Gust);
        _air.SetFloat(Amount, Mathf.SmoothStep(0, 1, _amount));
    }
}
