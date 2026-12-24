using DG.Tweening;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// The robot's speech bubble. Floats above its head and stays readable when the robot is far away. There is no bubble
/// when the robot has something in its hand that already says it: a poster in space or a sign on a planet.
/// </summary>
[RequireComponent(typeof(WorldPanel))]
public class DialogBoxView : MonoBehaviour
{
    private const float SecondsToRead = 1.5f;
    private const float SecondsPerCharacter = .08f;

    public Transform Robot;

    [Tooltip("Height above the robot's middle, in metres")]
    public float Height = .2f;

    private WorldPanel _panel;
    private TypedText _text;
    private DialogModel _dialogModel;
    private MenuModel _menuModel;
    private PlanetModel _planetModel;
    private PlayerStateModel _playerStateModel;
    private Tween _hide;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _text = new TypedText(_panel.Find<Label>("text"), gameObject);
        _dialogModel = App.Get<DialogModel>();
        _menuModel = App.Get<MenuModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += Talk;
        _planetModel.OnVisitChanged += Hide;
        _playerStateModel.OnStateChanged += StopTalking;
        _menuModel.OnScreenChanged += StopTalking;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= Talk;
        _planetModel.OnVisitChanged -= Hide;
        _playerStateModel.OnStateChanged -= StopTalking;
        _menuModel.OnScreenChanged -= StopTalking;
    }

    private bool RobotHoldsText => _planetModel.Visited != null || _playerStateModel.CurrentPlayerState == PlayerState.Surface;

    private void Talk(DialogItem dialog)
    {
        if (RobotHoldsText)
            return;

        // A new line replaces the one that is still on screen, or the old one would hide it too early.
        _hide.Kill();
        _text.Type(dialog.Text);
        _panel.SetVisible(true);
        _hide = DOVirtual.DelayedCall(SecondsToRead + dialog.Text.Length * SecondsPerCharacter, () => _panel.SetVisible(false))
            .SetLink(gameObject);
    }

    private void StopTalking(PlayerState state) => Hide();

    private void StopTalking(MenuScreen screen) => Hide();

    private void Hide()
    {
        _hide.Kill();
        _panel.SetVisible(false);
    }

    private void Update()
    {
        var speaker = _dialogModel.Speaker != null ? _dialogModel.Speaker : Robot;
        transform.position = speaker.position + Vector3.up * Height;
    }
}
