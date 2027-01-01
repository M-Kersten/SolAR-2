using System.Collections;
using UnityEngine;

/// <summary>A black quad right in front of the player's eyes. Starts black, so the player never sees the app set itself up.</summary>
[RequireComponent(typeof(MeshRenderer))]
public class FaderView : MonoBehaviour
{
    /// <summary>The player sees enough to go on when there is only so much black left.</summary>
    private const float NearlyClear = .3f;
    // The frame in which a place is made takes longer than this, and so do the first ones after it. In seconds
    private const float SlowFrame = .05f;
    private const int SmoothFrames = 3;
    /// <summary>In seconds. A headset that is always slow has to show something too.</summary>
    private const float LongestWait = 1.5f;

    private static readonly int ColorProperty = Shader.PropertyToID("_BaseColor");

    private FaderModel _faderModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private MeshRenderer _renderer;
    private Material _material;
    private Color _color;
    private Coroutine _fade;

    private void Awake()
    {
        _faderModel = App.Get<FaderModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _renderer = GetComponent<MeshRenderer>();
        _renderer.enabled = true;
        _material = _renderer.material;
        _color = _material.GetColor(ColorProperty);

        _faderModel.OnFadeStart += FadeThrough;
        _playerStateModel.OnStateChanged += FadeInFirstTime;
    }

    private void OnDestroy()
    {
        _faderModel.OnFadeStart -= FadeThrough;
        _playerStateModel.OnStateChanged -= FadeInFirstTime;
        // Asking a renderer for its material makes a copy that Unity doesn't clean up.
        Destroy(_material);
    }

    private void FadeInFirstTime(PlayerState state)
    {
        _playerStateModel.OnStateChanged -= FadeInFirstTime;
        // The player may have pressed something already
        if (_fade == null)
            Run(true);
    }

    private void FadeThrough() => Run(false);

    /// <summary>Somebody can leave again while the last bit of black goes away.</summary>
    private void Run(bool isBlack)
    {
        if (_fade != null)
            StopCoroutine(_fade);

        _fade = StartCoroutine(Fade(isBlack));
    }

    private IEnumerator Fade(bool isBlack)
    {
        _renderer.enabled = true;
        if (!isBlack)
        {
            // Light falls away with the square of the time, and to the eye that is even
            var clear = 1 - _color.a;
            for (var time = 0f; time < _faderModel.ToBlack; time += Step)
            {
                var left = 1 - time / _faderModel.ToBlack;
                SetBlack(1 - clear * left * left);
                yield return null;
            }

            SetBlack(1);
            // First a frame that is really black, because the next one can stay in view for a while
            yield return null;
            _faderModel.ReachBlack();
            FirstDraws.Make(_playerRig.Camera);
        }
        else
        {
            // At the very start the headset doesn't show two pictures yet, and those are what the materials have to be ready for. The
            // Sun and the planets come later into the room of the player, and there it never gets black
            yield return WaitUntilSmooth();
            FirstDraws.Make(_playerRig.Camera, _placementModel.SolarSystem.gameObject);
        }

        // The new place was made in this frame, and that takes long. Light that comes back in the meantime would be over
        // before the player has seen anything of it
        yield return WaitUntilSmooth();
        yield return new WaitForSeconds(_faderModel.ShortestBlack);

        _faderModel.Reveal();
        for (var time = 0f; time < _faderModel.FromBlack; time += Step)
        {
            var passed = time / _faderModel.FromBlack;
            SetBlack(1 - passed * passed);
            if (_faderModel.IsFading && _color.a < NearlyClear)
                _faderModel.CompleteFade();
            yield return null;
        }

        SetBlack(0);
        _renderer.enabled = false;
        _fade = null;
        _faderModel.CompleteFade();
    }

    private static IEnumerator WaitUntilSmooth()
    {
        var smooth = 0;
        for (var waited = 0f; smooth < SmoothFrames && waited < LongestWait; waited += Time.unscaledDeltaTime)
        {
            yield return null;
            smooth = Time.unscaledDeltaTime < SlowFrame ? smooth + 1 : 0;
        }
    }

    /// <summary>One slow frame doesn't skip a part of it.</summary>
    private static float Step => Mathf.Min(Time.deltaTime, SlowFrame);

    private void SetBlack(float alpha)
    {
        _color.a = alpha;
        _material.SetColor(ColorProperty, _color);
    }
}
