using System;
using System.Collections;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints the map in the passport: the places around the player on a planet. That happens each time that they open it, on a
/// small sheet of its own, because it shows in which direction everything is. The layout is in MapPage.uxml.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class MapPrints : MonoBehaviour
{
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;
    private const int LongestShortTitle = 14;

    [SerializeField]
    private RenderTexture _sheet;

    [SerializeField]
    private VisualTreeAsset _page;

    /// <summary>The map is new.</summary>
    public event Action OnPrinted;

    private UIDocument _document;
    private MapGuide _guide;
    private Coroutine _printing;

    public Texture Sheet => _sheet;

    /// <summary>In space and at home there is no map.</summary>
    public bool IsPrinted => _guide.Here != null;
    /// <summary>Where the map is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 Place { get; private set; }

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _document.enabled = false;
        _guide = new MapGuide();
    }

    /// <summary>It takes a few frames, less than the passport needs to open.</summary>
    /// <param name="ahead">Where the player looks, without looking up or down. That is the top of the map</param>
    public void Print(Vector3 ahead)
    {
        if (_printing != null)
            StopCoroutine(_printing);

        if (IsPrinted)
            _printing = StartCoroutine(PrintPage(ahead));
    }

    private IEnumerator PrintPage(Vector3 ahead)
    {
        // Makes a new, empty panel
        _document.enabled = false;
        _document.enabled = true;
        var sheet = _document.rootVisualElement.Q("sheet");
        var page = AddPage(sheet, _guide.Here.Name.ToString(), _guide.Advise(ahead));

        // The fonts and the size of the map are only known after a frame
        yield return null;
        var names = new MapNames(page.Q("names"));
        new PlaceMap(page, names, _guide).Draw(page.Q("map").contentRect.center, ahead);
        yield return null;
        names.Settle();

        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        Place = page.PlaceOn(sheet);
        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        _document.enabled = false;
        _printing = null;
        OnPrinted?.Invoke();
    }

    private VisualElement AddPage(VisualElement sheet, string title, MapAdvice advice)
    {
        var page = _page.Instantiate().Q("page");
        page.Q<Label>("title").text = title;
        page.Q<Label>("advice").text = advice.Title;
        page.Q<Label>("advice").EnableInClassList("map__advice--long", advice.Title.Length > LongestShortTitle);
        page.Q<Label>("first-line").text = advice.FirstLine;
        page.Q<Label>("second-line").text = advice.SecondLine;
        var symbol = page.Q("symbol");
        symbol.AddToClassList($"map__symbol--{advice.Symbol.ToString().ToLowerInvariant()}");
        symbol.style.rotate = new Rotate(advice.Direction);
        sheet.Add(page);
        return page;
    }
}
