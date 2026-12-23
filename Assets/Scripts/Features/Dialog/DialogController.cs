using DG.Tweening;
using UnityEngine;

public class DialogController : MonoBehaviour
{
    private const float VisitDelay = .7f;

    private DialogModel _dialogModel;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
    }

    public void Greet() => Talk(_dialogModel.GreetDialog);

    public void ExplainPlacement() => Talk(_dialogModel.ExplainPlacementDialog);

    public void WellDone() => Talk(_dialogModel.WellDoneDialog);

    public void Visit(string planetName)
    {
        var dialog = Instantiate(_dialogModel.VisitDialog);
        dialog.Text = dialog.Text.Replace("[Planet]", planetName);
        DOVirtual.DelayedCall(VisitDelay, () => Talk(dialog)).SetLink(gameObject);
    }

    public void Talk(DialogItem dialog)
    {
        _dialogModel.StartTalking(dialog);
    }
}
