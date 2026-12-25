using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Inputs;

/// <summary>
/// Helps a player who doesn't know what to do. First an arrow points at what they need, and then the guide says it too. A
/// player who goes on by themselves never sees any of this. The demo helps with every step. The full game only shows the way
/// to the next planet.
/// </summary>
public class HelpController : MonoBehaviour
{
    /// <summary>In seconds. Looking takes more work than waiting.</summary>
    private const float LookInterval = .25f;
    /// <summary>When the player can choose, the arrow goes from one to the next.</summary>
    private const float ChoiceDuration = 2.4f;

    private DialogController _dialogController;
    private FaderModel _faderModel;
    private HelpModel _helpModel;
    private KioskModel _kioskModel;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

    private HelpFinder _finder;
    private HelpMoment _moment;
    private HelpLine _line;
    private float _lookAt;
    /// <summary>How long nothing happened, and nobody said anything.</summary>
    private float _waited;
    private float _sayAt;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _helpModel = App.Get<HelpModel>();
        _kioskModel = App.Get<KioskModel>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();
    }

    private void Start() => _finder = new HelpFinder();

    private void Update()
    {
        if (Time.time >= _lookAt)
        {
            _lookAt = Time.time + LookInterval;
            Look();
        }

        if (_line == null || _faderModel.IsFading)
        {
            _helpModel.PointAt(null);
            return;
        }

        if (!_dialogController.IsTalking)
            _waited += Time.deltaTime;

        if (_waited >= _sayAt)
        {
            _sayAt = _waited + _line.RepeatDelay;
            Explain();
        }

        _helpModel.PointAt(_waited >= _line.ArrowDelay ? Choice() : null);
    }

    /// <summary>The player asks for help, so the arrow doesn't wait any longer.</summary>
    public void ShowNow()
    {
        if (_line != null)
            _waited = Mathf.Max(_waited, _line.ArrowDelay);
    }

    private void Look()
    {
        var moment = _finder.Find();
        var isNew = !moment.IsSameAs(_moment);
        _moment = moment;
        if (!isNew)
            return;

        _waited = 0;
        _line = _tourModel.HelpWith(moment.Step);
        _sayAt = _line != null && DialogFor(_line) != null ? _line.DialogDelay : float.PositiveInfinity;
    }

    private HelpTarget? Choice()
    {
        var target = _moment.Targets[(int)((_waited - _line.ArrowDelay) / ChoiceDuration) % _moment.Targets.Count];
        return target.CanBeUsed ? target : null;
    }

    private void Explain()
    {
        var isAtKiosk = _playerStateModel.CurrentPlayerState == PlayerState.Intro;
        _dialogController.Talk(DialogFor(_line), isAtKiosk ? _kioskModel.Guide : null);
    }

    /// <summary>Null when the arrow says enough.</summary>
    private DialogItem DialogFor(HelpLine line)
    {
        if (_moment.About is PlanetInfo planet && _tourModel.StopAt(planet) is { } stop)
        {
            if (line.Step == HelpStep.ChoosePlanet)
                return stop.FindDialog;
            if (line.Step == HelpStep.BackToSpace)
                return stop.LeaveDialog;
        }

        var usesHands = XRInputModalityManager.currentInputMode.Value == XRInputModalityManager.InputMode.TrackedHand;
        return usesHands && line.DialogForHands != null ? line.DialogForHands : line.Dialog;
    }
}
