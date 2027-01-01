using System;
using UnityEngine;

/// <summary>
/// A small board with two keys, for how old the player is. It comes down at the kiosk when the guide asks that, and it is also
/// under the settings box. The key that is chosen stays down and glows.
/// </summary>
public class AgeKeysView : MonoBehaviour
{
    [SerializeField]
    private AgeKey[] _keys;

    [SerializeField, Tooltip("At the kiosk no key is down until the player has answered")]
    private bool _isQuestion;

    private PassportModel _passportModel;

    public event Action OnPressed;

    private void Awake()
    {
        _passportModel = App.Get<PassportModel>();
        var passportController = App.Get<PassportController>();
        foreach (var key in _keys)
        {
            key.Key.OnPressed += () => passportController.ChooseAudience(key.Audience);
            key.Key.OnPressed += () => OnPressed?.Invoke();
        }

        _passportModel.OnAudienceChosen += ShowChoice;
        _passportModel.OnTaken += ShowChoice;
    }

    private void OnDestroy()
    {
        _passportModel.OnAudienceChosen -= ShowChoice;
        _passportModel.OnTaken -= ShowChoice;
    }

    /// <summary>The player sees the board again, and nothing moves yet.</summary>
    public void Prepare()
    {
        foreach (var key in _keys)
            key.Key.Prepare(true);
        ShowChoice();
    }

    public void SetEnabled(bool isEnabled)
    {
        foreach (var key in _keys)
            key.Key.SetEnabled(isEnabled);
    }

    private void ShowChoice()
    {
        var hasAnswer = !_isQuestion || _passportModel.HasChosenAudience;
        foreach (var key in _keys)
        {
            var isChosen = hasAnswer && key.Audience == _passportModel.Audience;
            key.Key.Rest(isChosen, isChosen);
        }
    }

    [Serializable]
    private class AgeKey
    {
        public Audience Audience;
        public MachineKey Key;
    }
}
