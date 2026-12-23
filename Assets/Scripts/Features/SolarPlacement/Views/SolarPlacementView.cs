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

    public GameObject Cursor;
    [SerializeField]
    private Collider _sunCollider;

    private readonly List<ARRaycastHit> _hits = new();
    private XRGrabInteractable _grabInteractable;
    private ARRaycastManager _raycastManager;
    private PlayerRig _playerRig;

    public event Action OnFirstGrabbed;

    private void Awake()
    {
        _raycastManager = App.Get<ARRaycastManager>();
        _playerRig = App.Get<PlayerRig>();
        _grabInteractable = GetComponent<XRGrabInteractable>();
        _grabInteractable.selectEntered.AddListener(OnGrabbed);
        Cursor.SetActive(true);
    }

    private void Start()
    {
        // Grabbing sets the scale too, so it has to wait until the sun has grown to its full size.
        _grabInteractable.enabled = false;
        transform.DOScale(transform.localScale, AppearDuration)
            .From(0)
            .SetEase(Ease.InOutQuad)
            .OnComplete(() => _grabInteractable.enabled = true)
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

    public void StopPlacing()
    {
        // The sun's collider would otherwise block pointing at the planets behind it.
        _grabInteractable.enabled = false;
        _sunCollider.enabled = false;
        Cursor.SetActive(false);
        enabled = false;
    }
}
