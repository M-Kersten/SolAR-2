using UnityEngine;
using UnityEngine.Rendering;

/// <summary>
/// The film in a camera while its shutter is open. Every frame adds the light of the sky to what is already there, as on a
/// real film: what stays in the same place becomes clear, and what moves becomes a stripe. All directions are those in the
/// painted place, and not in the world.
/// </summary>
public class LongExposure
{
    // In pixels
    private const int Width = 640;
    private const int Height = 480;

    /// <summary>When the moon goes further than this in one frame, it gets there in steps. Of half the height of the film.</summary>
    private const float LongestStep = .008f;
    private const int MostSteps = 24;

    // The passes of the shader
    private const int MoonPass = 0;
    private const int StarsPass = 1;
    private const int DevelopPass = 2;

    private static readonly int Amount = Shader.PropertyToID("_Amount");
    private static readonly int Grain = Shader.PropertyToID("_Grain");
    private static readonly int Place = Shader.PropertyToID("_Place");
    private static readonly int Before = Shader.PropertyToID("_Before");
    private static readonly int Now = Shader.PropertyToID("_Now");
    private static readonly int FilmProperty = Shader.PropertyToID("_Film");

    private readonly Material _material;
    private readonly Mesh _stars;
    /// <summary>From the middle of the film to its sides, for something that is one metre away.</summary>
    private readonly Vector2 _reach;
    private readonly RenderTexture _film;
    private readonly CommandBuffer _commands = new() { name = "Long exposure" };
    private readonly MaterialPropertyBlock _properties = new();

    /// <param name="stars">Four corners in the direction of every star</param>
    /// <param name="field">What the camera sees, in degrees</param>
    public LongExposure(Material material, Mesh stars, Vector2 field)
    {
        _material = material;
        _stars = stars;
        _reach = new Vector2(Mathf.Tan(field.x / 2 * Mathf.Deg2Rad), Mathf.Tan(field.y / 2 * Mathf.Deg2Rad));
        // The light of one frame is so little that a picture with 256 steps would not notice it
        _film = new RenderTexture(Width, Height, 0, RenderTextureFormat.ARGBHalf) { name = "Film", wrapMode = TextureWrapMode.Clamp };
        Clear();
    }

    /// <summary>The light that has fallen on it so far.</summary>
    public Texture Film => _film;

    public void Release()
    {
        _film.Release();
        _commands.Release();
    }

    /// <summary>A new film, without light on it.</summary>
    public void Clear()
    {
        _commands.Clear();
        _commands.SetRenderTarget(_film);
        _commands.ClearRenderTarget(false, true, Color.clear);
        Graphics.ExecuteCommandBuffer(_commands);
    }

    /// <summary>Where a direction is on the film: from -1 to 1, or further when it is beside it.</summary>
    public Vector2 PlaceOf(Vector3 direction, Quaternion camera)
    {
        var seen = Quaternion.Inverse(camera) * direction;
        return seen.z > 0 ? new Vector2(seen.x / _reach.x, seen.y / _reach.y) / seen.z : new Vector2(9, 9);
    }

    /// <summary>For every frame while the shutter is open.</summary>
    /// <param name="before">How the camera was turned, and where the moon was, in the last frame</param>
    /// <param name="now">And in this one</param>
    /// <param name="moonSize">In degrees</param>
    /// <param name="moonLight">1 is a clear photo when it has all come to the same place</param>
    public void Expose((Quaternion Camera, Vector3 Moon) before, (Quaternion Camera, Vector3 Moon) now, float moonSize, float moonLight, float starLight)
    {
        _commands.Clear();
        _commands.SetRenderTarget(_film, RenderBufferLoadAction.Load, RenderBufferStoreAction.Store);
        _properties.Clear();
        _properties.SetFloat(Grain, Random.value);

        var from = PlaceOf(before.Moon, before.Camera);
        var to = PlaceOf(now.Moon, now.Camera);
        var radius = Mathf.Tan(moonSize / 2 * Mathf.Deg2Rad);
        var steps = Mathf.Clamp(Mathf.CeilToInt(Vector2.Distance(from, to) / LongestStep), 1, MostSteps);
        _properties.SetFloat(Amount, moonLight / steps);
        for (var i = 0; i < steps; i++)
        {
            var place = Vector2.Lerp(from, to, (i + .5f) / steps);
            _properties.SetVector(Place, new Vector4(place.x, place.y, radius / _reach.x, radius / _reach.y));
            _commands.DrawProcedural(Matrix4x4.identity, _material, MoonPass, MeshTopology.Triangles, 6, 1, _properties);
        }

        _properties.SetFloat(Amount, starLight);
        _properties.SetMatrix(Before, ToFilm(before.Camera));
        _properties.SetMatrix(Now, ToFilm(now.Camera));
        _commands.DrawMesh(_stars, Matrix4x4.identity, _material, 0, StarsPass, _properties);
        Graphics.ExecuteCommandBuffer(_commands);
    }

    /// <summary>Makes a picture of it.</summary>
    public void Develop(RenderTexture photo)
    {
        _properties.Clear();
        _properties.SetTexture(FilmProperty, _film);
        _commands.Clear();
        _commands.SetRenderTarget(photo);
        _commands.DrawProcedural(Matrix4x4.identity, _material, DevelopPass, MeshTopology.Triangles, 3, 1, _properties);
        Graphics.ExecuteCommandBuffer(_commands);
        photo.GenerateMips();
    }

    private Matrix4x4 ToFilm(Quaternion camera)
    {
        var turn = Matrix4x4.Rotate(Quaternion.Inverse(camera));
        return Matrix4x4.Scale(new Vector3(1 / _reach.x, 1 / _reach.y, 1)) * turn;
    }
}
