using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The lunch box of the robot, with an apple. Without air the water in the apple turns into gas and is gone. The apple gets smaller but its skin
/// doesn't, so the player gets wrinkles in their hand. The great cliff behind it is a wrinkle too: the planet cooled down and shrank.
/// </summary>
public class AppleView : SightView
{
    // The last part of the names of the lines, in the settings of the game
    private const string AppleMoment = "Apple";
    private const string LongMoment = "Long";

    // In seconds
    private const float LidDuration = .55f;
    private const float FlightTime = .6f;
    /// <summary>The robot first tells that there is no air here, and only after that to watch its skin.</summary>
    private const float FreshTime = 1.5f;
    private const float WrinkleDuration = 6;
    private const float LookTime = 2.6f;

    /// <summary>In degrees. At 112 the tin is a mirror that throws the Sun right into the eyes of the player.</summary>
    private const float LidAngle = 134;
    /// <summary>In front of the hand and above it, so that the hand is not in the apple.</summary>
    private static readonly Vector3 PlaceInHand = new(0, .035f, .085f);
    /// <summary>Of its size, when all water is gone.</summary>
    private const float ShrunkSize = .80f;
    // It crackles in the hand. In times per second
    private const float Crackles = 9;
    private const float CrackleStrength = .34f;
    private const float CrackleDuration = .03f;
    private const float AllWrinkles = 100;

    private static readonly int Dried = Shader.PropertyToID("_Dried");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    [SerializeField, Tooltip("Turns around its hinge")]
    private Transform _lid;

    [SerializeField, Tooltip("What flies to the hand. Its origin is the middle of the apple")]
    private Transform _apple;

    [SerializeField, Tooltip("The first blend shape is an apple without water")]
    private SkinnedMeshRenderer _skin;

    [SerializeField, Tooltip("Water that becomes gas, and shoots away in straight lines")]
    private Renderer _vapor;

    private HandyThing _thing;
    private Quaternion _closed;
    private MaterialPropertyBlock _look;
    private InteractorHandedness _hand;
    private bool _isTaken;
    private int _eaten;

    protected override void Awake()
    {
        base.Awake();
        _look = new MaterialPropertyBlock();
        _thing = new HandyThing(_apple);
        _closed = _lid.localRotation;
        Tidy();
    }

    public override IEnumerator Show()
    {
        _hand = ButtonOf(0).UsedBy;
        _apple.gameObject.SetActive(true);
        yield return TurnLid(0, LidAngle);
        Fly(true);
        yield return new WaitForSeconds(FlightTime);
        // Who points at the box again first hears the end of what the robot tells about it
        yield return new WaitUntil(() => CanTalk);
        Remark(_eaten++ == 1 ? LongMoment : AppleMoment);
        yield return new WaitForSeconds(FreshTime);
        for (var time = 0f; time < WrinkleDuration; time += Time.deltaTime)
        {
            var passed = time / WrinkleDuration;
            Dry(Mathf.SmoothStep(0, 1, passed));
            Boil(Mathf.Sin(passed * Mathf.PI));
            yield return null;
        }

        Dry(1);
        ShowVapor(0);
        yield return new WaitForSeconds(LookTime);
        Fly(false);
        yield return new WaitForSeconds(FlightTime);
        yield return TurnLid(LidAngle, 0);
        // There are more of them in it
        Tidy();
    }

    public override void Restore()
    {
        base.Restore();
        Tidy();
    }

    private void Tidy()
    {
        _isTaken = false;
        _thing.Rest();
        _lid.localRotation = _closed;
        ShowVapor(0);
        Dry(0);
        _apple.gameObject.SetActive(false);
    }

    private void Fly(bool isTaken)
    {
        _isTaken = isTaken;
        _thing.Leave();
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        if (_isTaken)
            _thing.Follow(Upright(_thing.InHand(PlayerRig.PointerOf(_hand), PlaceInHand)));
        else if (!_thing.IsThere)
            _thing.GoHome();
    }

    /// <summary>It turns along with the hand but it doesn't tip over, so its stalk stays on top.</summary>
    private static Pose Upright(Pose pose)
    {
        var ahead = Vector3.ProjectOnPlane(pose.rotation * Vector3.forward, Vector3.up);
        return ahead.sqrMagnitude > .01f ? new Pose(pose.position, Quaternion.LookRotation(ahead)) : pose;
    }

    private IEnumerator TurnLid(float from, float to)
    {
        for (var time = 0f; time < LidDuration; time += Time.deltaTime)
        {
            SetLid(Mathf.Lerp(from, to, Mathf.SmoothStep(0, 1, time / LidDuration)));
            yield return null;
        }

        SetLid(to);
    }

    private void SetLid(float angle) => _lid.localRotation = _closed * Quaternion.AngleAxis(angle, Vector3.right);

    /// <param name="share">Of the water that is gone, from 0 to 1</param>
    private void Dry(float share)
    {
        _skin.SetBlendShapeWeight(0, share * AllWrinkles);
        _apple.localScale = Vector3.one * Mathf.Lerp(1, ShrunkSize, share);
        _look.Clear();
        _look.SetFloat(Dried, share);
        _skin.SetPropertyBlock(_look);
    }

    private void ShowVapor(float strength)
    {
        _vapor.enabled = strength > 0;
        _look.Clear();
        _look.SetFloat(Strength, strength);
        _vapor.SetPropertyBlock(_look);
    }

    private void Boil(float strength)
    {
        ShowVapor(strength);
        if (Random.value > Crackles * strength * Time.deltaTime)
            return;

        var pointer = PlayerRig.PointerOf(_hand);
        if (pointer != null)
            pointer.Vibrate(CrackleStrength * Random.Range(.4f, 1), CrackleDuration);
    }
}
