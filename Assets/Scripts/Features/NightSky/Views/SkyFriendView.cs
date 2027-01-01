using System.Collections;
using UnityEngine;

/// <summary>
/// Somebody who answered the question of the journey, as a constellation. It is the same character that the player met on its
/// planet, but made of starlight and as large as a hill. It stays up there, looks around and listens to the others.
/// </summary>
public class SkyFriendView : MonoBehaviour
{
    private const float UnfoldDuration = 3;
    /// <summary>By then the player sees who it is, so it can say something.</summary>
    private const float KnownAfter = 1.9f;
    private const float GreetDuration = 2.8f;
    /// <summary>In metres. A voice comes from there, but from further away the player would not hear it.</summary>
    private const float VoiceDistance = 2.5f;

    [SerializeField, Tooltip("The name of what they answer, in the settings of the homecoming")]
    private string _line;

    [SerializeField, Tooltip("Switched off until it is there")]
    private CharacterView _character;

    [SerializeField]
    private Renderer[] _shapes;

    [SerializeField]
    private StarFigureView _figure;

    [SerializeField, Tooltip("This goes to a place close to the player, in the same direction")]
    private Mouth _mouth;

    [SerializeField, Tooltip("When it appears")]
    private AudioSource _sound;

    [SerializeField, Tooltip("The beep of Sputnik, but at its own height")]
    private AudioSource _beep;

    [Header("Moods in its text file")]
    [SerializeField]
    private string _hello = "Hello";

    [SerializeField]
    private string _talking = "Happy";

    [SerializeField]
    private string _listening = "Curious";

    private PlayerRig _playerRig;
    private Coroutine _greeting;

    public string Line => _line;
    public Mouth Mouth => _mouth;
    public Color Ink => _mouth.Ink;
    public Vector3 FirstStar => _figure.FirstStar;
    public bool IsThere { get; private set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _figure.Draw(_character.GetComponentsInChildren<Transform>(true), _shapes);
    }

    private void Update()
    {
        var eyes = _playerRig.Camera.transform.position;
        _mouth.transform.position = eyes + (transform.position - eyes).normalized * VoiceDistance;
    }

    /// <summary>It goes on when the player can see who it is.</summary>
    public IEnumerator Unfold()
    {
        IsThere = true;
        _character.gameObject.SetActive(true);
        _sound.Play();
        StartCoroutine(Appear());
        // Its own story begins in its first frame, and after that it does what this tells
        yield return null;
        _character.Feel(_hello);
        yield return new WaitForSeconds(KnownAfter);
    }

    private IEnumerator Appear()
    {
        for (var time = 0f; time < UnfoldDuration; time += Time.deltaTime)
        {
            _figure.Shown = Mathf.SmoothStep(0, 1, time / UnfoldDuration);
            yield return null;
        }

        _figure.Shown = 1;
    }

    /// <summary>Brighter than the others, because it says something. After that it listens again.</summary>
    public void Talk(bool isTalking)
    {
        _figure.Brightness = isTalking ? 1 : 0;
        _character.Feel(isTalking ? _talking : _listening);
    }

    /// <summary>It answers Sputnik with a beep.</summary>
    /// <param name="pitch">1 is as high as Sputnik</param>
    public void Beep(float pitch)
    {
        _beep.pitch = pitch;
        _beep.Play();
        _figure.Brightness = 1;
        _character.Feel(_hello);
    }

    public void Rest()
    {
        _figure.Brightness = 0;
        _character.Feel(_listening);
    }

    /// <summary>To the player, for example when they wave.</summary>
    public void Greet()
    {
        if (_greeting != null)
            StopCoroutine(_greeting);
        _greeting = StartCoroutine(SayHello());
    }

    private IEnumerator SayHello()
    {
        _character.Feel(_hello);
        yield return new WaitForSeconds(GreetDuration);
        _character.Feel(_talking);
    }

    /// <param name="place">In the world. Null is the player</param>
    public void LookAt(Vector3? place) => _character.LookAt(place);
}
