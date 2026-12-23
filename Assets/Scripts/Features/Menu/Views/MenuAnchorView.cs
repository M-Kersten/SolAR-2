using UnityEngine;

/// <summary>
/// Holds the pause menu. It opens in front of the player and stays there, so the player can look around it. It never opens
/// behind a planet or the robot, because they would hide it and catch the pointer.
/// </summary>
public class MenuAnchorView : MonoBehaviour
{
    private const float Distance = .9f;
    private const float ClosestDistance = .45f;
    private const float Drop = .1f;
    private const float FreeRadius = .25f;

    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private bool _wasOpen;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();

        _menuModel.OnScreenChanged += Place;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= Place;
    }

    private void Place(MenuScreen screen)
    {
        if (screen == MenuScreen.Pause && !_wasOpen)
            PlaceInFront();

        _wasOpen = screen != MenuScreen.None;
    }

    private void PlaceInFront()
    {
        var direction = (_playerRig.InFront(Distance, Drop).position - _playerRig.Camera.transform.position).normalized;
        var distance = Mathf.Max(ClosestDistance, _playerRig.FreeDistance(direction, Distance, FreeRadius));
        var place = _playerRig.InFront(distance, Drop);
        transform.SetPositionAndRotation(place.position, place.rotation);
        // Smaller when closer, so its text always looks as big
        transform.localScale = Vector3.one * distance;
    }
}
