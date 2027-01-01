using System;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Something that the player chooses by pointing at it for a moment, or faster with a press.
/// </summary>
[RequireComponent(typeof(PropButton))]
public class PatientButton : MonoBehaviour
{
    private const float PointingTime = 1;
    // A button that is switched on under a hand finds that hand within a few frames. Later it is a hand that just came
    private const float LeftoverTime = .1f;

    private MenuModel _menuModel;
    private PropButton _button;
    private bool _isOffered;
    private bool _isPointedAt;
    private bool _ignoresLeftover;
    private bool _isLeftover;
    private float _offeredAt;
    private float _pointed;

    public event Action OnChosen;

    /// <summary>The player can choose it now.</summary>
    public bool IsOffered => _isOffered;

    /// <summary>The hand that points at it, or did that last.</summary>
    public InteractorHandedness UsedBy => _button.UsedBy;

    /// <summary>From 0 to 1: how long the player points at it already.</summary>
    public float Progress => _pointed / PointingTime;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _button = GetComponent<PropButton>();
        _button.OnPointedAtChanged += PointAt;
        _button.OnPressed += Choose;
        _menuModel.OnScreenChanged += OnMenuChanged;
        UpdateButton();
    }

    private void OnDestroy() => _menuModel.OnScreenChanged -= OnMenuChanged;

    /// <summary>From now on the player can choose it, once.</summary>
    /// <param name="handHasToLeave">
    /// A hand that is still there from before doesn't count, because it can't be an answer to something new. It has to go away
    /// and come back first, or press.
    /// </param>
    public void Offer(bool handHasToLeave = false)
    {
        if (_isOffered)
            return;

        _isOffered = true;
        _ignoresLeftover = handHasToLeave;
        _isLeftover = false;
        _offeredAt = Time.time;
        _pointed = 0;
        UpdateButton();
    }

    public void Withdraw()
    {
        _isOffered = false;
        _pointed = 0;
        UpdateButton();
    }

    private void OnMenuChanged(MenuScreen screen)
    {
        _offeredAt = Time.time;
        UpdateButton();
    }

    private void UpdateButton()
    {
        var isEnabled = _isOffered && !_menuModel.IsOpen;
        _button.SetEnabled(isEnabled);
        if (!isEnabled)
            _isPointedAt = false;
    }

    private void PointAt(bool isPointedAt)
    {
        _isPointedAt = isPointedAt;
        _isLeftover = isPointedAt && _ignoresLeftover && Time.time - _offeredAt < LeftoverTime;
        _pointed = 0;
    }

    private void Update()
    {
        if (!_isOffered || !_isPointedAt || _isLeftover)
            return;

        _pointed += Time.deltaTime;
        if (_pointed >= PointingTime)
            Choose();
    }

    /// <summary>
    /// The player can also choose it in another way, for example with a gesture. When they can't choose it now, nothing happens.
    /// </summary>
    public void Choose()
    {
        if (!_isOffered || _menuModel.IsOpen)
            return;

        Withdraw();
        OnChosen?.Invoke();
    }
}
