using DG.Tweening;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.UI;

/// <summary>A black image right in front of the player's eyes.</summary>
public class FaderView : MonoBehaviour
{
    private static readonly int ZTestMode = Shader.PropertyToID("unity_GUIZTestMode");

    public Image FadeImage;

    private FaderModel _faderModel;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _faderModel.OnFadeStart += Fade;

        // Without this, hands and anything else closer than the image would stay visible.
        FadeImage.material = new Material(FadeImage.material);
        FadeImage.material.SetInt(ZTestMode, (int)CompareFunction.Always);
        SetVisible(false);
    }

    private void OnDestroy()
    {
        _faderModel.OnFadeStart -= Fade;
        Destroy(FadeImage.material);
    }

    private void Fade()
    {
        SetVisible(true);
        var halfDuration = _faderModel.FadeDuration / 2;
        DOTween.Sequence()
            .Append(FadeImage.DOFade(1, halfDuration))
            .AppendCallback(_faderModel.ReachBlack)
            .Append(FadeImage.DOFade(0, halfDuration))
            .OnComplete(() =>
            {
                SetVisible(false);
                _faderModel.CompleteFade();
            })
            .SetLink(gameObject);
    }

    private void SetVisible(bool visible)
    {
        FadeImage.enabled = visible;
    }
}
