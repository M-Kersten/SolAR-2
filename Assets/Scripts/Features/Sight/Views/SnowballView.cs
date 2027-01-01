using System.Collections;
using UnityEngine;

/// <summary>
/// Enceladus, a small white moon with fountains of ice. Everything weighs almost nothing there, so a snowball that the player throws goes up until nobody sees it
/// anymore. Much later it comes back, on the head of the robot. The fountains are faster: what gets into one of them never comes back, and that ice makes a ring
/// around Saturn.
/// </summary>
public class SnowballView : SightView
{
    // The last part of the names of the lines
    private const string HighMoment = "High";
    private const string BackMoment = "Back";

    // Of the hand of the player, in metres per second
    private const float ThrowSpeed = 1.2f;
    /// <summary>The ball leaves a hand that slows down to this part of its highest speed.</summary>
    private const float LetGo = .85f;
    /// <summary>Taking a swing goes backwards, and that is no throw. As a part of its speed.</summary>
    private const float MostBackwards = -.35f;
    /// <summary>In seconds. A ball that nobody throws floats away by itself.</summary>
    private const float LongestHold = 8;

    // Of the ball
    private const float Gravity = .113f;
    private const float SpeedOfHand = 1.6f;
    private const float SlowestFlight = 3.6f;
    private const float FastestFlight = 7;
    // In degrees. The first ball goes almost straight up, between the fountains
    private const float SteepThrow = 58;
    private const float LowestThrow = 26;
    private const float MostAside = 62;
    private const float OverTheShoulder = 125;
    /// <summary>In turns per second.</summary>
    private const float Spin = .7f;

    // In seconds
    private const float HighAfter = 1.3f;
    private const float FlightTime = 5.6f;
    private const float SnowyTime = 2.4f;
    private const float ShakeTime = .7f;
    private const float GoneTime = 2.6f;

    // Of the way back, in metres and metres per second
    private const float FallFrom = 11;
    private const float FallSpeed = 4.4f;
    /// <summary>The robot looks up when it is this close.</summary>
    private const float SeesItAt = 2.4f;
    private const float HitSpeed = 1.1f;
    private const float SnowOnHead = 1;
    private const float SnowAfterShake = .25f;
    /// <summary>From the middle of the ball to the hand under it.</summary>
    private const float AbovePalm = .046f;

    // Of a fountain. It takes a ball that comes this close, in degrees around the player
    private const float ReachOfFountain = 9;
    private const float FountainSpeed = 26;
    private const float FountainPull = 30;
    private const float CaughtHeight = 4.5f;

    // How strong the fountains are. The robot talks about them, or one of them just got a ball
    private const float QuietPower = 1;
    private const float FullPower = 1.75f;
    private const float PowerTime = 7;
    private const float PowerSpeed = 1.3f;
    /// <summary>For the light to go all the way around the sky, in seconds.</summary>
    private const float RingTime = 7;

    private const float TakeVibration = .25f;
    private const float ThrowVibration = .5f;
    private const float VibrationDuration = .05f;

    private static readonly int Power = Shader.PropertyToID("_Power");
    private static readonly int Shown = Shader.PropertyToID("_Shown");

    [SerializeField, Tooltip("What flies. It lies on top of the others in the bowl")]
    private Transform _ball;

    [SerializeField, Tooltip("Around the bowl")]
    private PropGlow _glow;

    [SerializeField, Tooltip("Loose snow that it leaves behind")]
    private ParticleSystem _trail;

    [SerializeField, Tooltip("For when it hits something")]
    private ParticleSystem _puff;

    [SerializeField]
    private Renderer _fountains;

    [SerializeField, Tooltip("Where the nearest fountains come out of the ice. Their Y goes along with them")]
    private Transform[] _nozzles;

    [SerializeField, Tooltip("The band of ice across the sky")]
    private Renderer _ring;

    [SerializeField]
    private AudioSource _takeSound;

    [SerializeField]
    private AudioSource _throwSound;

    [SerializeField]
    private AudioSource _fallSound;

    [SerializeField]
    private AudioSource _hitSound;

    private BotController _botController;
    private BotModel _botModel;
    private GuideController _guideController;
    private LandmarkModel _landmarkModel;
    private Renderer _ballRenderer;
    private MaterialPropertyBlock _look;
    private HandyThing _thing;
    private HandMotion _hand;
    private Vector3 _fastest;
    private float _held;
    private float _power = QuietPower;
    private float _strongFor;
    private float _shown;
    private bool _isRingLit;
    private int _thrown;
    private int _returned;

    protected override bool KeepsHandsBusy => true;

    protected override void Awake()
    {
        base.Awake();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _guideController = App.Get<GuideController>();
        _landmarkModel = App.Get<LandmarkModel>();
        _ballRenderer = _ball.GetComponentInChildren<Renderer>();
        _look = new MaterialPropertyBlock();
        _thing = new HandyThing(_ball);
        _landmarkModel.OnSetSail += PackUp;
        ShowSky();
    }

    private void Start()
    {
        // Once the player knows that this ring is there, they always see it
        var here = Stop.Landmark.Info;
        _isRingLit = _landmarkModel.HasVisited(here) || App.Get<PassportModel>().HasSeen(here);
        _shown = _isRingLit ? 1 : 0;
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _landmarkModel.OnSetSail -= PackUp;
    }

    public override IEnumerator Show()
    {
        Take();
        while (!IsThrown())
            yield return null;

        var velocity = Throw();
        var fountain = _thrown++ > 0 ? FindFountain(velocity) : null;
        yield return fountain != null ? FlyIntoFountain(velocity, fountain) : FlyAndComeBack(velocity);
        PutBack();
    }

    public override void Illustrate(string moment)
    {
        if (moment == FirstMoment)
            _strongFor = PowerTime;
        else if (moment == SecondMoment)
            _isRingLit = true;
    }

    public override void Restore()
    {
        base.Restore();
        PutBack();
        _botController.CoverWithSnow(0);
        _botController.LookAt(null);
        _trail.Clear();
        _strongFor = 0;
    }

    /// <summary>The deck sails away, and the snow stays here.</summary>
    private void PackUp(LandmarkView destination)
    {
        _hand = null;
        _ballRenderer.enabled = false;
        _botController.CoverWithSnow(0);
        _botController.LookAt(null);
    }

    protected override void Update()
    {
        base.Update();
        var button = ButtonOf(0);
        (_glow.IsWaiting, _glow.IsPointedAt) = (button.IsOffered, button.Progress > 0);
        _strongFor -= Time.deltaTime;
        _power = Mathf.Lerp(_power, _strongFor > 0 ? FullPower : QuietPower, Smoothing.Step(PowerSpeed));
        if (_isRingLit)
            _shown = Mathf.MoveTowards(_shown, 1, Time.deltaTime / RingTime);
        ShowSky();
    }

    private void ShowSky()
    {
        _look.Clear();
        _look.SetFloat(Power, _power);
        _fountains.SetPropertyBlock(_look);
        _look.Clear();
        _look.SetFloat(Shown, Mathf.SmoothStep(0, 1, _shown));
        _ring.SetPropertyBlock(_look);
        _ring.enabled = _shown > 0;
    }

    private void Take()
    {
        _hand = new HandMotion(ButtonOf(0).UsedBy);
        _hand.Read();
        _thing.Leave();
        (_fastest, _held) = (Vector3.zero, 0);
        _takeSound.Play();
        Vibrate(TakeVibration);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        if (_hand == null)
            return;

        _hand.Read();
        // It hangs still next to the passport
        if (!IsReading)
            _thing.Follow(new Pose(_hand.Palm.position + _hand.Palm.up * AbovePalm, _hand.Palm.rotation));
        // Somebody with a snowball in their hand is not waiting for the robot
        _guideController.GiveTime();
    }

    /// <summary>Up or away from the player, and it lets go when the hand slows down again.</summary>
    private bool IsThrown()
    {
        if (!_thing.IsThere || IsReading)
            return false;

        if (CanTalk)
            _held += Time.deltaTime;
        var velocity = _hand.Velocity;
        if (velocity.magnitude > _fastest.magnitude && Vector3.Dot(velocity.normalized, Ahead) > MostBackwards && velocity.y > MostBackwards * velocity.magnitude)
            _fastest = velocity;
        var isSwung = _fastest.magnitude > ThrowSpeed;
        return isSwung && velocity.magnitude < _fastest.magnitude * LetGo || !isSwung && _held > LongestHold;
    }

    private Vector3 Ahead => Vector3.ProjectOnPlane(PlayerRig.Camera.transform.forward, Vector3.up).normalized;

    /// <summary>However the player throws it, it goes up and to where they can see it.</summary>
    private Vector3 Throw()
    {
        var hand = _fastest.magnitude > ThrowSpeed ? _fastest : Vector3.up * ThrowSpeed;
        _hand = null;
        _throwSound.transform.position = _ball.position;
        _throwSound.Play();
        _trail.transform.position = _ball.position;
        _trail.Play();
        Vibrate(ThrowVibration);

        var aside = Vector3.SignedAngle(Ahead, Vector3.ProjectOnPlane(hand, Vector3.up), Vector3.up);
        if (Mathf.Abs(aside) > OverTheShoulder)
            aside = 0;
        var height = Mathf.Asin(hand.normalized.y) * Mathf.Rad2Deg;
        height = Mathf.Max(height, _thrown == 0 ? SteepThrow : LowestThrow);
        var turn = Quaternion.LookRotation(Quaternion.AngleAxis(Mathf.Clamp(aside, -MostAside, MostAside), Vector3.up) * Ahead);
        return turn * Quaternion.Euler(-height, 0, 0) * Vector3.forward * Mathf.Clamp(hand.magnitude * SpeedOfHand, SlowestFlight, FastestFlight);
    }

    private IEnumerator FlyAndComeBack(Vector3 velocity)
    {
        _botController.LookAt(_ball);
        yield return Fly(velocity, FlightTime, _thrown == 1 ? HighMoment : null);
        _ballRenderer.enabled = false;
        // It is gone, so it looks at the player again. That is just when it comes back
        _botController.LookAt(null);
        yield return new WaitUntil(() => CanTalk);

        _ballRenderer.enabled = true;
        _fallSound.Play();
        for (var height = FallFrom; height > 0; height -= FallSpeed * Time.deltaTime)
        {
            var head = _botModel.HeadTop.position;
            _ball.position = head + Vector3.up * height;
            _fallSound.transform.position = _ball.position;
            Turn();
            if (height < SeesItAt)
                _botController.LookAt(_ball);
            yield return null;
        }

        _ballRenderer.enabled = false;
        _botController.LookAt(null);
        HitRobot();
        yield return new WaitForSeconds(SnowyTime);
        _botController.Move(BotAnimation.Do_Spin);
        yield return new WaitForSeconds(ShakeTime);
        PuffAt(_botModel.HeadTop.position);
        _botController.CoverWithSnow(SnowAfterShake);
        yield return new WaitForSeconds(ShakeTime);
        _botController.CoverWithSnow(0);
    }

    private void HitRobot()
    {
        PuffAt(_botModel.HeadTop.position);
        _botController.CoverWithSnow(SnowOnHead);
        _botController.Bump(HitSpeed);
        _botController.Move(_returned++ % 2 == 0 ? BotAnimation.Do_Shock_And_Awe : BotAnimation.Do_Giggle);
        if (_returned == 1)
            Remark(BackMoment);
    }

    private void PuffAt(Vector3 place)
    {
        _puff.transform.position = _hitSound.transform.position = place;
        _puff.Play();
        _hitSound.Play();
    }

    /// <summary>First to the fountain, and then up with it, faster and faster.</summary>
    private IEnumerator FlyIntoFountain(Vector3 velocity, Transform nozzle)
    {
        _botController.LookAt(_ball);
        var goal = nozzle.position + nozzle.up * CaughtHeight;
        yield return Fly((goal - _ball.position).normalized * velocity.magnitude, Vector3.Distance(goal, _ball.position) / velocity.magnitude, null);
        PuffAt(_ball.position);
        _strongFor = GoneTime;
        var speed = velocity.magnitude;
        for (var time = 0f; time < GoneTime; time += Time.deltaTime)
        {
            speed = Mathf.Min(FountainSpeed, speed + FountainPull * Time.deltaTime);
            _ball.position += nozzle.up * (speed * Time.deltaTime);
            Turn();
            yield return null;
        }

        _botController.LookAt(null);
        _botController.Move(BotAnimation.Do_Flip_Happy);
    }

    /// <param name="moment">What the robot says about it, or null</param>
    private IEnumerator Fly(Vector3 velocity, float duration, string moment)
    {
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            velocity += Vector3.down * (Gravity * Time.deltaTime);
            _ball.position += velocity * Time.deltaTime;
            _trail.transform.position = _ball.position;
            Turn();
            if (moment != null && time > HighAfter && CanTalk)
            {
                Remark(moment);
                moment = null;
            }

            _guideController.GiveTime();
            yield return null;
        }

        _trail.Stop();
    }

    private void Turn() => _ball.Rotate(new Vector3(.8f, .3f, .5f), 360 * Spin * Time.deltaTime);

    /// <returns>The fountain in this direction, or null when it flies in between.</returns>
    private Transform FindFountain(Vector3 velocity)
    {
        var best = (Nozzle: (Transform)null, Angle: ReachOfFountain);
        foreach (var nozzle in _nozzles)
        {
            var angle = Vector3.Angle(Vector3.ProjectOnPlane(velocity, Vector3.up), Vector3.ProjectOnPlane(nozzle.position - _ball.position, Vector3.up));
            if (angle < best.Angle)
                best = (nozzle, angle);
        }

        return best.Nozzle;
    }

    /// <summary>There are more of them in the bowl, so there is always one on top.</summary>
    private void PutBack()
    {
        _hand = null;
        _thing.Rest();
        _ballRenderer.enabled = true;
        _trail.Stop();
    }

    private void Vibrate(float strength)
    {
        var pointer = PlayerRig.PointerOf(ButtonOf(0).UsedBy);
        if (pointer != null)
            pointer.Vibrate(strength, VibrationDuration);
    }
}
