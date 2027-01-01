using UnityEngine;

/// <summary>
/// What flies up when the player or their deck comes down on the ground. In air that is a ring of soft dust, without air only grains
/// that fly in arcs and fall. The shader knows the way of every grain, so this only says when it starts and where.
/// </summary>
[RequireComponent(typeof(MeshRenderer))]
public class LandingDustView : MonoBehaviour
{
    private static readonly int BeganProperty = Shader.PropertyToID("_Began");

    /// <summary>For the controllers in the hands of the player. The view itself never shakes.</summary>
    private const float ThudStrength = .35f;
    private const float ThudDuration = .08f;

    /// <summary>So long after the first light the player comes down, or the dust would be gone before they see it. In seconds.</summary>
    private const float Dark = .4f;

    [SerializeField, Tooltip("The player comes down here when it gets light. Otherwise somebody else calls Blow")]
    private bool _isUnderPlayer = true;

    [SerializeField, Tooltip("In seconds. After that nothing is left of it")]
    private float _duration = 2;

    private FaderModel _faderModel;
    private MaterialPropertyBlock _properties;
    private PlayerRig _playerRig;
    private MeshRenderer _renderer;
    private float _left;
    private float _untilLanding;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _playerRig = App.Get<PlayerRig>();
        _properties = new MaterialPropertyBlock();
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = false;
    }

    // A place with more than one spot only has the one where the player is switched on
    private void OnEnable()
    {
        if (_isUnderPlayer)
            _faderModel.OnReveal += ComeDown;
    }

    private void OnDisable()
    {
        _faderModel.OnReveal -= ComeDown;
        _renderer.enabled = false;
        _left = 0;
        _untilLanding = 0;
    }

    private void Update()
    {
        if (_untilLanding > 0)
        {
            _untilLanding -= Time.deltaTime;
            if (_untilLanding <= 0)
                Land();
        }

        if (_left <= 0)
            return;

        _left -= Time.deltaTime;
        _renderer.enabled = _left > 0;
    }

    private void ComeDown() => _untilLanding = Dark;

    private void Land()
    {
        var eyes = _playerRig.Camera.transform.position;
        transform.position = new Vector3(eyes.x, _playerRig.FloorHeight, eyes.z);
        Blow();
    }

    public void Blow()
    {
        _properties.SetFloat(BeganProperty, Time.timeSinceLevelLoad);
        _renderer.SetPropertyBlock(_properties);
        _renderer.enabled = true;
        _left = _duration;
        _playerRig.Vibrate(ThudStrength, ThudDuration);
    }
}
