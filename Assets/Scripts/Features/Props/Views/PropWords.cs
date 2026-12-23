using UnityEngine;

/// <summary>Lays a piece of text from the sheet of printed words on a prop.</summary>
[RequireComponent(typeof(Renderer))]
public class PropWords : MonoBehaviour
{
    private static readonly int WordsOnSheet = Shader.PropertyToID("_WordsOnSheet");

    [SerializeField]
    private PrintedWords _words;

    [SerializeField, Tooltip("Name of the element in PrintedWords.uxml or PrintedPlanet.uxml")]
    private string _print;

    /// <summary>The words that belong here, for a planet when they are different on every planet.</summary>
    public void Show(PlanetInfo planet = null) => Show(_print, planet);

    public void Show(string print, PlanetInfo planet = null)
    {
        GetComponent<Renderer>().material.SetVector(WordsOnSheet, _words.PlaceOf(print, planet));
    }
}
