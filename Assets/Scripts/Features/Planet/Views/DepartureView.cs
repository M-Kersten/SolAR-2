using System.Collections;
using UnityEngine;

/// <summary>
/// What the player sees between the ticket and the black. It gets dark around the planet that they go to, the robot flies ahead and
/// waves from there, and fine dust streams past. The player and their room stay still, or they would get dizzy.
/// </summary>
public class DepartureView : MonoBehaviour
{
    // In seconds after the robot has started to leave
    private const float DuskDuration = 1.3f;
    private const float StartOfDust = .6f;
    private const float DustDuration = .9f;
    private const float StartOfWave = 1.1f;
    private const float FlightDuration = .8f;

    /// <summary>From 0 to 1: how dark it gets around the planet.</summary>
    private const float Darkness = .85f;
    // From the edge of the planet to where it starts to get dark, and from there to where it is darkest. It has no edge that the
    // player can see, because in this game a circle is something to point at. In degrees
    private const float LightAround = 5;
    private const float Softness = 20;
    /// <summary>At the start the light is so much wider, in degrees.</summary>
    private const float Narrowing = 30;

    // The place of the robot, in metres: beside the edge of the planet, closer to the player, and lower
    private const float Beside = .2f;
    private const float Before = .14f;
    private const float Below = .06f;
    private const float ClosestToEyes = .85f;
    /// <summary>From its middle to its end.</summary>
    private const float RobotSize = .14f;
    // It never flies through the sun, but in an arc over it. In metres
    private const float SunRadius = .28f;
    private const float RoomAboveSun = .24f;
    private const float LowestArc = .06f;

    // Of the dust, in metres per second and as a part of all specks. With "Darken edges" the player likes it calm
    private const float Speed = 2.8f;
    private const float CalmSpeed = 1.4f;
    private const float Share = .5f;
    private const float CalmShare = .25f;

    private static readonly int Goal = Shader.PropertyToID("_Goal");
    private static readonly int Reach = Shader.PropertyToID("_Reach");
    private static readonly int Sun = Shader.PropertyToID("_Sun");
    private static readonly int From = Shader.PropertyToID("_From");
    private static readonly int Stream = Shader.PropertyToID("_Stream");

    [SerializeField, Tooltip("A ball around the head of the player, seen from inside")]
    private MeshRenderer _dusk;

    [SerializeField]
    private MeshRenderer _dust;

    [SerializeField, Tooltip("The robot flies to this")]
    private Transform _robotPlace;

    private MaterialPropertyBlock _duskProperties;
    private MaterialPropertyBlock _dustProperties;
    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private PlacementModel _placementModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private SettingsModel _settingsModel;
    private Coroutine _departure;

    private void Awake()
    {
        _duskProperties = new MaterialPropertyBlock();
        _dustProperties = new MaterialPropertyBlock();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        _placementModel = App.Get<PlacementModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _settingsModel = App.Get<SettingsModel>();

        _planetModel.OnLeaving += Leave;
        _playerStateModel.OnStateChanged += Stop;
        Hide();
    }

    private void OnDestroy()
    {
        _planetModel.OnLeaving -= Leave;
        _playerStateModel.OnStateChanged -= Stop;
    }

    private void Leave() => _departure = StartCoroutine(Depart(_planetModel.Visited));

    /// <summary>Everything is black now, or the player went somewhere else.</summary>
    private void Stop(PlayerState state)
    {
        if (_departure != null)
            StopCoroutine(_departure);

        _departure = null;
        Hide();
    }

    private void Hide()
    {
        _dusk.enabled = false;
        _dust.enabled = false;
    }

    private IEnumerator Depart(PlanetView planet)
    {
        var start = _playerRig.Camera.transform.position;
        var (speed, share) = _settingsModel.ComfortVignette ? (CalmSpeed, CalmShare) : (Speed, Share);
        var travelled = 0f;
        var way = (Start: Vector3.zero, End: Vector3.zero, Arc: 0f);
        var hasLeft = false;
        var hasWaved = false;
        // It stays like this until everything is black, because the planet can take long to get ready
        for (var time = 0f; ; time += Time.deltaTime)
        {
            if (!hasLeft && time >= PlanetModel.FlyAheadTime)
            {
                hasLeft = true;
                way = WayTo(planet);
                _robotPlace.position = way.Start;
                _botController.FlyAhead(_robotPlace, planet.transform);
            }

            if (hasLeft)
            {
                var flown = PropTweenExtensions.Carry((time - PlanetModel.FlyAheadTime) / FlightDuration);
                _robotPlace.position = Vector3.Lerp(way.Start, way.End, flown) + Vector3.up * (way.Arc * Mathf.Sin(flown * Mathf.PI));
            }

            if (!hasWaved && time >= StartOfWave)
            {
                hasWaved = true;
                // It stays with the settings box when the player has that open
                if (_botModel.Place == _robotPlace)
                {
                    _botController.LookAt(null);
                    _botController.Move(BotAnimation.Do_Wave_Emphatic);
                }
            }

            Darken(planet, Mathf.SmoothStep(0, 1, time / DuskDuration));

            var strength = Mathf.SmoothStep(0, 1, (time - StartOfDust) / DustDuration);
            travelled += speed * strength * Time.deltaTime;
            ShowDust(planet, start, travelled, speed * strength, share, strength);
            yield return null;
        }
    }

    /// <summary>The passport and the settings have to stay readable, so with a menu in front of the player it stays light.</summary>
    private void Darken(PlanetView planet, float amount)
    {
        var eyes = _playerRig.Camera.transform.position;
        var distance = Vector3.Distance(planet.transform.position, eyes);
        var light = Mathf.Asin(Mathf.Clamp01(planet.Radius / distance)) * Mathf.Rad2Deg + LightAround + Narrowing * (1 - amount);
        _duskProperties.SetVector(Goal, planet.transform.position);
        _duskProperties.SetVector(Reach, new Vector4(
            Mathf.Cos(light * Mathf.Deg2Rad), Mathf.Cos((light + Softness) * Mathf.Deg2Rad), Darkness * amount));
        var sun = _placementModel.Light.position;
        _duskProperties.SetVector(Sun, new Vector4(sun.x, sun.y, sun.z, SunRadius));
        _dusk.SetPropertyBlock(_duskProperties);
        _dusk.transform.position = eyes;
        _dusk.enabled = amount > 0 && !_menuModel.IsOpen;
    }

    private void ShowDust(PlanetView planet, Vector3 start, float travelled, float speed, float share, float strength)
    {
        _dustProperties.SetVector(Goal, planet.transform.position);
        _dustProperties.SetVector(From, start);
        _dustProperties.SetVector(Stream, new Vector4(travelled, speed, share, strength));
        _dust.SetPropertyBlock(_dustProperties);
        _dust.enabled = strength > 0 && !_menuModel.IsOpen;
    }

    // --- The robot ---

    private (Vector3 Start, Vector3 End, float Arc) WayTo(PlanetView planet)
    {
        var start = _botModel.Backpack.position;
        var end = PlaceBeside(planet);
        var sun = _placementModel.Light.position;
        var part = Mathf.Clamp01(Vector3.Dot(sun - start, end - start) / (end - start).sqrMagnitude);
        var room = Vector3.Distance(sun, Vector3.Lerp(start, end, part));
        // An arc is lower at its ends
        var arc = (SunRadius + RoomAboveSun - room) / Mathf.Max(Mathf.Sin(part * Mathf.PI), .5f);
        return (start, end, Mathf.Max(arc, LowestArc));
    }

    /// <summary>On the side where the robot already is, on the other side or above the planet: the first one that the player can see.</summary>
    private Vector3 PlaceBeside(PlanetView planet)
    {
        var eyes = _playerRig.Camera.transform.position;
        var toPlanet = (planet.transform.position - eyes).normalized;
        var aside = Vector3.Cross(Vector3.up, toPlanet).normalized;
        if (Vector3.Dot(_botModel.Backpack.position - eyes, aside) < 0)
            aside = -aside;

        var middle = planet.transform.position - toPlanet * Before + Vector3.down * Below;
        foreach (var direction in new[] { aside, -aside, Vector3.up })
        {
            var place = NotTooClose(middle + direction * (planet.Radius + Beside), eyes);
            if (IsFree(place, planet, eyes))
                return place;
        }

        return NotTooClose(middle + aside * (planet.Radius + Beside), eyes);
    }

    private static Vector3 NotTooClose(Vector3 place, Vector3 eyes)
    {
        return eyes + (place - eyes).normalized * Mathf.Max(ClosestToEyes, Vector3.Distance(place, eyes));
    }

    /// <summary>Not behind the sun or another planet, and not in front of one.</summary>
    private bool IsFree(Vector3 place, PlanetView goal, Vector3 eyes)
    {
        if (IsInLine(_placementModel.Light.position, SunRadius))
            return false;

        foreach (var planet in FindObjectsByType<PlanetView>())
        {
            if (planet != goal && IsInLine(planet.transform.position, planet.Radius))
                return false;
        }

        return true;

        bool IsInLine(Vector3 ball, float radius)
        {
            var room = Mathf.Atan(radius / Vector3.Distance(ball, eyes)) + Mathf.Atan(RobotSize / Vector3.Distance(place, eyes));
            return Vector3.Angle(ball - eyes, place - eyes) * Mathf.Deg2Rad < room;
        }
    }
}
