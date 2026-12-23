using UnityEngine;

/// <summary>Lays a piece of text from the sheet of printed words on a prop.</summary>
[RequireComponent(typeof(Renderer))]
public class PropWords : MonoBehaviour
{
    private static readonly int WordsOnSheet = Shader.PropertyToID("_WordsOnSheet");

    [SerializeField]
    private PrintedWords _words;

    [SerializeField, Tooltip("Name of the element in PrintedWords.uxml, PrintedPlanet.uxml or PrintedLandmark.uxml")]
    private string _print;

    /// <summary>The words that belong here, about a planet or a landmark when they are different for every one of them.</summary>
    public void Show(ScriptableObject about = null) => Show(_print, about);

    public void Show(string print, ScriptableObject about = null)
    {
        GetComponent<Renderer>().material.SetVector(WordsOnSheet, _words.PlaceOf(print, about));
    }
}
