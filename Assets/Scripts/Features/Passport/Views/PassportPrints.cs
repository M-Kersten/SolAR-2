using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the pages of the passport next to each other on one sheet: when the game starts, and after every new trip. The
/// layout of a page is in PassportPage.uxml, what is on it in the Passport asset. The stamps are not on it, because the
/// guide puts them on the paper later.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class PassportPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;
    private const int LongestShortTitle = 9;

    [SerializeField]
    private RenderTexture _sheet;

    [SerializeField]
    private VisualTreeAsset _page;

    /// <summary>The pages are new, or have another place on the sheet.</summary>
    public event Action OnPrinted;

    private readonly Dictionary<PassportTrip, Vector4> _places = new();
    private UIDocument _document;
    private PassportModel _passportModel;
    private Coroutine _printing;
    private Vector4 _lastPlace;
    private Vector4 _placeWithoutStamp;

    private int PageCount => _passportModel.Trips.Length + 1;

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _passportModel = App.Get<PassportModel>();
        _passportModel.OnTripAdded += Print;
    }

    private void Start() => Print();

    private void OnDestroy()
    {
        _passportModel.OnTripAdded -= Print;
    }

    /// <summary>Where the page of a trip is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 PlaceOf(PassportTrip trip) => _places[trip];

    /// <summary>The page about who came first.</summary>
    public Vector4 PlaceOfLast() => _lastPlace;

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
        var last = AddLast(sheet);
        var waiting = Array.IndexOf(trips, _passportModel.Waiting);
        var withoutStamp = waiting >= 0 ? AddTrip(sheet, trips[waiting], waiting, false) : null;

        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        for (var i = 0; i < trips.Length; i++)
            _places[trips[i]] = pages[i].PlaceOn(sheet);
        _lastPlace = last.PlaceOn(sheet);
        if (withoutStamp != null)
            _placeWithoutStamp = withoutStamp.PlaceOn(sheet);

        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        _document.enabled = false;
        OnPrinted?.Invoke();
    }

    private VisualElement AddTrip(VisualElement sheet, PassportTrip trip, int number, bool isMade)
    {
        var page = AddPage(sheet, number, trip.Title);
        page.Q<Label>("title").EnableInClassList("page__title--long", trip.Title.Length > LongestShortTitle);
        page.Q("history").RemoveFromHierarchy();
        if (!isMade)
            return page;

        page.Q("empty").RemoveFromHierarchy();
        var learned = page.Q("learned");
        foreach (var line in trip.Learned.Split('\n'))
            learned.Add(LabelWith(line, "page__line"));

        return page;
    }

    private VisualElement AddLast(VisualElement sheet)
    {
        var page = AddPage(sheet, PageCount - 1, null);
        page.Q<Label>("title").AddToClassList("page__title--long");
        page.Q("empty").RemoveFromHierarchy();

        var visits = page.Q("visits");
        foreach (var visit in _passportModel.FirstVisits)
        {
            var isKnown = _passportModel.Knows(visit);
            var row = new VisualElement();
            row.AddToClassList("page__visit");
            row.EnableInClassList("page__visit--known", isKnown);
            row.Add(LabelWith(visit.Year.ToString(), "page__year"));
            var dot = new VisualElement();
            dot.AddToClassList("page__dot");
            row.Add(dot);
            row.Add(LabelWith(isKnown ? visit.Spacecraft : "", "page__craft"));
            visits.Add(row);
        }

        return page;
    }

    /// <summary>Without a title the page keeps the one from the layout.</summary>
    private VisualElement AddPage(VisualElement sheet, int number, string title)
    {
        var page = _page.Instantiate().Q("page");
        if (title != null)
            page.Q<Label>("title").text = title;

        page.EnableInClassList("page--even", number % 2 == 1);
        page.Q<Label>("number").text = $"{number + 1} of {PageCount}";
        if (number == 0)
            page.Q("back").RemoveFromHierarchy();
        if (number == PageCount - 1)
            page.Q("next").RemoveFromHierarchy();

        sheet.Add(page);
        return page;
    }

    private static Label LabelWith(string text, string className)
    {
        var label = new Label(text);
        label.AddToClassList(className);
        return label;
    }
}
