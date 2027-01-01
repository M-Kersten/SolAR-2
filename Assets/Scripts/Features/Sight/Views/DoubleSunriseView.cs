using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The end of a night of three months. When the player raises a hand, the time runs: the Sun comes up, stops, goes down again, and comes up for the
/// second time. That is what it really does here. The painting gets its light from Sunrise.hlsl.
/// </summary>
public class DoubleSunriseView : SightView
{
    // The last part of the names of the lines, in the settings of the game
    private const string BlueDotMoment = "Dot";
    private const string StopMoment = "Stop";
    private const string BackMoment = "Back";

    // In days on Earth, see MercurySun
    private const float Night = -12;
    private const float Morning = 15.7f;

    // In seconds, for a player who keeps their hand up
    private const float RiseDuration = 9;
    private const float StopDuration = 2;
    private const float SinkDuration = 7.5f;
    private const float LastRiseDuration = 10;
    private const float RewindDuration = 2.6f;
    /// <summary>Of the time, when the player has their hands down.</summary>
    private const float LazySpeed = .6f;

    private const float RaisingTime = .4f;
    /// <summary>In metres. A hand that only points is lower.</summary>
    private const float RaisedBelowEyes = .06f;
    /// <summary>In seconds. A player who doesn't do anything hears something about the stars first.</summary>
    private const float BlueDotAfter = 7;

    /// <summary>The Sun is so bright that the eyes forget the stars at once. This part of it is enough.</summary>
    private const float DazzlingPart = .55f;
    /// <summary>How high the Sun is in the painting, in degrees.</summary>
    private const float PaintedHeight = 8;
    /// <summary>Of the light from all sides in the morning, as soon as the Sun is there.</summary>
    private const float FirstShine = .2f;
    /// <summary>Everybody who is here has to know that there is a sun in this place, also when it is not up yet.</summary>
    private const float Starlight = .05f;
    private const float BuzzStrength = .3f;
    private const float BuzzDuration = .25f;

    private static readonly int RisingSun = Shader.PropertyToID("_RisingSun");
    private static readonly int RisingSunLook = Shader.PropertyToID("_RisingSunLook");

    [SerializeField]
    private Light _sun;

    [SerializeField, Tooltip("Where the Sun comes up in the painting, in degrees to the right")]
    private float _direction = 9;

    [SerializeField, Tooltip("How high the land is there, in degrees")]
    private float _horizon;

    [SerializeField, Tooltip("Of the Sun, in the morning")]
    private float _sunlight = 2.4f;

    [SerializeField, Tooltip("From all sides, when the Sun is up. Measured in the painting")]
    private PlaceLight _morningAround;

    [SerializeField, Tooltip("The real stars. They turn around the player")]
    private Transform _stars;

    private PaintedPlaceView _place;
    private PlanetModel _planetModel;
    private float _day = Night;
    private float _raised;
    private float _waited;
    private bool _wasRaised;
    private bool _toldBlueDot;
    private bool _hasSun;

    private float Height => MercurySun.HeightOn(_day) + _horizon;

    protected override void Awake()
    {
        base.Awake();
        _place = GetComponentInParent<PaintedPlaceView>();
        _planetModel = App.Get<PlanetModel>();
        // The place is as light as in its painting when the player recenters. This comes after that
        _planetModel.OnSpawnedOnPlanet += ShowSameDay;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _planetModel.OnSpawnedOnPlanet -= ShowSameDay;
    }

    private void OnEnable() => ShowDay(_day);

    private void ShowSameDay(Vector3 ground)
    {
        if (isActiveAndEnabled)
            ShowDay(_day);
    }

    /// <summary>The player leaves, and the next time it is night again.</summary>
    public override void Restore()
    {
        base.Restore();
        _waited = 0;
        if (isActiveAndEnabled)
            ShowDay(Night);
        else
            _day = Night;
    }

    public override IEnumerator Show()
    {
        // The hand has to come down before it can start again
        _wasRaised = true;
        _toldBlueDot = true;
        if (_day > Night)
        {
            var from = _day;
            for (var time = 0f; time < RewindDuration; time += Time.deltaTime)
            {
                ShowDay(Mathf.Lerp(from, Night, Mathf.SmoothStep(0, 1, time / RewindDuration)));
                yield return null;
            }

            ShowDay(Night);
        }

        yield return PassTime(MercurySun.FirstStop, RiseDuration);
        Remark(StopMoment);
        yield return new WaitForSeconds(StopDuration);
        yield return PassTime(0, SinkDuration / 2);
        Remark(BackMoment);
        yield return PassTime(MercurySun.SecondStop, SinkDuration / 2);
        yield return PassTime(Morning, LastRiseDuration);
    }

    /// <param name="end">The day on which it stops</param>
    /// <param name="duration">In seconds, for a player who helps</param>
    private IEnumerator PassTime(float end, float duration)
    {
        var speed = (end - _day) / duration;
        while (_day < end)
        {
            yield return null;
            ShowDay(Mathf.Min(end, _day + speed * (IsHandRaised() ? 1 : LazySpeed) * Time.deltaTime));
        }
    }

    protected override void Update()
    {
        base.Update();
        _raised = IsHandRaised() ? _raised + Time.deltaTime : 0;
        if (_raised <= 0)
            _wasRaised = false;
        else if (_raised > RaisingTime && !_wasRaised)
            ButtonOf(0).Choose();

        _waited += Time.deltaTime;
        if (_waited < BlueDotAfter || _toldBlueDot || !ButtonOf(0).IsOffered)
            return;

        _toldBlueDot = true;
        Remark(BlueDotMoment);
    }

    private bool IsHandRaised() => IsRaised(InteractorHandedness.Right) || IsRaised(InteractorHandedness.Left);

    private bool IsRaised(InteractorHandedness side)
    {
        var pointer = PlayerRig.PointerOf(side);
        return pointer != null && pointer.HandOrigin().position.y > PlayerRig.Camera.transform.position.y - RaisedBelowEyes;
    }

    private void ShowDay(float day)
    {
        _day = day;
        var height = Height;
        var radius = MercurySun.RadiusOn(day);
        var seen = PartAbove((height - _horizon) / radius);
        var direction = Quaternion.Euler(-height, _direction, 0) * Vector3.forward;
        var climbed = Mathf.Clamp01(height / PaintedHeight);
        var dark = 1 - Mathf.SmoothStep(0, 1, seen * (.3f + climbed) / DazzlingPart);
        Shader.SetGlobalVector(RisingSun, new Vector4(direction.x, direction.y, direction.z, height));
        Shader.SetGlobalVector(RisingSunLook, new Vector4(radius, seen, dark));

        var shine = seen * Mathf.Lerp(FirstShine, 1, climbed);
        _sun.transform.localRotation = Quaternion.LookRotation(-direction);
        _sun.intensity = Mathf.Lerp(Starlight, _sunlight, shine);
        _place.Shine(PlaceLight.Lerp(((PaintedSpot)Stop).LightAround, _morningAround, shine));

        // They come up in the same place as the Sun, but they don't wait for anything
        var turn = MercurySun.TurnOn(day) - MercurySun.TurnOn(Night);
        _stars.localRotation = Quaternion.AngleAxis(turn, Quaternion.Euler(0, _direction, 0) * Vector3.left);

        if (seen > 0 && !_hasSun)
            PlayerRig.Vibrate(BuzzStrength, BuzzDuration);
        _hasSun = seen > 0;
    }

    /// <summary>The part of a disc that is above a line, from 0 to 1.</summary>
    /// <param name="middle">How far its middle is above that line, when its radius is 1</param>
    private static float PartAbove(float middle)
    {
        middle = Mathf.Clamp(middle, -1, 1);
        return .5f + (middle * Mathf.Sqrt(1 - middle * middle) + Mathf.Asin(middle)) / Mathf.PI;
    }
}
