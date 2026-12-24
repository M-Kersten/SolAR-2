using DG.Tweening;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

/// <summary>
/// The robot as a guide on the counter of the kiosk. It is not the one that flies along: that one is in space. Puts its
/// body in place before MascotShoulderView does that with the shoulders.
/// </summary>
[DefaultExecutionOrder(-10)]
[RequireComponent(typeof(XRSimpleInteractable))]
public class KioskGuideView : MonoBehaviour
{
    private const float JumpDuration = .62f;
    // Part of the jump that goes up, and the part after which it also comes forward
    private const float Rise = .55f;
    private const float Lean = .45f;
    private const float JumpHeight = .1f;
    private const float TurnSpeed = 4;

    // From the front of the counter, in metres
    private static readonly Vector3 OnCounter = new(-.27f, .001f, .055f);
    private static readonly Vector3 BehindCounter = new(-.27f, -.30f, .285f);

    private static readonly int MotionX = Animator.StringToHash("Motion_X");
    private static readonly int MotionY = Animator.StringToHash("Motion_Y");

    [SerializeField]
    private Animator _animator;

    [SerializeField, Tooltip("The bone that carries all others")]
    private Transform _body;

    [SerializeField, Tooltip("From that bone down to the feet, in metres")]
    private float _bodyHeight;

    [SerializeField, Tooltip("As high as the middle of the robot that flies along, for the speech bubble")]
    private Transform _middle;

    [SerializeField]
    private DialogItem _introduction;

    private DialogController _dialogController;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _playerRig = App.Get<PlayerRig>();
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Play(BotAnimation.Do_Giggle));
    }

    private void Update()
    {
        var toPlayer = Vector3.ProjectOnPlane(_playerRig.Camera.transform.position - transform.position, Vector3.up);
        transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(toPlayer), Smoothing.Step(TurnSpeed));
    }

    /// <summary>All animations float a little, as in space. On the counter the feet have to stay down.</summary>
    private void LateUpdate()
    {
        var lift = _body.position.y - transform.position.y - _bodyHeight;
        _animator.transform.position -= Vector3.up * lift;
    }

    public void Hide() => gameObject.SetActive(false);

    public void Stand() => Appear(OnCounter);

    /// <summary>Jumps up from behind the counter and lands on it.</summary>
    public Tween JumpUp()
    {
        Appear(BehindCounter);
        return DOVirtual.Float(0, 1, JumpDuration, Jump).SetEase(Ease.Linear);
    }

    /// <summary>Waves and says its name.</summary>
    public void Introduce()
    {
        Play(_introduction.Animation);
        _dialogController.Talk(_introduction, _middle);
    }

    public void Play(BotAnimation animation) => _animator.SetTrigger(animation.ToString());

    private void Appear(Vector3 position)
    {
        transform.localPosition = position;
        gameObject.SetActive(true);
        // The animator starts in full flight, and it forgets this every time the robot is switched off
        _animator.SetFloat(MotionX, 0);
        _animator.SetFloat(MotionY, 0);
    }

    private void Jump(float time)
    {
        var top = OnCounter.y + JumpHeight;
        var fall = (time - Rise) / (1 - Rise);
        var height = time < Rise
            ? Mathf.Lerp(BehindCounter.y, top, DOVirtual.EasedValue(0, 1, time / Rise, Ease.OutCubic))
            : top - JumpHeight * fall * fall;
        var forward = DOVirtual.EasedValue(0, 1, Mathf.InverseLerp(Lean, 1, time), Ease.InOutCubic);
        transform.localPosition = new Vector3(OnCounter.x, height, Mathf.Lerp(BehindCounter.z, OnCounter.z, forward));
    }
}
