using System;
using UnityEngine;

public class DialogModel : MonoBehaviour
{
    public DialogItem GreetDialog;
    public DialogItem ExplainPlacementDialog;
    public DialogItem VisitDialog;
    public DialogItem WellDoneDialog;
    public DialogItem MenuDialog;

    public event Action<DialogItem> OnTalk;

    /// <summary>The middle of who says it, or null when it is the robot that flies along.</summary>
    public Transform Speaker { get; private set; }

    internal void StartTalking(DialogItem dialog, Transform speaker)
    {
        Speaker = speaker;
        OnTalk?.Invoke(dialog);
    }
}
