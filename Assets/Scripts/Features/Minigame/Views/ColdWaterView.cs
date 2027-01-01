using System.Collections;
using UnityEngine;

/// <summary>
/// A tin mug with cold water. It stands on a boulder until the player takes it. The air on Mars is so thin that the water
/// boils and freezes at the same time, and then it is gone.
/// </summary>
public class ColdWaterView : TakeableView
{
    // Of the boiling as a whole. It boils until the ice comes, and the ice goes up in the air
    private const float BoilingDuration = 9.5f;
    private const float FullBoil = .12f;
    private const float IceStart = .52f;
    private const float IceEnd = .64f;
    private const float GoneStart = .70f;
    private const float GoneEnd = .98f;
    // Above the bottom of the mug, in metres
    private const float FullLevel = .074f;
    private const float BoiledLevel = .060f;
    private const float EmptyLevel = .012f;
    private const float SteamPerSecond = 16;

    private static readonly int Boiling = Shader.PropertyToID("_Boiling");
    private static readonly int Ice = Shader.PropertyToID("_Ice");

    [SerializeField]
    private Renderer _water;

    [SerializeField]
    private ParticleSystem _steam;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _boilSound;

    [SerializeField]
    private AudioSource _iceSound;

    // The water goes on when the mug stops. The edge is 17 millimetres above it, and with 10 degrees it comes 6 higher
    private const float MostSlosh = 10;
    private readonly Swing _slosh = new(.058f, 2);

    private MaterialPropertyBlock _properties;
    private Quaternion _waterTurn;
    private float _frozen;
    private float _loudest;

    // A mug hangs a bit below the hand
    protected override Vector3 PlaceInHand => new(0, -.075f, .07f);

    protected override void Awake()
    {
        base.Awake();
        _properties = new MaterialPropertyBlock();
        _loudest = _boilSound.volume;
        _waterTurn = _water.transform.localRotation;
        Fill();
    }

    /// <summary>Cold water again, back on its boulder.</summary>
    public void Fill()
    {
        StopAllCoroutines();
        Show(0);
        _boilSound.Stop();
        LieReady();
    }

    protected override void Use() => StartCoroutine(Boil());

    private IEnumerator Boil()
    {
        _boilSound.Play();
        var isFrozen = false;
        for (var time = 0f; time < BoilingDuration; time += Time.deltaTime)
        {
            var passed = time / BoilingDuration;
            Show(passed);
            if (!isFrozen && passed > IceStart)
            {
                isFrozen = true;
                _iceSound.Play();
            }

            yield return null;
        }

        Show(1);
        _boilSound.Stop();
    }

    /// <summary>After the mug has moved.</summary>
    protected override void LateUpdate()
    {
        base.LateUpdate();
        var level = Quaternion.Euler(0, Thing.eulerAngles.y, 0);
        level *= _slosh.Move(Thing.position, level, Time.deltaTime);
        // Ice goes along with the mug
        _water.transform.rotation = Quaternion.RotateTowards(Thing.rotation, level, MostSlosh * (1 - _frozen)) * _waterTurn;
    }

    /// <param name="passed">0 is cold water, .5 boils hard, .7 is ice, and 1 is an empty mug</param>
    private void Show(float passed)
    {
        var ice = Mathf.InverseLerp(IceStart, IceEnd, passed);
        var left = 1 - Mathf.InverseLerp(GoneStart, GoneEnd, passed);
        _frozen = ice;
        var boiling = Mathf.Clamp01(passed / FullBoil) * (1 - ice);
        var level = Mathf.Lerp(FullLevel, BoiledLevel, passed / IceEnd);

        _water.enabled = left > 0;
        _water.transform.localPosition = Vector3.up * Mathf.Lerp(EmptyLevel, level, left);
        _properties.SetFloat(Boiling, boiling);
        _properties.SetFloat(Ice, ice);
        _water.SetPropertyBlock(_properties);
        _boilSound.volume = _loudest * boiling;
        var emission = _steam.emission;
        // The ice goes up in the air without a sound
        emission.rateOverTime = SteamPerSecond * Mathf.Max(boiling, passed > IceEnd && passed < GoneEnd ? .35f : 0);
    }
}
