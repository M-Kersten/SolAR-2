using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the page of the passport with the story: when the game starts, and after every new trip, answer or lesson. There are two of
/// them on the sheet: the page as it is, and as it was before the last answer. So the player can see how that one is written.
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
    private SettingsModel _settingsModel;
    private TourModel _tourModel;
    private Coroutine _printing;

    public Texture Sheet => _sheet;
    /// <summary>Where the page is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 Place { get; private set; }
    public Vector4 PlaceBefore { get; private set; }
    /// <summary>Of the answer that is on the page and wasn't there before. See StoryPage.PlaceOf.</summary>
    public Vector2 NewStop { get; private set; }
    public bool IsPrinting => _printing != null;

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _document.enabled = false;
        _passportModel = App.Get<PassportModel>();
        _tourModel = App.Get<TourModel>();
        _settingsModel = App.Get<SettingsModel>();
        _settingsModel.OnLanguageChanged += Print;
        _passportModel.OnTripsChanged += Print;
        _passportModel.OnAnswered += Print;
        _passportModel.OnWritten += Print;
        _passportModel.OnLessonOpened += Print;
    }

    private void Start() => Print();

    private void OnDestroy()
    {
        _settingsModel.OnLanguageChanged -= Print;
        _passportModel.OnTripsChanged -= Print;
        _passportModel.OnAnswered -= Print;
        _passportModel.OnWritten -= Print;
        _passportModel.OnLessonOpened -= Print;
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
        NewStop = StoryPage.PlaceOf(isTold || answers.Count == 0 ? 0 : StopOf(answers[^1]));

        var pageBefore = AddPage(sheet, out var storyBefore);
        if (isTold || answers.Count == 0)
            storyBefore.Draw(answers, null, false);
        else
            storyBefore.Draw(answers.SkipLast(1).ToArray(), _passportModel.Info.Friends[StopOf(answers[^1])].Planet, false);

        // The fonts are only known after a frame
        yield return null;
        sheet.ShrinkToFit();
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

    private int StopOf(PlanetName planet) => Array.FindIndex(_passportModel.Info.Friends, friend => friend.Planet.Name == planet);

    private VisualElement AddPage(VisualElement sheet, out StoryPage story)
    {
        var page = _page.Instantiate().Q("page");
        page.Translate();
        story = new StoryPage(page, _passportModel);
        // While somebody writes in it there are no pages to turn
        page.Q("footer").visible = !_passportModel.IsWriting;
        sheet.Add(page);
        return page;
    }
}
