using UnityEngine;
using UnityEngine.UI;

[RequireComponent(typeof(Button))]
public class StartGameButton : MonoBehaviour
{
    private GalaxyController _galaxyController;
    private PlayerRig _playerRig;

    private void Awake()
    {
        _galaxyController = App.Get<GalaxyController>();
        _playerRig = App.Get<PlayerRig>();
        GetComponent<Button>().onClick.AddListener(() => _galaxyController.StartGame(transform));
    }

    private void Update()
    {
        transform.FacePlayer(_playerRig.Camera);
    }
}
