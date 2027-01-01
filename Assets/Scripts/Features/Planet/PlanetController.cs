using System.Collections;
using UnityEngine;

public class PlanetController : MonoBehaviour
{
    /// <summary>In seconds. The ticket comes out of the machine in that time.</summary>
    private const float TicketTime = .5f;
    /// <summary>In seconds. When the planet is still not there after this, the player waits for the rest in the dark.</summary>
    private const float LongestWait = 4;

    private DialogController _dialogController;
    private FaderModel _faderModel;
    private PlanetModel _planetModel;
    private PlayerStateController _playerStateController;
    private PlayerStateModel _playerStateModel;
    private TourModel _tourModel;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerStateController = App.Get<PlayerStateController>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _tourModel = App.Get<TourModel>();

        _playerStateModel.OnStateChanged += ForgetPlanets;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= ForgetPlanets;
    }

    private void ForgetPlanets(PlayerState state)
    {
        _planetModel.PointAt(null);
        _planetModel.Visit(null);
    }

    public void PointAt(PlanetView planet)
    {
        _planetModel.PointAt(planet);
    }

    public void StopPointingAt(PlanetView planet)
    {
        // The other hand may already point at the next planet.
        if (_planetModel.PointedAt == planet)
            _planetModel.PointAt(null);
    }

    /// <summary>The robot shows the poster of a planet. Selecting the same planet again lands on it.</summary>
    public void Select(PlanetView planet)
    {
        if (_planetModel.IsDeparting)
            return;

        if (_planetModel.Visited == planet)
        {
            Land();
            return;
        }

        _planetModel.Visit(planet);
        _dialogController.Visit(_planetModel.CurrentPlanetInfo);
    }

    /// <summary>The robot rolls up its poster and comes back.</summary>
    public void Leave()
    {
        if (_planetModel.IsDeparting)
            return;

        _dialogController.FallSilent();
        _planetModel.Visit(null);
    }

    /// <summary>Buys a ticket to the visited planet and leaves, if the player can go there now.</summary>
    public void Land()
    {
        if (_planetModel.IsDeparting || _planetModel.Visited == null || !_tourModel.IsOpen(_planetModel.CurrentPlanetInfo))
            return;

        _planetModel.Depart();
        StartCoroutine(TakeOff(_planetModel.Visited, SayGoodbye(_planetModel.CurrentPlanetInfo.DepartureDialog)));
    }

    /// <summary>Returns the time until the robot leaves. It may finish its sentence while the view turns black.</summary>
    private float SayGoodbye(DialogItem dialog)
    {
        if (dialog == null)
            return TicketTime;

        _dialogController.Talk(dialog);
        return Mathf.Max(TicketTime, dialog.Duration - _faderModel.ToBlack - PlanetModel.LeavingTime);
    }

    private IEnumerator TakeOff(PlanetView planet, float delay)
    {
        yield return new WaitForSeconds(delay);
        if (!IsDepartingFor(planet))
            yield break;

        _planetModel.Leave();
        yield return new WaitForSeconds(PlanetModel.LeavingTime);

        // A place that has to be made in one go stops the picture for a moment. On the way there is something to see
        for (var waited = 0f; waited < LongestWait && _planetModel.Loading is { isDone: false }; waited += Time.deltaTime)
            yield return null;

        if (IsDepartingFor(planet))
            _playerStateController.Land();
    }

    /// <summary>The player may have chosen something else in the menu in the meantime.</summary>
    private bool IsDepartingFor(PlanetView planet) => _planetModel.IsDeparting && _planetModel.Visited == planet;
}
