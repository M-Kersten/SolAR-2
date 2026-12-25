using DG.Tweening;
using UnityEngine;

/// <summary>
/// How the kiosk leaves the room when the player goes to space: the lamps go off, the guide jumps behind the counter, and the
/// kiosk goes down through the floor.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class KioskDepartureView : MonoBehaviour
{
    private const float LampsOffDuration = .9f;
    private const float GuideDelay = .15f;
    private const float SinkDelay = .85f;
    private const float SinkDuration = 1.5f;
    /// <summary>From the counter to the top of the lamps above the name, in metres.</summary>
    private const float HeightAboveCounter = 1.05f;
    // The guide is under the light when it leaves, and the kiosk is only a shape in the dark
    private const float Darkness = .82f;

    private static readonly int LampsOff = Shader.PropertyToID("_LampsOff");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
    private static readonly Color ColdBulb = new(.30f, .27f, .22f);

    [SerializeField, Tooltip("The bulbs above the name of the kiosk")]
    private Renderer _signBulbs;

    [SerializeField, Tooltip("The bulb whose light becomes the sun")]
    private Renderer _bulb;

    [SerializeField, Tooltip("Hides what is under the real floor")]
    private Renderer _floor;

    [SerializeField]
    private KioskGuideView _guide;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _jumpSound;

    [SerializeField]
    private AudioClip _sinkSound;

    private AudioSource _audioSource;
    private Color _warmGlow;
    private Color _warmBulb;
    private Sequence _departure;

    private KioskModel _kioskModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    /// <summary>How far the kiosk has gone down, in metres.</summary>
    public float Depth { get; private set; }

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _warmGlow = _bulb.sharedMaterial.GetColor(GlowColor);
        _warmBulb = _bulb.sharedMaterial.GetColor(BaseColor);
        _kioskModel = App.Get<KioskModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _kioskModel.OnSunrise += Depart;
        _playerStateModel.OnStateChanged += Return;
        Return(_playerStateModel.CurrentPlayerState);
    }

    private void OnDestroy()
    {
        _kioskModel.OnSunrise -= Depart;
        _playerStateModel.OnStateChanged -= Return;
        Destroy(_signBulbs.material);
        Destroy(_bulb.material);
    }

    /// <summary>Also when the player has left: then nobody sees it, and the kiosk is ready for the next time.</summary>
    private void Return(PlayerState state)
    {
        _departure.Kill();
        Depth = 0;
        _floor.enabled = false;
        Shader.SetGlobalFloat(LampsOff, 0);
        Switch(_signBulbs, true);
        Switch(_bulb, true);
    }

    private void Depart()
    {
        Switch(_signBulbs, false);
        _audioSource.PlayOneShot(_lampSound);

        var bottom = transform.position.y + HeightAboveCounter - _playerRig.FloorHeight;
        _departure = DOTween.Sequence()
            .Append(DOVirtual.Float(0, Darkness, LampsOffDuration, dark => Shader.SetGlobalFloat(LampsOff, dark)))
            .InsertCallback(GuideDelay, () => _audioSource.PlayOneShot(_jumpSound))
            .Insert(GuideDelay, _guide.JumpDown())
            .InsertCallback(KioskModel.LampDuration, () => Switch(_bulb, false))
            .InsertCallback(SinkDelay, () =>
            {
                _guide.Hide();
                _floor.transform.position = new Vector3(transform.position.x, _playerRig.FloorHeight, transform.position.z);
                _floor.enabled = true;
                _audioSource.PlayOneShot(_sinkSound);
            })
            // It comes up a little first, as if it gets loose
            .Insert(SinkDelay, DOVirtual.Float(0, bottom, SinkDuration, depth => Depth = depth).SetEase(Ease.InBack, .6f))
            .SetLink(gameObject);
    }

    private void Switch(Renderer bulb, bool isOn)
    {
        bulb.material.SetColor(GlowColor, isOn ? _warmGlow : Color.black);
        bulb.material.SetColor(BaseColor, isOn ? _warmBulb : ColdBulb);
    }
}
