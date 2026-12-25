using System;
using UnityEngine;

/// <summary>
/// An old radio that hears what the antenna points at. Only noise, or somewhere between the noise the beeps of a satellite.
/// It can also be somebody who talks, but then that voice comes from somewhere else.
/// A green eye, like radios really had, shows the same: it closes when the sound is good.
/// </summary>
public class RadioView : MonoBehaviour
{
    // From the sound: half of the time it is quiet
    private const float BeepInterval = .6f;
    // Always a little beep, or the player would not know that they can search for it
    private const float SoftestBeep = .05f;
    private const float LoudestNoise = .32f;
    private const float SoftestNoise = .02f;
    private const float TuningSpeed = 9;

    private static readonly int Signal = Shader.PropertyToID("_Signal");
    private static readonly int Lit = Shader.PropertyToID("_Lit");

    [SerializeField, Tooltip("A loop that starts with a beep, and has at least two of them")]
    private AudioSource _beep;

    [SerializeField, Tooltip("A loop")]
    private AudioSource _noise;

    [SerializeField]
    private AudioSource _switch;

    [SerializeField, Tooltip("The green eyes: on the radio, and at the back of the antenna")]
    private Renderer[] _eyes;

    private MaterialPropertyBlock _properties;
    private float _signal;
    private float _strength;
    private bool _isOn;
    private bool _hearsBeep;
    private int _lastBeep;

    /// <summary>At the start of every beep. Passes how well the radio hears it, from 0 to 1.</summary>
    public event Action<float> OnBeep;

    private void Awake()
    {
        _properties = new MaterialPropertyBlock();
        ShowEyes();
    }

    public void SwitchOn()
    {
        if (_isOn)
            return;

        _isOn = true;
        _signal = _strength = 0;
        _beep.volume = _noise.volume = 0;
        _switch.Play();
        _beep.Play();
        _noise.Play();
    }

    public void SwitchOff()
    {
        if (!_isOn)
            return;

        _isOn = _hearsBeep = false;
        _signal = _strength = 0;
        _switch.Play();
        _beep.Stop();
        _noise.Stop();
        ShowEyes();
    }

    /// <summary>What there is to hear at this moment.</summary>
    /// <param name="strength">From 0 to 1: how well it comes in. 0 is only noise</param>
    /// <param name="hearsBeep">It is the satellite</param>
    public void Tune(float strength, bool hearsBeep)
    {
        _strength = strength;
        _hearsBeep = hearsBeep;
    }

    private void Update()
    {
        if (!_isOn)
            return;

        _signal = Mathf.Lerp(_signal, _strength, Smoothing.Step(TuningSpeed));
        var beep = _hearsBeep ? Mathf.Lerp(SoftestBeep, 1, _signal) : 0;
        _beep.volume = Mathf.Lerp(_beep.volume, beep, Smoothing.Step(TuningSpeed));
        _noise.volume = Mathf.Lerp(LoudestNoise, SoftestNoise, _signal);
        ShowEyes();

        var count = Mathf.FloorToInt(_beep.time / BeepInterval);
        if (count == _lastBeep)
            return;

        _lastBeep = count;
        if (_hearsBeep)
            OnBeep?.Invoke(_signal);
    }

    private void ShowEyes()
    {
        _properties.SetFloat(Signal, _signal);
        _properties.SetFloat(Lit, _isOn ? 1 : 0);
        foreach (var eye in _eyes)
            eye.SetPropertyBlock(_properties);
    }
}
