using System.Collections;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Prints one slide of a lesson for the screen of the guide. The layout is in LessonSlide.uxml.</summary>
[RequireComponent(typeof(UIDocument))]
public class LessonPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;

    [SerializeField]
    private RenderTexture _sheet;

    private UIDocument _document;
    private Coroutine _printing;

    public bool IsPrinting => _printing != null;

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _document.enabled = false;
    }

    /// <summary>The slide is on the sheet as soon as it doesn't print any more.</summary>
    public void Print(LessonInfo lesson, int number)
    {
        if (_printing != null)
            StopCoroutine(_printing);

        // A page that is alone needs no number
        var count = lesson.Slides.Length;
        _printing = StartCoroutine(PrintSlide(lesson.Slides[number], count > 1 ? Translation.Of("{0} of {1}", number + 1, count) : ""));
    }

    private IEnumerator PrintSlide(LessonSlide slide, string number)
    {
        // Makes a new, empty panel
        _document.enabled = false;
        _document.enabled = true;
        var page = _document.rootVisualElement;
        page.Translate();
        page.Q<Label>("title").text = Translation.Of(slide.Title);
        page.Q<Label>("text").text = Translation.Of(slide.Text);
        page.Q<Label>("caption").text = Translation.Of(slide.Caption);
        page.Q<Label>("number").text = number;
        page.Q("picture").style.backgroundImage = Translation.Of(slide.Picture);

        // The fonts are only known after a frame
        yield return null;
        page.ShrinkToFit();
        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        _document.enabled = false;
        _printing = null;
    }
}
