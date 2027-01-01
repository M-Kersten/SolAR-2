using System.Collections;
using UnityEngine;

/// <summary>
/// Owns the solar system: brings it into the room, lets the player place it, and removes it in the main menu. When the player
/// has let go of the sun, the robot asks if that is a good place.
/// </summary>
public class SolarPlacementController : MonoBehaviour
{
    // In seconds in which nobody says anything
    /// <summary>After the player let go of the sun. Maybe they grab it again right away.</summary>
    private const float AskDelay = .4f;
    /// <summary>For a player who likes the place where the sun appeared, and doesn't grab it.</summary>
    private const float AskAnywayDelay = 20;

    private BotController _botController;
    private DialogController _dialogController;
    private FaderModel _faderModel;
    private MenuModel _menuModel;
    private PlacementModel _placementModel;
    private PlayerRig _playerRig;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private SolarPlacementView _solarSystem;
    private Coroutine _question;
    private bool _hasAsked;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _menuModel = App.Get<MenuModel>();
        _placementModel = App.Get<PlacementModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += OnStateChanged;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= OnStateChanged;
    }

    private void OnStateChanged(PlayerState state)
    {
        if (state == PlayerState.Placing)
        {
            _placementModel.StartPlacing();
            _hasAsked = false;
            AskAfter(AskAnywayDelay);
        }
        else
            StopAsking();

        switch (state)
        {
            case PlayerState.Placing when _solarSystem == null || !_solarSystem.HasRisen:
                Prepare();
                _solarSystem.Rise();
                _placementModel.Light = _solarSystem.transform;
                break;
            case PlayerState.Placing:
                _solarSystem.StartPlacing();
                break;
            case PlayerState.Space when _placementModel.IsBirth:
                _dialogController.WellDone(_placementModel.HasSeenBirth ? null : _placementModel.BornDialog);
                _placementModel.EndBirth();
                break;
            case PlayerState.Space when _solarSystem.IsPlacing:
                _solarSystem.StopPlacing();
                break;
            case PlayerState.Intro when _solarSystem != null:
                _placementModel.ForgetBirth();
                Destroy(_solarSystem.gameObject);
                _solarSystem = null;
                _placementModel.Light = null;
                break;
        }
    }

    /// <summary>
    /// Brings the solar system into the room, still too small to see. That takes a moment, so when the player keeps seeing
    /// their room it is better to do this before the sun rises.
    /// </summary>
    public void Prepare()
    {
        if (_solarSystem != null)
            return;

        var spot = _playerRig.InFront(_placementModel.SpawnDistance, _placementModel.SpawnDrop);
        _solarSystem = Instantiate(_placementModel.SolarSystem, spot.position, spot.rotation);
        _solarSystem.OnHeldChanged += FollowSun;
        _placementModel.Spot = spot.position;
    }

    private void FollowSun()
    {
        // The player already said yes
        if (_playerStateModel.CurrentPlayerState != PlayerState.Placing || _faderModel.IsFading)
            return;

        if (!_solarSystem.IsHeld)
        {
            AskAfter(AskDelay);
            return;
        }

        StopAsking();
        _botController.WithdrawPlace();
        if (_placementModel.HasBeenGrabbed)
            return;

        _placementModel.GrabSolarSystem();
        _dialogController.ExplainPlacement();
    }

    private void AskAfter(float delay)
    {
        StopAsking();
        _question = StartCoroutine(AskIfGood(delay));
    }

    private void StopAsking()
    {
        if (_question != null)
            StopCoroutine(_question);
    }

    /// <summary>After the first time the hand of the robot says enough.</summary>
    private IEnumerator AskIfGood(float delay)
    {
        for (var quiet = 0f; quiet < delay;)
        {
            yield return null;
            if (!_dialogController.IsTalking && !_menuModel.IsOpen && !_faderModel.IsFading)
                quiet += Time.deltaTime;
        }

        _botController.AskAboutPlace(_hasAsked ? null : _placementModel.QuestionDialog);
        _hasAsked = true;
    }

    /// <summary>The sun stays where it is, and the planets are born around it.</summary>
    public void Place()
    {
        StopAsking();
        _solarSystem.StopPlacing();
        _placementModel.BeginBirth();
    }

    /// <summary>All planets are in their place. From now on the player can point at them.</summary>
    public void EndBirth() => _playerStateController.OpenSpace();
}
