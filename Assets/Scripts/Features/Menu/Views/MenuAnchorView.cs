using UnityEngine;

/// <summary>
/// Holds the menu panels. The main menu has a fixed spot in front of the galaxy, any other menu opens in front of the
/// player and stays there, so the player can look around it. It never opens behind a planet or the robot, because they
/// would hide it and catch the pointer.
/// </summary>
public class MenuAnchorView : MonoBehaviour
{
    private const float Distance = .9f;
    private const float ClosestDistance = .45f;
    private const float Drop = .1f;
    private const float FreeRadius = .25f;
    private const float Clearance = .1f;

    private MenuModel _menuModel;
    private PlayerRig _playerRig;
    private Pose _mainMenuPose;
    private bool _wasOpen;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _playerRig = App.Get<PlayerRig>();
        _mainMenuPose = new Pose(transform.position, transform.rotation);

        _menuModel.OnScreenChanged += Place;
    }

    private void OnDestroy()
    {
        _menuModel.OnScreenChanged -= Place;
    }

    private void Place(MenuScreen screen)
    {
        if (screen == MenuScreen.Main)
            Place(_mainMenuPose, MainMenuScale());
        else if (screen != MenuScreen.None && !_wasOpen)
            PlaceInFront();

        _wasOpen = screen != MenuScreen.None;
    }

    /// <summary>Larger when further away, so its text looks as big as in the other menus.</summary>
    private float MainMenuScale()
    {
        // Without the height, because the headset may not know yet how tall the player is.
        var toMenu = Vector3.ProjectOnPlane(_mainMenuPose.position - _playerRig.Camera.transform.position, Vector3.up);
        return Mathf.Max(1, toMenu.magnitude);
    }

    private void PlaceInFront()
    {
        var eyes = _playerRig.Camera.transform.position;
        var direction = (_playerRig.InFront(Distance, Drop).position - eyes).normalized;
        var isBlocked = Physics.SphereCast(eyes, FreeRadius, direction, out var hit, Distance + FreeRadius);
        var distance = isBlocked ? Mathf.Clamp(hit.distance - Clearance, ClosestDistance, Distance) : Distance;

        // Smaller when closer, for the same reason.
        Place(_playerRig.InFront(distance, Drop), distance);
    }

    private void Place(Pose pose, float scale)
    {
        transform.SetPositionAndRotation(pose.position, pose.rotation);
        transform.localScale = Vector3.one * scale;
    }
}
