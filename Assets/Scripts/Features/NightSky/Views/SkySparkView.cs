using System.Collections;
using UnityEngine;

/// <summary>
/// A spark that leaves from something close to the player and flies up to its place in the sky. It starts where they already look, so
/// it takes their eyes along to where something is about to happen. Its light hangs behind it for a moment.
/// </summary>
[DefaultExecutionOrder(190)]
[RequireComponent(typeof(AudioSource))]
public class SkySparkView : MonoBehaviour
{
    // In seconds
    private const float Duration = 2;
    private const float TrailDuration = .55f;

    private const int TrailDots = 26;
    /// <summary>It goes up first, and then to the side.</summary>
    private const float Rise = .55f;
    // In degrees, with the glow
    private const float LargestSize = 3.4f;
    private const float SmallestSize = 1.5f;
    private const float Glow = 2.4f;
    /// <summary>How far the light behind it drifts away, as a part of the distance to the player.</summary>
    private const float Drift = .012f;
    /// <summary>In metres. Further away the player would not hear it.</summary>
    private const float SoundDistance = 3;
    /// <summary>In seconds. The sound swells first, but a spark is loudest when it leaves.</summary>
    private const float SoundStart = .9f;

    [SerializeField]
    private StarPenView _pen;

    private AudioSource _sound;
    private PlayerRig _playerRig;
    private Vector3 _eyes;
    private Vector3 _from;
    private Vector3 _to;
    private Color _ink;
    private float _time = float.MaxValue;

    private void Awake()
    {
        _sound = GetComponent<AudioSource>();
        _playerRig = App.Get<PlayerRig>();
    }

    /// <summary>It goes on when the spark is there. Its trail is still visible then.</summary>
    /// <param name="ink">Of the light around it</param>
    public IEnumerator Fly(Vector3 from, Vector3 to, Color ink)
    {
        // The way is a line in the view of the player at this moment. When they move, it stays where it is
        _eyes = _playerRig.Camera.transform.position;
        (_from, _to, _ink) = (from - _eyes, to - _eyes, ink);
        _time = 0;
        transform.position = PlaceForSound();
        _sound.Play();
        _sound.time = SoundStart;
        yield return new WaitForSeconds(Duration);
    }

    private void LateUpdate()
    {
        if (_time > Duration + TrailDuration)
            return;

        for (var i = TrailDots; i > 0; i--)
            DrawTrail(i / (float)TrailDots);
        if (_time < Duration)
        {
            var size = SizeAt(_time);
            _pen.Dot(PlaceAt(_time), size * Glow, _ink * .35f);
            _pen.Dot(PlaceAt(_time), size, Color.white * 1.5f);
        }

        transform.position = PlaceForSound();
        _time += Time.deltaTime;
    }

    /// <param name="age">From 0, right behind the spark, to 1</param>
    private void DrawTrail(float age)
    {
        var then = _time - age * TrailDuration;
        if (then is < 0 or > Duration)
            return;

        var place = PlaceAt(then);
        var drift = new Vector3(Mathf.Sin(then * 53), Mathf.Sin(then * 71 + 2) - .6f, Mathf.Sin(then * 37 + 4));
        place += drift * (Vector3.Distance(place, _eyes) * Drift * age);
        _pen.Dot(place, SizeAt(then) * Mathf.Lerp(.8f, .25f, age), Color.Lerp(Color.white, _ink, age * 2) * ((1 - age) * (1 - age) * .8f));
    }

    private static float SizeAt(float time) => Mathf.Lerp(LargestSize, SmallestSize, time / Duration);

    private Vector3 PlaceAt(float time)
    {
        var part = Mathf.Clamp01(time / Duration);
        var way = Mathf.SmoothStep(0, 1, part);
        var direction = Vector3.Slerp(_from.normalized, _to.normalized, way) + Vector3.up * (Rise * Mathf.Sin(way * Mathf.PI));
        // Every moment it is as many times further away. From the player it then seems to fly at one speed
        var distance = _from.magnitude * Mathf.Pow(_to.magnitude / _from.magnitude, part * part);
        return _eyes + direction.normalized * distance;
    }

    private Vector3 PlaceForSound() => _eyes + Vector3.ClampMagnitude(PlaceAt(_time) - _eyes, SoundDistance);
}
