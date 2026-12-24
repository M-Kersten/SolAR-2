using UnityEngine;

/// <summary>
/// Drifts the ripples (detail normal map) of a URP Lit water material.
/// The base map stays in place, since it holds the depth colour of the shoreline.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class WaterView : MonoBehaviour
{
    public Vector2 RippleSpeed = new Vector2(.02f, .03f);

    // URP Lit tiles all detail maps with the scale and offset of the detail albedo map
    private static readonly int _detailMap = Shader.PropertyToID("_DetailAlbedoMap");

    private Material _material;

    private void Awake()
    {
        _material = GetComponent<Renderer>().material;
    }

    private void Update()
    {
        var offset = RippleSpeed * Time.time;
        _material.SetTextureOffset(_detailMap, new Vector2(Mathf.Repeat(offset.x, 1), Mathf.Repeat(offset.y, 1)));
    }

    private void OnDestroy()
    {
        Destroy(_material);
    }
}
