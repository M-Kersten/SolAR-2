using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Shows the name of the planet that the player points at, right below it.</summary>
[RequireComponent(typeof(WorldPanel))]
public class PlanetLabelView : MonoBehaviour
{
    private const float Margin = .05f;

    private WorldPanel _panel;
    private Label _name;
    private PlanetModel _planetModel;
    private PlanetView _planet;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _name = _panel.Find<Label>("name");
        _planetModel = App.Get<PlanetModel>();

        _planetModel.OnPointedAtChanged += UpdateLabel;
        _planetModel.OnVisitChanged += UpdateLabel;
    }

    private void OnDestroy()
    {
        _planetModel.OnPointedAtChanged -= UpdateLabel;
        _planetModel.OnVisitChanged -= UpdateLabel;
    }

    private void UpdateLabel()
    {
        var planet = _planetModel.PointedAt;
        // The card of a visited planet already has its name on it.
        var visible = planet != null && planet != _planetModel.Visited;
        if (visible)
        {
            // Kept while the label fades out, or it would lose its place.
            _planet = planet;
            _name.text = planet.PlanetName.ToString();
        }

        _panel.SetVisible(visible);
    }

    private void Update()
    {
        if (_planet != null)
            transform.position = _planet.transform.position + Vector3.down * (_planet.Radius + Margin * transform.localScale.y);
    }
}
