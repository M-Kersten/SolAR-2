using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A spoon with a small rocket made of lead. It lies on the closed suitcase. In the hand of the player the rocket melts,
/// because the air on Venus is hotter than any oven.
/// </summary>
public class LeadSpoonView : TakeableView
{
    private const float MeltDelay = .8f;
    private const float MeltDuration = 5.2f;
    private const float PackDuration = .55f;
    // Of a blend shape in Unity
    private const float FullShape = 100;

    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");

    [SerializeField, Tooltip("Its first blend shape is a puddle")]
    private SkinnedMeshRenderer _rocket;

    [SerializeField, Tooltip("How liquid lead shines")]
    private Color _shine = new(.5f, .4f, .3f);

    private MaterialPropertyBlock _properties;

    // The bowl is ahead of the hand, so the player looks into it
    protected override Vector3 PlaceInHand => new(0, -.015f, .02f);

    /// <summary>In seconds, from when the player takes it.</summary>
    public float TimeToMelt => MeltDelay + MeltDuration;

    protected override void Awake()
    {
        base.Awake();
        _properties = new MaterialPropertyBlock();
        Melt(0);
        LieReady();
    }

    protected override void Use() => StartCoroutine(Melt());

    /// <summary>The robot takes it along in its backpack, because the suitcase opens now.</summary>
    public void PackAway(Vector3 backpack)
    {
        // It doesn't follow the hand any more
        enabled = false;
        Offer(false);
        Thing.DOMove(backpack, PackDuration).SetEase(Ease.InOutQuad).SetLink(gameObject);
        Thing.DOScale(0, PackDuration).SetEase(Ease.InQuad).OnComplete(() => gameObject.SetActive(false)).SetLink(gameObject);
    }

    private IEnumerator Melt()
    {
        yield return new WaitForSeconds(MeltDelay);
        for (var time = 0f; time < MeltDuration; time += Time.deltaTime)
        {
            Melt(Mathf.SmoothStep(0, 1, time / MeltDuration));
            yield return null;
        }

        Melt(1);
    }

    private void Melt(float melted)
    {
        _rocket.SetBlendShapeWeight(0, FullShape * melted);
        _properties.SetColor(GlowColor, _shine * melted);
        _rocket.SetPropertyBlock(_properties);
    }
}
