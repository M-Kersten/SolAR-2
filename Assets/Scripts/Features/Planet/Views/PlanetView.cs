using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

[RequireComponent(typeof(SphereCollider), typeof(XRSimpleInteractable))]
public class PlanetView : MonoBehaviour
{
    public PlanetName PlanetName;

    private PlanetController _planetController;

    private void Awake()
    {
        _planetController = App.Get<PlanetController>();
        GetComponent<XRSimpleInteractable>().selectEntered.AddListener(_ => Select());
    }

    public void Visit()
    {
        _planetController.Visit(PlanetName, transform.position);
    }

    public void Leave()
    {
        _planetController.Leave(PlanetName);
    }

    private void Select()
    {
        if (_planetController.IsVisiting(PlanetName))
            _planetController.LandOnPlanet();
        else
            Visit();
    }
}
