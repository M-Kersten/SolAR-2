using System.Collections;
using UnityEngine;

/// <summary>Moves the player between the parts of the game. Everything else follows the state.</summary>
public class PlayerStateController : MonoBehaviour
{
    private FaderModel _faderModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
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

    /// <summary>Shows the player's room to put the solar system in, for the first time or again.</summary>
    public void MoveSolarSystem() => FadeTo(PlayerState.Placing);

    public void BackToSpace() => FadeTo(PlayerState.Space);

    public void Land() => FadeTo(PlayerState.Surface);

    private void FadeTo(PlayerState state)
    {
        _faderModel.FadeThrough(() => _playerStateModel.UpdateState(state));
    }
}
