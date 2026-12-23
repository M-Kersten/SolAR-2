using UnityEngine;

/// <summary>Hangs a tag on the landmark that the player points at, until the robot asks about it.</summary>
[RequireComponent(typeof(LuggageTag))]
public class LandmarkTagView : MonoBehaviour
{
    private LandmarkModel _landmarkModel;
    private LuggageTag _tag;

    private void Awake()
    {
        _tag = GetComponent<LuggageTag>();
        _landmarkModel = App.Get<LandmarkModel>();

        _landmarkModel.OnPointedAtChanged += UpdateTag;
        _landmarkModel.OnInvitedChanged += UpdateTag;
    }

    private void OnDestroy()
    {
        _landmarkModel.OnPointedAtChanged -= UpdateTag;
        _landmarkModel.OnInvitedChanged -= UpdateTag;
    }

    private void UpdateTag()
    {
        var landmark = _landmarkModel.PointedAt;
        if (landmark != null && landmark != _landmarkModel.Invited)
            _tag.Hang(landmark, () => landmark.TagSpot, landmark.Info);
        else
            _tag.Remove();
    }
}
