using UnityEngine;

[CreateAssetMenu(fileName = "Planet", menuName = "Planet", order = 0)]
public class PlanetInfo : ScriptableObject
{
    public PlanetName Name;
    [TextArea, Tooltip("A few lines for the planet's card. The card leaves it out when it is empty")]
    public string Summary;
    public PlanetSurfaceView PlanetSurface;
    public Material Skybox;
    public DialogItem PlanetWelcomeDialog;
}