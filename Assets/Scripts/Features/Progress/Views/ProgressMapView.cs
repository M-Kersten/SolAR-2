using DG.Tweening;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class ProgressMapView : MonoBehaviour
{
    public Button MapButton;
    public Image MapButtonIcon;
    public Sprite OpenIcon;
    public Sprite CloseIcon;
    public CanvasGroup MapGroup;
    public TMP_Text ProgressText;
    public RectTransform ProgressBarFill;
    public ProgressMapPlanetView[] Planets;

    private const float FadeDuration = .25f;

    private ProgressModel _progressModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private bool _isOpen;

    private void Awake()
    {
        _progressModel = FindObjectOfType<ProgressModel>();
        _planetModel = FindObjectOfType<PlanetModel>();
        _playerStateModel = FindObjectOfType<PlayerStateModel>();

        _progressModel.OnProgressChanged += UpdateMap;
        _playerStateModel.OnStateChanged += CheckState;
        MapButton.onClick.AddListener(ToggleMap);

        MapButton.gameObject.SetActive(false);
        MapGroup.alpha = 0;
        SetOpen(false);
    }

    private void OnDestroy()
    {
        _progressModel.OnProgressChanged -= UpdateMap;
        _playerStateModel.OnStateChanged -= CheckState;
        MapGroup.DOKill();
    }

    void CheckState(PlayerState state)
    {
        MapButton.gameObject.SetActive(state == PlayerState.Space || state == PlayerState.Surface);
        SetOpen(false);
    }

    void ToggleMap()
    {
        SetOpen(!_isOpen);
    }

    void SetOpen(bool isOpen)
    {
        _isOpen = isOpen;
        if (isOpen)
            UpdateMap();

        MapButtonIcon.sprite = isOpen ? CloseIcon : OpenIcon;
        MapGroup.interactable = isOpen;
        MapGroup.blocksRaycasts = isOpen;
        MapGroup.DOKill();
        MapGroup.DOFade(isOpen ? 1 : 0, FadeDuration);
    }

    void UpdateMap()
    {
        var isOnSurface = _playerStateModel.CurrentPlayerState == PlayerState.Surface;
        var landedCount = 0;
        foreach (var planet in Planets)
        {
            var progress = _progressModel.GetProgress(planet.PlanetName);
            if (progress == PlanetProgress.Landed)
                landedCount++;

            planet.Show(progress, isOnSurface && _planetModel.CurrentPlanetInfo.Name == planet.PlanetName);
        }

        ProgressText.text = $"Landed on {landedCount} of {Planets.Length} planets";
        ProgressBarFill.gameObject.SetActive(landedCount > 0);
        ProgressBarFill.anchorMax = new Vector2((float)landedCount / Planets.Length, 1);
    }
}
