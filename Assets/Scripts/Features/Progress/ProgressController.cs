using UnityEngine;

public class ProgressController : MonoBehaviour
{
    public ProgressModel ProgressModel;
    public PlanetModel PlanetModel;
    public PlayerStateModel PlayerStateModel;

    private void Awake()
    {
        PlanetModel.OnPlanetVisited += PlanetVisited;
        PlayerStateModel.OnStateChanged += CheckForLanding;
    }

    private void OnDestroy()
    {
        PlanetModel.OnPlanetVisited -= PlanetVisited;
        PlayerStateModel.OnStateChanged -= CheckForLanding;
    }

    void PlanetVisited(PlanetName planet)
    {
        ProgressModel.UpdateProgress(planet, PlanetProgress.Discovered);
    }

    void CheckForLanding(PlayerState state)
    {
        if (state == PlayerState.Surface)
            ProgressModel.UpdateProgress(PlanetModel.CurrentPlanetInfo.Name, PlanetProgress.Landed);
    }
}
