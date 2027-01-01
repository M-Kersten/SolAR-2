using UnityEngine;

/// <summary>
/// The shadow of the deck and of the player on the clouds beside it. The clouds work it out themselves from the shape of the deck
/// (PaintedClouds.shader with _DECK): they are too far away for the shadow map. In the dark they get the light of its lanterns.
/// </summary>
[RequireComponent(typeof(PaintedStopView))]
public class DeckShadeView : MonoBehaviour
{
    private static readonly int DeckShade = Shader.PropertyToID("_DeckShade");
    private static readonly int PlayerShade = Shader.PropertyToID("_PlayerShade");
    private static readonly int DeckSun = Shader.PropertyToID("_DeckSun");
    private static readonly int LanternLight = Shader.PropertyToID("_LanternLight");

    [SerializeField, Range(0, 1), Tooltip("The part of the light on the clouds that the shadow takes away. The rest comes from the sky and from other clouds")]
    private float _darkness = .45f;

    [SerializeField, Tooltip("How strong the sun is when that shadow is at its darkest")]
    private float _fullSun = 1.2f;

    [SerializeField, ColorUsage(false, true), Tooltip("Of the four lanterns together. Black by day")]
    private Color _lanterns = Color.black;

    private PaintedStopView _stop;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _stop = GetComponent<PaintedStopView>();
        _playerRig = App.Get<PlayerRig>();
    }

    private void LateUpdate()
    {
        var seen = 1 - _stop.Clouds;
        Vector4 floor = transform.position;
        floor.w = _darkness * seen * Mathf.Clamp01(_stop.Brightness / _fullSun);
        Shader.SetGlobalVector(DeckShade, floor);
        Shader.SetGlobalVector(PlayerShade, _playerRig.Camera.transform.position);
        Shader.SetGlobalVector(DeckSun, -_stop.Light.transform.forward);
        Shader.SetGlobalVector(LanternLight, _lanterns.linear * seen);
    }

    private void OnDestroy()
    {
        Shader.SetGlobalVector(DeckShade, Vector4.zero);
        Shader.SetGlobalVector(LanternLight, Vector4.zero);
    }
}
