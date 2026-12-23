using System;
using UnityEngine;

public class TutorialModel : MonoBehaviour
{
    public const string TutorialKey = "TutorialSeen";

    public TutorialDialog[] TutorialDialogs;
    [Tooltip("Always start with the tutorial, also when the player has seen it")]
    public bool DebugTutorial;

    private int _activeStep;

    public event Action OnTutorialStart;
    public event Action OnNextTutorialStep;
    public event Action OnAllStepsCompleted;
    public event Action OnTutorialFinished;

    public bool TutorialSeen { get; private set; }
    public TutorialDialog CurrentTutorial => TutorialDialogs[_activeStep];

    internal void UpdateTutorialSeen(bool tutorialSeen)
    {
        TutorialSeen = tutorialSeen && !DebugTutorial;
    }

    internal void StartTutorial()
    {
        _activeStep = 0;
        OnTutorialStart?.Invoke();
    }

    internal void NextTutorialStep()
    {
        // Extra taps while the robot flies away after the last step must not run past the end of the list.
        if (_activeStep >= TutorialDialogs.Length)
            return;

        _activeStep++;
        if (_activeStep < TutorialDialogs.Length)
            OnNextTutorialStep?.Invoke();
        else
            OnAllStepsCompleted?.Invoke();
    }

    /// <summary>Goes straight to the end. Does nothing when the tutorial is already ending.</summary>
    internal void SkipToEnd()
    {
        if (_activeStep >= TutorialDialogs.Length)
            return;

        _activeStep = TutorialDialogs.Length;
        OnAllStepsCompleted?.Invoke();
    }

    internal void FinishTutorial()
    {
        OnTutorialFinished?.Invoke();
    }
}
