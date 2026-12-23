using UnityEngine;

[CreateAssetMenu(fileName = "Planet", menuName = "Planet", order = 0)]
public class PlanetInfo : ScriptableObject
{
    public PlanetName Name;

    [Header("Poster")]
    public PosterPicture Picture;
    public Texture Poster;
    [Tooltip("For the shared pictures, which are printed in two inks")]
    public Color LightInk = Color.white;
    public Color DarkInk = Color.black;
    [Tooltip("The poster has room for three")]
    public PlanetFact[] Facts = { };

    [Header("Surface")]
    [Tooltip("Leave it empty as long as the planet has no landscape of its own: its poster then says 'Coming soon'")]
    public PlanetSurfaceView PlanetSurface;
    public Material Skybox;
    public DialogItem PlanetWelcomeDialog;

    public bool CanLand => PlanetSurface != null;
}
