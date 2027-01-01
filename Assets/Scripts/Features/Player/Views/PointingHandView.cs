using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Casters;
using UnityEngine.XR.Interaction.Toolkit.Interactors.Visuals;
using UnityEngine.XR.Interaction.Toolkit.Samples.Hands;

/// <summary>
/// For one hand of the player: when it points with a finger, the beam comes out of that finger. Any other hand keeps the beam
/// of the headset, which goes along with the whole hand. It takes the place of PokeGestureDetector of the toolkit, which
/// turned the beam off for a hand that points.
/// </summary>
// After App, and before the toolkit looks at what the beam hits
[DefaultExecutionOrder(-500)]
public class PointingHandView : MonoBehaviour
{
    // The first joints of these fingers in HandJoints
    private const int Wrist = 0;
    private const int Index = 5;
    private const int Middle = 9;
    private const int Ring = 13;

    // In degrees. Between the two limits a hand keeps doing what it did, or the beam would jump there and back.
    private const float StraightBelow = 40;
    private const float BentAbove = 60;
    private const float FoldedAbove = 90;
    private const float OpenBelow = 70;

    // A pinch bends the finger, and must not take the beam down with it. So a finger that quickly bends further than this no
    // longer turns the beam. One that slowly gets less straight, in degrees per second, still does.
    private const float MostBending = 8;
    private const float RelaxingSpeed = 12;

    private const float StartDuration = .12f;
    /// <summary>The beam also stays where it is until that pinch counts.</summary>
    private const float StopDuration = .4f;

    [SerializeField]
    private InteractorHandedness _hand;

    private readonly Vector3[] _joints = new Vector3[HandJoints.Count];
    private HandJoints _hands;
    private Renderer[] _pinchDot;
    /// <summary>Where the headset thinks that the whole hand points.</summary>
    private Transform _handAim;
    /// <summary>Between the thumb and the finger.</summary>
    private Transform _pinchPoint;
    private Transform _aim;
    private Transform _beamStart;
    private Vector3 _fingertip;
    /// <summary>From where the whole hand points to where the finger points.</summary>
    private Quaternion _turn = Quaternion.identity;
    private bool _isPointing;
    /// <summary>How far the finger is bent while it just points.</summary>
    private float _usualBend;
    /// <summary>From 0 for the whole hand to 1 for the finger.</summary>
    private float _strength;

    private void Awake()
    {
        _hands = new HandJoints();
        _pinchDot = GetComponentInChildren<PinchPointFollow>(true).GetComponentsInChildren<Renderer>(true);
        var pointer = GetComponentInChildren<NearFarInteractor>(true);
        var caster = (InteractionCasterBase)pointer.farInteractionCaster;
        var beam = pointer.GetComponentInChildren<CurveVisualController>(true);
        _handAim = caster.castOrigin;
        _pinchPoint = beam.lineOriginTransform;
        caster.castOrigin = _aim = CreatePoint("Beam Aim");
        beam.lineOriginTransform = _beamStart = CreatePoint("Beam Start");
    }

    private Transform CreatePoint(string pointName)
    {
        var point = new GameObject(pointName).transform;
        point.SetParent(transform, false);
        return point;
    }

    private void OnEnable() => Application.onBeforeRender += Follow;

    private void OnDisable()
    {
        Application.onBeforeRender -= Follow;
        SetPointing(false);
        _strength = 0;
    }

    private void Update()
    {
        _usualBend += RelaxingSpeed * Time.deltaTime;
        Follow();
        var duration = _isPointing ? StartDuration : StopDuration;
        _strength = Mathf.MoveTowards(_strength, _isPointing ? 1 : 0, Time.deltaTime / duration);
    }

    /// <summary>Also just before a frame is drawn, because the hand itself moves then too. Before the beam, which has 101.</summary>
    [BeforeRenderOrder(90)]
    private void Follow()
    {
        if (_hands.TryRead(_hand, _joints))
            Read();
        else
            SetPointing(false);

        var part = Mathf.SmoothStep(0, 1, _strength);
        var turn = Quaternion.Slerp(Quaternion.identity, _turn, part);
        _aim.SetPositionAndRotation(Vector3.Lerp(_handAim.position, _fingertip, part), turn * _handAim.rotation);
        _beamStart.SetPositionAndRotation(Vector3.Lerp(_pinchPoint.position, _fingertip, part),
            Quaternion.Slerp(_pinchPoint.rotation, _aim.rotation, part));
    }

    private void Read()
    {
        var bend = Vector3.Angle(_joints[Index + 1] - _joints[Index], _joints[Index + 3] - _joints[Index + 2]);
        var fold = Mathf.Min(FoldOf(Middle), FoldOf(Ring));
        SetPointing(_isPointing ? bend < BentAbove && fold > OpenBelow : bend < StraightBelow && fold > FoldedAbove);
        _fingertip = _joints[Index + 3];
        _usualBend = _isPointing ? Mathf.Min(bend, _usualBend) : StraightBelow;
        if (_isPointing && bend < _usualBend + MostBending)
            _turn = Quaternion.FromToRotation(_handAim.forward, _fingertip - _joints[Index]);
    }

    /// <summary>How far a finger is folded to the palm: 0 when it is in line with the hand.</summary>
    private float FoldOf(int finger)
    {
        return Vector3.Angle(_joints[finger] - _joints[Wrist], _joints[finger + 3] - _joints[finger]);
    }

    private void SetPointing(bool isPointing)
    {
        _isPointing = isPointing;
        // Not "enabled", because PlayerRig uses that to put the beams away
        foreach (var dot in _pinchDot)
            dot.forceRenderingOff = isPointing;
    }
}
