using System;
using UnityEngine;

/// <summary>
/// The LED screen that the robot carries rolled up on its back, like the roll-out solar panels of a space station. An arm
/// from the backpack swings the drum next to the robot, and the sheet rolls out of it, away from the robot.
/// Where the screen comes to hang is the place of this object: the middle of the robot and the screen together.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class RollOutScreen : MonoBehaviour
{
    private const float RollOutDuration = .8f;
    private const float RollUpDuration = .42f;
    // First the drum swings to its place, then the sheet rolls out. As a part of the whole.
    private const float SwingEnd = .34f;
    // The words already start to light up while the last part comes out
    private const float WipeStart = .8f;
    private const float WipeDuration = .45f;

    // Seen by the player, when the screen rolls out to the right. To the left it is mirrored.
    private static readonly Vector3 RobotPlace = new(-.236f, -.042f, -.03f);
    private static readonly Vector3 DrumPlace = new(-.124f, 0, 0);
    // On the back of the robot, tilted like a quiver, so that both ends show
    private static readonly Vector3 DrumOnBack = new(0, .004f, -.030f);
    private const float TiltOnBack = 42;

    // From build_screen.py
    private const float SheetWidth = .42f;
    private const float ArmLength = .072f;
    private static readonly Vector3 ArmOnDrum = new(0, 0, .0205f);
    // On the side of the backpack where the screen is
    private static readonly Vector3 ArmOnBack = new(-.024f, .010f, -.004f);
    // The sheet can't be nothing: a scale of 0 has no normals
    private const float SmallestScale = .001f;

    private static readonly int Open = Shader.PropertyToID("_Open");
    private static readonly int ToTheLeft = Shader.PropertyToID("_ToTheLeft");
    private static readonly int Wipe = Shader.PropertyToID("_Wipe");
    private static readonly int WordsOnSheet = Shader.PropertyToID("_WordsOnSheet");
    private static readonly int WordsBefore = Shader.PropertyToID("_WordsBefore");

    [SerializeField]
    private Transform _drum;

    [SerializeField, Tooltip("Rolls out of the drum")]
    private Renderer _sheet;

    [SerializeField, Tooltip("The two rods that keep the sheet open")]
    private Transform _booms;

    [SerializeField, Tooltip("At the end of the sheet")]
    private Transform _bar;

    [SerializeField]
    private Transform _upperArm;

    [SerializeField]
    private Transform _lowerArm;

    [SerializeField, Tooltip("Where the robot stands")]
    private Transform _robotPlace;

    [SerializeField, Tooltip("Hangs under the middle of the sheet")]
    private Transform _hanger;

    [SerializeField]
    private PropWords _words;

    [SerializeField]
    private AudioClip _rollOutSound;

    [SerializeField]
    private AudioClip _rollUpSound;

    [SerializeField]
    private AudioClip _wordsSound;

    private AudioSource _audioSource;
    private BotModel _botModel;
    private Material _material;
    private bool _isWanted;
    private bool _isWantedToTheLeft;
    private bool _isToTheLeft;
    /// <summary>From 0, on the back of the robot, to 1, when it can be read.</summary>
    private float _progress;
    private float _wipe = 1;

    /// <summary>The sheet is out as far as it goes.</summary>
    public event Action OnRolledOut;

    /// <summary>The robot stays at this place while it is on a planet.</summary>
    public Transform RobotSpot => _robotPlace;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _botModel = App.Get<BotModel>();
        _material = _sheet.material;
        PlaceRobot(0);
    }

    private void OnDestroy() => Destroy(_material);

    /// <summary>Rolls out beside the robot. The words appear when there is room for them.</summary>
    public void RollOut(bool toTheLeft)
    {
        _isWanted = true;
        _isWantedToTheLeft = toTheLeft;
    }

    public void RollUp()
    {
        if (_isWanted && _progress > SwingEnd)
            _audioSource.PlayOneShot(_rollUpSound);
        _isWanted = false;
    }

    /// <summary>At once, for when the player doesn't see it.</summary>
    public void PutAway()
    {
        _isWanted = false;
        _progress = 0;
        SwitchOff();
    }

    /// <summary>It comes out dark the next time.</summary>
    private void SwitchOff()
    {
        _wipe = 0;
        _material.SetVector(WordsBefore, Vector4.zero);
    }

    public void Show(string print, ScriptableObject about = null) => ChangeWords(() => _words.Show(print, about));

    public void Show(ScriptableObject about) => ChangeWords(() => _words.Show(about));

    private void ChangeWords(Action change)
    {
        // What nobody has seen yet doesn't have to go away
        var before = _wipe > 0 ? _material.GetVector(WordsOnSheet) : _material.GetVector(WordsBefore);
        change();
        if (_material.GetVector(WordsOnSheet) == before)
            return;

        _material.SetVector(WordsBefore, before);
        _wipe = 0;
    }

    /// <summary>On its way to another place the robot also moves to the side of the screen where it has to be there.</summary>
    /// <param name="toTheLeft">From 0 to 1: how much the screen is on the left of the robot.</param>
    public void PlaceRobot(float toTheLeft)
    {
        _robotPlace.localPosition = Vector3.Lerp(RobotPlace, Mirrored(RobotPlace), toTheLeft);
    }

    private static Vector3 Mirrored(Vector3 place) => new(-place.x, place.y, place.z);

    private void Update()
    {
        // It can only change sides on the back of the robot
        if (_progress == 0)
            _isToTheLeft = _isWantedToTheLeft;

        var isRollingOut = _isWanted && _isToTheLeft == _isWantedToTheLeft;
        var before = _progress;
        _progress = isRollingOut
            ? Mathf.Min(1, _progress + Time.deltaTime / RollOutDuration)
            : Mathf.Max(0, _progress - Time.deltaTime / RollUpDuration);
        if (isRollingOut && before < SwingEnd && _progress >= SwingEnd)
            _audioSource.PlayOneShot(_rollOutSound);
        if (before > 0 && _progress == 0)
            SwitchOff();

        if (isRollingOut && _progress >= WipeStart && _wipe < 1)
        {
            if (_wipe == 0)
                _audioSource.PlayOneShot(_wordsSound);
            _wipe = Mathf.Min(1, _wipe + Time.deltaTime / WipeDuration);
        }

        if (before < 1 && _progress == 1)
            OnRolledOut?.Invoke();
    }

    /// <summary>After the robot has moved.</summary>
    private void LateUpdate()
    {
        var swing = Mathf.SmoothStep(0, 1, _progress / SwingEnd);
        var open = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(SwingEnd, 1, _progress));
        var back = _botModel.Backpack;
        var size = back.lossyScale.x;

        // The robot faces the player, so its left is their right
        var turned = _isToTheLeft ? 180 : 0;
        var placeOnBack = back.position + back.rotation * DrumOnBack * size;
        var turnOnBack = back.rotation * Quaternion.Euler(0, 180, TiltOnBack + turned);
        var place = transform.TransformPoint(_isToTheLeft ? Mirrored(DrumPlace) : DrumPlace);
        var turn = transform.rotation * Quaternion.Euler(0, 0, turned);
        _drum.SetPositionAndRotation(Vector3.Lerp(placeOnBack, place, swing), Quaternion.Slerp(turnOnBack, turn, swing));
        _drum.localScale = Vector3.one * Mathf.Max(size, SmallestScale);

        var scale = new Vector3(Mathf.Max(open, SmallestScale), 1, Mathf.Max(open, SmallestScale));
        _sheet.transform.localScale = scale;
        _booms.localScale = scale;
        // Rolled up, the bar is against the slit of the drum
        _bar.localPosition = Vector3.right * Mathf.Lerp(.017f, SheetWidth, open);
        _hanger.localPosition = (_isToTheLeft ? Mirrored(DrumPlace) : DrumPlace) + Vector3.right * (SheetWidth / 2 * (_isToTheLeft ? -1 : 1));

        _material.SetFloat(Open, open);
        _material.SetFloat(ToTheLeft, _isToTheLeft ? 1 : 0);
        _material.SetFloat(Wipe, _wipe);
        BendArm(back.TransformPoint(_isToTheLeft ? Mirrored(ArmOnBack) : ArmOnBack), _drum.TransformPoint(ArmOnDrum), size);
    }

    /// <summary>
    /// Two parts of the same length. They make up for the hovering of the robot. The elbow hangs down, and on the back of the
    /// robot it is behind the drum.
    /// </summary>
    private void BendArm(Vector3 shoulder, Vector3 wrist, float size)
    {
        // When the robot leans far away, its arm gets longer
        var half = (wrist - shoulder) / 2;
        var length = Mathf.Max(ArmLength * size, half.magnitude);
        size = Mathf.Max(size, SmallestScale);
        var stretch = length / (ArmLength * size);
        var down = Vector3.ProjectOnPlane(_isToTheLeft ? _drum.up : -_drum.up, half).normalized;
        var elbow = shoulder + half + down * Mathf.Sqrt(Mathf.Max(0, length * length - half.sqrMagnitude));

        _upperArm.SetPositionAndRotation(shoulder, Quaternion.FromToRotation(Vector3.right, elbow - shoulder));
        _lowerArm.SetPositionAndRotation(elbow, Quaternion.FromToRotation(Vector3.right, wrist - elbow));
        _upperArm.localScale = _lowerArm.localScale = new Vector3(stretch, 1, 1) * size;
    }
}
