using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Leads the player past the planets: in space the guide says which one is next. The demo also goes home after the last one,
/// and then everything is as new for the next player.
/// </summary>
public class TourController : MonoBehaviour
{
    /// <summary>Time to look around before the guide says where to go.</summary>
    private const float CallDelay = 1;
    /// <summary>In seconds. When nobody wore the headset for so long, the next one is a new player.</summary>
    private const float HandOverTime = 60;

    private DialogController _dialogController;
    private FaderModel _faderModel;
    private KioskController _kioskController;
    private KioskModel _kioskModel;
    private MenuController _menuController;
    private MenuModel _menuModel;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;
    private BotModel _botModel;
    private DateTime? _takenOff;
    /// <summary>What the guide has already told since the player took this passport.</summary>
    private readonly HashSet<DialogItem> _told = new();

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _kioskController = App.Get<KioskController>();
        _kioskModel = App.Get<KioskModel>();
        _menuController = App.Get<MenuController>();
        _menuModel = App.Get<MenuModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _playerStateModel.OnStateChanged += FollowPlayer;
        _passportModel.OnTaken += MeetNewPlayer;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= FollowPlayer;
        _passportModel.OnTaken -= MeetNewPlayer;
    }

    private void OnApplicationPause(bool isPaused)
    {
        if (isPaused)
            _takenOff = DateTime.UtcNow;
        else if (_takenOff is { } moment && _tourModel.IsDemo && (DateTime.UtcNow - moment).TotalSeconds > HandOverTime)
            _kioskController.StartOver();
    }

    private void FollowPlayer(PlayerState state)
    {
        StopAllCoroutines();
        if (!_tourModel.IsDemo)
        {
            if (state == PlayerState.Space)
                StartCoroutine(NameNextStop());
            return;
        }

        if (state == PlayerState.Space)
            StartCoroutine(LeadThroughSpace());
        else if (state == PlayerState.Intro)
            StartCoroutine(ReceiveAtKiosk());
    }

    private bool IsBusy => _faderModel.IsFading || _menuModel.IsOpen || _planetModel.Visited != null;

    private IEnumerator WaitForAttention()
    {
        for (var free = 0f; free < CallDelay; free += Time.deltaTime)
        {
            if (IsBusy)
                free = 0;
            yield return null;
        }
    }

    private IEnumerator LeadThroughSpace()
    {
        yield return WaitForAttention();
        // The player was already on the way to another planet when it had to open by itself
        while (_passportModel.Waiting != null)
        {
            _menuController.OpenPause();
            yield return WaitForAttention();
        }

        if (_tourModel.IsFinished)
        {
            _dialogController.Talk(_tourModel.HomeDialog);
            yield return new WaitForSeconds(_tourModel.HomeDialog.Duration);
            yield return WaitForAttention();
            _playerStateController.BackToMainMenu();
            yield break;
        }

        // The guide may still say something about the planets that were just born
        yield return new WaitWhile(() => _dialogController.IsTalking);
        // When the player doesn't find it, the help goes on from here
        _dialogController.Talk(_tourModel.NextStop.CallDialog);
    }

    private IEnumerator NameNextStop()
    {
        // A new stamp and the other explanations come first
        yield return WaitForSilence();
        var next = _tourModel.NextStop;
        if (next == null)
        {
            TellOnce(_botModel.Guide.AllVisitedDialog);
            yield break;
        }

        foreach (var dialog in next.OnTheWay)
            if (TellOnce(dialog))
                yield return WaitForSilence();
        _dialogController.Talk(next.CallDialog);
    }

    private IEnumerator WaitForSilence()
    {
        do
        {
            yield return WaitForAttention();
            yield return new WaitWhile(() => _passportModel.Waiting != null || _dialogController.IsTalking);
        }
        while (IsBusy);
    }

    private bool TellOnce(DialogItem dialog)
    {
        if (!_told.Add(dialog))
            return false;

        _dialogController.Talk(dialog);
        return true;
    }

    private IEnumerator ReceiveAtKiosk()
    {
        // The last trip comes in the passport in the same frame
        yield return null;
        if (_kioskModel.IsGuideThere)
        {
            if (!_tourModel.IsFinished)
                yield break;

            _kioskController.SayFarewell();
            yield return new WaitWhile(() => _kioskModel.IsGuideThere);
        }

        _passportModel.Clear();
    }

    /// <summary>Maybe it is somebody else, who has not heard any of it.</summary>
    private void MeetNewPlayer()
    {
        _told.Clear();
        _dialogController.MeetNewPlayer();
    }
}
