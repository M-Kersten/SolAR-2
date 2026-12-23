using System;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// A UI Toolkit panel that floats in the world. Its layout needs one element called "panel", and every element that
/// reacts to the player needs the class "control". Wakes up before the views, so they can use their panel in Awake.
/// </summary>
[DefaultExecutionOrder(-50)]
[RequireComponent(typeof(UIDocument), typeof(BoxCollider))]
public class WorldPanel : MonoBehaviour
{
    /// <summary>The panel settings use the same number, so 1 pixel in a style sheet is 1 mm in the world.</summary>
    private const float PixelsPerMetre = 1000;
    private const float Thickness = .01f;
    private const string HiddenClass = "panel--hidden";
    private const string ControlClass = "control";

    [SerializeField, Tooltip("Keep turning to the player")]
    private bool _facePlayer;

    [SerializeField, Tooltip("Beyond this distance the panel grows, so it stays readable. In metres, 0 is never")]
    private float _readableDistance;

    private UIDocument _document;
    private BoxCollider _collider;
    private PlayerRig _playerRig;
    private VisualElement _panel;
    private Vector3 _originalScale;

    /// <summary>The player pressed one of the controls on any panel.</summary>
    public static event Action<WorldPanel> OnControlPressed;

    public bool IsVisible { get; private set; }

    private void Awake()
    {
        _document = GetComponent<UIDocument>();
        _collider = GetComponent<BoxCollider>();
        _playerRig = App.Get<PlayerRig>();
        _originalScale = transform.localScale;

        _panel = _document.rootVisualElement.Q("panel");
        _panel.style.display = DisplayStyle.None;
        _panel.RegisterCallback<GeometryChangedEvent>(_ => FitCollider());
        _panel.RegisterCallback<TransitionEndEvent>(_ => RemoveWhenHidden());
        _panel.RegisterCallback<ClickEvent>(ReportPress, TrickleDown.TrickleDown);

        _collider.enabled = false;
    }

    private void LateUpdate()
    {
        if (!IsVisible)
            return;

        if (_facePlayer)
            transform.FacePlayer(_playerRig.Camera);

        if (_readableDistance > 0)
        {
            var distance = Vector3.Distance(transform.position, _playerRig.Camera.transform.position);
            transform.localScale = _originalScale * Mathf.Max(1, distance / _readableDistance);
        }
    }

    public T Find<T>(string elementName) where T : VisualElement
    {
        return _document.rootVisualElement.Q<T>(elementName)
            ?? throw new InvalidOperationException($"{name} has no {typeof(T).Name} called {elementName}");
    }

    public static bool IsControl(VisualElement element)
    {
        while (element != null && !element.ClassListContains(ControlClass))
            element = element.parent;

        return element is { enabledInHierarchy: true };
    }

    public void SetVisible(bool visible)
    {
        if (visible == IsVisible)
            return;

        IsVisible = visible;
        // A hidden panel must not block the player from pointing at what is behind it.
        _collider.enabled = visible && _panel.pickingMode == PickingMode.Position;

        if (visible)
            _panel.style.display = DisplayStyle.Flex;

        // A frame later, because an element that was not displayed yet has nothing to animate from.
        _panel.schedule.Execute(() => _panel.EnableInClassList(HiddenClass, !IsVisible));
    }

    public void MoveTo(Pose pose)
    {
        transform.SetPositionAndRotation(pose.position, pose.rotation);
    }

    private void RemoveWhenHidden()
    {
        if (!IsVisible)
            _panel.style.display = DisplayStyle.None;
    }

    private void FitCollider()
    {
        var size = _panel.layout.size / PixelsPerMetre;
        _collider.size = new Vector3(size.x, size.y, Thickness);
        _collider.center = _document.pivot == Pivot.BottomCenter ? Vector3.up * size.y / 2 : Vector3.zero;
    }

    private void ReportPress(ClickEvent press)
    {
        if (IsControl(press.target as VisualElement))
            OnControlPressed?.Invoke(this);
    }
}
