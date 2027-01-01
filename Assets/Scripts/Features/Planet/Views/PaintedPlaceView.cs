using UnityEngine;

/// <summary>
/// A landscape that is a painting of 360 degrees, laid over simple shapes. It is painted from the eyes of a player who looks
/// straight ahead, so on arrival the painting moves to the player's eyes and the whole place turns with the player.
/// </summary>
[RequireComponent(typeof(PlanetSurfaceView))]
public class PaintedPlaceView : MonoBehaviour
{
    private static readonly int PaintingTurn = Shader.PropertyToID("_PaintingTurn");
    private static readonly int PlanetShine = Shader.PropertyToID("_PlanetShine");

    private const float LowestEyes = .5f;

    [SerializeField, Tooltip("The shapes with the painting on them. Their origin is the point that it was painted from")]
    private Transform _painting;

    [SerializeField, Tooltip("The part of the painting that is too far away to need a shape")]
    private Material _sky;

    [SerializeField, Tooltip("How high the eyes of the painter were above the painted ground, in metres. 0 when there is no ground")]
    private float _painterHeight;

    [SerializeField, Tooltip("Light that the planet below throws on the signs. Only needed when the sun is behind them")]
    private Vector3 _planetShine;

    [SerializeField, Tooltip("From all sides, measured in the painting. For everybody who is here")]
    private PlaceLight _light;

    private float _groundBelowFloor;
    // From below, and not in the painting
    private Vector3 _lanterns;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        RenderSettings.skybox = _sky;
        Shader.SetGlobalVector(PlanetShine, _planetShine);
        _light.Shine(transform.rotation);

        // Before OnLanded, because then the signs look for a place where they are not in front of anything
        _planetModel.OnSpawnedOnPlanet += FacePlayer;
        _playerRig.OnRecentered += LandAgain;
    }

    private void OnDestroy()
    {
        _planetModel.OnSpawnedOnPlanet -= FacePlayer;
        _playerRig.OnRecentered -= LandAgain;
        Shader.SetGlobalVector(PlanetShine, Vector4.zero);
        PlaceLight.TurnOff();
    }

    private void FacePlayer(Vector3 ground) => FacePlayer();

    private void FacePlayer()
    {
        var eyes = _playerRig.Camera.transform.position;
        transform.RotateAround(eyes, Vector3.up, Vector3.SignedAngle(transform.forward, _playerRig.FlatForward, Vector3.up));
        HangPainting(eyes);
        Shader.SetGlobalFloat(PaintingTurn, transform.eulerAngles.y * Mathf.Deg2Rad);
        _light.Shine(transform.rotation, _lanterns);
    }

    private void HangPainting(Vector3 eyes)
    {
        _painting.position = eyes;
        // Seen from the point where it was painted from, a painting looks the same at every size. So it can grow with the
        // player until its ground is under their feet
        if (_painterHeight > 0)
        {
            var height = Mathf.Max(eyes.y - _playerRig.FloorHeight, LowestEyes) + _groundBelowFloor;
            _painting.localScale = Vector3.one * (height / _painterHeight);
        }
    }

    /// <summary>Hangs up the painting of another place, while the player only sees clouds. The deck keeps its direction.</summary>
    public void Repaint(PaintedStopView stop)
    {
        _painting = stop.Painting;
        _painterHeight = stop.PainterHeight;
        _groundBelowFloor = stop.GroundBelowDeck;
        HangPainting(_playerRig.Camera.transform.position);
        _sky = stop.Sky;
        RenderSettings.skybox = _sky;
        Shader.SetGlobalVector(PlanetShine, stop.Shine);
        _lanterns = stop.IsDark ? stop.Shine : Vector3.zero;
        Shine(stop.LightAround);
        FirstDraws.Make(_playerRig.Camera);
    }

    /// <summary>The light from all sides changes, because it becomes night or morning.</summary>
    public void Shine(PlaceLight light)
    {
        _light = light;
        _light.Shine(transform.rotation, _lanterns);
    }

    /// <summary>The deck sails through clouds, and those have a light of their own.</summary>
    /// <param name="light">Of the clouds, from all sides</param>
    /// <param name="cover">How thick they are: 0 = nothing, 1 = nothing else to see</param>
    public void Cover(Color light, float cover) => _light.Shine(transform.rotation, _lanterns, light, cover);

    /// <summary>Hangs up the painting of another place, while the player sees nothing, and turns that place to them.</summary>
    public void Show(PaintedSpot spot)
    {
        _painting = spot.Painting;
        _painterHeight = spot.PainterHeight;
        _sky = spot.Sky;
        _light = spot.LightAround;
        RenderSettings.skybox = _sky;
        FacePlayer();
    }

    /// <summary>A painting only looks right from one place, and beside the deck there is nothing to stand on.</summary>
    private void LandAgain() => GetComponent<PlanetSurfaceView>().Land();
}
