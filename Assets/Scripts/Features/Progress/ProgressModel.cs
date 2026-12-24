using UnityEngine;

public class ProgressModel : MonoBehaviour
{
    private const string ProgressKey = "PlanetProgress_";

    public delegate void Eventhandler();
    public event Eventhandler OnProgressChanged;

    public PlanetProgress GetProgress(PlanetName planet)
    {
        return (PlanetProgress)PlayerPrefs.GetInt(ProgressKey + planet, (int)PlanetProgress.Undiscovered);
    }

    internal void UpdateProgress(PlanetName planet, PlanetProgress progress)
    {
        // Flying past a planet again shouldn't undo having landed on it
        if (progress <= GetProgress(planet))
            return;

        PlayerPrefs.SetInt(ProgressKey + planet, (int)progress);
        PlayerPrefs.Save();
        OnProgressChanged?.Invoke();
    }
}
