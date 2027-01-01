using System.Collections;
using UnityEngine;

/// <summary>Changes the settings and applies the ones that belong to the whole app.</summary>
public class SettingsController : MonoBehaviour
{
    private const int Buzzes = 2;
    private const float BuzzStrength = .7f;
    private const float BuzzDuration = .06f;
    private const float BuzzPause = .15f;

    private SettingsModel _settingsModel;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _settingsModel = App.Get<SettingsModel>();
        _playerRig = App.Get<PlayerRig>();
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

    /// <summary>Everything is printed again, so nothing happens for the language that is there already.</summary>
    public void SetLanguage(Language language)
    {
        if (language != _settingsModel.Language)
            _settingsModel.ChangeLanguage(language);
    }

    /// <summary>So the player feels at once what they switched on.</summary>
    private IEnumerator Buzz()
    {
        for (var i = 0; i < Buzzes; i++)
        {
            yield return new WaitForSeconds(BuzzPause);
            _playerRig.Vibrate(BuzzStrength, BuzzDuration);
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
        _playerRig.SetVibration(_settingsModel.Vibration);
    }
}
