using UnityEngine;

/// <summary>
/// The light in the rings of Uranus, seen from behind the planet. It comes round with a small moon, from the top and
/// clockwise, and the more there is of it, the more light falls on the deck. The rings themselves are in the shader of the sky.
/// </summary>
[RequireComponent(typeof(PaintedStopView))]
public class RingLightView : MonoBehaviour
{
    private static readonly int Middle = Shader.PropertyToID("_Middle");
    private static readonly int Pole = Shader.PropertyToID("_Pole");
    private static readonly int LitTo = Shader.PropertyToID("_LitTo");
    private static readonly int Closed = Shader.PropertyToID("_Closed");
    private static readonly int Outer = Shader.PropertyToID("_Outer");
    private static readonly int Front = Shader.PropertyToID("_Front");
    private static readonly int FrontLight = Shader.PropertyToID("_FrontLight");

    [SerializeField, Tooltip("How far the small moon is from the middle of the planet, in radii of the planet")]
    private float _moonDistance = 1.947f;

    [SerializeField, Tooltip("On the deck when the whole circle is lit")]
    private float _brightest = .75f;

    [SerializeField]
    private Color _ringColor = new(1, .74f, .45f);

    private PaintedStopView _stop;
    private Material _sky;
    private Color _darkColor;
    private float _darkest;
    private Vector3 _middle;
    private Vector3 _right;
    private Vector3 _up;

    private void Awake()
    {
        _stop = GetComponent<PaintedStopView>();
        // Its own copy, because this changes it
        _sky = _stop.Sky = new Material(_stop.Sky);
        _middle = _sky.GetVector(Middle);
        var pole = (Vector3)_sky.GetVector(Pole);
        // The shader does the same
        _right = Vector3.Cross(Vector3.up, pole).normalized;
        _up = Vector3.Cross(pole, _right);
    }

    /// <summary>The place knows how bright its light is from then on.</summary>
    private void Start()
    {
        _darkest = _stop.Brightness;
        _darkColor = _stop.Light.color;
        Show(0, 0, 0, 0, 0);
    }

    private void OnDestroy() => Destroy(_sky);

    /// <summary>To the middle of the planet, in the world.</summary>
    public Vector3 ToMiddle => transform.rotation * _middle.normalized;

    /// <summary>To the small moon, in the world.</summary>
    /// <param name="round">1 is once around the planet, from the top and clockwise</param>
    public Vector3 DirectionAt(float round)
    {
        var angle = round * 2 * Mathf.PI;
        return transform.rotation * (_middle + (_up * Mathf.Cos(angle) + _right * Mathf.Sin(angle)) * _moonDistance).normalized;
    }

    /// <summary>How far this direction is past the small moon. In rounds, less than half of one.</summary>
    /// <param name="round">Where the moon is</param>
    public float PastMoon(Vector3 direction, float round)
    {
        // Around the middle of the planet, as the player sees it
        var local = Quaternion.Inverse(transform.rotation) * direction;
        var aside = local / Mathf.Max(.1f, Vector3.Dot(local, _middle.normalized)) - _middle.normalized;
        var angle = Mathf.Atan2(Vector3.Dot(aside, _right), Vector3.Dot(aside, _up)) / (2 * Mathf.PI);
        return Mathf.Repeat(angle - round + .5f, 1) - .5f;
    }

    /// <param name="litTo">How far the light has come, in rounds</param>
    /// <param name="closed">From 0 to 1: the light is everywhere</param>
    /// <param name="outer">From 0 to 1: the faint rings further away too</param>
    /// <param name="front">Where the most light is now, in rounds. It can go around once more when everything is lit</param>
    /// <param name="frontLight">From 0 to 1: how much of it there is</param>
    public void Show(float litTo, float closed, float outer, float front, float frontLight)
    {
        _sky.SetFloat(Front, front);
        _sky.SetFloat(FrontLight, frontLight);
        _sky.SetFloat(LitTo, litTo);
        _sky.SetFloat(Closed, closed);
        _sky.SetFloat(Outer, outer);
        var light = Mathf.Max(litTo, closed);
        _stop.Brightness = Mathf.Lerp(_darkest, _brightest, light);
        _stop.Light.color = Color.Lerp(_darkColor, _ringColor, Mathf.Sqrt(light));
    }
}
