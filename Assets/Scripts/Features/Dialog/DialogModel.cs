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

    internal void StartTalking(DialogItem dialog)
    {
        OnTalk?.Invoke(dialog);
    }
}
