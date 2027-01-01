using UnityEngine;

/// <summary>Paper with the words already in its picture, such as posters and books. Every language has its own picture.</summary>
public class TranslatedPrintsView : MonoBehaviour
{
    [SerializeField, Tooltip("They all have the same material, with the English picture")]
    private Renderer[] _prints;

    private Material _material;
    private Texture2D _english;
    private SettingsModel _settingsModel;

    private void Awake()
    {
        _material = new Material(_prints[0].sharedMaterial);
        _english = (Texture2D)_material.mainTexture;
        foreach (var print in _prints)
            print.sharedMaterial = _material;

        _settingsModel = App.Get<SettingsModel>();
        _settingsModel.OnLanguageChanged += Show;
    }

    private void Start() => Show();

    private void OnDestroy()
    {
        _settingsModel.OnLanguageChanged -= Show;
        Destroy(_material);
    }

    private void Show() => _material.mainTexture = Translation.Of(_english);
}
