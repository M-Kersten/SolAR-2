using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(SphereCollider), typeof(XRSimpleInteractable))]
public class PlanetView : MonoBehaviour
{
    private const float PointedAtScale = 1.3f;
    /// <summary>In seconds. It grows a little too far, and shrinks calmly.</summary>
    private const float GrowDuration = .28f;
    private const float ShrinkDuration = .34f;
    private const float Overshoot = 1.5f;
    /// <summary>
    /// How big the target is in the player's view, from its middle to its edge in degrees. Far planets look tiny and a
    /// hand is never quite still, so the target grows with the distance.
    /// </summary>
    private const float TargetAngle = 2.5f;
    private const float TargetMargin = 1.2f;
    /// <summary>Nobody sees it, but the headset already makes everything ready to draw the planet.</summary>
    private const float HiddenSize = .001f;

    public PlanetName PlanetName;

    private SphereCollider _target;
    private Vector3 _originalScale;
    private PlanetBallView _ball;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;

    /// <summary>What the player points at.</summary>
    public Collider Target => _target;
    /// <summary>Radius of the visible planet in the world. The planet models all have a radius of 1.</summary>
    public float Radius => transform.lossyScale.x;
    /// <summary>What the player sees of the planet.</summary>
    public PlanetBallView Ball => _ball;

    private void Awake()
    {
        _target = GetComponent<SphereCollider>();
        _originalScale = transform.localScale;
        _ball = GetComponentInChildren<PlanetBallView>(true);
        _planetController = App.Get<PlanetController>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();

        var interactable = GetComponent<XRSimpleInteractable>();
        interactable.selectEntered.AddListener(_ => _planetController.Select(this));
        interactable.firstHoverEntered.AddListener(_ => SetPointedAt(true));
        interactable.lastHoverExited.AddListener(_ => SetPointedAt(false));
        _planetModel.Add(this);
    }

    private void OnDestroy()
    {
        _planetModel.Remove(this);
    }

    private void Update()
    {
        var distance = Vector3.Distance(transform.position, _playerRig.Camera.transform.position);
        var readableRadius = distance * Mathf.Tan(TargetAngle * Mathf.Deg2Rad);
        _target.radius = Mathf.Max(Radius * TargetMargin, readableRadius) / transform.lossyScale.x;
    }

    /// <summary>A planet starts small when it is born. The player can only point at it when it is done.</summary>
    /// <param name="size">From 0 to 1</param>
    public void Grow(float size)
    {
        transform.DOKill();
        transform.localScale = _originalScale * Mathf.Max(size, HiddenSize);
        _target.enabled = size >= 1;
    }

    private void SetPointedAt(bool pointedAt)
    {
        if (pointedAt)
            _planetController.PointAt(this);
        else
            _planetController.StopPointingAt(this);

        _ball.IsPointedAt = pointedAt;
        transform.DOKill();
        if (pointedAt)
            transform.DOScale(_originalScale * PointedAtScale, GrowDuration).SetEase(Ease.OutBack, Overshoot).SetLink(gameObject);
        else
            transform.DOScale(_originalScale, ShrinkDuration).SetEase(Ease.OutCubic).SetLink(gameObject);
    }
}
