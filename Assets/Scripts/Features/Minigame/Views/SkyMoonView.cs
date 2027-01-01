using UnityEngine;

/// <summary>A moon that goes past in the sky, or only its light. It is so far away that it moves along with the player.</summary>
[RequireComponent(typeof(Renderer))]
public class SkyMoonView : MonoBehaviour
{
    // In metres. Everything that the player can touch is closer
    private const float Distance = 40;

    private static readonly int Strength = Shader.PropertyToID("_Strength");

    private PlayerRig _playerRig;
    private Renderer _renderer;
    private MaterialPropertyBlock _look;

    /// <summary>Where it is now, in the world. For something that is drawn around it.</summary>
    public Vector3 Place => transform.position;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _renderer = GetComponent<Renderer>();
        _look = new MaterialPropertyBlock();
        Hide();
    }

    public void Hide() => _renderer.enabled = false;

    /// <param name="direction">In the world</param>
    /// <param name="size">In degrees</param>
    /// <param name="strength">From 0 to 1</param>
    public void Show(Vector3 direction, float size, float strength)
    {
        transform.SetPositionAndRotation(_playerRig.Camera.transform.position + direction * Distance, Quaternion.LookRotation(direction));
        transform.localScale = Vector3.one * (2 * Distance * Mathf.Tan(size / 2 * Mathf.Deg2Rad));
        _look.SetFloat(Strength, strength);
        _renderer.SetPropertyBlock(_look);
        _renderer.enabled = strength > 0;
    }
}
