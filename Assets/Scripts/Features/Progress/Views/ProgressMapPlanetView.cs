using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class ProgressMapPlanetView : MonoBehaviour
{
    public PlanetName PlanetName;
    public Image Icon;
    public TMP_Text Label;
    public GameObject LandedMark;
    public GameObject CurrentMark;

    [SerializeField]
    private Color _undiscoveredIconColor;
    [SerializeField]
    private Color _undiscoveredLabelColor;

    public void Show(PlanetProgress progress, bool isCurrentPlanet)
    {
        var isDiscovered = progress != PlanetProgress.Undiscovered;
        Icon.color = isDiscovered ? Color.white : _undiscoveredIconColor;
        Label.color = isDiscovered ? Color.white : _undiscoveredLabelColor;
        LandedMark.SetActive(progress == PlanetProgress.Landed);
        CurrentMark.SetActive(isCurrentPlanet);
    }
}
