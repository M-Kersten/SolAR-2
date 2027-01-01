using System.Collections;
using UnityEngine;

/// <summary>Moves the player between the parts of the game. Everything else follows the state.</summary>
public class PlayerStateController : MonoBehaviour
{
    private DialogController _dialogController;
    private FaderModel _faderModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
    }

    private IEnumerator Start()
    {
        // Give every view the chance to finish its own Start before the first state arrives.
        yield return null;
        _playerStateModel.UpdateState(PlayerState.Intro);
    }

    public void BackToMainMenu() => FadeTo(PlayerState.Intro);

    /// <summary>The solar system comes into the player's room. They keep seeing that room, so nothing turns black.</summary>
    public void RiseSun() => _playerStateModel.UpdateState(PlayerState.Placing);

    /// <summary>The planets have come into that same room, so nothing turns black here either.</summary>
    public void OpenSpace() => _playerStateModel.UpdateState(PlayerState.Space);

    /// <summary>Shows the player's room to put the solar system in, for the first time or again.</summary>
    public void MoveSolarSystem() => FadeTo(PlayerState.Placing);

    /// <summary>From a planet.</summary>
    public void BackToSpace()
    {
        _dialogController.FallSilent();
        FadeTo(PlayerState.Space);
    }

    public void Land() => FadeTo(PlayerState.Surface);

    private void FadeTo(PlayerState state)
    {
        _faderModel.FadeThrough(() => _playerStateModel.UpdateState(state));
    }
}
