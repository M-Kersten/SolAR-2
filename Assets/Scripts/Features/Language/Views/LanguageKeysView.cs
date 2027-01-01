using System;
using UnityEngine;

/// <summary>
/// A small board under the keys of the kiosk, with a key for every language. The one that is chosen stays down and glows.
/// It also works before the guide is there, because the card that asks for him already has words on it.
/// </summary>
public class LanguageKeysView : MonoBehaviour
{
    // From its hooks to its middle in metres, and how fast it comes to rest, per second
    private const float Length = .076f;
    private const float Damping = 6;
    // In degrees per second
    private const float Press = -42;

    [SerializeField]
    private LanguageKey[] _keys;

    private readonly Swing _swing = new(Length, Damping);
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _settingsModel = App.Get<SettingsModel>();
        var settingsController = App.Get<SettingsController>();
        foreach (var key in _keys)
        {
            key.Key.OnPressed += () => settingsController.SetLanguage(key.Language);
            key.Key.OnPressed += () => Push(Press);
        }

        _settingsModel.OnLanguageChanged += ShowChoice;
    }

    private void OnDestroy()
    {
        _settingsModel.OnLanguageChanged -= ShowChoice;
    }

    /// <summary>The player comes to the kiosk, and nothing moves yet.</summary>
    public void Prepare()
    {
        _swing.Rest();
        foreach (var key in _keys)
            key.Key.Prepare(true);
        ShowChoice();
    }

    public void SetEnabled(bool isEnabled)
    {
        foreach (var key in _keys)
            key.Key.SetEnabled(isEnabled);
    }

    public void Push(float push) => _swing.Push(push);

    /// <param name="rest">How the kiosk stands</param>
    public void Hang(Quaternion rest) => transform.localRotation = _swing.Move(transform.position, rest, Time.deltaTime);

    private void ShowChoice()
    {
        foreach (var key in _keys)
        {
            var isChosen = key.Language == _settingsModel.Language;
            key.Key.Rest(isChosen, isChosen);
        }
    }

    [Serializable]
    private class LanguageKey
    {
        public Language Language;
        public MachineKey Key;
    }
}
