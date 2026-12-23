using UnityEngine;
using UnityEngine.UIElements;

/// <summary>The way back to space while the player stands on a planet.</summary>
[RequireComponent(typeof(WorldPanel))]
public class SurfacePanelView : MonoBehaviour
{
    private const float Distance = 1;
    private const float Drop = .5f;

    private WorldPanel _panel;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _planetModel.OnLanded += Place;
        _playerStateModel.OnStateChanged += OnStateChanged;
        _menuModel.OnScreenChanged += OnMenuChanged;
    }

    private void Start()
    {
        _panel.Find<Button>("back-to-space").clicked += App.Get<PlayerStateController>().BackToSpace;
    }

    private void OnDestroy()
    {
        _planetModel.OnLanded -= Place;
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void Place() => _panel.MoveTo(_playerRig.InFront(Distance, Drop));

    private void OnStateChanged(PlayerState state) => UpdateVisibility();

    private void OnMenuChanged(MenuScreen screen) => UpdateVisibility();

    private void UpdateVisibility()
    {
        _panel.SetVisible(_playerStateModel.CurrentPlayerState == PlayerState.Surface && !_menuModel.IsOpen);
    }
}
