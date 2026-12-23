using System.Collections;
using UnityEngine;

public class PlayerStateController : MonoBehaviour
{
    private PlayerStateModel _playerStateModel;
    private TutorialModel _tutorialModel;

    private void Awake()
    {
        _playerStateModel = App.Get<PlayerStateModel>();
        _tutorialModel = App.Get<TutorialModel>();
        _tutorialModel.OnTutorialFinished += ShowIntro;
    }

    private IEnumerator Start()
    {
        // Give every view the chance to finish its own Start before the first state arrives.
        yield return null;
        _playerStateModel.UpdateState(_tutorialModel.TutorialSeen ? PlayerState.Intro : PlayerState.Tutorial);
    }

    private void OnDestroy()
    {
        _tutorialModel.OnTutorialFinished -= ShowIntro;
    }

    private void ShowIntro()
    {
        _playerStateModel.UpdateState(PlayerState.Intro);
    }
}
