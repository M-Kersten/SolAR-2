using System.Collections;

/// <summary>
/// The rover Curiosity, who has been alone on Mars since 2012. From far away the player sees it at work. It looks up when
/// they point at it, waves when they arrive, and is sad when they leave.
/// </summary>
public class CuriosityView : CharacterView
{
    private LandmarkModel _landmarkModel;
    private LandmarkView _landmark;
    private bool _isNoticed;
    private bool _isVisited;

    protected override void Awake()
    {
        base.Awake();
        _landmarkModel = App.Get<LandmarkModel>();
        _landmark = GetComponentInParent<LandmarkView>();

        _landmarkModel.OnPointedAtChanged += UpdateNoticed;
        _landmarkModel.OnInvitedChanged += UpdateNoticed;
        _landmarkModel.OnArrived += UpdateVisited;
    }

    private void Start()
    {
        Begin(Script.StoriesOf("Alone")[0][0].Mood);
        Tell(Repeat("Alone"));
    }

    private void OnDestroy()
    {
        _landmarkModel.OnPointedAtChanged -= UpdateNoticed;
        _landmarkModel.OnInvitedChanged -= UpdateNoticed;
        _landmarkModel.OnArrived -= UpdateVisited;
    }

    private void UpdateNoticed()
    {
        var isNoticed = _landmarkModel.PointedAt == _landmark || _landmarkModel.Invited == _landmark;
        if (isNoticed == _isNoticed || _isVisited)
            return;

        _isNoticed = isNoticed;
        // Somebody points at it! Or they point at something else after all, or say no to the robot
        Tell(isNoticed ? PlayOnce("LookUp") : PlayThen("Hope", "Alone"));
    }

    private void UpdateVisited()
    {
        var wasVisited = _isVisited;
        _isVisited = _landmarkModel.Current == _landmark;
        _isNoticed = false;
        if (_isVisited)
            Tell(PlayThen("Welcome", "Stay"));
        else if (wasVisited)
            Tell(PlayThen("Goodbye", "Alone"));
    }

    private IEnumerator PlayOnce(string story) => Play(Script.StoriesOf(story)[0]);

    private IEnumerator PlayThen(string story, string afterwards)
    {
        yield return PlayOnce(story);
        yield return Repeat(afterwards);
    }

    private IEnumerator Repeat(string story)
    {
        while (true)
            yield return PlayOnce(story);
    }
}
