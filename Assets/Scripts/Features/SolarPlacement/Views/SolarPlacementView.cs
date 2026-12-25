using System;
using System.Collections.Generic;
using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>
/// Lets the player move the sun with one hand and scale it with two, until the solar system is placed. A cursor marks
/// the spot on the table or floor below it.
/// </summary>
[RequireComponent(typeof(XRGrabInteractable))]
public class SolarPlacementView : MonoBehaviour
{
    private const float AppearDuration = 1;
    /// <summary>Nobody sees it, but the headset already makes everything ready to draw the sun.</summary>
    private const float HiddenScale = .001f;

    public GameObject Cursor;
    [SerializeField]
    private Collider _sunCollider;

    private readonly List<ARRaycastHit> _hits = new();
    private XRGrabInteractable _grabInteractable;
    private ARRaycastManager _raycastManager;
    private PlayerRig _playerRig;
    private Vector3 _fullScale;

    /// <summary>The first time the player grabs the sun, and again each time they come back to move it.</summary>
    public event Action OnFirstGrabbed;

    public bool HasRisen { get; private set; }
    public bool IsPlacing => enabled;
    public bool IsHeld => _grabInteractable.isSelected;

    private void Awake()
    {
        _raycastManager = App.Get<ARRaycastManager>();
        _playerRig = App.Get<PlayerRig>();
        _grabInteractable = GetComponent<XRGrabInteractable>();
        _fullScale = transform.localScale;
        transform.localScale = _fullScale * HiddenScale;
        SetPlacing(false);
    }

    public void Rise()
    {
        HasRisen = true;
        enabled = true;
        Cursor.SetActive(true);
        // Grabbing sets the scale too, so it has to wait until the sun has grown to its full size.
        transform.DOScale(_fullScale, AppearDuration)
            .SetEase(Ease.OutCubic)
            .OnComplete(StartPlacing)
            .SetLink(gameObject);
    }

    private void OnGrabbed(SelectEnterEventArgs args)
    {
        _grabInteractable.selectEntered.RemoveListener(OnGrabbed);
        OnFirstGrabbed?.Invoke();
    }

    private void Update()
    {
        var sun = transform.position;
        // The raycast manager is switched off in the scene on purpose: it finds planes without running, and running it
        // starts the headset's depth raycaster, which fails until the player shares the room.
        var hitSurface = _raycastManager.Raycast(new Ray(sun, Vector3.down), _hits, TrackableType.PlaneWithinPolygon);
        Cursor.transform.position = hitSurface
            ? _hits[0].pose.position
            : new Vector3(sun.x, _playerRig.FloorHeight, sun.z);
    }

    public void StartPlacing()
    {
        SetPlacing(true);
        _grabInteractable.selectEntered.AddListener(OnGrabbed);
    }

    public void StopPlacing()
    {
        // The player can also confirm while the sun still appears.
        transform.DOKill(true);
        _grabInteractable.selectEntered.RemoveListener(OnGrabbed);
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
