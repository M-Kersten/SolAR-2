using DG.Tweening;
using TMPro;
using UnityEngine;

public class DialogBoxView : MonoBehaviour
{
    private const float FadeDuration = .5f;
    private const float SecondsPerCharacter = .1f;

    public CanvasGroup TalkBox;
    public TMP_Text DialogueText;

    private DialogModel _dialogModel;
    private PlayerRig _playerRig;
    private Sequence _talk;

    private void Awake()
    {
        _dialogModel = App.Get<DialogModel>();
        _playerRig = App.Get<PlayerRig>();
        _dialogModel.OnTalk += Talk;
        TalkBox.alpha = 0;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= Talk;
        _talk.Kill();
    }

    private void Talk(DialogItem dialog)
    {
        // A new line replaces the one that is still on screen, or the old fade-out would hide it too early.
        _talk.Kill();
        TalkBox.alpha = 0;
        DialogueText.text = dialog.Text;
        _talk = DOTween.Sequence()
            .Append(TalkBox.DOFade(1, FadeDuration))
            .AppendInterval(dialog.Text.Length * SecondsPerCharacter)
            .Append(TalkBox.DOFade(0, FadeDuration));
    }

    private void Update()
    {
        transform.FacePlayer(_playerRig.Camera);
    }
}
