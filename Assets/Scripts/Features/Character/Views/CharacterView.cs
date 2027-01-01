using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using Random = UnityEngine.Random;

/// <summary>
/// A spacecraft that is alive. Its text file says which moods it has, and this brings them to life: springs move its parts,
/// it looks at the player, blinks, and looks away now and then. What it does when is up to the classes that use this.
/// </summary>
public abstract class CharacterView : MonoBehaviour
{
    // The part that turns it around as a whole
    private const string Root = "Root";

    // An eye is quick and turns first. The slow head comes after it when the eye has to turn too far
    private const float HeadPatience = 7;
    private const float BlinkDuration = .2f;
    private const float PupilSpeed = 9;
    // After a hitch, for example when a place loads, a character goes on where it was
    private const float LongestStep = .1f;

    // The eyes go to a new mood first, then the neck, and what hangs far away comes last. In seconds
    private const float WaitOfNeck = .05f;
    private const float WaitOfRest = .1f;
    private const float WaitPerPart = .045f;

    // It breathes, also when it does nothing else. In seconds, and in degrees. Its text file can say that it is somebody who breathes slowly
    private const float UsualBreath = 3.7f;
    private const float BreathOfNeck = .55f;
    private const float BreathOfRest = 1.1f;
    private const float BreathBehind = .55f;

    // While it talks it nods a moment before the loud words, and its lamp gets brighter with them
    private const float NodAhead = .12f;
    private const float Nod = 13;
    private const float MostNod = 6;
    private const float NodSpeed = 9;
    private const float SlowEar = 2;
    // Its arms, its hat and everything else that hangs on it talk too: they come up with every few words. In degrees, and slower than the nods
    private static readonly Vector3 Gesture = new(-9, 3, 5);
    private const float GestureSpeed = 3.2f;
    private const float GestureTurns = .9f;
    private const float LampWithVoice = 2.2f;
    /// <summary>Slower than the syllables, so it never flickers.</summary>
    private const float LampSpeed = 7;

    // Who listens looks at the one who talks, but not all the time. In seconds
    private const float TimeToHear = .25f;
    private static readonly Vector2 LookAtSpeaker = new(1.1f, 2.2f);
    private static readonly Vector2 LookAtPlayer = new(1, 2);

    /// <summary>Whoever turns their eyes this far blinks at that moment. In degrees</summary>
    private const float FarLook = 9;

    // When the player looks at it again after a while: how wide its pupils are, and how its head comes up, in degrees per second
    private const float WidePupil = 100;
    private static readonly Vector3 LiftOfHead = new(-55, 0, 0);

    /// <summary>The part of a burst in which it waves, and how much is left of that in the pause.</summary>
    private const float PartOfBurst = .68f;
    private const float BetweenBursts = .12f;

    private static readonly int Voice = Shader.PropertyToID("_Voice");

    private static readonly Vector2 BlinkPause = new(2, 6);
    private static readonly Vector2 GlancePause = new(3, 7);
    private static readonly Vector2 GlanceDuration = new(.4f, 1.1f);
    private static readonly Vector2 GlanceReach = new(7, 13);

    private static readonly Vector3 ClosedTopLid = new(60, 0, 0);
    private static readonly Vector3 ClosedBottomLid = new(-36, 0, 0);

    private static readonly Vector2 QuickSpring = new(30, .9f);
    private static readonly Vector2 HeavySpring = new(4.5f, .85f);

    [SerializeField]
    private SkinnedMeshRenderer _skin;

    [SerializeField, Tooltip("Its moods and stories")]
    private TextAsset _script;

    [SerializeField, Tooltip("On its head. Only for who has something to say")]
    private Mouth _mouth;

    /// <summary>From the body to the eyes: a bone takes everything along that hangs on it.</summary>
    private CharacterJoint[] _joints;
    private CharacterJoint _firstEye;
    private Blink[] _blinks;
    private Mood _mood;
    /// <summary>For the parts that hold something. Null when it holds nothing.</summary>
    private Mood _grip;
    private int _pupilWideShape;
    private int _pupilSmallShape;
    private float _pupil;
    private float _swayPhase;
    private float _breath;
    private float _nodding;
    private float _nextGlance;
    private float _endOfGlance;
    private Vector2 _glance;
    /// <summary>Where the head points: nod, turn. It stays there as long as the eyes can still see the player.</summary>
    private Vector2 _headAim;
    private float _turned;
    private Vector3? _sight;
    /// <summary>Everybody who talks with this body, and the part that their mouth is on. The passenger of Cassini has its own.</summary>
    private (Mouth Mouth, CharacterJoint Part)[] _mouths;
    private BotModel _botModel;
    private DialogModel _dialogModel;
    private Material _look;
    private float _lamp;
    private float _gesture;
    private CharacterJoint _talkingPart;
    private float _nod;
    private float _heard;
    private float _timeInMood;
    /// <summary>It looks at who talks, or back at the player.</summary>
    private bool _isLookingAtSpeaker;
    private float _nextLook;

    protected PlayerRig Player { get; private set; }
    protected CharacterScript Script { get; private set; }

    public Mouth Mouth => _mouth;

    /// <summary>Where it looks from.</summary>
    protected Vector3 EyePosition => _firstEye.Position;

    protected virtual void Awake()
    {
        Player = App.Get<PlayerRig>();
        _botModel = App.Get<BotModel>();
        _dialogModel = App.Get<DialogModel>();
        // A copy, because another one of its kind can be silent
        _look = _skin.material;
        Script = new CharacterScript(_script);
        _pupilWideShape = _skin.sharedMesh.GetBlendShapeIndex("PupilWide");
        _pupilSmallShape = _skin.sharedMesh.GetBlendShapeIndex("PupilSmall");

        var parts = Script.Parts;
        parts.Add(Root);
        _joints = GetComponentsInChildren<Transform>()
            .Where(bone => parts.Contains(bone.name) && _skin.bones.Contains(bone))
            .Select(bone => new CharacterJoint(
                transform,
                bone,
                SpringOf(bone.name),
                Script.Headings.TryGetValue(bone.name, out var heading) ? heading : null,
                bone.GetComponentsInParent<Transform>().Count(above => above != bone && above.name != Root && parts.Contains(above.name))))
            .ToArray();
        var missing = parts.Except(_joints.Select(joint => joint.Name)).Where(part => part != Root).ToArray();
        if (missing.Length > 0)
            throw new FormatException($"{_script.name} has no part with the name {string.Join(", ", missing)}.");

        _breath = Script.Temper.GetValueOrDefault("Breath", UsualBreath);
        _nodding = Script.Temper.GetValueOrDefault("Nod", 1);
        var depth = Script.Temper.GetValueOrDefault("Depth", 1);
        foreach (var joint in _joints)
        {
            if (joint.Name is Root or "Body" || IsQuick(joint.Name))
                continue;

            joint.IsArm = !IsOfNeck(joint);
            joint.Breath = (joint.IsArm ? BreathOfRest : BreathOfNeck) * depth;
        }
        _mouths = GetComponentsInChildren<Mouth>(true)
            .Select(mouth => (mouth, _joints.LastOrDefault(joint => joint.Carries(mouth.transform)))).ToArray();
        _firstEye = JointOf(Script.Eyes.Keys.First());
        _blinks = Script.Blinks.Select(lids => new Blink { Lids = lids.Select(JointOf).ToArray() }).ToArray();
    }

    protected virtual void OnDestroy() => Destroy(_look);

    /// <summary>In this mood until the game tells something else.</summary>
    public virtual void Feel(string mood) => Tell(StayIn(mood));

    /// <summary>
    /// There is something in its hand now, so its arm stays the same in every mood. Null when that is gone.
    /// </summary>
    /// <param name="grip">A mood in its text file with only the parts of that arm</param>
    public void Hold(string grip)
    {
        _grip = grip != null ? Script.MoodOf(grip) : null;
        UpdateGoals();
    }

    /// <summary>Something hits it, or it catches something. It gives way, and what hangs loose on it swings.</summary>
    /// <param name="direction">Where that goes, in the world</param>
    /// <param name="strength">1 for something that it can hold in one hand</param>
    public void Nudge(Vector3 direction, float strength = 1)
    {
        var away = Quaternion.Inverse(transform.rotation) * Vector3.ProjectOnPlane(direction, Vector3.up).normalized;
        var axis = new Vector3(away.z, 0, -away.x) * strength;
        var body = _joints.First(joint => joint.Name != Root && !IsQuick(joint.Name));
        foreach (var joint in _joints)
        {
            if (joint.Name != Root && !IsQuick(joint.Name))
                joint.Knock(axis, joint == body);
        }
    }

    /// <summary>It is in this mood already when the player comes in.</summary>
    protected void Begin(string mood)
    {
        Show(mood);
        foreach (var joint in _joints)
            joint.Jump();
    }

    /// <summary>Starts a story. The one that was going on stops.</summary>
    protected void Tell(IEnumerator story)
    {
        StopAllCoroutines();
        StartCoroutine(story);
    }

    protected IEnumerator Play(Beat[] story)
    {
        foreach (var beat in story)
            yield return Show(beat.Mood, beat.Duration());
    }

    protected WaitForSeconds Show(string mood, float duration = 0)
    {
        _mood = Script.MoodOf(mood);
        _timeInMood = 0;
        UpdateGoals();
        return new WaitForSeconds(duration);
    }

    private IEnumerator StayIn(string mood)
    {
        yield return Show(mood);
    }

    private void UpdateGoals()
    {
        foreach (var joint in _joints)
        {
            var isGripping = _grip != null && _grip.Parts.ContainsKey(joint.Name);
            var pose = (isGripping ? _grip : _mood).Parts.GetValueOrDefault(joint.Name);
            joint.GoTo(pose, _mood.IsQuick ? 0 : WaitOf(joint), !_mood.IsQuick && !IsQuick(joint.Name));
        }
    }

    private float WaitOf(CharacterJoint joint)
    {
        if (IsQuick(joint.Name))
            return 0;
        return IsOfNeck(joint) ? WaitOfNeck : WaitOfRest + WaitPerPart * joint.Depth;
    }

    private bool IsOfNeck(CharacterJoint joint) => joint.Name == "Neck" || Script.Neck.Any(neck => neck.Part == joint.Name);

    protected virtual void Update()
    {
        var step = Mathf.Min(Time.deltaTime, LongestStep);
        _swayPhase += _mood.SwaySpeed * step;
        _timeInMood += step;
        // After a dance it stops with its face to the player
        _turned = _mood.Spin != 0 ? _turned + _mood.Spin * step : Mathf.Round(_turned / 360) * 360;

        var toPlayer = AnglesTo(Quaternion.Inverse(transform.rotation) * (Sight - _firstEye.Position));
        if (Mathf.Max(Mathf.Abs(toPlayer.x - _headAim.x), Mathf.Abs(toPlayer.y - _headAim.y)) > HeadPatience)
            _headAim = toPlayer;

        Listen();
        Glance();
        BreatheAndTalk();
        var size = SizeOfSwing();
        foreach (var joint in _joints)
        {
            joint.Wait(step);
            joint.Move(AnglesFor(joint), _swayPhase, size, step);
        }

        foreach (var blink in _blinks)
            Close(blink);

        _pupil = Mathf.Lerp(_pupil, _mood.Pupil, Smoothing.Step(PupilSpeed));
        _skin.SetBlendShapeWeight(_pupilWideShape, Mathf.Max(_pupil, 0));
        _skin.SetBlendShapeWeight(_pupilSmallShape, Mathf.Max(-_pupil, 0));
    }

    private Vector2 SpringOf(string part)
    {
        if (Script.Springs.TryGetValue(part, out var spring))
            return spring;
        return IsQuick(part) ? QuickSpring : HeavySpring;
    }

    private static bool IsQuick(string part) => part.StartsWith("Eye") || part.StartsWith("Lid");

    // --- Being alive ---

    /// <summary>The head and the arms go up and down with its breath. Its eyes make up for that, so they stay on the player.</summary>
    private Vector3 BreathOf(CharacterJoint joint)
    {
        if (_mood.IsStill)
            return Vector3.zero;

        var phase = Time.time * 2 * Mathf.PI / _breath - joint.Depth * BreathBehind;
        return new Vector3(-Mathf.Sin(phase), 0, .4f * Mathf.Sin(phase * .5f)) * joint.Breath;
    }

    private void BreatheAndTalk()
    {
        foreach (var joint in _joints)
            joint.Extra = BreathOf(joint);

        var isTalking = false;
        foreach (var (mouth, part) in _mouths)
        {
            if (mouth != _dialogModel.Speaker)
                continue;

            isTalking = true;
            _talkingPart = part;
        }

        // Also when it has just said its last word: then its head and its arms come back
        var loud = isTalking && !_mood.IsStill ? _dialogModel.Loudness(NodAhead) : 0;
        // Compared to a moment ago: it nods with a loud word, and not all through a loud sentence
        _heard = Mathf.Lerp(_heard, loud, Smoothing.Step(SlowEar));
        _nod = Mathf.Lerp(_nod, isTalking ? Mathf.Clamp((loud - _heard) * Nod, -MostNod, MostNod) : 0, Smoothing.Step(NodSpeed));
        if (_talkingPart != null)
            _talkingPart.Extra += _nod * _nodding * Vector3.right;
        _gesture = Mathf.Lerp(_gesture, loud, Smoothing.Step(GestureSpeed));
        TalkWithArms();

        _lamp = Mathf.Lerp(_lamp, isTalking ? _dialogModel.Loudness() * LampWithVoice : 0, Smoothing.Step(LampSpeed));
        _look.SetFloat(Voice, _lamp);
    }

    /// <summary>What it holds stays where it is. The parts take turns, so it is never twice the same.</summary>
    private void TalkWithArms()
    {
        for (var i = 0; i < _joints.Length; i++)
        {
            var joint = _joints[i];
            if (!joint.IsArm || _grip != null && _grip.Parts.ContainsKey(joint.Name))
                continue;

            var turn = Mathf.Sin(Time.time * GestureTurns + i * 1.7f);
            joint.Extra += Vector3.Scale(Gesture, new Vector3(1, turn, turn)) * (_gesture * _nodding * (.65f + .35f * turn));
        }
    }

    /// <summary>The player looks at it again: its pupils open and its head comes up a moment, whatever it does.</summary>
    protected void Notice()
    {
        _pupil = WidePupil;
        foreach (var joint in _joints.Where(IsOfNeck))
            joint.Nudge(LiftOfHead);
        BlinkNow();
    }

    /// <summary>Whoever waves does that a few times, and then lets their arm rest a moment.</summary>
    private float SizeOfSwing()
    {
        if (_mood.Bursts <= 0)
            return 1;

        var part = Mathf.Repeat(_timeInMood / _mood.Bursts, 1) / PartOfBurst;
        return Mathf.Lerp(BetweenBursts, 1, part < 1 ? Mathf.Sqrt(Mathf.Sin(part * Mathf.PI)) : 0);
    }

    // --- Looking ---

    private CharacterJoint JointOf(string part) => _joints.Single(joint => joint.Name == part);

    /// <summary>What it looks at in every mood that looks at the player. Most of the time that is the player.</summary>
    private Vector3 Sight => _sight ?? (_isLookingAtSpeaker ? SpeakerPosition : null) ?? Player.Camera.transform.position;

    /// <summary>Who talks that is not itself. The robot has no mouth of its own in the story. Null when that one is not here.</summary>
    private Vector3? SpeakerPosition
    {
        get
        {
            var speaker = _dialogModel.Speaker != null ? _dialogModel.Speaker.transform : _botModel.HeadTop;
            return speaker != null ? speaker.position : null;
        }
    }

    /// <summary>When the robot says something, or who rides along, it looks there. In between it looks back at the player.</summary>
    private void Listen()
    {
        if (!_dialogModel.IsVoiceHeard || IsOwnVoice() || _sight != null || _mood.IsStill)
        {
            _nextLook = Time.time + TimeToHear;
            LookAtSpeakerNow(false);
            return;
        }

        if (Time.time < _nextLook)
            return;

        LookAtSpeakerNow(!_isLookingAtSpeaker);
        var time = _isLookingAtSpeaker ? LookAtSpeaker : LookAtPlayer;
        _nextLook = Time.time + Random.Range(time.x, time.y);
    }

    private bool IsOwnVoice()
    {
        foreach (var own in _mouths)
            if (own.Mouth == _dialogModel.Speaker)
                return true;
        return false;
    }

    private void LookAtSpeakerNow(bool isLooking)
    {
        if (_isLookingAtSpeaker != isLooking)
            BlinkNow();
        _isLookingAtSpeaker = isLooking;
    }

    /// <summary>At something else than the player. Null is the player again.</summary>
    public void LookAt(Vector3? place) => _sight = place;

    private Vector3 AnglesFor(CharacterJoint joint)
    {
        var angles = joint.Angles;
        if (joint.Name == Root)
            angles.y += _turned;
        if (!_mood.LooksAtPlayer)
            return angles;

        if (Script.Eyes.TryGetValue(joint.Name, out var reach))
            return _mood.LooksWith(joint.Name) ? AnglesToPlayer(joint, reach) : angles;

        // Every part of the neck does what it can, and leaves the rest to the next one
        var left = _headAim;
        foreach (var (part, partReach) in Script.Neck)
        {
            var share = new Vector2(Mathf.Clamp(left.x, -partReach.y, partReach.y), Mathf.Clamp(left.y, -partReach.x, partReach.x));
            if (part == joint.Name)
                return angles + (Vector3)share;
            left -= share;
        }

        return angles;
    }

    /// <summary>The head leans and nods with the mood, and the eye makes up for that.</summary>
    private Vector2 AnglesToPlayer(CharacterJoint eye, float reach)
    {
        var aim = AnglesTo(Quaternion.Inverse(eye.TurnOfParent) * Quaternion.Inverse(transform.rotation) * (Sight - eye.Position));
        return Vector2.ClampMagnitude(aim + _glance, reach);
    }

    /// <summary>Now and then it looks at something else for a moment, because nobody stares.</summary>
    private void Glance()
    {
        if (Time.time > _nextGlance)
        {
            _glance = Vector2.Scale(Random.insideUnitCircle, GlanceReach);
            if (_glance.magnitude > FarLook)
                BlinkNow();
            _endOfGlance = Time.time + Random.Range(GlanceDuration.x, GlanceDuration.y);
            _nextGlance = _endOfGlance + Random.Range(GlancePause.x, GlancePause.y);
        }
        else if (Time.time > _endOfGlance)
            _glance = Vector2.zero;
    }

    private void BlinkNow()
    {
        foreach (var blink in _blinks)
            blink.Next = Mathf.Min(blink.Next, Time.time);
    }

    /// <summary>How far to nod and turn to look in a direction, for something that now looks straight ahead.</summary>
    private static Vector2 AnglesTo(Vector3 direction)
    {
        var flat = new Vector2(direction.x, direction.z).magnitude;
        return new Vector2(-Mathf.Atan2(direction.y, flat), -Mathf.Atan2(direction.x, direction.z)) * Mathf.Rad2Deg;
    }

    private static void Close(Blink blink)
    {
        var elapsed = Time.time - blink.Next;
        if (elapsed > BlinkDuration)
            blink.Next = Time.time + Random.Range(BlinkPause.x, BlinkPause.y);
        if (elapsed is <= 0 or >= BlinkDuration)
            return;

        var closed = Mathf.Sin(elapsed / BlinkDuration * Mathf.PI);
        foreach (var lid in blink.Lids)
            lid.Override(lid.Name.StartsWith("LidTop") ? ClosedTopLid : ClosedBottomLid, closed);
    }

    /// <summary>Lids that close together, and when they do that.</summary>
    private class Blink
    {
        public CharacterJoint[] Lids;
        public float Next;
    }
}
