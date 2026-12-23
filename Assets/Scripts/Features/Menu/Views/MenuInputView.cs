using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.XR.Interaction.Toolkit.Samples.Hands;

/// <summary>
/// Opens the menu with the menu button on the left controller, or by looking at the left palm and pinching: the gesture
/// that Quest itself uses for an app's menu. Escape does the same in the editor.
/// </summary>
public class MenuInputView : MonoBehaviour
{
    public MetaSystemGestureDetector LeftHandGesture;

    private MenuController _menuController;
    private InputAction _menuButton;

    private void Awake()
    {
        _menuController = App.Get<MenuController>();

        _menuButton = new InputAction("Menu", InputActionType.Button, "<XRController>{LeftHand}/{MenuButton}");
        _menuButton.AddBinding("<Keyboard>/escape");
        _menuButton.performed += _ => _menuController.TogglePause();
        _menuButton.Enable();

        LeftHandGesture.menuPressed.AddListener(_menuController.TogglePause);
    }

    private void OnDestroy()
    {
        _menuButton.Dispose();
        LeftHandGesture.menuPressed.RemoveListener(_menuController.TogglePause);
    }
}
