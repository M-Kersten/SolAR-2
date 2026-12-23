using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs.Haptics;

/// <summary>Changes the settings and applies the ones that belong to the whole app.</summary>
public class SettingsController : MonoBehaviour
{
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

    public void SetVibration(bool on) => Change(_settingsModel.Volume, on, _settingsModel.ComfortVignette);

    public void SetComfortVignette(bool on) => Change(_settingsModel.Volume, _settingsModel.Vibration, on);

    /// <summary>Separate from the changes, because dragging a slider makes one every frame.</summary>
    public void Save() => _settingsModel.Save();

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
