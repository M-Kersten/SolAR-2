using UnityEngine;

public class SolarSystemView : MonoBehaviour
{
    public GameObject Planets;
    public GameObject Sun;

    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _playerStateModel = App.Get<PlayerStateModel>();
        _playerStateModel.OnStateChanged += UpdateVisibility;
        Planets.SetActive(false);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= UpdateVisibility;
    }

    private void UpdateVisibility(PlayerState state)
    {
        Planets.SetActive(state == PlayerState.Space);
        Sun.SetActive(state is PlayerState.Placing or PlayerState.Space);
    }
}
