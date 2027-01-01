using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Draws a circle around every place where the player can go, like on the map in the passport. When the player arrives
/// somewhere, the circles are drawn one after the other. They are calm, and get clearer when a hand comes close. Where the
/// player has been, a faint circle with a check is left.
/// </summary>
public class LandmarkRingsView : MonoBehaviour
{
    // From the middle to the line as the player sees it, in degrees
    private const float SmallestAngle = 2.3f;
    private const float LargestAngle = 5.2f;
    /// <summary>Around a loose thing, or somebody right next to the player: those get a circle around all of them.</summary>
    private const float LargestAngleAroundThing = 11;
    private const float Margin = 1.2f;
    /// <summary>Two circles that are close together get smaller until they don't cross, but not smaller than this.</summary>
    private const float SmallestBesideOther = 1.7f;

    // In metres. A circle that is closer than its place floats in front of it, and then two eyes can see only one of them sharp. Beyond the
    // last one they see no difference any more. Right behind a place its circle would be hidden
    private const float FurthestAway = 200;
    private const float LeastNearness = .8f;

    // In seconds
    private const float FirstDelay = .6f;
    private const float Interval = .45f;
    private const float DrawingTime = .8f;
    private const float FadeTime = .3f;

    // How clear a circle is
    private const float Resting = .6f;
    private const float Visited = .3f;
    private const float VisitedCheck = .75f;
    // Between the beam and the middle of the place, in degrees
    private const float CloseBeam = 7;
    private const float FarBeam = 16;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField]
    private DrawnRingView _ringPrefab;

    private readonly List<Circle> _circles = new();
    private ExplanationModel _explanationModel;
    private FaderModel _faderModel;
    private LandmarkModel _landmarkModel;
    private PlayerRig _playerRig;
    private float _pointedAtSince;
    private float _nextStart;

    private void Awake()
    {
        _explanationModel = App.Get<ExplanationModel>();
        _faderModel = App.Get<FaderModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _playerRig = App.Get<PlayerRig>();
        _landmarkModel.OnPointedAtChanged += RememberPointing;
    }

    private void OnDestroy() => _landmarkModel.OnPointedAtChanged -= RememberPointing;

    private void RememberPointing() => _pointedAtSince = Time.time;

    /// <summary>After the place and the player have moved.</summary>
    private void LateUpdate()
    {
        // The player arrives somewhere else in the dark
        if (_faderModel.IsFading)
            _circles.ForEach(circle => circle.Presence = 0);

        foreach (var place in _landmarkModel.All)
            if (IsMarked(place) && !_circles.Exists(circle => circle.Place == place))
                Draw(place);

        foreach (var circle in _circles)
            if (circle.Place != null)
                Aim(circle);
        for (var i = _circles.Count - 1; i >= 0; i--)
            Show(_circles[i]);
    }

    /// <summary>The player can point at it now. Who stands next to the player gets a circle until they have met.</summary>
    private bool IsMarked(LandmarkView place)
    {
        return place.Target.enabled && !_faderModel.IsFading && !(place.IsNearby && _landmarkModel.HasVisited(place.Info));
    }

    private void Draw(LandmarkView place)
    {
        _nextStart = Mathf.Max(_nextStart + Interval, Time.time + FirstDelay);
        _circles.Add(new Circle { Place = place, Ring = Instantiate(_ringPrefab, transform), Start = _nextStart });
    }

    private void Aim(Circle circle)
    {
        var place = circle.Place;
        circle.Way = place.Middle - _playerRig.Camera.transform.position;
        var visible = Mathf.Atan(place.Radius / circle.Way.magnitude) * Mathf.Rad2Deg;
        var largest = place.IsNearby || place.IsLoose ? LargestAngleAroundThing : LargestAngle;
        circle.Angle = Mathf.Clamp(visible * Margin, SmallestAngle, largest);
    }

    private void Show(Circle circle)
    {
        var place = circle.Place;
        var isMarked = place != null && IsMarked(place);
        var isShown = isMarked && (HeldOn(place) > 0 || !IsInTheWay(circle) && !IsBehindDrawing(circle));
        circle.Presence = Mathf.MoveTowards(circle.Presence, isShown ? 1 : 0, Time.deltaTime / FadeTime);
        if (!isMarked && circle.Presence <= 0)
        {
            Destroy(circle.Ring.gameObject);
            _circles.Remove(circle);
            return;
        }

        var hasVisited = place != null && _landmarkModel.HasVisited(place.Info);
        var strength = Mathf.Lerp(hasVisited ? Visited : Resting, 1, ClosenessOfBeam(circle.Way));
        var distance = Mathf.Min(Mathf.Max(circle.Way.magnitude - RadiusOf(place), circle.Way.magnitude * LeastNearness), FurthestAway);
        circle.Ring.Show(
            _playerRig.Camera.transform.position + circle.Way.normalized * distance,
            Mathf.Min(circle.Angle, RoomFor(circle)),
            strength * circle.Presence,
            Mathf.SmoothStep(0, 1, (Time.time - circle.Start) / DrawingTime),
            HeldOn(place),
            hasVisited ? VisitedCheck * circle.Presence : 0);
    }

    private static float RadiusOf(LandmarkView place) => place != null ? place.Radius : 0;

    /// <summary>From 0 to 1. While the robot asks about the place, its circle stays full.</summary>
    private float HeldOn(LandmarkView place)
    {
        if (place == null)
            return 0;
        if (place == _landmarkModel.Invited)
            return 1;

        return place == _landmarkModel.PointedAt ? (Time.time - _pointedAtSince) / LandmarkController.PointingTime : 0;
    }

    /// <summary>
    /// Two places in the same direction would get two circles through each other. Then the one where the player has been makes
    /// room, until a hand points at it.
    /// </summary>
    private bool IsInTheWay(Circle circle)
    {
        return _landmarkModel.HasVisited(circle.Place.Info) && _circles.Exists(other => other.Place != null
            && !_landmarkModel.HasVisited(other.Place.Info) && Vector3.Angle(circle.Way, other.Way) < SmallestBesideOther * 2);
    }

    /// <summary>While somebody explains something, a circle behind the drawing would look like a part of it.</summary>
    private bool IsBehindDrawing(Circle circle)
    {
        if (_explanationModel.Current == null || _playerRig.InUse == null)
            return false;

        var (middle, size) = _playerRig.InUse.Value;
        var way = middle - _playerRig.Camera.transform.position;
        var half = Mathf.Atan(size.x / 2 / way.magnitude) * Mathf.Rad2Deg;
        return Vector3.Angle(circle.Way, way) < half + circle.Angle;
    }

    /// <summary>A circle that is not there doesn't need any.</summary>
    private float RoomFor(Circle circle)
    {
        var room = LargestAngleAroundThing;
        foreach (var other in _circles)
            if (other != circle)
                room = Mathf.Min(room, Mathf.Lerp(LargestAngleAroundThing, Vector3.Angle(circle.Way, other.Way) / 2, other.Presence));

        return Mathf.Max(room, SmallestBesideOther);
    }

    private float ClosenessOfBeam(Vector3 way)
    {
        var angle = FarBeam;
        foreach (var hand in Hands)
        {
            var pointer = _playerRig.PointerOf(hand);
            if (pointer != null)
                angle = Mathf.Min(angle, Vector3.Angle(pointer.BeamOrigin().forward, way));
        }

        return Mathf.InverseLerp(FarBeam, CloseBeam, angle);
    }

    private class Circle
    {
        /// <summary>Null when it is gone, together with the planet.</summary>
        public LandmarkView Place;
        public DrawnRingView Ring;
        public float Start;
        /// <summary>From 0 to 1.</summary>
        public float Presence = 1;
        /// <summary>From the eyes to the middle of the place.</summary>
        public Vector3 Way;
        public float Angle;
    }
}
