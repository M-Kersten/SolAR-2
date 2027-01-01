using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Every planet has its own note when the player points at it. A planet far from the Sun goes around slower, so its note is
/// lower. Kepler already thought of the planets as music like this. All notes fit the music in space.
/// </summary>
public class PlanetSoundView : MonoBehaviour
{
    private const float StepsPerOctave = 12;

    /// <summary>In steps of a piano, from the note that was recorded.</summary>
    private static readonly Dictionary<PlanetName, int> Notes = new()
    {
        [PlanetName.Mercury] = 9,
        [PlanetName.Venus] = 7,
        [PlanetName.Earth] = 4,
        [PlanetName.Mars] = 2,
        [PlanetName.Jupiter] = 0,
        [PlanetName.Saturn] = -3,
        [PlanetName.Uranus] = -5,
        [PlanetName.Neptune] = -8
    };

    [SerializeField, Tooltip("They take turns, so that a note can fade while the next one starts")]
    private AudioSource[] _strings;

    private PlanetModel _planetModel;
    private int _next;

    /// <summary>How fast the recorded note has to play for this planet.</summary>
    public static float PitchOf(PlanetName planet) => Mathf.Pow(2, Notes[planet] / StepsPerOctave);

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _planetModel.OnPointedAtChanged += Play;
    }

    private void OnDestroy()
    {
        _planetModel.OnPointedAtChanged -= Play;
    }

    private void Play()
    {
        var planet = _planetModel.PointedAt;
        if (planet == null || !Notes.ContainsKey(planet.PlanetName))
            return;

        var source = _strings[_next];
        _next = (_next + 1) % _strings.Length;
        source.transform.position = planet.transform.position;
        source.pitch = PitchOf(planet.PlanetName);
        source.Play();
    }
}
