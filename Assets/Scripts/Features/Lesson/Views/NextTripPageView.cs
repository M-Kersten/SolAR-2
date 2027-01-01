using System.Collections;
using UnityEngine;

/// <summary>
/// The page after the end of the journey: it explains what the next trip is. One key goes back to the kiosk. The other one goes on
/// with that trip, but that is not there yet.
/// </summary>
public class NextTripPageView : RolledScreenView
{
    /// <summary>In seconds, between two lines.</summary>
    private const float Pause = .45f;

    [SerializeField, Tooltip("One slide")]
    private LessonInfo _page;

    [SerializeField, Tooltip("What the guide tells about it, one after the other. There are no words in the view: they are on the page")]
    private DialogItem[] _story;

    [SerializeField]
    private MachineKey _kioskKey;

    [SerializeField]
    private MachineKey _continueKey;

    [SerializeField, Tooltip("When the player wants to go on already")]
    private DialogItem _soonDialog;

    protected override MenuScreen Menu => MenuScreen.NextTrip;
    protected override MachineKey[] Keys => new[] { _kioskKey, _continueKey };

    protected override void Start()
    {
        _kioskKey.OnPressed += GoToKiosk;
        _continueKey.OnStuck += TellItComesSoon;
        base.Start();
    }

    protected override void Prepare()
    {
        Prints.Print(_page.Slides, 0);
        _kioskKey.Prepare(true);
        _continueKey.Prepare(false);
    }

    protected override IEnumerator Tell()
    {
        foreach (var line in _story)
        {
            Tell(line.Sound);
            yield return new WaitWhile(() => IsTelling);
            yield return new WaitForSeconds(Pause);
        }
    }

    private void GoToKiosk()
    {
        Push();
        StopTelling();
        FallSilent();
        SetKeysEnabled(false);
        App.Get<PlayerStateController>().BackToMainMenu();
    }

    private void TellItComesSoon()
    {
        Push();
        StopTelling();
        Say(_soonDialog);
    }
}
