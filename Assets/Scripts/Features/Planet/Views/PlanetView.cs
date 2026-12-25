using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(SphereCollider), typeof(XRSimpleInteractable))]
public class PlanetView : MonoBehaviour
{
    private const float PointedAtScale = 1.25f;
    private const float ScaleDuration = .2f;
    /// <summary>
    /// How big the target is in the player's view, from its middle to its edge in degrees. Far planets look tiny and a
    /// hand is never quite still, so the target grows with the distance.
    /// </summary>
    private const float TargetAngle = 2.5f;
    private const float TargetMargin = 1.2f;

    public PlanetName PlanetName;

    private SphereCollider _target;
    private Vector3 _originalScale;
    private PlanetController _planetController;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;

    /// <summary>What the player points at.</summary>
    public Collider Target => _target;
    /// <summary>Radius of the visible planet in the world. The planet models all have a radius of 1.</summary>
    public float Radius => transform.lossyScale.x;

    private void Awake()
    {
        _target = GetComponent<SphereCollider>();
        _originalScale = transform.localScale;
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

    private void SetPointedAt(bool pointedAt)
    {
        if (pointedAt)
            _planetController.PointAt(this);
        else
            _planetController.StopPointingAt(this);

        transform.DOKill();
        transform.DOScale(pointedAt ? _originalScale * PointedAtScale : _originalScale, ScaleDuration)
            .SetEase(Ease.OutQuad)
            .SetLink(gameObject);
    }
}
