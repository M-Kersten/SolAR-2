using UnityEngine;

/// <summary>Lays a piece of text from the sheet of printed words on a prop.</summary>
[RequireComponent(typeof(Renderer))]
public class PropWords : MonoBehaviour
{
    private static readonly int WordsOnSheet = Shader.PropertyToID("_WordsOnSheet");

    [SerializeField, Tooltip("Empty in a place that is loaded later: then it finds the sheet itself")]
    private PrintedWords _words;

    [SerializeField, Tooltip("Name of the element in PrintedWords.uxml, PrintedPlanet.uxml or PrintedLandmark.uxml")]
    private string _print;

    [SerializeField, Tooltip("These words never change, so they can be there from the start")]
    private bool _isFixed;

    private string _shownPrint;
    private ScriptableObject _shownAbout;

    private void Awake()
    {
        if (_words != null)
            _words.OnPrinted += ShowAgain;
    }

    private void OnDestroy()
    {
        if (_words != null)
            _words.OnPrinted -= ShowAgain;
    }

    /// <summary>In another language everything has another place on the sheet.</summary>
    private void ShowAgain()
    {
        if (_shownPrint != null)
            Show(_shownPrint, _shownAbout);
        else if (_isFixed)
            Show();
    }

    /// <summary>The words that belong here, about a planet or a landmark when they are different for every one of them.</summary>
    public void Show(ScriptableObject about = null) => Show(_print, about);

    public void Show(string print, ScriptableObject about = null)
    {
        (_shownPrint, _shownAbout) = (print, about);
        // Then it comes as soon as they are on the sheet
        if (_words != null && !_words.IsPrinted)
            return;

        GetComponent<Renderer>().material.SetVector(WordsOnSheet, PlaceOf(print, about));
    }

    /// <summary>For a prop that shows more than one print: where another one is on the same sheet.</summary>
    public Vector4 PlaceOf(string print, ScriptableObject about = null)
    {
        if (_words == null)
        {
            _words = FindAnyObjectByType<PrintedWords>();
            _words.OnPrinted += ShowAgain;
        }

        return _words.PlaceOf(print, about);
    }
}
