using UnityEngine;
using UnityEngine.UIElements;

[RequireComponent(typeof(WorldPanel))]
public class TutorialView : MonoBehaviour
{
    [SerializeField]
    private Light _tutorialLight;

    private WorldPanel _panel;
    private TypedText _text;
    private TutorialModel _tutorialModel;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _text = new TypedText(_panel.Find<Label>("text"), gameObject);
        _tutorialModel = App.Get<TutorialModel>();

        _tutorialModel.OnTutorialStart += StartTutorial;
        _tutorialModel.OnNextTutorialStep += ShowText;
        _tutorialModel.OnAllStepsCompleted += HideText;
        _tutorialModel.OnTutorialFinished += TurnOffLight;
        TurnOffLight();
    }

    private void Start()
    {
        var tutorialController = App.Get<TutorialController>();
        _panel.Find<Button>("next").clicked += tutorialController.NextTutorialStep;
        _panel.Find<Button>("skip").clicked += tutorialController.SkipTutorial;
    }

    private void OnDestroy()
    {
        _tutorialModel.OnTutorialStart -= StartTutorial;
        _tutorialModel.OnNextTutorialStep -= ShowText;
        _tutorialModel.OnAllStepsCompleted -= HideText;
        _tutorialModel.OnTutorialFinished -= TurnOffLight;
    }

    private void StartTutorial()
    {
        _tutorialLight.enabled = true;
        _panel.SetVisible(true);
        ShowText();
    }

    private void ShowText()
    {
        _text.Type(_tutorialModel.CurrentTutorial.Text);
    }

    private void HideText() => _panel.SetVisible(false);

    private void TurnOffLight() => _tutorialLight.enabled = false;
}
