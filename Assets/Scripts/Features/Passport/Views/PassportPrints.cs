using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the pages of the trips on one sheet, and the photos that hang on them: when the game starts, after every new trip, and in
/// every new language. The layout of a page is in TripPage.uxml, what is on it in the Passport asset. The stamps are not on it,
/// because the guide puts them on the paper later. The first page of the passport is somewhere else: see StoryPrints.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class PassportPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;
    private const string GuideTitle = "WUBBO";

    [SerializeField]
    private RenderTexture _sheet;

    [SerializeField]
    private VisualTreeAsset _page;

    [SerializeField, Tooltip("In the passport of the guide. It is half as wide")]
    private VisualTreeAsset _guidePage;

    /// <summary>The pages are new, or have another place on the sheet.</summary>
    public event Action OnPrinted;

    private readonly Dictionary<PassportTrip, Vector4> _places = new();
    private readonly Dictionary<PassportTrip, Vector4> _photos = new();
    private UIDocument _document;
    private PassportModel _passportModel;
    private SettingsModel _settingsModel;
    private Coroutine _printing;
    private Vector4 _placeWithoutStamp;

    public Texture Sheet => _sheet;
    /// <summary>The page in the passport of the guide.</summary>
    public Vector4 PlaceOfGuide { get; private set; }

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _passportModel = App.Get<PassportModel>();
        _passportModel.OnTripsChanged += Print;
        _settingsModel = App.Get<SettingsModel>();
        _settingsModel.OnLanguageChanged += Print;
    }

    private void Start() => Print();

    private void OnDestroy()
    {
        _passportModel.OnTripsChanged -= Print;
        _settingsModel.OnLanguageChanged -= Print;
    }

    /// <summary>Where the page of a trip is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 PlaceOf(PassportTrip trip) => _places[trip];

    /// <summary>The same for the photo on that page. There is one after every trip.</summary>
    public Vector4 PhotoOf(PassportTrip trip) => _photos[trip];

    /// <summary>The page of the trip that still waits for its stamp, as it was before the trip.</summary>
    public Vector4 PlaceWithoutStamp() => _placeWithoutStamp;

    private void Print()
    {
        if (_printing != null)
            StopCoroutine(_printing);

        _printing = StartCoroutine(PrintPages());
    }

    private IEnumerator PrintPages()
    {
        // Makes a new, empty panel
        _document.enabled = false;
        _document.enabled = true;
        var sheet = _document.rootVisualElement.Q("sheet");
        var trips = _passportModel.Trips;
        var pages = trips.Select((trip, number) => AddTrip(sheet, trip, number, _passportModel.HasMade(trip))).ToArray();
        var waiting = Array.IndexOf(trips, _passportModel.Waiting);
        var withoutStamp = waiting >= 0 ? AddTrip(sheet, trips[waiting], waiting, false) : null;
        var guide = AddGuide(sheet);
        var photos = AddPhotos(sheet, trips.Where(_passportModel.HasMade));

        // The fonts are only known after a frame
        yield return null;
        sheet.ShrinkToFit();
        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        for (var i = 0; i < trips.Length; i++)
            _places[trips[i]] = pages[i].PlaceOn(sheet);
        PlaceOfGuide = guide.PlaceOn(sheet);
        foreach (var (trip, photo) in photos)
            _photos[trip] = photo.PlaceOn(sheet);
        if (withoutStamp != null)
            _placeWithoutStamp = withoutStamp.PlaceOn(sheet);

        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        _document.enabled = false;
        OnPrinted?.Invoke();
    }

    private VisualElement AddTrip(VisualElement sheet, PassportTrip trip, int number, bool isMade)
    {
        var count = _passportModel.Trips.Length;
        var page = _page.Instantiate().Q("page");
        page.Translate();
        page.Q<Label>("title").text = Translation.Of(trip.Title);
        page.EnableInClassList("page--even", number % 2 == 1);
        page.Q<Label>("number").text = Translation.Of("{0} of {1}", number + 1, count);
        if (number == count - 1)
            page.Q("next").RemoveFromHierarchy();
        sheet.Add(page);
        if (!isMade)
            return page;

        page.Q("empty").RemoveFromHierarchy();
        var learned = page.Q("learned");
        foreach (var line in Translation.Of(trip.Learned).Split('\n'))
            learned.Add(LabelWith(line, "page__line"));
        return page;
    }

    /// <summary>It is printed once, so it has no words where the stamp comes.</summary>
    private VisualElement AddGuide(VisualElement sheet)
    {
        var page = _guidePage.Instantiate().Q("page");
        page.Q<Label>("title").text = GuideTitle;
        sheet.Add(page);
        return page;
    }

    private Dictionary<PassportTrip, VisualElement> AddPhotos(VisualElement sheet, IEnumerable<PassportTrip> trips)
    {
        var row = new VisualElement();
        row.AddToClassList("photos");
        sheet.Add(row);
        return trips.ToDictionary(trip => trip, trip => AddPhoto(row, trip));
    }

    /// <summary>Without a lesson it is a portrait of who lives there.</summary>
    private VisualElement AddPhoto(VisualElement row, PassportTrip trip)
    {
        var photo = new VisualElement { name = trip.Title };
        photo.AddToClassList("photo");
        row.Add(photo);
        if (trip.Lesson != null)
        {
            photo.AddPhoto("photo__picture", trip.Lesson);
            photo.Add(LabelWith(Translation.Of(trip.Lesson.PhotoName), "photo__name"));
            return photo;
        }

        var friend = _passportModel.Info.Friends.First(friend => trip.Planets.Contains(friend.Planet));
        var portrait = new VisualElement();
        portrait.AddToClassList("photo__picture");
        portrait.AddToClassList("photo__picture--portrait");
        portrait.style.backgroundImage = friend.Portrait;
        photo.Add(portrait);
        photo.Add(LabelWith(Translation.Of(friend.Name), "photo__name"));
        return photo;
    }

    private static Label LabelWith(string text, string className)
    {
        var label = new Label(text);
        label.AddToClassList(className);
        return label;
    }
}
