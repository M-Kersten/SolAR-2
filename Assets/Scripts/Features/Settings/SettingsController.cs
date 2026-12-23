using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;

/// <summary>Changes the settings and applies the ones that belong to the whole app.</summary>
public class SettingsController : MonoBehaviour
{
    private const int Buzzes = 2;
    private const float BuzzStrength = .7f;
    private const float BuzzDuration = .06f;
    private const float BuzzPause = .15f;

    private SettingsModel _settingsModel;
    private HapticImpulsePlayer[] _controllerMotors;

    private void Awake()
    {
        _settingsModel = App.Get<SettingsModel>();
        _controllerMotors = App.Get<PlayerRig>().GetComponentsInChildren<HapticImpulsePlayer>(true);
    }

    private void Start()
    {
        Apply();
    }

    public void SetVolume(float volume) => Change(volume, _settingsModel.Vibration, _settingsModel.ComfortVignette);

    public void SetVibration(bool on)
    {
        Change(_settingsModel.Volume, on, _settingsModel.ComfortVignette);
        if (on)
            StartCoroutine(Buzz());
    }

    public void SetComfortVignette(bool on) => Change(_settingsModel.Volume, _settingsModel.Vibration, on);

    /// <summary>So the player feels at once what they switched on.</summary>
    private IEnumerator Buzz()
    {
        for (var i = 0; i < Buzzes; i++)
        {
            yield return new WaitForSeconds(BuzzPause);
            foreach (var motor in _controllerMotors)
                if (motor.isActiveAndEnabled)
                    motor.SendHapticImpulse(BuzzStrength, BuzzDuration);
        }
    }

    private void Change(float volume, bool vibration, bool comfortVignette)
    {
        _settingsModel.Change(volume, vibration, comfortVignette);
        Apply();
    }

    private void Apply()
    {
        AudioListener.volume = _settingsModel.Volume;
        foreach (var motor in _controllerMotors)
            motor.enabled = _settingsModel.Vibration;
    }
}
