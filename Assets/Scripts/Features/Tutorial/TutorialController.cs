using UnityEngine;

public class TutorialController : MonoBehaviour
{
    private FaderModel _faderModel;
    private PlayerStateModel _playerStateModel;
    private TutorialModel _tutorialModel;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tutorialModel = App.Get<TutorialModel>();

        _playerStateModel.OnStateChanged += CheckForTutorialState;
        _tutorialModel.UpdateTutorialSeen(PlayerPrefs.GetInt(TutorialModel.TutorialKey) == 1);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= CheckForTutorialState;
    }

    private void CheckForTutorialState(PlayerState state)
    {
        if (state == PlayerState.Tutorial)
            _tutorialModel.StartTutorial();
    }

    public void NextTutorialStep()
    {
        _tutorialModel.NextTutorialStep();
    }

    public void SkipTutorial()
    {
        _tutorialModel.SkipToEnd();
    }

    public void EndTutorial()
    {
        _faderModel.FadeThrough(() =>
        {
            PlayerPrefs.SetInt(TutorialModel.TutorialKey, 1);
            PlayerPrefs.Save();
            _tutorialModel.UpdateTutorialSeen(true);
            _tutorialModel.FinishTutorial();
            _playerStateModel.UpdateState(PlayerState.Intro);
        });
    }
}
