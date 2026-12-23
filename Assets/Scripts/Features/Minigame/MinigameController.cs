using UnityEngine;

public class MinigameController : MonoBehaviour
{
    private MinigameModel _minigameModel;
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _minigameModel = App.Get<MinigameModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
    }

    public void StartMinigame(MinigameType type)
    {
        _minigameModel.StartNewMinigame(type);
        _playerStateModel.UpdateState(PlayerState.Minigame);
    }

    private void Update()
    {
        if (_minigameModel.SecondsLeft > 0)
            _minigameModel.SecondsLeft -= Time.deltaTime;
        else if (_minigameModel.SecondsLeft < 0)
            _minigameModel.CompleteMinigame();
    }
}
