using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

[CreateAssetMenu(fileName = "Planet", menuName = "Planet", order = 0)]
public class PlanetInfo : ScriptableObject
{
    public PlanetName Name;

    [Header("Poster")]
    public PosterPicture Picture;
    public Texture Poster;
    [Tooltip("Only when the picture is made on the planet itself: the poster for a player who hasn't been there yet")]
    public Texture PosterBefore;
    [Tooltip("For the shared pictures, which are printed in two inks")]
    public Color LightInk = Color.white;
    public Color DarkInk = Color.black;
    [Tooltip("The poster has room for three")]
    public PlanetFact[] Facts = { };

    [Header("Surface")]
    [Tooltip("Leave this and the painted place empty as long as the planet has no landscape: its poster then says 'Coming soon'")]
    public PlanetSurfaceView PlanetSurface;
    [Tooltip("Instead of a surface: the name of a prefab in Resources/Places. Its pictures are large, so they are only in memory during the visit")]
    public string PaintedPlace;
    [Tooltip("A painted place brings its own")]
    public Material Skybox;
    [Tooltip("Off when the haze is already in the painting of the landscape, or when there is no air")]
    public bool HasFog = true;
    public DialogItem PlanetWelcomeDialog;
    [Tooltip("What the robot says while the ticket comes out of the machine. Can be empty")]
    public DialogItem DepartureDialog;
    [Tooltip("What the robot says once, when the story is over and before it asks to fly on: that there is more to see here. Empty when it only says that to who wants to stay")]
    public DialogItem MoreDialog;
    [Tooltip("Who the player meets in the painted place. The robot's words about them are printed before that place is loaded")]
    public LandmarkInfo Neighbor;
    [Tooltip("The places that the lookout deck sails to, also the one where the player lands. For the same reason they are here")]
    public LandmarkInfo[] Stops = { };
    [Tooltip("What the player can do here together with who they meet. Can be empty")]
    public MinigameInfo Minigame;
    [Tooltip("A loop. The wind is not in it: that belongs to the place")]
    public AudioClip Music;

    /// <summary>Everything on the planet that the robot can tell about.</summary>
    public IEnumerable<LandmarkInfo> LandmarkInfos
    {
        get
        {
            var landmarks = PlanetSurface != null ? PlanetSurface.Landmarks : Array.Empty<LandmarkView>();
            return landmarks.Select(landmark => landmark.Info)
                .Concat(Neighbor != null ? new[] { Neighbor } : Array.Empty<LandmarkInfo>())
                .Concat(Stops);
        }
    }

    public bool CanLand => PlanetSurface != null || HasPaintedPlace;
    public bool HasPaintedPlace => !string.IsNullOrEmpty(PaintedPlace);
}
