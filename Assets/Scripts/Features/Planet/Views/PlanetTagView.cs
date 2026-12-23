using UnityEngine;

/// <summary>Hangs a tag on the planet that the player points at.</summary>
[RequireComponent(typeof(LuggageTag))]
public class PlanetTagView : MonoBehaviour
{
    private LuggageTag _tag;
    private PlanetModel _planetModel;

    private void Awake()
    {
        _tag = GetComponent<LuggageTag>();
        _planetModel = App.Get<PlanetModel>();

        _planetModel.OnPointedAtChanged += UpdateTag;
        _planetModel.OnVisitChanged += UpdateTag;
    }

    private void OnDestroy()
    {
        _planetModel.OnPointedAtChanged -= UpdateTag;
        _planetModel.OnVisitChanged -= UpdateTag;
    }

    private void UpdateTag()
    {
        var planet = _planetModel.PointedAt;
        // The poster of a visited planet already has its name on it
        if (planet != null && planet != _planetModel.Visited)
            _tag.Hang(planet, () => planet.transform.position + Vector3.down * planet.Radius, _planetModel.InfoOf(planet));
        else
            _tag.Remove();
    }
}
