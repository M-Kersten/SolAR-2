using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// The page with the planet that the player stands on. They are in the middle, and the top is where they look, so everything
/// on the map is in the same direction as the real thing. The map is wide, so to the sides there is more room for the distance.
/// A red dot with a check mark is a place where they have been.
/// </summary>
public class PlaceMap
{
    // From the player to a place, in millimetres on the map. Things nearby would otherwise be on top of each other
    private const float Nearest = 19;
    /// <summary>To the side and up.</summary>
    private static readonly Vector2 Furthest = new(88, 32);
    /// <summary>In the real world, in metres. When nothing is further away, somebody nearby doesn't end up at the edge.</summary>
    private const float ShortestReach = 20;
    private const float DotRadius = 2.9f;
    private const float CheckSize = 4;
    private const float PinSize = 10.4f;
    // The point of the pin is on the player
    private const float PinHeight = 4.7f;
    private const float NameBelowPlayer = 6.4f;
    private const float NameAbovePlayer = 15;
    private const float NameDistance = 8.4f;
    private const float NameAside = 4.2f;

    private readonly LandmarkModel _landmarkModel;
    private readonly PassportModel _passportModel;
    private readonly PlayerRig _playerRig;
    private readonly MapGuide _guide;
    private readonly VisualElement _page;
    private readonly MapNames _names;

    public PlaceMap(VisualElement page, MapNames names, MapGuide guide)
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _passportModel = App.Get<PassportModel>();
        _playerRig = App.Get<PlayerRig>();
        _page = page;
        _names = names;
        _guide = guide;
    }

    /// <param name="middle">Of the map, in millimetres</param>
    /// <param name="ahead">Where the top of the map points</param>
    public void Draw(Vector2 middle, Vector3 ahead)
    {
        var lines = _page.Q("lines");
        var hills = new VisualElement();
        hills.AddToClassList("map__hills");
        hills.style.unityBackgroundImageTintColor = _guide.Here.DarkInk;
        lines.Add(hills);
        lines.AddCircle("map__distance", middle, Nearest);
        lines.AddEllipse("map__distance", middle, Furthest);

        // The paper counts down from its top
        var pin = middle - new Vector2(0, PinHeight);
        _page.Q("marks").AddMark("map__pin", pin, PinSize);
        _names.KeepFree(pin, PinSize / 2);
        var current = _landmarkModel.Current;
        _names.Add(Translation.Of(current != null ? current.Info.Name : "You"), "map__name--reached", middle,
            new Vector2(0, NameBelowPlayer), new Vector2(0, -NameAbovePlayer));
        // On the way there is nothing around the deck but clouds
        if (_landmarkModel.IsSailing)
            return;

        var places = _landmarkModel.All.Where(place => place != current).ToArray();
        var reach = places.Select(DistanceTo).Append(ShortestReach).Max();
        var next = _guide.NextPlace;
        foreach (var place in places)
        {
            var angle = _guide.DirectionTo(place.Middle, ahead) * Mathf.Deg2Rad;
            var direction = new Vector2(Mathf.Sin(angle), -Mathf.Cos(angle));
            // The edge of the map in that direction, so the direction itself stays true
            var furthest = 1 / (direction / Furthest).magnitude;
            var distance = Mathf.Lerp(Nearest, furthest, Mathf.Sqrt(DistanceTo(place) / reach));
            DrawPlace(place, middle + direction * distance, place == next);
        }
    }

    private float DistanceTo(LandmarkView place) => Vector3.Distance(_playerRig.Camera.transform.position, place.Middle);

    private void DrawPlace(LandmarkView place, Vector2 spot, bool isNext)
    {
        var marks = _page.Q("marks");
        var isSeen = _passportModel.HasSeen(place.Info);
        var dot = marks.AddCircle("map__place", spot, DotRadius);
        dot.EnableInClassList("map__place--seen", isSeen);
        dot.EnableInClassList("map__place--next", isNext);
        if (isSeen)
            marks.AddMark("map__check", spot, CheckSize);

        _names.KeepFree(spot, DotRadius);
        var style = isNext ? "map__name--next" : isSeen ? "map__name--reached" : "map__name--later";
        _names.Add(Translation.Of(place.Info.Name), style, spot,
            new Vector2(0, NameDistance), new Vector2(0, -NameDistance), new Vector2(NameAside, 0), new Vector2(-NameAside, 0));
    }
}
