using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// Somebody on a planet who has a story to tell, when there is no game to play with them. The first time that the player
/// points at them they tell what belongs to the journey, and the robot joins in. After that they tell something short, every
/// time that the player points at them.
/// </summary>
public class StorytellerView : MonoBehaviour
{
    [SerializeField, Tooltip("Has all lines. It doesn't need to be a real game")]
    private MinigameInfo _game;

    [SerializeField]
    private LandmarkView _landmark;

    [SerializeField]
    private SpacecraftView _guest;

    [SerializeField, Tooltip("For the sound of somebody who is not here, like Sputnik")]
    private AudioSource _farSound;

    [SerializeField, Tooltip("The first time, one after the other")]
    private StoryPart[] _visit;

    [SerializeField, Tooltip("After that, one every time that the player points at them")]
    private StoryPart[] _shortStories;

    private LandmarkModel _landmarkModel;
    private MinigameController _minigameController;
    private PassportModel _passportModel;
    private StoryReader _story;
    private int _toldShortStories;
    private bool _hasMet;
    private bool _isTelling;

    private void Awake()
    {
        _landmarkModel = App.Get<LandmarkModel>();
        _minigameController = App.Get<MinigameController>();
        _passportModel = App.Get<PassportModel>();
        _story = new StoryReader(_game, _farSound);
        // The lookout deck comes back to a new copy of this place, and then they have already told it
        _hasMet = App.Get<MinigameModel>().IsComplete;

        _landmarkModel.OnMet += Meet;
    }

    /// <summary>The player left in the middle of a short story, and now they are back.</summary>
    private void OnEnable()
    {
        if (!_isTelling)
            return;

        _isTelling = false;
        _guest.Relax();
    }

    /// <summary>They say hello themselves, so the robot doesn't have to tell who they are.</summary>
    private void Start() => _landmark.SpeaksForItself = true;

    private void OnDestroy()
    {
        _landmarkModel.OnMet -= Meet;
    }

    private void Meet(LandmarkView landmark)
    {
        if (landmark == _landmark && !_isTelling)
            StartCoroutine(_hasMet ? TellShortStory() : TellVisit());
    }

    /// <summary>This counts as a game: nobody else asks for attention, and a hand that rests on them starts nothing new.</summary>
    private IEnumerator TellVisit()
    {
        _hasMet = true;
        _minigameController.Begin(_game);
        // The robot still says to point at them
        _minigameController.FallSilent();
        yield return Tell(_visit.Where(IsForPlayer).ToArray());
        _minigameController.End();
    }

    /// <summary>This is not a game: otherwise a hand that rests on them would start one after the other.</summary>
    private IEnumerator TellShortStory()
    {
        var stories = _shortStories.Where(IsForPlayer).ToArray();
        yield return Tell(stories[_toldShortStories++ % stories.Length]);
    }

    private bool IsForPlayer(StoryPart part) => part.OnlyAfter.All(_passportModel.HasVisited);

    private IEnumerator Tell(params StoryPart[] parts)
    {
        _isTelling = true;
        yield return _story.Tell(_guest, parts.SelectMany(part => part.Lines));
        _guest.Relax();
        _isTelling = false;
    }
}
