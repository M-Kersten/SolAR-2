using UnityEngine;

/// <summary>
/// The air that the rocket pushes away. It needs a second and a half to reach the player: first the rocket burns without a
/// breath of wind, and then the grass around the deck bends, dust runs over the ground and the lanterns swing. When all engines
/// burn it blows the lanterns out, so only the fire is left to see by. Meanwhile the ice on the cold tanks breaks off and
/// falls down.
/// </summary>
public class GustView : MonoBehaviour
{
    private static readonly int Gust = Shader.PropertyToID("_LandGust");

    /// <summary>In metres a second. Slower than the sound: that comes first.</summary>
    private const float Speed = 25;
    private const float Distance = 36;
    /// <summary>How high the rocket is when it has half of its force left on the ground, in metres.</summary>
    private const float HalfForceAt = 45;
    // It comes all at once, and calms down slowly
    private const float RiseDuration = .5f;
    private const float FallDuration = 2.6f;
    /// <summary>With less than this there is no wind.</summary>
    private const float Calm = .01f;

    /// <summary>How hard the flames of the lanterns are blown away.</summary>
    private const float WindOnLanterns = 1;
    /// <summary>With this much force they go out.</summary>
    private const float PutsOut = .7f;
    /// <summary>In seconds after the rocket left the ground. Then somebody lights them again, one after the other.</summary>
    private const float LitAgain = 19;
    /// <summary>What hangs loose on the deck rattles as long as it blows. In seconds, from one push to the next.</summary>
    private const float Rattle = .8f;

    // Ice breaks off while everything starts to shake, until it is all gone
    private const float IceFrom = -3.2f;
    private const float IceUntil = 2.4f;
    private const float IcePerSecond = 34;

    [SerializeField]
    private RocketView _rocket;

    [SerializeField, Tooltip("How far it bends a high plant, and where to, in metres. Straight away from the rocket")]
    private Vector3 _push = new(0, -.02f, -.2f);

    [SerializeField, Tooltip("Runs low over the ground, away from the rocket")]
    private ParticleSystem _dust;

    [SerializeField, Tooltip("At full force, for every second")]
    private float _dustPerSecond = 9;

    [SerializeField, Tooltip("Hangs on the rocket. White pieces that fall down")]
    private ParticleSystem _ice;

    [SerializeField, Tooltip("Cold air that creeps over the ground around the platform, until the rocket burns")]
    private ParticleSystem _vapour;

    private DeckLightView _lanterns;
    private float _force;
    private float _dusty;
    private float _icy;
    private float _nextRattle;
    /// <summary>When it is calm again the lanterns belong to the deck, that has a wind of its own while it sails.</summary>
    private bool _isBlowing;

    private void Start() => _lanterns = GetComponentInParent<DeckLightView>();

    // Everywhere else the wind is what it was
    private void OnDisable()
    {
        Shader.SetGlobalVector(Gust, Vector4.zero);
        if (_lanterns != null)
        {
            _lanterns.BlowOut(false);
            if (_isBlowing)
                _lanterns.Blow(Vector3.zero);
        }

        _isBlowing = false;
        _force = 0;
    }

    private void Update()
    {
        var time = _rocket.Time;
        // Long before the start
        if (time < -100)
            return;

        if (_vapour.isEmitting && _rocket.FireAt(time) > 0)
            _vapour.Stop();
        if (time > IceFrom && time < IceUntil)
            Emit(_ice, ref _icy, IcePerSecond);

        var then = time - Distance / Speed;
        var height = Mathf.Max(0, _rocket.TailAt(then).y - _rocket.TailAt(-1).y);
        var goal = _rocket.FireAt(then) / (1 + height * height / (HalfForceAt * HalfForceAt));
        _force = Mathf.MoveTowards(_force, goal, Time.deltaTime / (goal > _force ? RiseDuration : FallDuration));
        if (_force < Calm && goal < Calm)
            _force = 0;

        // The grass follows in waves, and never hangs still in the wind. It has the axes of the painting, like this object
        Shader.SetGlobalVector(Gust, _push * (_force * (.8f + .2f * Mathf.Sin(Time.time * 2.7f))));
        if (_force > 0)
            Emit(_dust, ref _dusty, _dustPerSecond * _force);
        Swing();
    }

    private void Swing()
    {
        if (_lanterns == null)
            return;

        if (_rocket.Time > LitAgain)
            _lanterns.BlowOut(false);
        if (_force <= 0 && !_isBlowing)
            return;

        // Also once without any force, to stop it
        _isBlowing = _force > 0;
        _lanterns.Blow(transform.TransformDirection(_push.normalized) * (WindOnLanterns * _force));
        if (_force > PutsOut)
            _lanterns.BlowOut(true);
        if (_force < .3f || Time.time < _nextRattle)
            return;

        _nextRattle = Time.time + Rattle;
        _lanterns.Shake();
    }

    private static void Emit(ParticleSystem particles, ref float waiting, float rate)
    {
        waiting += rate * Time.deltaTime;
        var count = Mathf.FloorToInt(waiting);
        if (count == 0)
            return;

        waiting -= count;
        particles.Emit(count);
    }
}
