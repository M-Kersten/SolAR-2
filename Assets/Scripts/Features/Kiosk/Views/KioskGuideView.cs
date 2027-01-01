using System;
using System.Collections.Generic;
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
    // It is thrown up, and falls like everything else, only a bit slower. In metres and seconds
    private const float JumpHeight = .1f;
    private const float Gravity = 5.6f;
    private const float JumpLean = 9;

    // The way back: it bends, hops, and falls behind the counter
    private const float BendDuration = .16f;
    private const float BentHeight = .9f;
    private const float HopHeight = .06f;
    private const float HopDuration = .16f;
    private const float FallGravity = 10;
    /// <summary>In degrees: it looks where it goes, over its shoulder.</summary>
    private const float LookBack = 38;

    // It has weight: long when it goes fast, and flat for a moment when it lands
    private const float Stretch = .034f;
    private const float SquashSpeed = 28;
    private const float SquashDamping = .45f;
    private const float LandingPush = -6.8f;
    private const float TurnSpeed = 4;
    /// <summary>It looks at what it tells about, and then at the player again. In seconds.</summary>
    private const float LookDuration = 1.5f;
    /// <summary>To think about the question, before it goes on. The player can still answer after that. In seconds.</summary>
    private const float AnswerTime = 7;

    // The dark spot under its feet, that says how high it is. On the counter, in metres
    private const float ShadeSize = .21f;
    private const float ShadeHeight = .0012f;
    private const float ShadeFade = 9;
    private const float ShadeGrowth = 3;
    private const float CounterEdge = .13f;

    // From the front of the counter, in metres
    private static readonly Vector3 OnCounter = new(-.27f, .001f, .055f);
    private static readonly Vector3 BehindCounter = new(-.27f, -.30f, .285f);
    // Nobody sees it there, but its voice comes from there
    private static readonly Vector3 UnderCounter = new(-.27f, -.14f, .11f);

    private static readonly int Strength = Shader.PropertyToID("_Strength");
    private static readonly int MotionX = Animator.StringToHash("Motion_X");
    private static readonly int MotionY = Animator.StringToHash("Motion_Y");

    [SerializeField]
    private Animator _animator;

    [SerializeField, Tooltip("The bone that carries all others")]
    private Transform _body;

    [SerializeField, Tooltip("From that bone down to the feet, in metres")]
    private float _bodyHeight;

    [SerializeField, Tooltip("A soft dark spot on the counter")]
    private Renderer _shade;

    [SerializeField]
    private Mouth _mouth;

    [SerializeField, Tooltip("When the player rings the bell for the first time. After the last line they may ask about everything")]
    private DialogItem[] _introduction;

    [SerializeField, Tooltip("Only for a new passport, after the first line of that. The keys for the answer come down meanwhile")]
    private DialogItem _ageQuestion;

    [SerializeField, Tooltip("When the player goes on with a journey")]
    private DialogItem[] _welcomeBack;

    [SerializeField, Tooltip("When the player rings the bell again")]
    private DialogItem[] _bellAnswer;

    [SerializeField, Tooltip("At the end of the demo")]
    private DialogItem[] _farewell;

    private DialogController _dialogController;
    private DialogModel _dialogModel;
    private PlayerRig _playerRig;
    private Sequence _talk;
    /// <summary>What it still has to tell about this place. The first one is what it says now.</summary>
    private readonly List<DialogItem> _untold = new();
    private Material _shadeMaterial;
    private readonly Spring _squash = new(SquashSpeed, SquashDamping);
    private Quaternion _facing = Quaternion.identity;
    private float _lean;
    private float _lookBack;
    private bool _isInAir;
    /// <summary>What it tells about. Null when it looks at the player.</summary>
    private Transform _thing;
    private float _lookUntil;

    public Mouth Mouth => _mouth;

    /// <summary>It still tells where the player is, and nothing should come in between.</summary>
    public bool IsIntroducing { get; private set; }

    /// <summary>The player may ask about everything now.</summary>
    public event Action OnIntroduced;

    /// <summary>It asks how old the player is.</summary>
    public event Action OnAskedAge;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _dialogModel = App.Get<DialogModel>();
        _playerRig = App.Get<PlayerRig>();
        _shadeMaterial = _shade.material;
        GetComponentInChildren<MascotFaceView>(true).Mouth = _mouth;
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Play(BotAnimation.Do_Giggle));
        _dialogModel.OnTalk += MoveAlong;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= MoveAlong;
        Destroy(_shadeMaterial);
    }

    private void MoveAlong(DialogItem line)
    {
        if (_dialogModel.Speaker == _mouth && gameObject.activeInHierarchy)
            Play(line.Animation);
    }

    private void Update()
    {
        var goal = _thing != null && Time.time < _lookUntil ? _thing.position : _playerRig.Camera.transform.position;
        var toGoal = Vector3.ProjectOnPlane(goal - transform.position, Vector3.up);
        _facing = Quaternion.Slerp(_facing, Quaternion.LookRotation(toGoal), Smoothing.Step(TurnSpeed));
        transform.rotation = _facing * Quaternion.Euler(_lean, _lookBack, 0);
    }

    private void LateUpdate()
    {
        if (!_isInAir)
            _squash.Move(Vector3.up, Time.deltaTime);

        // What it loses in height, it gets in width
        var height = _squash.Value.y;
        var width = 1 / Mathf.Sqrt(height);
        transform.localScale = new Vector3(width, height, width);

        // All animations float a little, as in space. On the counter the feet have to stay down
        var lift = _body.position.y - transform.position.y - _bodyHeight * height;
        _animator.transform.position -= Vector3.up * lift;
        ShowShade();
    }

    private void ShowShade()
    {
        var place = transform.localPosition;
        var above = place.y - OnCounter.y;
        var strength = above < 0 ? 0 : Mathf.Exp(-ShadeFade * above) * Mathf.InverseLerp(CounterEdge + ShadeSize / 2, CounterEdge, place.z);
        _shade.enabled = strength > .01f;
        _shadeMaterial.SetFloat(Strength, strength);
        _shade.transform.localPosition = new Vector3(place.x, ShadeHeight, place.z);
        _shade.transform.localScale = Vector3.one * (ShadeSize * (1 + ShadeGrowth * Mathf.Max(0, above)));
    }

    public void Hide()
    {
        StopTalking();
        _shade.enabled = false;
        transform.localPosition = UnderCounter;
        gameObject.SetActive(false);
    }

    public void Stand() => Appear(OnCounter);

    /// <summary>Jumps up from behind the counter and lands on it.</summary>
    public Tween JumpUp()
    {
        Appear(BehindCounter);
        _isInAir = true;
        Jump(0);
        return DOVirtual.Float(0, JumpDuration, JumpDuration, Jump).SetEase(Ease.Linear).OnComplete(Land);
    }

    /// <summary>It bends, hops backwards and falls behind the counter. It never comes back the way it came.</summary>
    public Tween JumpDown()
    {
        return DOTween.Sequence()
            .Append(DOVirtual.Float(0, 1, BendDuration, Bend).SetEase(Ease.OutQuad))
            .Append(DOVirtual.Float(0, DownDuration, DownDuration, HopDown).SetEase(Ease.Linear))
            .OnComplete(() => _shade.enabled = false);
    }

    /// <summary>Tells who it is and what this place is. Somebody who goes on with a journey knows that already.</summary>
    /// <param name="asksAge">After it said who it is, it also wants to know something about the player</param>
    public void Introduce(bool isStarted, bool asksAge)
    {
        IsIntroducing = true;
        _untold.Clear();
        _untold.AddRange(isStarted ? _welcomeBack : _introduction);
        if (asksAge)
            _untold.Insert(1, _ageQuestion);
        TellRest();
    }

    /// <summary>It answers at once, and then goes on with what it was telling.</summary>
    public void HearAge(Audience audience)
    {
        var reply = _dialogModel.ReplyTo(audience);
        _untold.Remove(_ageQuestion);
        if (IsIntroducing)
            TellRest(reply);
        else
            Say(reply);
    }

    /// <param name="first">What comes before that. Null when there is nothing</param>
    private void TellRest(DialogItem first = null)
    {
        Say();
        if (first != null)
            Append(first);

        foreach (var line in _untold.ToArray())
        {
            if (line == _ageQuestion)
                _talk.AppendCallback(() => OnAskedAge?.Invoke());
            Append(line);
            if (line == _ageQuestion)
                _talk.AppendInterval(AnswerTime);
            _talk.AppendCallback(() => _untold.Remove(line));
        }

        _talk.AppendCallback(() =>
        {
            IsIntroducing = false;
            OnIntroduced?.Invoke();
        });
    }

    /// <summary>The player rings again. Until it has told everything, that changes nothing.</summary>
    public void AnswerBell()
    {
        if (!IsIntroducing)
            Say(_bellAnswer);
    }

    public void TellAbout(KioskThingView thing)
    {
        _thing = thing.transform;
        _lookUntil = Time.time + LookDuration;
        Say(thing.Line);
    }

    public Tween SayFarewell() => Say(_farewell);

    /// <summary>What it still wanted to say, it keeps to itself.</summary>
    public void StopTalking()
    {
        _talk.Kill();
        IsIntroducing = false;
    }

    private Sequence Say(params DialogItem[] lines)
    {
        _talk.Kill();
        _talk = DOTween.Sequence().SetLink(gameObject);
        foreach (var line in lines)
            Append(line);
        return _talk;
    }

    private void Append(DialogItem line)
    {
        _talk.AppendCallback(() => _dialogController.Talk(line, _mouth));
        _talk.AppendInterval(line.Duration);
    }

    public void Play(BotAnimation animation) => _animator.SetTrigger(animation.ToString());

    private void Appear(Vector3 position)
    {
        transform.localPosition = position;
        gameObject.SetActive(true);
        _squash.Jump(Vector3.up);
        _isInAir = false;
        _lean = _lookBack = 0;
        _facing = transform.parent.rotation * Quaternion.Euler(0, 180, 0);
        _thing = null;
        // The animator starts in full flight, and it forgets this every time the robot is switched off
        _animator.SetFloat(MotionX, 0);
        _animator.SetFloat(MotionY, 0);
    }

    private static float RiseDuration => Mathf.Sqrt(2 * (OnCounter.y + JumpHeight - BehindCounter.y) / Gravity);
    private static float LandingDuration => Mathf.Sqrt(2 * JumpHeight / Gravity);
    private static float JumpDuration => RiseDuration + LandingDuration;
    private static float DownDuration => HopDuration + Mathf.Sqrt(2 * (OnCounter.y + HopHeight - BehindCounter.y) / FallGravity);

    /// <param name="time">In seconds</param>
    private void Jump(float time)
    {
        var fromTop = time - RiseDuration;
        var height = OnCounter.y + JumpHeight - Gravity / 2 * fromTop * fromTop;
        // It comes forward as soon as its feet are above the wood
        var forward = Mathf.InverseLerp(RiseDuration - LandingDuration, JumpDuration, time);
        transform.localPosition = new Vector3(OnCounter.x, height, Mathf.Lerp(BehindCounter.z, OnCounter.z, Soften(forward)));
        _lean = JumpLean * Mathf.Sin(Mathf.PI * forward);
        ShowSpeed(Gravity * fromTop);
    }

    private void Land()
    {
        _isInAir = false;
        _lean = 0;
        _squash.Push(Vector3.up * LandingPush);
    }

    private void Bend(float time)
    {
        _isInAir = true;
        _lookBack = LookBack * time;
        _squash.Jump(Vector3.up * Mathf.Lerp(1, BentHeight, time));
    }

    private void HopDown(float time)
    {
        var top = OnCounter.y + HopHeight;
        var fall = Mathf.Max(0, time - HopDuration);
        var up = 1 - Mathf.Min(1, time / HopDuration);
        var height = time < HopDuration ? top - HopHeight * up * up : top - FallGravity / 2 * fall * fall;
        // Its feet have to be past the wood before it falls
        var back = Mathf.Clamp01(time / (HopDuration + Mathf.Sqrt(2 * HopHeight / FallGravity)));
        transform.localPosition = new Vector3(OnCounter.x, height, Mathf.Lerp(OnCounter.z, BehindCounter.z, Soften(back)));
        _lean = -JumpLean * back;
        ShowSpeed(time < HopDuration ? 2 * HopHeight * up / HopDuration : FallGravity * fall);
    }

    /// <summary>Half of a smooth start and end: somebody who jumps doesn't slide.</summary>
    private static float Soften(float time) => (time + Mathf.SmoothStep(0, 1, time)) / 2;

    private void ShowSpeed(float speed) => _squash.Jump(Vector3.up * (1 + Stretch * Mathf.Abs(speed)));
}
