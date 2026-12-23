using UnityEngine;

public class TutorialView : MonoBehaviour
{
    [SerializeField]
    private AnimatedText _tutorialText;
    [SerializeField]
    private Canvas _tutorialCanvas;
    [SerializeField]
    private Light _tutorialLight;

    private TutorialModel _tutorialModel;

    private void Awake()
    {
        _tutorialModel = App.Get<TutorialModel>();
        _tutorialModel.OnTutorialStart += StartTutorial;
        _tutorialModel.OnNextTutorialStep += ShowText;
        _tutorialModel.OnTutorialFinished += Hide;
        Hide();
    }

    private void OnDestroy()
    {
        _tutorialModel.OnTutorialStart -= StartTutorial;
        _tutorialModel.OnNextTutorialStep -= ShowText;
        _tutorialModel.OnTutorialFinished -= Hide;
    }

    private void StartTutorial()
    {
        _tutorialLight.enabled = true;
        _tutorialCanvas.enabled = true;
        ShowText();
    }

    private void ShowText()
    {
        _tutorialText.SetText(_tutorialModel.CurrentTutorial.Text);
    }

    private void Hide()
    {
        _tutorialLight.enabled = false;
        _tutorialCanvas.enabled = false;
    }
}
