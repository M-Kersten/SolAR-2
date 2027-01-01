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
    /// <summary>Through clouds with something in them to look at. A part of the normal speed.</summary>
    private const float DriftingPace = .45f;

    /// <summary>For the controllers in the hands of the player. The deck itself never shakes.</summary>
    private const float ThudStrength = .35f;
    private const float ThudDuration = .08f;

    [SerializeField, Tooltip("Where the player lands")]
    private PaintedStopView _stop;

    [SerializeField]
    private CloudBankView _clouds;

    [SerializeField]
    private DeckLightView _light;

    [SerializeField, Tooltip("On the way to some places it sails through a storm. Empty when there is none")]
    private StormRideView _storm;

    [SerializeField, Tooltip("A loop. It gets louder when the deck is in the clouds")]
    private AudioSource _wind;

    [SerializeField, Range(0, 1)]
    private float _loudestWind = .5f;

    private FaderModel _faderModel;
    private LandmarkController _landmarkController;
    private LandmarkModel _landmarkModel;
    private PaintedPlaceView _place;
    private PlayerRig _playerRig;
    /// <summary>How the deck came here: up is more than 0.</summary>
    private float _climb;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _landmarkController = App.Get<LandmarkController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _playerRig = App.Get<PlayerRig>();
        _place = GetComponent<PaintedPlaceView>();

        _landmarkModel.OnSetSail += SetSail;
        _faderModel.OnReveal += Land;
    }

    private void Start() => Show(0, _stop.LightClouds);

    private void OnDestroy()
    {
        _landmarkModel.OnSetSail -= SetSail;
        _faderModel.OnReveal -= Land;
    }

    /// <summary>The player came down on the deck, so what hangs loose on it still moves when they see it.</summary>
    private void Land()
    {
        _light.Shake();
        _playerRig.Vibrate(ThudStrength, ThudDuration);
    }

    private void SetSail(LandmarkView destination) => StartCoroutine(Sail(destination));

    /// <summary>
    /// To another side of the place where the deck is, in the middle of what somebody tells there. This side only hides
    /// its clouds and moons, so the deck can come back. It goes on when the player sees nothing but clouds, and then everything
    /// can get ready for <see cref="ComeAround"/>.
    /// </summary>
    /// <param name="heading">Where that is, in the world</param>
    public IEnumerator GoAround(PaintedStopView side, Vector3 heading)
    {
        _landmarkController.GoAround();
        yield return CloseClouds(heading);

        var (light, dark) = (_stop.LightClouds, _stop.DarkClouds);
        _stop.Light.enabled = false;
        // The clouds and the moons of this side are not on the other one
        _stop.Painting.gameObject.SetActive(false);
        _stop = side;
        _stop.Light.enabled = true;
        _stop.Painting.gameObject.SetActive(true);
        _place.Repaint(_stop);
        yield return StayInClouds(heading, light, dark);
    }

    /// <summary>The deck comes out of the clouds on that side.</summary>
    public IEnumerator ComeAround(Vector3 heading)
    {
        _landmarkController.ComeAround();
        yield return OpenClouds(heading);
    }

    /// <summary>The light changed at the place where the deck is, for example because it becomes night.</summary>
    public void ShowLight()
    {
        _light.Show(_stop, _stop.LightClouds, 0);
        _place.Shine(_stop.LightAround);
    }

    private IEnumerator Sail(LandmarkView destination)
    {
        // Back from a place far above or below, the deck goes the other way again
        var climb = destination.Info.Climb == 0 ? -_climb : destination.Info.Climb;
        _climb = destination.Info.Climb;
        var heading = Vector3.Slerp(_playerRig.FlatDirectionTo(destination.Middle), Vector3.up * Mathf.Sign(climb), Mathf.Abs(climb));
        var next = Resources.LoadAsync<PaintedStopView>(PaintedPlaces + destination.Info.PaintedStop);
        yield return CloseClouds(heading);

        // Nearly always ready by now
        var (light, dark) = CloudsOnTheWay;
        while (!next.isDone)
        {
            Show(1, light, heading, false);
            yield return null;
        }

        Destroy(_stop.gameObject);
        _stop = Instantiate((PaintedStopView)next.asset, transform, false);
        _place.Repaint(_stop);
        _landmarkController.ComeNear(_stop.Sight, _stop.Landmarks);

        // Unity destroys the last stop at the end of the frame. Until then its pictures are still in use
        Show(1, light, heading, false);
        yield return null;
        Resources.UnloadUnusedAssets();

        while (_storm != null && _storm.IsRaging)
        {
            Show(1, light, heading, false);
            yield return null;
        }

        yield return StayInClouds(heading, light, dark);
        _landmarkController.Dock();
        yield return OpenClouds(heading);
    }

    // --- In the clouds ---

    private IEnumerator CloseClouds(Vector3 heading)
    {
        _wind.Play();
        _light.Shake();
        for (var time = 0f; time < LandmarkModel.CloudsClosingTime; time += Time.deltaTime)
        {
            // Into a storm it gets dark on the way in
            var cover = Mathf.SmoothStep(0, 1, time / LandmarkModel.CloudsClosingTime);
            var color = Color.Lerp(_stop.LightClouds, CloudsOnTheWay.light, cover);
            _clouds.SetColors(color, Color.Lerp(_stop.DarkClouds, CloudsOnTheWay.dark, cover));
            Show(cover, color, heading, false);
            yield return null;
        }

        _clouds.SetColors(CloudsOnTheWay.light, CloudsOnTheWay.dark);
        Show(1, CloudsOnTheWay.light, heading, false);
    }

    /// <summary>Those of the place where the deck comes from, or of a storm.</summary>
    private (Color light, Color dark) CloudsOnTheWay => _storm != null && _storm.IsRaging
        ? (_storm.LightClouds, _storm.DarkClouds)
        : (_stop.LightClouds, _stop.DarkClouds);

    /// <summary>From day to night, or back.</summary>
    /// <param name="light">Of the clouds where the deck comes from, and so is the dark color</param>
    private IEnumerator StayInClouds(Vector3 heading, Color light, Color dark)
    {
        for (var time = 0f; time < HiddenTime; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / HiddenTime);
            var color = Color.Lerp(light, _stop.LightClouds, passed);
            _clouds.SetColors(color, Color.Lerp(dark, _stop.DarkClouds, passed));
            Show(1, color, heading, false);
            yield return null;
        }

        _clouds.SetColors(_stop.LightClouds, _stop.DarkClouds);
    }

    private IEnumerator OpenClouds(Vector3 heading)
    {
        for (var time = 0f; time < LandmarkModel.CloudsOpeningTime; time += Time.deltaTime)
        {
            Show(Mathf.SmoothStep(1, 0, time / LandmarkModel.CloudsOpeningTime), _stop.LightClouds, heading, true);
            yield return null;
        }

        Show(0, _stop.LightClouds, heading, true);
        _wind.Stop();
    }

    private void Show(float cover, Color cloudColor, Vector3 heading, bool isOpening)
    {
        _clouds.Pace = _landmarkModel.IsDrifting ? DriftingPace : 1;
        _clouds.Sail(cover, heading, isOpening);
        _light.Blow(_clouds.Wind);
        Show(cover, cloudColor);
    }

    private void Show(float cover, Color cloudColor)
    {
        if (_stop.Hide(cover))
            _light.Shake();
        _stop.Drift(_clouds.Travelled);
        _light.Show(_stop, cloudColor, cover);
        _place.Cover(_light.LightIn(cloudColor), cover);
        _wind.volume = _loudestWind * cover;
    }
}
