using System;
using System.Collections;
using UnityEngine;

/// <summary>
/// What Sputnik tells when it has come down to the player, with the robot as its interpreter. In the middle of it the player goes
/// along to its launch, and hears its question up there. After that they can point at Sputnik to launch the rocket once more.
/// </summary>
public class SputnikStoryView : MonoBehaviour
{
    // In the folder with everything that is only loaded when the player goes there
    private const string Launch = "Places/Earth_Launch";

    /// <summary>In degrees, around Sputnik.</summary>
    private const float RingAngle = 8;
    private const float RingStrength = .75f;
    private const float RingSpeed = 1.6f;

    [SerializeField, Tooltip("Has all lines")]
    private MinigameInfo _game;

    [SerializeField, Tooltip("Before the launch")]
    private StoryLine[] _before;

    [SerializeField, Tooltip("After it, when the player is back")]
    private StoryLine[] _after;

    [SerializeField]
    private SkyVisitorView _visitor;

    [SerializeField, Tooltip("The place that this belongs to")]
    private PaintedStopView _here;

    [SerializeField, Tooltip("What the player would see or hear of this place when they are somewhere else")]
    private GameObject[] _scenery;

    [SerializeField, Tooltip("Around Sputnik, for who wants to see the launch once more")]
    private PatientButton _again;

    [SerializeField]
    private DrawnRingView _ring;

    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private StoryReader _story;
    private ResourceRequest _loading;
    private bool _isOffering;
    private float _ringStrength;

    /// <summary>The player wants to see the launch once more.</summary>
    public event Action OnAskedAgain;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _story = new StoryReader(_game, _visitor.Voice);
        _again.GetComponent<PropButton>().ShowsHolding = true;
        _again.OnChosen += AskAgain;
    }

    private void Update()
    {
        _ringStrength = Mathf.MoveTowards(_ringStrength, _isOffering && !_menuModel.IsOpen ? 1 : 0, Time.deltaTime * RingSpeed);
        if (_ringStrength > 0)
            _ring.Show(_again.transform.position, RingAngle, RingStrength * _ringStrength, _ringStrength, _again.Progress);
        else
            _ring.Hide();
    }

    /// <summary>Sputnik is here, and says where it comes from.</summary>
    public IEnumerator Begin()
    {
        _minigameController.SetTellingStory(true);
        // It takes a while to load, and until then there is a story to listen to
        _loading = Resources.LoadAsync<LaunchView>(Launch);
        yield return _story.Tell(_visitor.Guest, _before);
    }

    /// <summary>To the night that it left, and back.</summary>
    /// <param name="onHidden">The player sees nothing but clouds on the way back, so everything can be as it was</param>
    /// <param name="isAgain">Only the launch itself</param>
    public IEnumerator Watch(Action onHidden, bool isAgain)
    {
        Withdraw();
        _minigameController.SetTellingStory(true);
        _visitor.Leave();
        var deck = GetComponentInParent<SailingDeckView>();
        _loading ??= Resources.LoadAsync<LaunchView>(Launch);
        yield return _loading;
        var launch = Instantiate((LaunchView)_loading.asset, deck.transform, false);
        yield return launch.Play(deck, () => ShowScenery(false), isAgain);

        yield return deck.GoAround(_here, Vector3.down);
        ShowScenery(true);
        Destroy(launch.gameObject);
        _loading = null;
        onHidden();
        _minigameController.Begin(_game);
        _minigameController.MoveRobot(_game.RobotAngle);
        // Its pictures are only free at the end of the frame
        yield return null;
        Resources.UnloadUnusedAssets();
        yield return deck.ComeAround(Vector3.down);
    }

    /// <summary>It comes down once more, to say goodbye.</summary>
    /// <param name="isAgain">It did that already, so it only comes down</param>
    public IEnumerator End(bool isAgain)
    {
        yield return _visitor.Arrive(transform.rotation * Quaternion.Euler(-48, 14, 0) * Vector3.forward, () => { });
        if (isAgain)
            yield break;

        yield return _story.Tell(_visitor.Guest, _after);
        _visitor.Guest.Relax();
    }

    /// <summary>From now on the player can point at Sputnik.</summary>
    public void Offer()
    {
        _isOffering = true;
        _again.Offer(true);
    }

    public void Withdraw()
    {
        _isOffering = false;
        _again.Withdraw();
    }

    private void AskAgain()
    {
        _isOffering = false;
        OnAskedAgain?.Invoke();
    }

    /// <summary>Not this object itself: it goes on with the story.</summary>
    private void ShowScenery(bool isVisible)
    {
        foreach (var part in _scenery)
            part.SetActive(isVisible);
    }
}
