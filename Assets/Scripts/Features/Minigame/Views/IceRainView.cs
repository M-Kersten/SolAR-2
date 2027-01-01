using UnityEngine;

/// <summary>
/// Ice that falls from the rings: tiny grains, all in one direction. All of them are one mesh, and the shader knows where each
/// of them is. A dish makes a dry place behind it: on the dish the grains slide to the edge, and there they fall like a
/// curtain. The dish sings when they fall on it. While the player has the menu open, everything hangs still in the air.
/// </summary>
public class IceRainView : MonoBehaviour
{
    // In metres per second. Slower than real rain, because it comes to the face of the player
    private const float Speed = 1.9f;
    /// <summary>In seconds, for all of it.</summary>
    private const float ChangeDuration = 2.2f;
    private const float TurnSpeed = 2;

    // As in IceRain.shader: the edge of the dry place behind the dish, for every metre
    private const float DryGrowth = .55f;
    /// <summary>Who is this close to the edge gets some of it.</summary>
    private const float DryMargin = .92f;
    /// <summary>How much of the dish still helps when it is turned away, in degrees.</summary>
    private const float LeastCoverAngle = 78;

    // Of the notes on the dish, in seconds
    private static readonly Vector2 TickPause = new(.07f, .34f);
    // In half tones above the clip. They fit the notes of the large pieces
    private static readonly int[] Notes = { 4, 7, 9, 12, 16, 19 };
    private const float MostTicks = .8f;

    private static readonly int Fall = Shader.PropertyToID("_Fall");
    private static readonly int Middle = Shader.PropertyToID("_Middle");
    private static readonly int Dish = Shader.PropertyToID("_Dish");
    private static readonly int DishSize = Shader.PropertyToID("_DishSize");

    [SerializeField]
    private Renderer _ice;

    [SerializeField, Tooltip("One after the other, so that a note can end while the next one sounds")]
    private AudioSource[] _tickSounds;

    private MenuModel _menuModel;
    private MaterialPropertyBlock _look;
    private DishShelterView _shelter;
    private Vector3 _middle;
    private Vector3 _goal = Vector3.down;
    private float _fallen;
    private float _shown;
    private float _loudest;
    private float _nextTick;
    private int _ticks;

    /// <summary>From 0 to 1: how much ice there is. It takes a moment before it is that much.</summary>
    public float Amount { get; set; }
    /// <summary>Where the ice falls to, in the world.</summary>
    public Vector3 Direction { get; private set; } = Vector3.down;
    /// <summary>From 0 to 1: how much of the dish is turned to the ice.</summary>
    public float Cover { get; private set; }

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _look = new MaterialPropertyBlock();
        _loudest = _tickSounds[0].volume;
        _ice.enabled = false;
    }

    private void OnDisable()
    {
        Amount = _shown = 0;
        _shelter = null;
        _ice.enabled = false;
    }

    /// <param name="middle">Between who stands in it. It stays there, because rain that comes along with a head makes dizzy</param>
    /// <param name="direction">From there to where the ice comes from</param>
    public void Begin(Vector3 middle, Vector3 direction)
    {
        _middle = middle;
        Direction = _goal = -direction;
    }

    /// <summary>It turns there slowly.</summary>
    /// <param name="direction">To where the ice comes from</param>
    public void ComeFrom(Vector3 direction) => _goal = -direction;

    /// <summary>Null when there is no dish.</summary>
    public void ShelterUnder(DishShelterView shelter) => _shelter = shelter;

    /// <summary>The ice doesn't get here, because the dish is in front of it.</summary>
    public bool IsDry(Vector3 place)
    {
        if (_shelter == null)
            return false;

        var fromDish = place - _shelter.Place;
        var past = Vector3.Dot(fromDish, Direction);
        var aside = (fromDish - Direction * past).magnitude;
        return past > 0 && aside < _shelter.Radius * Cover * (1 + DryGrowth * past) * DryMargin;
    }

    private void Update()
    {
        if (!_menuModel.IsOpen)
        {
            _shown = Mathf.MoveTowards(_shown, Amount, Time.deltaTime / ChangeDuration);
            _fallen += Speed * Time.deltaTime;
            Direction = Vector3.Slerp(Direction, _goal, Smoothing.Step(TurnSpeed));
        }

        Cover = _shelter != null ? Mathf.Sqrt(Mathf.InverseLerp(LeastCoverAngle, 0, Vector3.Angle(_shelter.Direction, -Direction))) : 0;
        _ice.enabled = _shown > 0;
        if (_shown > 0 && !_menuModel.IsOpen)
            Tick();
    }

    private void LateUpdate()
    {
        if (_shown <= 0)
            return;

        Vector4 fall = Direction;
        fall.w = _fallen;
        Vector4 middle = _middle;
        middle.w = _shown;
        Vector4 dish = _shelter != null ? _shelter.Place : Vector3.zero;
        dish.w = Cover;
        _look.SetVector(Fall, fall);
        _look.SetVector(Middle, middle);
        _look.SetVector(Dish, dish);
        _look.SetFloat(DishSize, _shelter != null ? _shelter.Radius : 1);
        _ice.SetPropertyBlock(_look);
    }

    /// <summary>Notes at random, softer when less ice falls on the dish.</summary>
    private void Tick()
    {
        if (Time.time < _nextTick || Cover < .3f)
            return;

        _nextTick = Time.time + Random.Range(TickPause.x, TickPause.y) / Mathf.Max(.25f, _shown);
        var sound = _tickSounds[_ticks++ % _tickSounds.Length];
        sound.transform.position = _shelter.Place;
        sound.pitch = Mathf.Pow(2, Notes[Random.Range(0, Notes.Length)] / 12f);
        sound.volume = _loudest * Cover * Random.Range(.25f, MostTicks);
        sound.Play();
    }
}
