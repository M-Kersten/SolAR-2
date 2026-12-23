using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Tells the player what to do with the sun, and lets them confirm where it goes.</summary>
[RequireComponent(typeof(WorldPanel))]
public class PlacementPromptView : MonoBehaviour
{
    private const string GrabHint = "Point at the sun and hold to grab it";
    private const string ResizeHint = "Grab it with both hands to resize";

    private WorldPanel _panel;
    private Label _hint;
    private MenuModel _menuModel;
    private PlacementModel _placementModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _hint = _panel.Find<Label>("hint");
        _menuModel = App.Get<MenuModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += OnStateChanged;
        _placementModel.OnSolarSystemGrabbed += ExplainResize;
        _menuModel.OnScreenChanged += OnMenuChanged;
    }

    private void Start()
    {
        _panel.Find<Button>("place").clicked += App.Get<SolarPlacementController>().Place;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OnStateChanged;
        _placementModel.OnSolarSystemGrabbed -= ExplainResize;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void OnStateChanged(PlayerState state)
    {
        if (state == PlayerState.Placing)
            _hint.text = GrabHint;

        UpdateVisibility();
    }

    private void ExplainResize() => _hint.text = ResizeHint;

    private void OnMenuChanged(MenuScreen screen) => UpdateVisibility();

    private void UpdateVisibility()
    {
        _panel.SetVisible(_playerStateModel.CurrentPlayerState == PlayerState.Placing && !_menuModel.IsOpen);
    }
}
