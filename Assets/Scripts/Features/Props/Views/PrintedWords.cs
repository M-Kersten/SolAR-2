using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// Prints all words of the props on one sheet when the game starts: the layout is in PrintedWords.uxml and, once for
/// every planet and landmark, in PrintedPlanet.uxml and PrintedLandmark.uxml. Every element with the class "print" is one
/// piece of text, and a prop finds its piece by the name of that element. After that the words are a picture like any
/// other, so they cost nothing.
/// </summary>
[RequireComponent(typeof(UIDocument))]
public class PrintedWords : MonoBehaviour
{
    private const string PrintClass = "print";
    // The first frame makes the layout, the second one draws it. One more, because a panel can be late.
    private const int FramesToDraw = 3;
    // On the screen of the robot there is room for two lines of large letters, or three of small ones
    private const float LargestSentence = 100;

    [SerializeField]
    private RenderTexture _sheet;

    [SerializeField]
    private VisualTreeAsset _planetPrints;

    [SerializeField]
    private VisualTreeAsset _landmarkPrints;

    /// <summary>From now on the props can show their words.</summary>
    public event Action OnPrinted;

    private readonly Dictionary<(string Print, ScriptableObject About), Vector4> _places = new();

    private IEnumerator Start()
    {
        var document = GetComponent<UIDocument>();
        var sheet = document.rootVisualElement.Q("sheet");
        var printed = new Dictionary<VisualElement, ScriptableObject>();
        var planets = App.Get<PlanetModel>().PlanetInfos;
        foreach (var planet in planets)
        {
            var prints = _planetPrints.Instantiate();
            Fill(prints, planet);
            printed[prints] = planet;
            sheet.Add(prints);
        }

        // After all planets: these are wider, so in between they would leave holes on the sheet
        foreach (var landmark in planets.SelectMany(planet => planet.LandmarkInfos))
        {
            var prints = _landmarkPrints.Instantiate();
            Fill(prints, landmark);
            printed[prints] = landmark;
            sheet.Add(prints);
        }

        // The fonts are only known after a frame
        yield return null;
        sheet.Query<Label>(className: "print-sign").ForEach(ShrinkLongSentence);

        for (var frame = 0; frame < FramesToDraw; frame++)
            yield return null;

        foreach (var (prints, about) in printed)
            RememberPlaces(prints, about, sheet);
        RememberPlaces(sheet.Q("everywhere"), null, sheet);

        _sheet.GenerateMips();
        // The picture stays, the panel is not needed any more
        document.enabled = false;
        OnPrinted?.Invoke();
    }

    /// <summary>Where a piece of text is on the sheet: X, Y, width and height in texture coordinates.</summary>
    public Vector4 PlaceOf(string print, ScriptableObject about = null) => _places[(print, about)];

    private static void Fill(VisualElement prints, PlanetInfo planet)
    {
        var planetName = planet.Name.ToString();
        prints.Q<Label>("tag").text = planetName;
        prints.Q<Label>("ticket").text = planetName.ToUpperInvariant();
        prints.Q<Label>("plate").text = planetName.ToUpperInvariant();
        prints.Q<Label>("poster-title").text = planetName.ToUpperInvariant();
        prints.Q<Label>("sign").text = planet.CanLand ? planet.PlanetWelcomeDialog.Text : "";
        prints.Q<Label>("passport-on-planet").text = planet.CanLand ? $"ON {planetName.ToUpperInvariant()}" : "";

        var facts = prints.Q("poster-facts");
        foreach (var fact in planet.Facts)
        {
            var element = new VisualElement();
            element.AddToClassList("print-fact");
            element.Add(FactLine(fact.Label, "print-fact__label"));
            element.Add(FactLine(fact.Value, "print-fact__value"));
            facts.Add(element);
        }
    }

    private static void Fill(VisualElement prints, LandmarkInfo landmark)
    {
        prints.Q<Label>("tag").text = landmark.Name;
        prints.Q<Label>("invitation").text = landmark.InvitationDialog.Text;
        prints.Q<Label>("sign").text = landmark.WelcomeDialog.Text;
    }

    private static void ShrinkLongSentence(Label sign)
    {
        var size = sign.MeasureTextSize(sign.text, sign.contentRect.width, VisualElement.MeasureMode.Exactly, 0,
            VisualElement.MeasureMode.Undefined);
        sign.EnableInClassList("print-sign--long", size.y > LargestSentence);
    }

    private static Label FactLine(string text, string className)
    {
        var line = new Label(text);
        line.AddToClassList(className);
        return line;
    }

    private void RememberPlaces(VisualElement prints, ScriptableObject about, VisualElement sheet)
    {
        foreach (var print in prints.Query(className: PrintClass).Build())
            _places[(print.name, about)] = print.PlaceOn(sheet);
    }
}
