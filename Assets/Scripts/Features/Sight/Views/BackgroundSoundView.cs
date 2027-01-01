using System.Linq;
using UnityEngine;

/// <summary>
/// Wind, thunder and other sounds around the player. They give way for a moment when somebody talks, as in a film: otherwise nobody hears a robot that
/// shouts in a gale, or that whispers in the dark.
/// </summary>
public class BackgroundSoundView : MonoBehaviour
{
    private const float UnderWords = .45f;
    // Fast, or the first word is lost. And back so slowly that nobody notices
    private const float GivesWaySpeed = 9;
    private const float ComesBackSpeed = 2;

    [SerializeField]
    private AudioSource[] _sounds;

    private DialogController _dialogController;
    private float[] _volumes;
    private float _room = 1;

    /// <summary>How loud they have to be at this moment. 1 is as they are in the prefab.</summary>
    public float Strength { get; set; } = 1;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _volumes = _sounds.Select(sound => sound.volume).ToArray();
    }

    private void Update()
    {
        var (goal, speed) = _dialogController.IsTalking ? (UnderWords, GivesWaySpeed) : (1, ComesBackSpeed);
        _room = Mathf.Lerp(_room, goal, Smoothing.Step(speed));
        for (var i = 0; i < _sounds.Length; i++)
            _sounds[i].volume = _volumes[i] * Strength * _room;
    }
}
