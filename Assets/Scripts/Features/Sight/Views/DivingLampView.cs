using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// A brass diving lamp. It stands on the rail of the deck until the player takes it. Then it flies to that hand and shines
/// where the hand points, and there the sea floor gets back the colours that the water took away. Pressing its empty holder
/// puts it back.
/// </summary>
public class DivingLampView : MonoBehaviour
{
    private const float FlightDuration = .45f;
    private const float FlightHeight = .08f;
    /// <summary>In the clip, before it knocks.</summary>
    private const float KnockDelay = .02f;
    private const float FollowSpeed = 26;
    private const float LightDuration = .45f;
    private const float AppearDuration = .4f;
    /// <summary>The hand has it by the handle, a bit lower than where the beam comes out. In metres.</summary>
    private static readonly Vector3 PlaceInHand = new(0, -.03f, -.01f);
    /// <summary>From the middle of the light to its edge, in degrees.</summary>
    private const float LightAngle = 14;

    private static readonly int MirrorPlace = Shader.PropertyToID("_MirrorPlace");
    private static readonly int MirrorBeam = Shader.PropertyToID("_MirrorBeam");
    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly Color Flame = new(3.2f, 2.9f, 2.3f);

    [SerializeField, Tooltip("What the player points at to take it")]
    private PropButton _button;

    [SerializeField, Tooltip("On the empty holder, to put it back. It needs a press, because the hand with the lamp points everywhere")]
    private PropButton _holder;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField, Tooltip("What moves to the hand. It shines to +Z, and its origin is the handle")]
    private Transform _lamp;

    [SerializeField, Tooltip("In the middle of the glass")]
    private Transform _lens;

    [SerializeField]
    private Renderer _glass;

    [SerializeField, Tooltip("What you see of the light in the water")]
    private Renderer _beam;

    [SerializeField]
    private AudioSource _knockSound;

    [SerializeField]
    private AudioSource _switchSound;

    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private MaterialPropertyBlock _look;
    private Vector3 _placeInHolder;
    private Quaternion _turnInHolder;
    private Vector3 _flightStart;
    private Quaternion _flightStartTurn;
    private float _flight = 1;
    private float _strength;
    private InteractorHandedness _hand;

    /// <summary>The player has it in their hand.</summary>
    public bool IsTaken { get; private set; }

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _look = new MaterialPropertyBlock();
        _placeInHolder = _lamp.localPosition;
        _turnInHolder = _lamp.localRotation;

        _button.OnPointedAtChanged += PointAt;
        _holder.OnPressed += PutBack;
        _menuModel.OnScreenChanged += OnMenuChanged;
        _landmarkModel.OnSetSail += PackUp;
        _landmarkModel.OnDocked += Appear;
        UpdateHolder();
        ShowLight();
        // The deck is already there while it still sails to this place, and the lamp only belongs here
        if (_landmarkModel.IsSailing)
            transform.localScale = Vector3.zero;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= OnMenuChanged;
        _landmarkModel.OnSetSail -= PackUp;
        _landmarkModel.OnDocked -= Appear;
    }

    private void OnDisable()
    {
        _strength = 0;
        ShowLight();
    }

    /// <summary>To the hand that pointed at it.</summary>
    public void Take()
    {
        if (IsTaken)
            return;

        _hand = _button.UsedBy;
        IsTaken = true;
        Fly();
    }

    public void PutBack()
    {
        if (!IsTaken)
            return;

        IsTaken = false;
        Fly();
    }

    /// <summary>It is back at once, for when nobody sees it.</summary>
    public void Restore()
    {
        IsTaken = false;
        _flight = 1;
        _strength = 0;
        _lamp.SetLocalPositionAndRotation(_placeInHolder, _turnInHolder);
        _glow.IsWaiting = false;
        UpdateHolder();
        ShowLight();
    }

    /// <summary>The player can take it, so it asks for attention.</summary>
    public void SetWaiting(bool isWaiting) => _glow.IsWaiting = isWaiting && !IsTaken;

    /// <summary>Its light falls on this place.</summary>
    public bool ShinesOn(Vector3 place) => _strength > .5f && Vector3.Angle(_lens.forward, place - _lens.position) < LightAngle;

    private void Appear() => transform.DOScale(1, AppearDuration).SetEase(Ease.OutBack).SetLink(gameObject);

    /// <summary>The deck sails away, and the lamp stays here.</summary>
    private void PackUp(LandmarkView destination)
    {
        PutBack();
        _glow.IsWaiting = false;
        transform.DOScale(0, AppearDuration).SetDelay(FlightDuration).SetEase(Ease.InBack).SetLink(gameObject);
    }

    private void PointAt(bool isPointedAt) => _glow.IsPointedAt = isPointedAt;

    private void OnMenuChanged(MenuScreen screen) => UpdateHolder();

    private void UpdateHolder() => _holder.SetEnabled(IsTaken && !_menuModel.IsOpen);

    private void Fly()
    {
        _glow.IsWaiting = _glow.IsPointedAt = false;
        UpdateHolder();
        _flight = 0;
        _lamp.GetPositionAndRotation(out _flightStart, out _flightStartTurn);
        // It knocks when it leaves its holder, and when it is back in it
        if (IsTaken)
            _knockSound.Play();
        else
            _knockSound.PlayDelayed(FlightDuration - KnockDelay);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        if (!IsTaken && _flight >= 1 && _strength <= 0)
            return;

        Move();
        var isOn = IsTaken && _flight >= 1;
        if (isOn && _strength <= 0)
            _switchSound.Play();
        _strength = Mathf.MoveTowards(_strength, isOn ? 1 : 0, Time.deltaTime / LightDuration);
        ShowLight();
    }

    private void Move()
    {
        var (place, turn) = IsTaken ? PoseInHand() : PoseInHolder();
        if (_flight < 1)
        {
            _flight = Mathf.Min(1, _flight + Time.deltaTime / FlightDuration);
            var passed = Mathf.SmoothStep(0, 1, _flight);
            var arc = Vector3.up * (FlightHeight * Mathf.Sin(passed * Mathf.PI));
            _lamp.SetPositionAndRotation(Vector3.Lerp(_flightStart, place, passed) + arc, Quaternion.Slerp(_flightStartTurn, turn, passed));
            return;
        }

        // A hand is never quite still, and far away that shows in the light
        var step = Smoothing.Step(FollowSpeed);
        _lamp.SetPositionAndRotation(Vector3.Lerp(_lamp.position, place, step), Quaternion.Slerp(_lamp.rotation, turn, step));
    }

    /// <summary>When the headset loses the hand for a moment, the lamp stays where it is.</summary>
    private (Vector3, Quaternion) PoseInHand()
    {
        var pointer = _playerRig.PointerOf(_hand);
        if (pointer == null)
            return (_lamp.position, _lamp.rotation);

        var origin = pointer.BeamOrigin();
        return (origin.position + origin.rotation * PlaceInHand, origin.rotation);
    }

    private (Vector3, Quaternion) PoseInHolder()
    {
        var holder = _lamp.parent;
        return (holder.TransformPoint(_placeInHolder), holder.rotation * _turnInHolder);
    }

    /// <summary>The painted sea floor and everybody in it get the light in their own shader.</summary>
    private void ShowLight()
    {
        Vector4 place = _lens.position;
        place.w = _strength;
        Shader.SetGlobalVector(MirrorPlace, place);
        Shader.SetGlobalVector(MirrorBeam, _lens.forward);

        _look.SetColor(GlowColor, Flame * _strength);
        _look.SetFloat(Strength, _strength);
        _glass.SetPropertyBlock(_look);
        _beam.SetPropertyBlock(_look);
        _beam.enabled = _strength > 0;
    }
}
