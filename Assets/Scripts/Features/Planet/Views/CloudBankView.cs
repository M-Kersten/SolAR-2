using UnityEngine;

/// <summary>The clouds that close around the lookout deck, move past while it sails, and open again.</summary>
[RequireComponent(typeof(MeshRenderer))]
public class CloudBankView : MonoBehaviour
{
    private static readonly int LightProperty = Shader.PropertyToID("_Light");
    private static readonly int ShadeProperty = Shader.PropertyToID("_Shade");
    private static readonly int CoverProperty = Shader.PropertyToID("_Cover");
    private static readonly int FirstProperty = Shader.PropertyToID("_First");
    private static readonly int TravelledProperty = Shader.PropertyToID("_Travelled");

    [SerializeField, Tooltip("How fast the clouds come past, in metres per second. Faster can make the player dizzy")]
    private float _speed = 1.6f;

    private MeshRenderer _renderer;
    private MaterialPropertyBlock _properties;
    private Vector3 _travelled;

    private void Awake()
    {
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = false;
        _properties = new MaterialPropertyBlock();
    }

    public void SetColors(Color light, Color dark)
    {
        _properties.SetColor(LightProperty, light);
        _properties.SetColor(ShadeProperty, dark);
    }

    /// <summary>Moves the clouds. Call it every frame. The deck sails into them and out of them with its front first.</summary>
    /// <param name="cover">0 = nothing, 1 = nothing else to see</param>
    /// <param name="heading">Where the deck sails to</param>
    /// <param name="isOpening">The deck comes out of the clouds</param>
    public void Sail(float cover, Vector3 heading, bool isOpening)
    {
        _travelled += heading * (_speed * Mathf.Lerp(.35f, 1, cover) * Time.deltaTime);
        _properties.SetFloat(CoverProperty, cover);
        _properties.SetVector(FirstProperty, isOpening ? -heading : heading);
        _properties.SetVector(TravelledProperty, _travelled);
        _renderer.SetPropertyBlock(_properties);
        _renderer.enabled = cover > 0;
    }
}
