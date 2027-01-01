using UnityEngine;

/// <summary>
/// What the player looks through to take a photo of the sky: a frame that goes where they point. In it they see how the light
/// gathers on the film. It is as far away as the sky, so both eyes see it in the same place as the moon.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class ViewfinderView : MonoBehaviour
{
    /// <summary>What is in the photo, in degrees.</summary>
    public static readonly Vector2 Field = new(20, 15);

    // In metres. The moon is a bit further away
    private const float Distance = 39;
    /// <summary>In degrees around the photo. The shader needs the same number, twice.</summary>
    private const float Margin = 1;
    private const float FadeDuration = .5f;
    private const float ColorSpeed = 5;
    // When the shutter opens or closes, the frame gives a small jerk
    private const float ClickDuration = .2f;
    private const float ClickSize = .05f;

    private static readonly int FilmProperty = Shader.PropertyToID("_Film");
    private static readonly int Size = Shader.PropertyToID("_Size");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Photo = Shader.PropertyToID("_Photo");
    private static readonly int Held = Shader.PropertyToID("_Held");

    private PlayerRig _playerRig;
    private Renderer _renderer;
    private MaterialPropertyBlock _look;
    private float _strength;
    private float _held;
    /// <summary>Goes from 1 to 0.</summary>
    private float _click;

    /// <summary>It fades in and out.</summary>
    public bool IsShown { get; set; }
    /// <summary>The light falls where it should, so the lines get another color.</summary>
    public bool IsOnTarget { get; set; }
    /// <summary>In the world.</summary>
    public Quaternion Turn { get; set; } = Quaternion.identity;
    public Texture Film { get; set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _renderer = GetComponent<Renderer>();
        _look = new MaterialPropertyBlock();
        _renderer.enabled = false;
    }

    public void Click() => _click = 1;

    private void LateUpdate()
    {
        _click = Mathf.MoveTowards(_click, 0, Time.deltaTime / ClickDuration);
        _strength = Mathf.MoveTowards(_strength, IsShown ? 1 : 0, Time.deltaTime / FadeDuration);
        _held = Mathf.Lerp(_held, IsOnTarget ? 1 : 0, Smoothing.Step(ColorSpeed));
        _renderer.enabled = _strength > 0 && Film != null;
        if (!_renderer.enabled)
            return;

        transform.SetPositionAndRotation(_playerRig.Camera.transform.position + Turn * Vector3.forward * Distance, Turn);
        var size = 1 - ClickSize * _click * _click;
        transform.localScale = new Vector3(Across(Field.x) * size, Across(Field.y) * size, 1);
        _look.SetTexture(FilmProperty, Film);
        _look.SetVector(Size, Field);
        _look.SetFloat(Strength, _strength);
        _look.SetFloat(Photo, _strength);
        _look.SetFloat(Held, _held);
        _renderer.SetPropertyBlock(_look);
    }

    /// <summary>How wide that is at this distance, in metres, with the margin.</summary>
    private static float Across(float degrees)
    {
        return 2 * Distance * Mathf.Tan(degrees / 2 * Mathf.Deg2Rad) * (degrees + 2 * Margin) / degrees;
    }
}
