using System;
using UnityEngine;

/// <summary>What the player chose on the settings box. Kept between sessions.</summary>
public class SettingsModel : MonoBehaviour
{
    private const string VolumeKey = "Volume";
    private const string VibrationKey = "Vibration";
    private const string ComfortKey = "ComfortVignette";

    public event Action OnChanged;

    public float Volume { get; private set; }
    public bool Vibration { get; private set; }
    /// <summary>Darken the edges of the view while the world moves around the player.</summary>
    public bool ComfortVignette { get; private set; }

    private void Awake()
    {
        Volume = PlayerPrefs.GetFloat(VolumeKey, 1);
        Vibration = PlayerPrefs.GetInt(VibrationKey, 1) == 1;
        ComfortVignette = PlayerPrefs.GetInt(ComfortKey, 1) == 1;
    }

    internal void Change(float volume, bool vibration, bool comfortVignette)
    {
        Volume = volume;
        Vibration = vibration;
        ComfortVignette = comfortVignette;
        Save();
        OnChanged?.Invoke();
    }

    private void Save()
    {
        PlayerPrefs.SetFloat(VolumeKey, Volume);
        PlayerPrefs.SetInt(VibrationKey, Vibration ? 1 : 0);
        PlayerPrefs.SetInt(ComfortKey, ComfortVignette ? 1 : 0);
        PlayerPrefs.Save();
    }
}
