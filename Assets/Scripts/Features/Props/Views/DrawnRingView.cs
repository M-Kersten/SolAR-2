using UnityEngine;

/// <summary>
/// A circle around something in the world, drawn by hand like the ones on the map in the passport. For the player the line is
/// always equally thick, however large the circle is. While they hold still on it, it is drawn once more in another colour.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class DrawnRingView : MonoBehaviour
{
    // As the player sees it, in degrees
    private const float LineWidth = .27f;
    private const float EdgeWidth = .2f;
    /// <summary>From the middle of the square to the line. The shader needs the same number.</summary>
    private const float LinePlace = .72f;

    private static readonly int Width = Shader.PropertyToID("_Width");
    private static readonly int Edge = Shader.PropertyToID("_EdgeWidth");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int Drawn = Shader.PropertyToID("_Drawn");
    private static readonly int Held = Shader.PropertyToID("_Held");
    private static readonly int Check = Shader.PropertyToID("_Check");
    private static readonly int Shape = Shader.PropertyToID("_Shape");

    private PlayerRig _playerRig;
    private Renderer _renderer;
    private MaterialPropertyBlock _look;
    private float _shape;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _renderer = GetComponent<Renderer>();
        _look = new MaterialPropertyBlock();
        _shape = Random.value;
        Hide();
    }

    public void Hide() => _renderer.enabled = false;

    /// <param name="angle">From the middle to the line as the player sees it, in degrees</param>
    /// <param name="strength">From 0 to 1: how clear it is</param>
    /// <param name="drawn">From 0 to 1: how much of the circle is there already</param>
    /// <param name="held">From 0 to 1: how long the player already holds still on it</param>
    /// <param name="check">From 0 to 1: the check mark of a place where the player has been</param>
    public void Show(Vector3 middle, float angle, float strength, float drawn = 1, float held = 0, float check = 0)
    {
        var toMiddle = middle - _playerRig.Camera.transform.position;
        var radius = toMiddle.magnitude * Mathf.Tan(angle * Mathf.Deg2Rad);
        transform.SetPositionAndRotation(middle, Quaternion.LookRotation(toMiddle));
        transform.localScale = Vector3.one * (2 * radius / LinePlace);

        _look.SetFloat(Width, LineWidth / angle);
        _look.SetFloat(Edge, EdgeWidth / angle);
        _look.SetFloat(Strength, strength);
        _look.SetFloat(Drawn, drawn);
        _look.SetFloat(Held, held);
        _look.SetFloat(Check, check);
        _look.SetFloat(Shape, _shape);
        _renderer.SetPropertyBlock(_look);
        _renderer.enabled = strength > 0 && drawn > 0;
    }
}
