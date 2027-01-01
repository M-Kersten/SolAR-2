using System;
using System.Collections.Generic;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>
/// Lets the player move the sun with one hand and scale it with two, until the solar system is placed. Its light on the
/// table or floor shows the spot right below it.
/// </summary>
[RequireComponent(typeof(XRGrabInteractable))]
public class SolarPlacementView : MonoBehaviour
{
    private const float AppearDuration = 1;
    /// <summary>Nobody sees it, but the headset already makes everything ready to draw the sun.</summary>
    private const float HiddenScale = .001f;

    // The spot of light below the sun. It glides over a surface, and on the edge of a table it goes out before it is on the floor
    private const float GlideSpeed = 12;
    private const float SameSurface = .12f;
    private const float SpotOffDuration = .08f;
    private const float SpotOnDuration = .18f;
    // A higher lamp lights more of the floor, and less brightly. In metres
    private const float SmallestSpot = .9f;
    private const float SpotGrowth = .75f;
    private const float SpotStrength = .5f;
    private const float SpotFading = 1.1f;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    public GameObject Cursor;
    [SerializeField]
    private SphereCollider _sunCollider;

    private readonly List<ARRaycastHit> _hits = new();
    private XRGrabInteractable _grabInteractable;
    private ARRaycastManager _raycastManager;
    private PlayerRig _playerRig;
    private Vector3 _fullScale;
    private MeshRenderer _spot;
    private MaterialPropertyBlock _spotLook;
    private Vector3 _spotPlace;
    /// <summary>From 0 to 1.</summary>
    private float _spotLight;

    /// <summary>The player grabs the sun, or lets go of it with their last hand.</summary>
    public event Action OnHeldChanged;

    public bool HasRisen { get; private set; }
    public bool IsPlacing => enabled;
    public bool IsHeld => _grabInteractable.isSelected;
    /// <summary>In metres. The collider is off as soon as the sun has its place, but it still knows how large the sun is.</summary>
    public float Radius => _sunCollider.radius * _sunCollider.transform.lossyScale.x;

    private void Awake()
    {
        _raycastManager = App.Get<ARRaycastManager>();
        _playerRig = App.Get<PlayerRig>();
        _grabInteractable = GetComponent<XRGrabInteractable>();
        _grabInteractable.firstSelectEntered.AddListener(_ => OnHeldChanged?.Invoke());
        _grabInteractable.lastSelectExited.AddListener(_ => OnHeldChanged?.Invoke());
        _fullScale = transform.localScale;
        _spot = Cursor.GetComponentInChildren<MeshRenderer>(true);
        _spotLook = new MaterialPropertyBlock();
        transform.localScale = _fullScale * HiddenScale;
        SetPlacing(false);
    }

    public void Rise()
    {
        HasRisen = true;
        _spotLight = 0;
        enabled = true;
        Cursor.SetActive(true);
        // Grabbing sets the scale too, so it has to wait until the sun has grown to its full size.
        transform.DOScale(_fullScale, AppearDuration)
            .SetEase(Ease.OutCubic)
            .OnComplete(() => SetPlacing(true))
            .SetLink(gameObject);
    }

    private void Update()
    {
        var sun = transform.position;
        // The raycast manager is switched off in the scene on purpose: it finds planes without running, and running it
        // starts the headset's depth raycaster, which fails until the player shares the room.
        var hitSurface = _raycastManager.Raycast(new Ray(sun, Vector3.down), _hits, TrackableType.PlaneWithinPolygon);
        ShineOn(hitSurface ? _hits[0].pose.position : new Vector3(sun.x, _playerRig.FloorHeight, sun.z), sun.y);
    }

    private void ShineOn(Vector3 place, float sunHeight)
    {
        var isOther = Mathf.Abs(place.y - _spotPlace.y) > SameSurface;
        _spotLight = Mathf.MoveTowards(_spotLight, isOther ? 0 : 1, Time.deltaTime / (isOther ? SpotOffDuration : SpotOnDuration));
        if (_spotLight <= 0)
            _spotPlace = place;
        else if (!isOther)
            _spotPlace = Vector3.Lerp(_spotPlace, place, Smoothing.Step(GlideSpeed));

        var height = Mathf.Max(0, sunHeight - _spotPlace.y);
        var size = transform.lossyScale.x / _fullScale.x;
        Cursor.transform.position = _spotPlace;
        _spot.transform.localScale = Vector3.one * ((SmallestSpot + SpotGrowth * height) / transform.lossyScale.x);
        _spotLook.SetFloat(Strength, SpotStrength * _spotLight * Mathf.Min(1, size) / (1 + SpotFading * height * height));
        _spot.SetPropertyBlock(_spotLook);
    }

    public void StartPlacing() => SetPlacing(true);

    public void StopPlacing()
    {
        // The player can also leave while the sun still appears.
        transform.DOKill(true);
        SetPlacing(false);
    }

    private void SetPlacing(bool placing)
    {
        _grabInteractable.enabled = placing;
        // Otherwise the sun would block pointing at the planets behind it.
        _sunCollider.enabled = placing;
        Cursor.SetActive(placing);
        enabled = placing;
    }
}
