using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;
using Random = UnityEngine.Random;

/// <summary>
/// The mug of the robot, with tea. On a deck that falls nothing has any weight, so the mug leaves its dish and the tea comes out of it in
/// round balls that tremble. The player can push them. When the deck brakes, the mug catches them again.
/// </summary>
public class FloatingTeaView : MonoBehaviour
{
    // In seconds after the deck let go
    private const float MugLeaves = 1.4f;
    private const float FirstBall = 3.6f;
    private const float BetweenBalls = 1.7f;
    private const float PourDuration = 1.9f;

    // To catch the tea and go back, in seconds
    private const float UnderBalls = 1.3f;
    private const float CatchDuration = .55f;
    private const float WayBack = 1.1f;
    private const float WayHeight = .12f;

    // From the eyes of the player: how far to the right in degrees, and how far down and away in metres
    private static readonly Vector3 PlaceOfTea = new(19, .20f, .57f);
    private static readonly Vector3 PlaceOfMug = new(33, .33f, .72f);
    /// <summary>For the words that somebody says, in metres.</summary>
    private static readonly Vector2 SizeOfTea = new(.36f, .34f);

    // Around that place, from large to small, in metres
    private static readonly Vector3[] PlaceOfBall = { new(0, 0, 0), new(-.115f, .075f, .06f), new(.085f, .115f, -.02f) };
    private const float DriftSize = .018f;
    private const float DriftSpeed = .45f;

    // Above the bottom of the mug, in metres
    private const float FullLevel = .066f;
    private const float BrimLevel = .081f;
    private const float EmptyLevel = .012f;
    private const float MugRadius = .05f;
    private const float SteamPerSecond = 9;

    // The mug turns slowly while it floats: in degrees, and per second
    private const float MugLean = 52;
    private const float MugTurnSpeed = 13;
    private const float LeanSpeed = .5f;

    // How a ball of water swings: how hard its skin pulls it round (newton per metre), and what a cubic metre weighs. It dies out per second
    private const float Tension = .072f;
    private const float Density = 1000;
    private const float Fading = .75f;
    /// <summary>The second way of swinging is this much faster.</summary>
    private const float SecondSwing = 1.94f;
    private const float LargestSwing = .24f;
    private const float SwingOfPush = .42f;
    private const float SwingOfPour = .16f;

    // Of a hand that pushes a ball, and of the splash: from 0 to 1, and in seconds
    private const float PushVibration = .35f;
    private const float VibrationDuration = .05f;
    private const float SplashDuration = .4f;
    private const float QuietPush = .05f;
    private const float LoudPush = .5f;
    private static readonly Vector2 SplashPitch = new(1.15f, 1.9f);

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    private static readonly int Axis = Shader.PropertyToID("_Axis");
    private static readonly int Swing = Shader.PropertyToID("_Swing");
    private static readonly int CliffTop = Shader.PropertyToID("_CliffTop");

    [SerializeField, Tooltip("It lies in its dish. Its origin is the bottom")]
    private Transform _mug;

    [SerializeField, Tooltip("The tea in the mug")]
    private Renderer _tea;

    [SerializeField]
    private ParticleSystem _steam;

    [SerializeField, Tooltip("From large to small")]
    private Renderer[] _balls;

    [SerializeField, Tooltip("A few seconds of water. Every push plays a short piece of it")]
    private AudioSource _splashSound;

    [SerializeField, Tooltip("The mug is back in its dish")]
    private AudioSource _knockSound;

    private PlayerRig _playerRig;
    private HandMotion[] _hands;
    private Ball[] _drops;
    private Floater _floatingMug;
    private Vector3 _restingPlace;
    private Quaternion _restingTurn;
    private float _loudest;
    private float _lean;
    private bool _isLoose;

    /// <summary>From 0 to 1: the tea that is in the air.</summary>
    public float Poured => _drops.Sum(ball => ball.Size) / _drops.Length;
    /// <summary>How often a hand pushed one of them.</summary>
    public int Pushes { get; private set; }
    public Vector3 PlaceOfLargest => _drops[0].Floater.Position;
    public Transform Mug => _mug;
    /// <summary>The dish itself stands a bit turned on the railing.</summary>
    private Quaternion Ahead => transform.parent.rotation;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _hands = Hands.Select(side => new HandMotion(side)).ToArray();
        _drops = _balls.Select(ball => new Ball(ball)).ToArray();
        _floatingMug = new Floater(MugRadius);
        (_restingPlace, _restingTurn) = (_mug.localPosition, _mug.localRotation);
        _loudest = _splashSound.volume;
        Restore();
    }

    private void OnDisable() => Forget();

    /// <summary>The deck let go.</summary>
    public void Float()
    {
        Restore();
        StartCoroutine(Pour());
    }

    /// <summary>The deck brakes, so everything gets its weight back.</summary>
    public void Settle()
    {
        StopAllCoroutines();
        StartCoroutine(Catch());
    }

    /// <summary>Everything in its place at once, for when nobody sees it.</summary>
    public void Restore()
    {
        StopAllCoroutines();
        Forget();
        _splashSound.Stop();
        _mug.SetLocalPositionAndRotation(_restingPlace, _restingTurn);
        foreach (var ball in _drops)
            ball.Show(0);
        Fill(1);
        Pushes = 0;
    }

    private void Forget()
    {
        _isLoose = false;
        _lean = 0;
        if (_playerRig != null)
            _playerRig.InUse = null;
    }

    /// <param name="sine">The end of the cliff that is to be seen in the tea: the sine of how high the player looks for that</param>
    public void ShowCliff(float sine)
    {
        foreach (var ball in _drops)
            ball.Look.SetFloat(CliffTop, sine);
    }

    private IEnumerator Pour()
    {
        yield return new WaitForSeconds(MugLeaves);
        _floatingMug.Put(_mug.position, Vector3.up * .05f);
        _isLoose = true;
        yield return new WaitForSeconds(FirstBall - MugLeaves);
        for (var i = 0; i < _drops.Length; i++)
        {
            StartCoroutine(Pour(_drops[i], 1 - (i + 1f) / _drops.Length));
            yield return new WaitForSeconds(BetweenBalls);
        }
    }

    /// <summary>It grows on the brim of the mug until it lets go.</summary>
    /// <param name="left">What is still in the mug after that, from 0 to 1</param>
    private IEnumerator Pour(Ball ball, float left)
    {
        var before = Mathf.InverseLerp(EmptyLevel, FullLevel, _tea.transform.localPosition.y);
        for (var time = 0f; time < PourDuration; time += Time.deltaTime)
        {
            var passed = time / PourDuration;
            ball.Show(Mathf.Pow(passed, .6f));
            ball.Floater.Put(_mug.position + _mug.up * (BrimLevel + ball.Radius * passed * 1.4f), Vector3.zero);
            Fill(Mathf.Lerp(before, left, passed));
            yield return null;
        }

        ball.Show(1);
        ball.Floater.Put(ball.Floater.Position, _mug.up * .06f);
        ball.Tremble(_mug.up, SwingOfPour);
        Splash(.35f, ball);
        ball.IsLoose = true;
    }

    private IEnumerator Catch()
    {
        // A ball that wasn't finished stays as large as it is
        foreach (var ball in _drops)
            ball.IsLoose = false;

        _isLoose = false;
        yield return Fly(_mug.position, _mug.rotation, () => MiddleOfTea() + Vector3.down * .17f, Quaternion.identity, UnderBalls);
        var full = 0f;
        foreach (var ball in _drops.Reverse())
        {
            var (from, size) = (ball.Floater.Position, ball.Size);
            for (var time = 0f; time < CatchDuration && size > 0; time += Time.deltaTime)
            {
                var passed = time / CatchDuration;
                ball.Floater.Put(Vector3.Lerp(from, _mug.position + Vector3.up * FullLevel, passed * passed), Vector3.zero);
                ball.Show(size * Mathf.Clamp01((1 - passed) * 3));
                yield return null;
            }

            if (size > 0)
                Splash(.5f, ball);
            ball.Show(0);
            full += 1f / _drops.Length;
            Fill(full);
        }

        _playerRig.InUse = null;
        var home = _mug.parent;
        yield return Fly(_mug.position, _mug.rotation, () => home.TransformPoint(_restingPlace), home.rotation * _restingTurn, WayBack);
        _knockSound.Play();
        Fill(1);
    }

    private IEnumerator Fly(Vector3 from, Quaternion turn, Func<Vector3> goal, Quaternion lastTurn, float duration)
    {
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / duration);
            var arc = Vector3.up * (WayHeight * Mathf.Sin(passed * Mathf.PI));
            _mug.SetPositionAndRotation(Vector3.Lerp(from, goal(), passed) + arc, Quaternion.Slerp(turn, lastTurn, passed));
            yield return null;
        }

        _mug.SetPositionAndRotation(goal(), lastTurn);
    }

    private Vector3 MiddleOfTea() => _drops.Aggregate(Vector3.zero, (sum, ball) => sum + ball.Floater.Position) / _drops.Length;

    private void Update()
    {
        foreach (var hand in _hands)
            hand.Read();

        if (_isLoose)
            FloatMug();
        for (var i = 0; i < _drops.Length; i++)
            FloatBall(i);
        if (_splashSound.isPlaying)
            _splashSound.volume = Mathf.MoveTowards(_splashSound.volume, 0, _loudest * Time.deltaTime / SplashDuration);
        if (_splashSound.volume <= 0)
            _splashSound.Stop();
    }

    private void FloatMug()
    {
        _floatingMug.Move(PlaceBeforePlayer(PlaceOfMug), _playerRig.Camera.transform.position);
        foreach (var hand in _hands)
        {
            if (_floatingMug.TryPush(hand) > QuietPush)
                _lean += 25 * Time.deltaTime;
        }

        _lean = Mathf.Lerp(_lean, 1, Smoothing.Step(LeanSpeed));
        var turn = Quaternion.AngleAxis(Time.time * MugTurnSpeed, Vector3.up) * Quaternion.AngleAxis(MugLean, new Vector3(-.5f, 0, .8f));
        _mug.SetPositionAndRotation(_floatingMug.Position, Quaternion.Slerp(_mug.parent.rotation * _restingTurn, turn, _lean));
    }

    private void FloatBall(int i)
    {
        var ball = _drops[i];
        if (ball.IsLoose)
        {
            var time = Time.time * DriftSpeed + i * 2;
            var drift = new Vector3(Mathf.Sin(time), Mathf.Sin(time * 1.3f + 1), Mathf.Cos(time * .8f)) * DriftSize;
            var place = PlaceBeforePlayer(PlaceOfTea);
            ball.Floater.Move(place + Ahead * PlaceOfBall[i] + drift, _playerRig.Camera.transform.position);
            _playerRig.InUse = (place, SizeOfTea);
            for (var other = 0; other < i; other++)
            {
                if (_drops[other].IsLoose)
                    ball.Floater.TryBounce(_drops[other].Floater);
            }

            for (var hand = 0; hand < _hands.Length; hand++)
                Push(ball, _hands[hand], Hands[hand]);
        }

        ball.Swing();
    }

    private void Push(Ball ball, HandMotion hand, InteractorHandedness side)
    {
        var from = ball.Floater.Position;
        var push = ball.Floater.TryPush(hand);
        if (push <= 0 || !ball.CanFeel())
            return;

        Pushes++;
        ball.Tremble(from - hand.Palm.position, push * SwingOfPush);
        Splash(Mathf.InverseLerp(QuietPush, LoudPush, push) * .8f + .2f, ball);
        var pointer = _playerRig.PointerOf(side);
        if (pointer != null)
            pointer.Vibrate(PushVibration, VibrationDuration);
    }

    /// <summary>In front of the player, wherever they stand on the deck.</summary>
    private Vector3 PlaceBeforePlayer(Vector3 place)
        => _playerRig.Camera.transform.position + Ahead * Quaternion.Euler(0, place.x, 0) * new Vector3(0, -place.y, place.z);

    /// <param name="full">From 0 to 1</param>
    private void Fill(float full)
    {
        _tea.enabled = full > 0;
        _tea.transform.localPosition = Vector3.up * Mathf.Lerp(EmptyLevel, FullLevel, full);
        var emission = _steam.emission;
        emission.rateOverTime = full >= 1 ? SteamPerSecond : 0;
    }

    /// <param name="loud">From 0 to 1</param>
    private void Splash(float loud, Ball ball)
    {
        _splashSound.transform.position = ball.Floater.Position;
        _splashSound.time = Random.Range(0, _splashSound.clip.length * .8f);
        _splashSound.pitch = Mathf.Lerp(SplashPitch.y, SplashPitch.x, ball.Radius / _drops[0].Radius) * Random.Range(.94f, 1.06f);
        _splashSound.volume = _loudest * loud;
        _splashSound.Play();
    }

    /// <summary>One ball of tea.</summary>
    private class Ball
    {
        /// <summary>In seconds: a hand that stays against it is one push.</summary>
        private const float BetweenPushes = .35f;

        private readonly Renderer _renderer;
        /// <summary>In radians per second. A small one trembles faster.</summary>
        private readonly float _rhythm;
        private Vector3 _axis = Vector3.up;
        private float _swing;
        private float _phase;
        private float _lastPush;

        public Ball(Renderer renderer)
        {
            _renderer = renderer;
            Radius = renderer.transform.localScale.x;
            Floater = new Floater(Radius);
            _rhythm = Mathf.Sqrt(8 * Tension / (Density * Radius * Radius * Radius));
        }

        public MaterialPropertyBlock Look { get; } = new();
        public Floater Floater { get; }
        /// <summary>In metres.</summary>
        public float Radius { get; }
        /// <summary>From 0 to 1.</summary>
        public float Size { get; private set; }
        public bool IsLoose { get; set; }

        public void Show(float size)
        {
            Size = size;
            _renderer.enabled = size > 0;
            _renderer.transform.localScale = Vector3.one * (Radius * Mathf.Max(size, .01f));
            if (size <= 0)
                (IsLoose, _swing) = (false, 0);
        }

        public bool CanFeel()
        {
            if (Time.time - _lastPush < BetweenPushes)
                return false;

            _lastPush = Time.time;
            return true;
        }

        public void Tremble(Vector3 along, float size)
        {
            _axis = along.normalized;
            _swing = Mathf.Min(LargestSwing, _swing * .5f + size);
            _phase = 0;
        }

        public void Swing()
        {
            if (Size <= 0)
                return;

            _swing *= Mathf.Exp(-Fading * Time.deltaTime);
            _phase += _rhythm * Time.deltaTime;
            _renderer.transform.position = Floater.Position;
            Look.SetVector(Axis, _axis);
            Look.SetVector(FloatingTeaView.Swing, new Vector2(-Mathf.Cos(_phase), .5f * Mathf.Sin(_phase * SecondSwing)) * _swing);
            _renderer.SetPropertyBlock(Look);
        }
    }
}
