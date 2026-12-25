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
    private float _nextGlance;
    private float _endOfGlance;
    private Vector2 _glance;
    /// <summary>Where the head points: nod, turn. It stays there as long as the eyes can still see the player.</summary>
    private Vector2 _headAim;
    private float _turned;

    protected PlayerRig Player { get; private set; }
    protected CharacterScript Script { get; private set; }

    public Mouth Mouth => _mouth;

    /// <summary>Where it looks from.</summary>
    protected Vector3 EyePosition => _firstEye.Position;

    protected virtual void Awake()
    {
        Player = App.Get<PlayerRig>();
        Script = new CharacterScript(_script);
        _pupilWideShape = _skin.sharedMesh.GetBlendShapeIndex("PupilWide");
        _pupilSmallShape = _skin.sharedMesh.GetBlendShapeIndex("PupilSmall");

        var parts = Script.Parts;
        parts.Add(Root);
        _joints = GetComponentsInChildren<Transform>()
            .Where(bone => parts.Contains(bone.name) && _skin.bones.Contains(bone))
            .Select(bone => new CharacterJoint(transform, bone, SpringOf(bone.name), Script.Headings.TryGetValue(bone.name, out var heading) ? heading : null))
            .ToArray();
        var missing = parts.Except(_joints.Select(joint => joint.Name)).Where(part => part != Root).ToArray();
        if (missing.Length > 0)
            throw new FormatException($"{_script.name} has no part with the name {string.Join(", ", missing)}.");

        _firstEye = JointOf(Script.Eyes.Keys.First());
        _blinks = Script.Blinks.Select(lids => new Blink { Lids = lids.Select(JointOf).ToArray() }).ToArray();
    }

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
            joint.Goal = (isGripping ? _grip : _mood).Parts.GetValueOrDefault(joint.Name);
        }
    }

    protected virtual void Update()
    {
        var step = Mathf.Min(Time.deltaTime, LongestStep);
        _swayPhase += _mood.SwaySpeed * step;
        // After a dance it stops with its face to the player
        _turned = _mood.Spin != 0 ? _turned + _mood.Spin * step : Mathf.Round(_turned / 360) * 360;

        var toPlayer = AnglesTo(Quaternion.Inverse(transform.rotation) * (Sight - _firstEye.Position));
        if (Mathf.Max(Mathf.Abs(toPlayer.x - _headAim.x), Mathf.Abs(toPlayer.y - _headAim.y)) > HeadPatience)
            _headAim = toPlayer;

        Glance();
        foreach (var joint in _joints)
            joint.Move(AnglesFor(joint), _swayPhase, step);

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
        return part.StartsWith("Eye") || part.StartsWith("Lid") ? QuickSpring : HeavySpring;
    }

    private CharacterJoint JointOf(string part) => _joints.Single(joint => joint.Name == part);

    /// <summary>What it looks at in every mood that looks at the player. Most of the time that is the player.</summary>
    protected virtual Vector3 Sight => Player.Camera.transform.position;

    private Vector3 AnglesFor(CharacterJoint joint)
    {
        var angles = joint.Goal.Angles;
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
            _endOfGlance = Time.time + Random.Range(GlanceDuration.x, GlanceDuration.y);
            _nextGlance = _endOfGlance + Random.Range(GlancePause.x, GlancePause.y);
        }
        else if (Time.time > _endOfGlance)
            _glance = Vector2.zero;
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
