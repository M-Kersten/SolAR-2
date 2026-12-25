using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the pages of the trips next to each other on one sheet: when the game starts, and after every new trip. The layout
/// of a page is in PassportPage.uxml, what is on it in the Passport asset. The stamps are not on it, because the guide puts
/// them on the paper later. The first page of the passport is somewhere else: see StoryPrints.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class PassportPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;
    private const int LongestShortTitle = 9;
    private const string GuideTitle = "WUBBO";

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
    private Vector4 _placeWithoutStamp;

    public Texture Sheet => _sheet;
    /// <summary>The page in the passport of the guide.</summary>
    public Vector4 PlaceOfGuide { get; private set; }

    private int PageCount => _passportModel.Trips.Length;

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _passportModel = App.Get<PassportModel>();
        _passportModel.OnTripsChanged += Print;
    }

    private void Start() => Print();

    private void OnDestroy()
    {
        _passportModel.OnTripsChanged -= Print;
    }

    /// <summary>Where the page of a trip is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 PlaceOf(PassportTrip trip) => _places[trip];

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
        var guide = AddGuide(sheet);
        var waiting = Array.IndexOf(trips, _passportModel.Waiting);
        var withoutStamp = waiting >= 0 ? AddTrip(sheet, trips[waiting], waiting, false) : null;

        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        for (var i = 0; i < trips.Length; i++)
            _places[trips[i]] = pages[i].PlaceOn(sheet);
        PlaceOfGuide = guide.PlaceOn(sheet);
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
        if (!isMade)
            return page;

        page.Q("empty").RemoveFromHierarchy();
        var learned = page.Q("learned");
        foreach (var line in trip.Learned.Split('\n'))
            learned.Add(LabelWith(line, "page__line"));

        return page;
    }

    /// <summary>
    /// A loose page: there is nothing to turn to. It is printed once, so it has no words where the stamp comes.
    /// </summary>
    private VisualElement AddGuide(VisualElement sheet)
    {
        var page = AddPage(sheet, PageCount - 1, GuideTitle);
        page.Q("empty").RemoveFromHierarchy();
        page.Q("back").RemoveFromHierarchy();
        page.Q("number").RemoveFromHierarchy();
        return page;
    }

    private VisualElement AddPage(VisualElement sheet, int number, string title)
    {
        var page = _page.Instantiate().Q("page");
        page.Q<Label>("title").text = title;
        page.EnableInClassList("page--even", number % 2 == 1);
        page.Q<Label>("number").text = $"{number + 1} of {PageCount}";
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
