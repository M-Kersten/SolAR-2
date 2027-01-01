using System;
using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The old field box that the player launches the rocket with. The key goes first: then five lamps light up one by one, and the
/// lid over the red button springs open. Both work by pointing at them and holding still, with a finger, or with a press. When
/// the player does nothing, they go on their own after a while.
/// </summary>
public class LaunchBoxView : MonoBehaviour
{
    // In seconds
    private const float PopUpDuration = .55f;
    private const float RemindsAfter = 6;
    private const float LongestWait = 15;
    private const float KeyDuration = .5f;
    private const float LampPause = .38f;
    /// <summary>The key clicks for the second time in its clip.</summary>
    private const float KeyClick = .24f;
    /// <summary>The lamps fade like real bulbs, and on is faster than off.</summary>
    private const float LampOnDuration = .09f;
    private const float LampOffDuration = .28f;
    private const float FlapDuration = .4f;
    // In the clip the flap falls against the panel after this time. It bounces back a bit, until it lies still
    private const float FlapFall = .28f;
    private const float FlapBounce = 14;
    private const float FlapBounceDuration = .17f;
    private const float FlapFade = 9;
    private const float FlapRest = .75f;
    private const float PressDuration = .09f;
    // The clip ends with the button that comes back, .52 seconds after the start
    private const float HeldDuration = .37f;
    private const float ReleaseDuration = .06f;
    private const float RingSpeed = 2.5f;

    // In degrees
    private const float KeyAngle = 90;
    /// <summary>As far as its hinge lets it go.</summary>
    private const float FlapAngle = 122;
    private const float RingAngle = 2.5f;

    // In metres
    private const float ButtonDepth = .007f;
    private const float Trembling = .0016f;
    private const float FlapTrembling = 2.5f;
    private const float TremblingSpeed = 27;

    private static readonly int GlowColor = Shader.PropertyToID("_GlowColor");
    private static readonly int Strength = Shader.PropertyToID("_Strength");

    /// <summary>What the player has to see of it: how wide and how high, in metres.</summary>
    private static readonly Vector2 Size = new(.44f, .30f);

    [SerializeField]
    private Transform _body;

    [SerializeField, Tooltip("The middle of the front, for who points at it")]
    private Transform _panel;

    [SerializeField]
    private Transform _key;

    [SerializeField]
    private PatientButton _keyTarget;

    [SerializeField]
    private Transform _button;

    [SerializeField]
    private PatientButton _buttonTarget;

    [SerializeField, Tooltip("The lid over the button. Zero is its hinge")]
    private Transform _flap;

    [SerializeField, Tooltip("From left to right")]
    private Renderer[] _lamps;

    [SerializeField, Tooltip("The soft light around each of them")]
    private Renderer[] _lampGlows;

    [SerializeField, ColorUsage(false, true)]
    private Color _lampColor = new(1.5f, .9f, .32f);

    [SerializeField]
    private DrawnRingView _ring;

    [SerializeField]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _popUpSound;

    [SerializeField]
    private AudioClip _keySound;

    [SerializeField]
    private AudioClip _lampSound;

    [SerializeField]
    private AudioClip _flapSound;

    [SerializeField]
    private AudioClip _buttonSound;

    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private BotModel _botModel;
    private MaterialPropertyBlock _look;
    private Vector3 _boxPlace;
    private Vector3 _place;
    private Vector3 _buttonPlace;
    /// <summary>Of every lamp, from 0 to 1.</summary>
    private float[] _glow;
    private float _flapAngle;
    private float _trembling;

    public Transform Key => _keyTarget.transform;
    public Transform Button => _buttonTarget.transform;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _botModel = App.Get<BotModel>();
        _look = new MaterialPropertyBlock();
        _boxPlace = transform.localPosition;
        _place = _body.localPosition;
        _glow = new float[_lamps.Length];
        _buttonPlace = _button.localPosition;
        // Around these there is a ring already
        _keyTarget.GetComponent<PropButton>().ShowsHolding = true;
        _buttonTarget.GetComponent<PropButton>().ShowsHolding = true;
        for (var i = 0; i < _lamps.Length; i++)
        {
            Glow(i, 0);
            _lampGlows[i].enabled = false;
        }

        transform.Hide();
    }

    private void OnDisable()
    {
        if (_playerRig.InUse?.Middle == _panel.position)
            _playerRig.InUse = null;
    }

    private void Update()
    {
        var time = Time.time * TremblingSpeed;
        var shake = new Vector3(Mathf.PerlinNoise(time, 0), Mathf.PerlinNoise(0, time), Mathf.PerlinNoise(time, time));
        _body.localPosition = _place + (shake - Vector3.one * .5f) * (2 * Trembling * _trembling);
        var rattle = (Mathf.PerlinNoise(time, 7) - .5f) * 2 * FlapTrembling * _trembling;
        _flap.localRotation = Quaternion.Euler(_flapAngle + rattle, 0, 0);
    }

    /// <param name="strength">From 0 to 1: how much everything shakes because of the rocket</param>
    public void Tremble(float strength) => _trembling = strength;

    public IEnumerator PopUp()
    {
        transform.DOBring(_boxPlace, _botModel);
        yield return new WaitForSeconds(BringTweenExtensions.FlightDuration);
        _audioSource.PlayOneShot(_popUpSound);
        yield return new WaitForSeconds(PopUpDuration);
        _playerRig.InUse = (_panel.position, Size);
    }

    /// <summary>The player looks at the rocket now.</summary>
    public void LetGo() => _playerRig.InUse = null;

    public void PutAway() => transform.DOTakeAway(_botModel);

    /// <param name="remind">When the player seems to have forgotten it</param>
    public IEnumerator TurnKey(Action remind)
    {
        yield return WaitFor(_keyTarget, remind);
        _audioSource.PlayOneShot(_keySound);
        // For the player it turns with the clock, and the front is -Z
        _key.DOLocalRotate(new Vector3(0, 0, -KeyAngle), KeyDuration).SetEase(Ease.OutBack).SetLink(gameObject);
        yield return new WaitForSeconds(KeyClick);
        _playerRig.Vibrate(.35f, .03f);
        yield return new WaitForSeconds(KeyDuration - KeyClick);
    }

    /// <summary>One by one: everything is ready. Then the player can get at the button.</summary>
    public IEnumerator LightUp()
    {
        for (var i = 0; i < _lamps.Length; i++)
        {
            Light(i, true);
            yield return new WaitForSeconds(LampPause);
        }

        _audioSource.PlayOneShot(_flapSound);
        DOVirtual.Float(0, FlapRest, FlapRest, time => _flapAngle = FlapAt(time)).SetEase(Ease.Linear).SetLink(gameObject);
        yield return new WaitForSeconds(FlapDuration);
    }

    /// <summary>It falls open by its own weight.</summary>
    /// <param name="time">In seconds</param>
    private static float FlapAt(float time)
    {
        if (time < FlapFall)
            return FlapAngle * (time / FlapFall) * (time / FlapFall);

        var after = time - FlapFall;
        return FlapAngle - FlapBounce * Mathf.Abs(Mathf.Sin(after / FlapBounceDuration * Mathf.PI)) * Mathf.Exp(-FlapFade * after);
    }

    /// <param name="remind">When the player seems to have forgotten it</param>
    public IEnumerator PressButton(Action remind)
    {
        yield return WaitFor(_buttonTarget, remind);
        _audioSource.PlayOneShot(_buttonSound);
        _playerRig.Vibrate(.5f, .04f);
        DOTween.Sequence().SetLink(gameObject)
            .Append(_button.DOLocalMove(_buttonPlace + Vector3.forward * ButtonDepth, PressDuration).SetEase(Ease.OutQuad))
            .AppendInterval(HeldDuration)
            .Append(_button.DOLocalMove(_buttonPlace, ReleaseDuration).SetEase(Ease.InQuad));
        yield return new WaitForSeconds(PressDuration);
    }

    /// <summary>They count down too: the last one that is lit goes out.</summary>
    /// <param name="left">So many of them stay lit</param>
    public void CountDown(int left) => Light(left, false);

    private void Light(int lamp, bool isLit)
    {
        // The light around it goes at once. Who counts them, counts these
        _lampGlows[lamp].enabled = isLit;
        DOTween.Kill(_lamps[lamp]);
        DOVirtual.Float(_glow[lamp], isLit ? 1 : 0, isLit ? LampOnDuration : LampOffDuration, glow => Glow(lamp, glow))
            .SetTarget(_lamps[lamp]).SetLink(gameObject);
        if (isLit)
            _audioSource.PlayOneShot(_lampSound);
    }

    private void Glow(int lamp, float glow)
    {
        _glow[lamp] = glow;
        _look.Clear();
        _look.SetColor(GlowColor, _lampColor * glow);
        _lamps[lamp].SetPropertyBlock(_look);
        _look.Clear();
        _look.SetFloat(Strength, glow);
        _lampGlows[lamp].SetPropertyBlock(_look);
    }

    private IEnumerator WaitFor(PatientButton target, Action remind)
    {
        var (isChosen, hasReminded, quiet, strength) = (false, false, 0f, 0f);
        target.OnChosen += Choose;
        target.Offer(true);
        while (!isChosen && quiet < LongestWait)
        {
            yield return null;
            if (_menuModel.IsOpen)
            {
                _ring.Hide();
                continue;
            }

            strength = Mathf.MoveTowards(strength, 1, Time.deltaTime * RingSpeed);
            _ring.Show(target.transform.position, RingAngle, strength, strength, target.Progress);
            if (target.Progress <= 0 && !_minigameController.IsTalking)
                quiet += Time.deltaTime;
            if (quiet < RemindsAfter || hasReminded)
                continue;

            hasReminded = true;
            remind();
        }

        target.OnChosen -= Choose;
        target.Withdraw();
        _ring.Hide();

        void Choose() => isChosen = true;
    }
}
