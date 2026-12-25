using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>The suitcase of Venera 13 on its folding stand, as high as the player needs. The lid opens by itself.</summary>
public class TravelCaseView : MonoBehaviour
{
    private const float ClosedAngle = 88;
    private const float OpenAngle = -14;
    private const float OpenDuration = .7f;
    // The player looks down into it, but still sees Venera 13 over the lid
    private const float BelowEyes = .845f;
    private const float Lowest = .3f;
    private const float Highest = .72f;

    [SerializeField, Tooltip("Turns around the hinge")]
    private Transform _lid;

    [SerializeField]
    private Transform _stand;

    [SerializeField, Tooltip("How high the stand was made, in metres")]
    private float _standHeight = .605f;

    [SerializeField]
    private AudioSource _openSound;

    private PlanetModel _planetModel;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _planetModel.OnSpawnedOnPlanet += FitPlayer;
        _lid.localRotation = Quaternion.Euler(-ClosedAngle, 0, 0);
    }

    private void OnDestroy() => _planetModel.OnSpawnedOnPlanet -= FitPlayer;

    public IEnumerator Open()
    {
        _openSound.Play();
        yield return _lid.DOLocalRotate(new Vector3(-OpenAngle, 0, 0), OpenDuration).SetEase(Ease.OutBack).SetLink(gameObject).WaitForCompletion();
    }

    /// <summary>A child has other eyes than a grown-up, and somebody who sits too.</summary>
    private void FitPlayer(Vector3 ground)
    {
        var height = Mathf.Clamp(_playerRig.Camera.transform.position.y - _playerRig.FloorHeight - BelowEyes, Lowest, Highest);
        var place = transform.position;
        place.y = ground.y + height;
        transform.position = place;
        _stand.localScale = new Vector3(1, height / _standHeight, 1);
    }
}
