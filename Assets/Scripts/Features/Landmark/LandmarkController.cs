using DG.Tweening;
using UnityEngine;

/// <summary>
/// Point at a landmark, the robot offers to go there, say yes, and the player stands in front of it. When it is close enough
/// already, the robot only tells who it is.
/// </summary>
public class LandmarkController : MonoBehaviour
{
    /// <summary>A hand that only passes by doesn't mean anything.</summary>
    private const float PointingTime = .7f;

    private DialogController _dialogController;
    private FaderModel _faderModel;
    private LandmarkModel _landmarkModel;
    private PlayerStateModel _playerStateModel;
    private Tween _pointing;

    private bool IsTravelling => _faderModel.IsFading || _landmarkModel.IsSailing;

    private void Awake()
    {
        _dialogController = App.Get<DialogController>();
        _faderModel = App.Get<FaderModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _playerStateModel.OnStateChanged += ForgetLandmarks;
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= ForgetLandmarks;
    }

    private void ForgetLandmarks(PlayerState state)
    {
        _pointing.Kill();
        _landmarkModel.Forget();
    }

    public void PointAt(LandmarkView landmark)
    {
        _landmarkModel.PointAt(landmark);
        _pointing.Kill();
        _pointing = DOVirtual.DelayedCall(PointingTime, () => Invite(landmark)).SetLink(gameObject);
    }

    public void StopPointingAt(LandmarkView landmark)
    {
        // The other hand may already point at the next landmark.
        if (_landmarkModel.PointedAt != landmark)
            return;

        _pointing.Kill();
        _landmarkModel.PointAt(null);
    }

    /// <summary>The robot goes in the direction of the landmark and asks if the player wants to go there.</summary>
    public void Invite(LandmarkView landmark)
    {
        if (IsTravelling || _landmarkModel.Invited == landmark)
            return;

        if (landmark.IsNearby)
        {
            _landmarkModel.Meet(landmark);
            if (!landmark.SpeaksForItself)
                _dialogController.Talk(landmark.Info.WelcomeDialog);
            return;
        }

        _landmarkModel.Invite(landmark);
        _dialogController.Talk(landmark.Info.InvitationDialog);
    }

    /// <summary>The robot comes back, and the player stays where they are.</summary>
    public void Decline()
    {
        if (!IsTravelling)
            _landmarkModel.Invite(null);
    }

    public void Travel()
    {
        var landmark = _landmarkModel.Invited;
        if (landmark == null || IsTravelling)
            return;

        if (landmark.Info.IsPaintedStop)
            _landmarkModel.SetSail(landmark);
        else
            _faderModel.FadeThrough(() => Arrive(landmark));
    }

    /// <summary>The deck is there, but the player only sees clouds.</summary>
    public void ComeNear(LandmarkView sight, LandmarkView[] landmarks) => _landmarkModel.ComeNear(sight, landmarks);

    /// <summary>The clouds open.</summary>
    public void Dock()
    {
        _landmarkModel.Dock();
        _dialogController.Talk(_landmarkModel.Current.Info.WelcomeDialog);
    }

    private void Arrive(LandmarkView landmark)
    {
        _landmarkModel.Arrive(landmark);
        _dialogController.Talk(landmark.Info.WelcomeDialog);
    }
}
