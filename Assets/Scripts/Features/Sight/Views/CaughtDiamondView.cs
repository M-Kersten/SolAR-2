using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// One diamond out of the rain. It comes down to a hand that the player holds out, and it grows on the way. Without a hand it falls in a dish on
/// the rail, and after a while it floats up from there to the lantern, so that a player who does nothing sees it too.
/// </summary>
public class CaughtDiamondView : MonoBehaviour
{
    // In seconds
    private const float FallDuration = 3;
    private const float HopDuration = .55f;
    private const float SettleTime = .35f;
    /// <summary>A hand that the headset loses, or that the player puts down, still has it for a moment.</summary>
    private const float LettingGoTime = .9f;
    /// <summary>So long it lies in the dish.</summary>
    private const float RestTime = 3.5f;
    private const float AppearDuration = .4f;
    /// <summary>From the hand to the lantern, slow enough to see where it goes.</summary>
    private const float FloatDuration = 2.2f;

    // Of a hand that is held out, from the eyes, in metres
    private const float Closest = .16f;
    private const float Furthest = .85f;
    private const float Lowest = .45f;
    /// <summary>Lower than this, the player doesn't hold it out any more.</summary>
    private const float LowestInHand = .7f;
    /// <summary>A hand that comes so close to a diamond that floats takes it.</summary>
    private const float WithinReach = .13f;

    private const float HopHeight = .12f;
    private const float AbovePalm = .055f;
    /// <summary>Below 1, or it would lie inside a hand that is turned over.</summary>
    private const float PalmPart = .6f;
    private const float FollowSpeed = 20;
    /// <summary>For how it turns, from one hand to the other or to the dish.</summary>
    private const float TurnSpeed = 6;
    private const float SmallestSize = .15f;
    /// <summary>In degrees per second. It never lies quite still in the air.</summary>
    private const float OwnSpin = 7;
    private const float FallingSpin = 160;
    /// <summary>When it hangs in front of the lantern by itself: in metres from the eyes, so that the player can take it.</summary>
    private const float FromEyes = .6f;
    /// <summary>For a player who stands close to the lantern: so much of the way to it, from 0 to 1.</summary>
    private const float BeforeLantern = .7f;

    private const float CatchBuzz = .6f;
    private const float CatchBuzzDuration = .08f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Right, InteractorHandedness.Left };
    private static readonly int Facets = Shader.PropertyToID("_Facets");
    private static readonly int Lanterns = Shader.PropertyToID("_Lanterns");
    private static readonly int ToPainting = Shader.PropertyToID("_ToPainting");

    [SerializeField, Tooltip("Its origin is the middle of the diamond")]
    private Renderer _diamond;

    [SerializeField, Tooltip("In metres")]
    private float _radius = .03f;

    [SerializeField, Tooltip("Where it comes from")]
    private Transform _top;

    [SerializeField, Tooltip("Where it lies in the dish")]
    private Transform _dish;

    [SerializeField, Tooltip("The flames of the lanterns on the deck")]
    private Transform[] _lanterns;

    [SerializeField, Tooltip("When it lands")]
    private AudioSource _pingSound;

    private readonly HandGrip[] _grips = new HandGrip[Hands.Length];
    private readonly float[] _heldOut = new float[Hands.Length];
    private readonly Vector4[] _lights = new Vector4[4];
    private LandmarkModel _landmarkModel;
    private PlayerRig _playerRig;
    private MenuModel _menuModel;
    private MaterialPropertyBlock _look;
    /// <summary>In Hands. Below 0 when it is in the dish.</summary>
    private int _hand = -1;
    /// <summary>It left the hand by itself, and hangs in front of the lantern.</summary>
    private bool _isLoose;
    private float _lost;
    private Vector3 _flightStart;
    private float _flight;
    private float _flightDuration;
    private float _rest;
    private float _spin;
    private Quaternion _lies = Quaternion.identity;

    /// <summary>It is there: it falls, or somebody has it.</summary>
    public bool IsShown => _diamond.enabled;
    /// <summary>It fell all the way.</summary>
    public bool IsCaught { get; private set; }
    public bool IsInHand => IsCaught && _hand >= 0;
    public Transform Diamond => _diamond.transform;
    /// <summary>The player holds out a hand, long enough to be sure of it.</summary>
    public bool IsHandHeldOut => HeldOutHand() >= 0;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _playerRig = App.Get<PlayerRig>();
        _menuModel = App.Get<MenuModel>();
        _look = new MaterialPropertyBlock();
        for (var i = 0; i < _grips.Length; i++)
            _grips[i] = new HandGrip();
        _landmarkModel.OnSetSail += Vanish;
        Restore();
    }

    private void OnDestroy() => _landmarkModel.OnSetSail -= Vanish;

    public void Fall()
    {
        _diamond.enabled = true;
        _diamond.transform.localScale = Vector3.one * (_radius * SmallestSize);
        _diamond.transform.position = _top.position;
        IsCaught = false;
        _isLoose = false;
        _hand = HeldOutHand();
        StartFlight(FallDuration);
    }

    /// <summary>For a player who has it, but doesn't know what to do with it. It shows that itself, and they can take it back.</summary>
    public void FloatToLantern()
    {
        _isLoose = true;
        _hand = -1;
        StartFlight(FloatDuration);
        _rest = RestTime;
    }

    public void Restore()
    {
        _diamond.transform.DOKill();
        _diamond.enabled = false;
        IsCaught = false;
        _isLoose = false;
        _hand = -1;
    }

    /// <summary>The deck sails away, and the rain stays here.</summary>
    private void Vanish(LandmarkView destination)
    {
        if (IsShown)
            _diamond.transform.DOScale(0, AppearDuration).SetEase(Ease.InBack).SetLink(gameObject);
    }

    private void StartFlight(float duration)
    {
        _flightStart = _diamond.transform.position;
        _flightDuration = duration;
        _flight = 0;
        _rest = 0;
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        WatchHands();
        if (!IsShown || _landmarkModel.IsSailing)
            return;

        ChooseHand();
        Move();
        ShowLight();
    }

    // --- The hands of the player ---

    private void WatchHands()
    {
        for (var i = 0; i < Hands.Length; i++)
        {
            var isHeldOut = !_menuModel.IsOpen && _grips[i].Read(Hands[i]) && IsInFront(_grips[i].Palm.position, Lowest);
            _heldOut[i] = isHeldOut ? _heldOut[i] + Time.deltaTime : 0;
        }
    }

    private bool IsInFront(Vector3 palm, float lowest)
    {
        var head = _playerRig.Camera.transform;
        var arm = palm - head.position;
        var flat = Vector3.ProjectOnPlane(arm, Vector3.up).magnitude;
        return arm.y > -lowest && flat > Closest && arm.magnitude < Furthest && Vector3.Dot(head.forward, arm) > 0;
    }

    private int HeldOutHand()
    {
        var best = _heldOut[0] >= _heldOut[1] ? 0 : 1;
        return _heldOut[best] > SettleTime ? best : -1;
    }

    private int HandWithinReach()
    {
        for (var i = 0; i < Hands.Length; i++)
        {
            if (_heldOut[i] > SettleTime && Vector3.Distance(_grips[i].Palm.position, _diamond.transform.position) < WithinReach)
                return i;
        }

        return -1;
    }

    private void ChooseHand()
    {
        // On its way to the lantern it is still close to the hand that it comes from
        if (_isLoose && _flight < 1)
            return;

        if (_hand >= 0)
        {
            var isThere = !_menuModel.IsOpen && _grips[_hand].Read(Hands[_hand]) && IsInFront(_grips[_hand].Palm.position, LowestInHand);
            _lost = isThere ? 0 : _lost + Time.deltaTime;
            if (_lost < LettingGoTime)
                return;
        }

        var next = _isLoose ? HandWithinReach() : HeldOutHand();
        if (next == _hand)
            return;

        _isLoose = false;
        _hand = next;
        _lost = 0;
        // While it still falls, it only changes its goal
        if (IsCaught)
            StartFlight(HopDuration);
    }

    // --- The diamond ---

    private Vector3 Goal()
    {
        if (_hand >= 0)
        {
            var palm = _grips[_hand].Palm;
            // Also above a hand that is turned over
            return palm.position + (Vector3.up + palm.up * PalmPart).normalized * AbovePalm;
        }

        if (_rest < RestTime)
            return _dish.position;

        var eyes = _playerRig.Camera.transform.position;
        var toLantern = NearestLantern(_dish.position).position - eyes;
        return eyes + toLantern.normalized * Mathf.Min(FromEyes, toLantern.magnitude * BeforeLantern);
    }

    private void Move()
    {
        var diamond = _diamond.transform;
        var goal = Goal();
        var wasFlying = _flight < 1;
        _flight = Mathf.Min(1, _flight + Time.deltaTime / _flightDuration);
        if (_flight < 1)
        {
            // It sinks as slowly as the rest of the rain, and comes down softly
            var passed = IsCaught ? Mathf.SmoothStep(0, 1, _flight) : 1 - Mathf.Pow(1 - _flight, 1.7f);
            var arc = IsCaught ? HopHeight * Mathf.Sin(passed * Mathf.PI) : 0;
            diamond.position = Vector3.Lerp(_flightStart, goal, passed) + Vector3.up * arc;
        }
        else
            diamond.position = wasFlying ? goal : Vector3.Lerp(diamond.position, goal, Smoothing.Step(_hand >= 0 ? FollowSpeed : 1.5f));

        if (!IsCaught)
            diamond.localScale = Vector3.one * (_radius * Mathf.Lerp(SmallestSize, 1, _flight));
        _spin += Time.deltaTime * Mathf.Lerp(FallingSpin, OwnSpin, _flight);
        var turn = Quaternion.AngleAxis(_spin, new Vector3(.3f, 1, .2f).normalized);
        // In a hand it turns along at once. On its way to another place it does that bit by bit
        var place = _hand >= 0 ? _grips[_hand].Palm.rotation : _dish.rotation;
        _lies = _hand >= 0 && _flight >= 1 ? place : Quaternion.Slerp(_lies, place, Smoothing.Step(TurnSpeed));
        diamond.rotation = _lies * turn;

        if (wasFlying && _flight >= 1)
            Land();
        if (IsCaught && _flight >= 1 && _hand < 0)
            _rest += Time.deltaTime;
    }

    private void Land()
    {
        IsCaught = true;
        _pingSound.transform.position = _diamond.transform.position;
        _pingSound.PlayOneShot(_pingSound.clip);
        if (_hand < 0)
            return;

        var pointer = _playerRig.PointerOf(Hands[_hand]);
        if (pointer != null)
            pointer.Vibrate(CatchBuzz, CatchBuzzDuration);
    }

    public Transform NearestLantern(Vector3 place)
    {
        var nearest = _lanterns[0];
        foreach (var lantern in _lanterns)
        {
            if ((lantern.position - place).sqrMagnitude < (nearest.position - place).sqrMagnitude)
                nearest = lantern;
        }

        return nearest;
    }

    private void ShowLight()
    {
        var diamond = _diamond.transform;
        for (var i = 0; i < _lights.Length; i++)
        {
            var way = Quaternion.Inverse(diamond.rotation) * (_lanterns[i].position - diamond.position);
            // A lantern close by looks bigger
            var brightness = 1 / Mathf.Max(.4f, way.magnitude);
            way.Normalize();
            _lights[i] = new Vector4(way.x, way.y, way.z, brightness);
        }

        _look.SetVectorArray(Facets, DiamondShape.Facets);
        _look.SetVectorArray(Lanterns, _lights);
        _look.SetMatrix(ToPainting, Matrix4x4.Rotate(Quaternion.Inverse(transform.rotation) * diamond.rotation));
        _diamond.SetPropertyBlock(_look);
    }
}
