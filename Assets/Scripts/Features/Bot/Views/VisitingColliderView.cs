using DG.Tweening;
using UnityEngine;

/// <summary>
/// A capsule that points forward from the headset. Whatever planet it touches is the one the player looks at.
/// </summary>
[RequireComponent(typeof(Collider), typeof(Rigidbody))]
public class VisitingColliderView : MonoBehaviour
{
    private const float EnableDelay = 4;

    private Collider _collider;
    private SolarSystemModel _solarSystemModel;

    private void Awake()
    {
        _collider = GetComponent<Collider>();
        _collider.enabled = false;

        _solarSystemModel = App.Get<SolarSystemModel>();
        _solarSystemModel.OnSolarSystemSpawned += EnableAfterWelcome;
    }

    private void OnDestroy()
    {
        _solarSystemModel.OnSolarSystemSpawned -= EnableAfterWelcome;
    }

    private void EnableAfterWelcome()
    {
        DOVirtual.DelayedCall(EnableDelay, () => _collider.enabled = true).SetLink(gameObject);
    }

    private void OnTriggerEnter(Collider other)
    {
        if (other.TryGetComponent(out PlanetView planet))
            planet.Visit();
    }

    private void OnTriggerExit(Collider other)
    {
        if (other.TryGetComponent(out PlanetView planet))
            planet.Leave();
    }
}
