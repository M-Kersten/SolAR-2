using System;
using UnityEngine;

public class DialogModel : MonoBehaviour
{
    public DialogItem GreetDialog;
    public DialogItem ExplainPlacementDialog;
    public DialogItem VisitDialog;
    [Tooltip("For a planet that isn't open yet")]
    public DialogItem LaterDialog;
    public DialogItem WellDoneDialog;
    public DialogItem MenuDialog;

    public event Action<DialogItem> OnTalk;
    /// <summary>What somebody was saying doesn't matter any more.</summary>
    public event Action OnFellSilent;

    /// <summary>Who says it, or null when it is the robot that flies along.</summary>
    public Mouth Speaker { get; private set; }

    internal void StartTalking(DialogItem dialog, Mouth speaker)
    {
        Speaker = speaker;
        OnTalk?.Invoke(dialog);
    }

    internal void FallSilent() => OnFellSilent?.Invoke();
}
