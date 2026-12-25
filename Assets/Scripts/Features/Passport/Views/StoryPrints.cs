using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the page of the passport with the story: when the game starts, and after every new trip or answer. There are two of
/// them on the sheet: the page as it is, and as it was before the last line. So the player can see how that line is written.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class StoryPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;

    [SerializeField]
    private RenderTexture _sheet;

    [SerializeField]
    private VisualTreeAsset _page;

    /// <summary>The page is new.</summary>
    public event Action OnPrinted;

    private UIDocument _document;
    private PassportModel _passportModel;
    private TourModel _tourModel;
    private Coroutine _printing;

    public Texture Sheet => _sheet;
    /// <summary>Where the page is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 Place { get; private set; }
    public Vector4 PlaceBefore { get; private set; }
    public bool IsPrinting => _printing != null;

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _document.enabled = false;
        _passportModel = App.Get<PassportModel>();
        _tourModel = App.Get<TourModel>();
        _passportModel.OnTripsChanged += Print;
        _passportModel.OnAnswered += Print;
        _passportModel.OnWritten += Print;
    }

    private void Start() => Print();

    private void OnDestroy()
    {
        _passportModel.OnTripsChanged -= Print;
        _passportModel.OnAnswered -= Print;
        _passportModel.OnWritten -= Print;
    }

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
        var answers = _passportModel.Answers;
        var isTold = _passportModel.IsStoryTold;
        var page = AddPage(sheet, out var story);
        story.Draw(answers, _tourModel.NextAnswer, isTold);

        var pageBefore = AddPage(sheet, out var storyBefore);
        if (isTold || answers.Count == 0)
            storyBefore.Draw(answers, null, false);
        else
            storyBefore.Draw(answers.SkipLast(1).ToArray(), PlanetOf(answers[^1]), false);

        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        Place = page.PlaceOn(sheet);
        PlaceBefore = pageBefore.PlaceOn(sheet);
        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        _document.enabled = false;
        _printing = null;
        OnPrinted?.Invoke();
    }

    private PlanetInfo PlanetOf(PlanetName name)
    {
        return _passportModel.Info.Friends.Single(friend => friend.Planet.Name == name).Planet;
    }

    private VisualElement AddPage(VisualElement sheet, out StoryPage story)
    {
        var page = _page.Instantiate().Q("page");
        story = new StoryPage(page, _passportModel.Info);
        // While somebody writes in it there are no pages to turn
        page.Q("footer").visible = !_passportModel.IsWriting;
        sheet.Add(page);
        return page;
    }
}
