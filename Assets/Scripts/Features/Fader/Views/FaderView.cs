using DG.Tweening;
using UnityEngine;

/// <summary>A black quad right in front of the player's eyes. Starts black, so the player never sees the app set itself up.</summary>
[RequireComponent(typeof(MeshRenderer))]
public class FaderView : MonoBehaviour
{
    private static readonly int Color = Shader.PropertyToID("_BaseColor");

    private FaderModel _faderModel;
    private PlayerStateModel _playerStateModel;
    private MeshRenderer _renderer;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = true;

        _faderModel.OnFadeStart += Fade;
        _playerStateModel.OnStateChanged += FadeInFirstTime;
    }

    private void OnDestroy()
    {
        _faderModel.OnFadeStart -= Fade;
        _playerStateModel.OnStateChanged -= FadeInFirstTime;
        // Asking a renderer for its material makes a copy that Unity doesn't clean up.
        Destroy(_renderer.material);
    }

    private void FadeInFirstTime(PlayerState state)
    {
        _playerStateModel.OnStateChanged -= FadeInFirstTime;
        FadeTo(0).OnComplete(() => _renderer.enabled = false);
    }

    private void Fade()
    {
        _renderer.enabled = true;
        DOTween.Sequence()
            .Append(FadeTo(1))
            .AppendCallback(_faderModel.ReachBlack)
            .Append(FadeTo(0))
            .OnComplete(() =>
            {
                _renderer.enabled = false;
                _faderModel.CompleteFade();
            })
            .SetLink(gameObject);
    }

    private Tween FadeTo(float alpha)
    {
        return _renderer.material.DOFade(alpha, Color, _faderModel.FadeDuration / 2).SetLink(gameObject);
    }
}
