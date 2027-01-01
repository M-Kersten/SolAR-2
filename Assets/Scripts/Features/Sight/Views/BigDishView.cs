using System;
using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// The dish of 70 metres that listens to spacecraft. The player points at a light in the sky, the dish slowly turns to it, and
/// then they hear who is there.
/// </summary>
public class BigDishView : SightView
{
    // The real one needs minutes for this
    private const float TurnDuration = 6.5f;
    // Something this heavy goes at one speed, and needs time to start and to stop. In seconds
    private const float RampDuration = .9f;
    /// <summary>The bowl starts later than the frame, and is ready at the same time.</summary>
    private const float TipDelay = .4f;
    private const float ListenPause = .4f;
    /// <summary>The robot first lets the player listen.</summary>
    private const float RemarkDelay = 1.8f;
    private const float PulseSpeed = 7;

    private static readonly int Brightness = Shader.PropertyToID("_Brightness");

    [SerializeField, Tooltip("Turns to the left and to the right")]
    private Transform _frame;

    [SerializeField, Tooltip("Tips up and down. It looks straight up when it is not turned")]
    private Transform _bowl;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _motorSound;

    [SerializeField, Tooltip("In the same order as what the player can choose")]
    private Voice[] _voices;

    private float _loudestMotor;
    private bool[] _isHeard;

    public override bool IsFinished => _isHeard.All(isHeard => isHeard);

    protected override void Awake()
    {
        base.Awake();
        _loudestMotor = _motorSound.volume;
        _isHeard = new bool[_voices.Length];
    }

    public override IEnumerator Show()
    {
        var chosen = Chosen;
        var voice = _voices[chosen];
        yield return TurnTo(voice.Light.forward);
        yield return new WaitForSeconds(ListenPause);

        voice.Sound.Play();
        _isHeard[chosen] = true;
        var skin = SkinOf(chosen);
        var brightness = skin.GetFloat(Brightness);
        var hasRemarked = false;
        for (var time = 0f; time < voice.Sound.clip.length; time += Time.deltaTime)
        {
            // The light goes along with the message, for who doesn't hear it
            skin.SetFloat(Brightness, brightness * (1 + .5f * Mathf.Sin(time * PulseSpeed)));
            if (!hasRemarked && time > RemarkDelay)
            {
                hasRemarked = true;
                Remark(voice.Moment);
            }

            yield return null;
        }

        skin.SetFloat(Brightness, brightness);
    }

    private IEnumerator TurnTo(Vector3 direction)
    {
        var local = _frame.parent.InverseTransformDirection(direction);
        var goalAround = Quaternion.Euler(0, Mathf.Atan2(local.x, local.z) * Mathf.Rad2Deg, 0);
        var goalTip = Quaternion.Euler(90 - Mathf.Asin(local.y) * Mathf.Rad2Deg, 0, 0);
        var startAround = _frame.localRotation;
        var startTip = _bowl.localRotation;

        _motorSound.Play();
        for (var time = 0f; time < TurnDuration; time += Time.deltaTime)
        {
            var passed = time / TurnDuration;
            _frame.localRotation = Quaternion.Slerp(startAround, goalAround, Steady(time, TurnDuration));
            _bowl.localRotation = Quaternion.Slerp(startTip, goalTip, Steady(time - TipDelay, TurnDuration - TipDelay));
            _motorSound.volume = _loudestMotor * Mathf.Clamp01(Mathf.Sin(passed * Mathf.PI) * 3);
            yield return null;
        }

        _frame.localRotation = goalAround;
        _bowl.localRotation = goalTip;
        _motorSound.Stop();
    }

    /// <summary>How far something is that speeds up, goes on at one speed and brakes.</summary>
    private static float Steady(float time, float duration)
    {
        time = Mathf.Clamp(time, 0, duration);
        var left = duration - time;
        var way = duration - RampDuration;
        if (time < RampDuration)
            return time * time / (2 * RampDuration * way);
        return left < RampDuration ? 1 - left * left / (2 * RampDuration * way) : (time - RampDuration / 2) / way;
    }

    /// <summary>The dish stays as it is: nobody can see where it pointed last time.</summary>
    public override void Restore()
    {
        base.Restore();
        _motorSound.Stop();
        foreach (var voice in _voices)
            voice.Sound.Stop();
    }

    /// <summary>Somebody far away in space.</summary>
    [Serializable]
    private class Voice
    {
        [Tooltip("Looks at the light in the sky")]
        public Transform Light;
        public AudioSource Sound;
        [Tooltip("The last part of the name of what the robot says about it")]
        public string Moment;
    }
}
