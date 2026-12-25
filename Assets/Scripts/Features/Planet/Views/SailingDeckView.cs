using System.Collections;
using UnityEngine;

/// <summary>
/// A lookout deck that sails to other places on its planet. A painting only looks right from one point, so the deck can't
/// really move through it. Instead it sails into a bank of clouds, and while the player sees nothing else, the next painting
/// takes the place of this one. The deck stays still under their feet, or they would get dizzy.
/// </summary>
[RequireComponent(typeof(PaintedPlaceView))]
public class SailingDeckView : MonoBehaviour
{
    private const string PaintedPlaces = "Places/";

    private const float HiddenTime = 1.8f;

    [SerializeField, Tooltip("Where the player lands")]
    private PaintedStopView _stop;

    [SerializeField]
    private CloudBankView _clouds;

    [SerializeField]
    private DeckLightView _light;

    [SerializeField, Tooltip("A loop. It gets louder when the deck is in the clouds")]
    private AudioSource _wind;

    [SerializeField, Range(0, 1)]
    private float _loudestWind = .5f;

    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private PaintedPlaceView _place;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _playerRig = App.Get<PlayerRig>();
        _place = GetComponent<PaintedPlaceView>();

        _landmarkModel.OnSetSail += SetSail;
    }

    private void Start() => Show(0, _stop.LightClouds);

    private void OnDestroy()
    {
        _landmarkModel.OnSetSail -= SetSail;
    }

    private void SetSail(LandmarkView destination) => StartCoroutine(Sail(destination));

    private IEnumerator Sail(LandmarkView destination)
    {
        var climb = destination.Info.Climb;
        var heading = Vector3.Slerp(_playerRig.FlatDirectionTo(destination.Middle), Vector3.up * Mathf.Sign(climb), Mathf.Abs(climb));
        var next = Resources.LoadAsync<PaintedStopView>(PaintedPlaces + destination.Info.PaintedStop);
        var light = _stop.LightClouds;
        var dark = _stop.DarkClouds;

        _wind.Play();
        _clouds.SetColors(light, dark);
        for (var time = 0f; time < LandmarkModel.CloudsClosingTime; time += Time.deltaTime)
        {
            var cover = Mathf.SmoothStep(0, 1, time / LandmarkModel.CloudsClosingTime);
            _clouds.Sail(cover, heading, false);
            Show(cover, light);
            yield return null;
        }

        // Nearly always ready by now
        while (!next.isDone)
        {
            _clouds.Sail(1, heading, false);
            Show(1, light);
            yield return null;
        }

        Destroy(_stop.gameObject);
        _stop = Instantiate((PaintedStopView)next.asset, transform, false);
        _place.Repaint(_stop);
        _landmarkController.ComeNear(_stop.Sight, _stop.Landmarks);

        // From day to night, or back
        var isCleaned = false;
        for (var time = 0f; time < HiddenTime; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / HiddenTime);
            var color = Color.Lerp(light, _stop.LightClouds, passed);
            _clouds.SetColors(color, Color.Lerp(dark, _stop.DarkClouds, passed));
            _clouds.Sail(1, heading, false);
            Show(1, color);
            yield return null;

            // Unity destroys the last stop at the end of the frame. Until then its pictures are still in use
            if (!isCleaned)
                Resources.UnloadUnusedAssets();
            isCleaned = true;
        }

        _landmarkController.Dock();
        _clouds.SetColors(_stop.LightClouds, _stop.DarkClouds);
        for (var time = 0f; time < LandmarkModel.CloudsOpeningTime; time += Time.deltaTime)
        {
            var cover = Mathf.SmoothStep(1, 0, time / LandmarkModel.CloudsOpeningTime);
            _clouds.Sail(cover, heading, true);
            Show(cover, _stop.LightClouds);
            yield return null;
        }

        _clouds.Sail(0, heading, true);
        Show(0, _stop.LightClouds);
        _wind.Stop();
    }

    private void Show(float cover, Color cloudColor)
    {
        _stop.Hide(cover);
        _light.Show(_stop, cloudColor, cover);
        _wind.volume = _loudestWind * cover;
    }
}
