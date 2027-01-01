using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// <summary>
/// A camera like the one of Juno. It never sees the whole picture: it looks through an upright slit, and while it turns, the
/// photo grows from left to right. So every strip of the photo is another moment, and who moves gets stretched. The player is
/// in the photo in their travel suit. It only shows this place, and never the room of the player.
/// </summary>
[DefaultExecutionOrder(200)]
public class SlitCameraView : MonoBehaviour
{
    // The size of a photo in pixels
    private const int Width = 1024;
    private const int Height = 768;
    /// <summary>In degrees: how much of its turn is in the photo.</summary>
    public const float Field = 36;
    /// <summary>What is above the camera, as a part of the whole height. The rest is below it.</summary>
    private const float AboveCamera = .32f;
    // In metres. Its own wings are closer than this
    private const float Near = .7f;
    private const float Far = 400;

    /// <summary>How wide the slit is, in columns of the photo. Every look through it takes time, so it can't be one column.</summary>
    private const int Slit = 8;
    private const int SlitSmoothness = 4;
    /// <summary>In one frame. After a hiccup it catches up in a few frames, and doesn't make it worse.</summary>
    private const int MostStrips = 3;

    private static readonly int StrikeLight = Shader.PropertyToID("_StrikeLight");
    private static readonly int PassingLight = Shader.PropertyToID("_PassingLight");

    [SerializeField, Tooltip("Looks through the slit. It is never on by itself")]
    private Camera _camera;

    [SerializeField]
    private TravelSuitView _suit;

    [SerializeField, Tooltip("The clouds all around. Their origin is the point that they were painted from")]
    private Transform _painting;

    private PlayerRig _playerRig;
    private readonly List<Renderer> _helpers = new();
    private RenderTexture _slit;
    private RenderTexture _strip;
    private RenderTexture _photo;
    private Transform _eye;
    private Transform _spacecraft;
    /// <summary>Where the left side of the photo is, in degrees from north.</summary>
    private float _start;
    /// <summary>How many columns of the photo are there already.</summary>
    private int _done;

    /// <summary>It is taking a photo now.</summary>
    public bool IsOpen => _photo != null;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _camera.enabled = false;
        _camera.nearClipPlane = Near;
        _camera.farClipPlane = Far;
        _camera.allowHDR = false;
        var settings = _camera.GetUniversalAdditionalCameraData();
        settings.allowXRRendering = false;
        settings.renderShadows = false;
        settings.renderPostProcessing = false;
    }

    private void OnDestroy()
    {
        if (_slit == null)
            return;

        _slit.Release();
        _strip.Release();
    }

    /// <summary>An empty photo. Whoever asks for it has to release it.</summary>
    public static RenderTexture MakePhoto()
    {
        return new RenderTexture(Width, Height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
        {
            name = "Photo",
            useMipMap = true,
            autoGenerateMips = false,
            filterMode = FilterMode.Trilinear,
            anisoLevel = 4
        };
    }

    /// <summary>From now on it takes the photo, as soon as the spacecraft turns past the start.</summary>
    /// <param name="eye">Where the camera is</param>
    /// <param name="spacecraft">Turns to the right. The camera looks the way that this looks</param>
    /// <param name="start">Where the left side of the photo is, in degrees from north</param>
    public void Open(RenderTexture photo, Transform eye, Transform spacecraft, float start)
    {
        if (_slit == null)
        {
            _slit = new RenderTexture(Slit, Height, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
            {
                name = "Slit",
                antiAliasing = SlitSmoothness
            };
            _strip = new RenderTexture(Slit, Height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Strip" };
        }

        _photo = photo;
        _eye = eye;
        _spacecraft = spacecraft;
        _start = start;
        _done = 0;
        _suit.PutOn();
        _helpers.Clear();
        _helpers.AddRange(FindHelpers().SelectMany(thing => thing.GetComponentsInChildren<Renderer>(true))
            .Where(thing => !_suit.IsHand(thing)));
    }

    /// <summary>The photo is finished.</summary>
    public void Close()
    {
        if (!IsOpen)
            return;

        _photo.GenerateMips();
        _photo = null;
        _suit.TakeOff();
    }

    /// <summary>Words, circles, beams and controllers are only there for the player.</summary>
    private IEnumerable<Component> FindHelpers()
    {
        yield return _playerRig;
        foreach (var words in FindObjectsByType<WorldPanel>())
            yield return words;
        foreach (var ring in FindObjectsByType<DrawnRingView>())
            yield return ring;
        foreach (var arrow in FindObjectsByType<HelpArrowView>())
            yield return arrow;
        foreach (var light in FindObjectsByType<PhotoLightView>())
            yield return light;
        foreach (var photos in FindObjectsByType<PhotoLineView>())
            yield return photos;
    }

    /// <summary>After everybody has moved, so all of them are where the player sees them.</summary>
    private void LateUpdate()
    {
        if (!IsOpen)
            return;

        var turned = Mathf.DeltaAngle(_start, _spacecraft.eulerAngles.y);
        var due = Mathf.Min(turned / Field * Width, Width);
        for (var i = 0; i < MostStrips && _done + Slit <= due; i++)
        {
            Take(_done);
            _done += Slit;
        }
    }

    /// <param name="column">The first one of this strip in the photo</param>
    private void Take(int column)
    {
        var middle = _start + Field * (column + Slit / 2f) / Width;
        var halfWidth = Near * Mathf.Tan(Field * Slit / (2f * Width) * Mathf.Deg2Rad);
        // In the photo a step up is as large as a step aside
        var height = Near * Field * Mathf.Deg2Rad * Height / Width;
        var top = height * AboveCamera;
        _camera.transform.SetPositionAndRotation(_eye.position, Quaternion.Euler(0, middle, 0));
        _camera.projectionMatrix = Matrix4x4.Frustum(-halfWidth, halfWidth, top - height, top, Near, Far);

        // What the player sees must be back before their own frame is drawn, so the photo can't wait for the end of it
        var painter = _painting.position;
        var (strike, shine) = (Shader.GetGlobalVector(StrikeLight), Shader.GetGlobalVector(PassingLight));
        Dress(true, _eye.position, Vector4.zero, Vector4.zero);
        RenderPipeline.SubmitRenderRequest(_camera, new UniversalRenderPipeline.SingleCameraRequest { destination = _slit });
        Dress(false, painter, strike, shine);
        // A picture with smooth lines can't be copied, so it becomes a plain one first
        var active = RenderTexture.active;
        Graphics.Blit(_slit, _strip);
        RenderTexture.active = active;
        // Exactly as it is. Drawing it on the photo would mix it with what was there, because the clouds are see-through
        Graphics.CopyTexture(_strip, 0, 0, 0, 0, Slit, Height, _photo, 0, 0, column, 0);
    }

    /// <summary>The place looks a bit different in the photo.</summary>
    /// <param name="painter">Seen from the point that they were painted from, the clouds have no holes</param>
    /// <param name="strike">Lightning would only be in a few strips, so the player would get a bright stripe over them</param>
    /// <param name="shine">The light of that on the deck</param>
    private void Dress(bool isPhoto, Vector3 painter, Vector4 strike, Vector4 shine)
    {
        _suit.Show(isPhoto);
        foreach (var helper in _helpers)
            if (helper != null)
                helper.forceRenderingOff = isPhoto;

        _painting.position = painter;
        Shader.SetGlobalVector(StrikeLight, strike);
        Shader.SetGlobalVector(PassingLight, shine);
    }
}
