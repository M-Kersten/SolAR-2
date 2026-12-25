using System.Collections;
using UnityEngine;

/// <summary>
/// A crack in the ground where thick lava comes out. When the player points at it, a pancake of lava grows, and it gets a
/// crust while it cools down. The next one comes on top of it. When the pile is high enough, it starts again.
/// </summary>
public class PancakeView : SightView
{
    private const float GrowDuration = 4.2f;
    private const float CoolingDuration = 5.5f;
    /// <summary>It still glows when the player can already ask for the next one.</summary>
    private const float ReadyAfter = 5.6f;
    private const float SinkDuration = 1.4f;
    // Compared to a whole one. It first comes up as a lump, and then it runs out
    private const float SmallestWidth = .10f;
    private const float LumpHeight = 2.1f;
    private const float LumpMoment = .28f;
    private const float Fresh = 1.25f;
    private const float BubblesPerSecond = 5;
    private const float BuzzStrength = .12f;

    private const float PointedAtGlow = .35f;

    private static readonly int Glow = Shader.PropertyToID("_Glow");
    private static readonly int Heat = Shader.PropertyToID("_Heat");

    [SerializeField, Tooltip("From the lowest to the highest")]
    private Renderer[] _pancakes;

    [SerializeField, Tooltip("Glowing drops, where the lava comes out")]
    private ParticleSystem _bubbles;

    [SerializeField]
    private AudioSource _boilSound;

    private Material[] _skins;
    private Vector3[] _sizes;
    private Vector3[] _places;
    private float _loudest;
    /// <summary>How many there are.</summary>
    private int _count;

    protected override void Awake()
    {
        base.Awake();
        _loudest = _boilSound.volume;
        _skins = new Material[_pancakes.Length];
        _sizes = new Vector3[_pancakes.Length];
        _places = new Vector3[_pancakes.Length];
        for (var i = 0; i < _pancakes.Length; i++)
        {
            _skins[i] = _pancakes[i].material;
            _sizes[i] = _pancakes[i].transform.localScale;
            _places[i] = _pancakes[i].transform.localPosition;
        }

        ShowPile();
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        foreach (var skin in _skins)
            Destroy(skin);
    }

    public override IEnumerator Show()
    {
        _boilSound.Play();
        if (_count == _pancakes.Length)
            yield return SinkPile();

        var pancake = _pancakes[_count].transform;
        var skin = _skins[_count];
        var size = _sizes[_count];
        _pancakes[_count].gameObject.SetActive(true);
        // From now on it stays, also when the player leaves before it is ready
        _count++;
        StartCoroutine(CoolDown(skin));
        for (var time = 0f; time < ReadyAfter; time += Time.deltaTime)
        {
            var passed = Mathf.Clamp01(time / GrowDuration);
            var width = Mathf.Lerp(SmallestWidth, 1, 1 - Mathf.Pow(1 - passed, 2.4f));
            var height = passed < LumpMoment
                ? LumpHeight * Mathf.Sin(passed / LumpMoment * Mathf.PI / 2)
                : Mathf.Lerp(LumpHeight, 1, Mathf.SmoothStep(0, 1, (passed - LumpMoment) / (1 - LumpMoment)));
            pancake.localScale = Vector3.Scale(size, new Vector3(width, height, width));
            Bubble(1 - passed);
            yield return null;
        }

        pancake.localScale = size;
        _boilSound.Stop();
    }

    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        _boilSound.Stop();
        _bubbles.Clear();
        ShowPile();
    }

    /// <summary>The crack is under the pile, so the highest one lights up when the player points at it.</summary>
    protected override void Update()
    {
        base.Update();
        if (_count > 0)
            _skins[_count - 1].SetFloat(Glow, PointedAtGlow * ButtonOf(0).Progress);
    }

    /// <summary>The ones that are there are ready and cold.</summary>
    private void ShowPile()
    {
        for (var i = 0; i < _pancakes.Length; i++)
        {
            _pancakes[i].gameObject.SetActive(i < _count);
            Shrink(i, 0);
            _skins[i].SetFloat(Heat, 0);
        }
    }

    private IEnumerator CoolDown(Material skin)
    {
        for (var time = 0f; time < GrowDuration + CoolingDuration; time += Time.deltaTime)
        {
            // While it grows, new lava keeps coming
            skin.SetFloat(Heat, Fresh * (1 - Mathf.SmoothStep(0, 1, (time - GrowDuration / 2) / (GrowDuration / 2 + CoolingDuration))));
            yield return null;
        }

        skin.SetFloat(Heat, 0);
    }

    /// <summary>They get hot again, and run back into the ground.</summary>
    private IEnumerator SinkPile()
    {
        for (var time = 0f; time < SinkDuration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / SinkDuration);
            for (var i = 0; i < _pancakes.Length; i++)
            {
                _skins[i].SetFloat(Heat, Fresh * passed);
                Shrink(i, passed);
            }

            yield return null;
        }

        _count = 0;
        ShowPile();
    }

    /// <summary>The whole pile gets smaller around the crack.</summary>
    private void Shrink(int pancake, float share)
    {
        _pancakes[pancake].transform.localPosition = _places[pancake] * (1 - share);
        _pancakes[pancake].transform.localScale = _sizes[pancake] * (1 - share);
    }

    private void Bubble(float strength)
    {
        _boilSound.volume = _loudest * Mathf.Lerp(.25f, 1, strength);
        if (Random.value > BubblesPerSecond * strength * Time.deltaTime)
            return;

        _bubbles.Emit(1);
        PlayerRig.Vibrate(BuzzStrength, .04f);
    }
}
