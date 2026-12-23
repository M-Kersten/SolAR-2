using UnityEngine;

/// <summary>Shows its children in the intro only.</summary>
public class IntroObjectView : MonoBehaviour
{
    private PlayerStateModel _playerStateModel;

    private void Awake()
    {
        _playerStateModel = App.Get<PlayerStateModel>();
        _playerStateModel.OnStateChanged += UpdateVisibility;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= UpdateVisibility;
    }

    private void UpdateVisibility(PlayerState state)
    {
        foreach (Transform child in transform)
            child.gameObject.SetActive(state == PlayerState.Intro);
    }
}
