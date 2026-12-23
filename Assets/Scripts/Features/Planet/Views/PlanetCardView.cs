using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Tells about the planet that the robot flew to, and offers to land on it.</summary>
[RequireComponent(typeof(WorldPanel))]
public class PlanetCardView : MonoBehaviour
{
    private const float MaxDistance = 1.1f;
    private const float BelowPlanetAngle = 18;

    private WorldPanel _panel;
    private Label _title;
    private Label _summary;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _title = _panel.Find<Label>("title");
        _summary = _panel.Find<Label>("summary");
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();

        _planetModel.OnVisitChanged += ShowPlanet;
        _menuModel.OnScreenChanged += OnMenuChanged;
    }

    private void Start()
    {
        var planetController = App.Get<PlanetController>();
        _panel.Find<Button>("land").clicked += planetController.Land;
        _panel.Find<Button>("close").clicked += planetController.Leave;
    }

    private void OnDestroy()
    {
        _planetModel.OnVisitChanged -= ShowPlanet;
        _menuModel.OnScreenChanged -= OnMenuChanged;
    }

    private void ShowPlanet()
    {
        if (_planetModel.Visited != null)
        {
            var info = _planetModel.CurrentPlanetInfo;
            _title.text = info.Name.ToString().ToUpperInvariant();
            _summary.text = info.Summary;
            _summary.style.display = string.IsNullOrEmpty(info.Summary) ? DisplayStyle.None : DisplayStyle.Flex;
            Place(_planetModel.Visited.transform.position);
        }

        UpdateVisibility();
    }

    /// <summary>Within easy reach of the pointer, below the planet as the player sees it.</summary>
    private void Place(Vector3 planet)
    {
        var eyes = _playerRig.Camera.transform.position;
        var toPlanet = planet - eyes;
        var sideways = Vector3.Cross(Vector3.up, toPlanet).normalized;
        var direction = Quaternion.AngleAxis(BelowPlanetAngle, sideways) * toPlanet.normalized;
        transform.position = eyes + direction * Mathf.Min(MaxDistance, toPlanet.magnitude);
    }

    private void OnMenuChanged(MenuScreen screen) => UpdateVisibility();

    private void UpdateVisibility()
    {
        _panel.SetVisible(_planetModel.Visited != null && !_menuModel.IsOpen);
    }
}
