using UnityEngine;
using UnityEngine.UIElements;

/// <summary>
/// What somebody says, for a player who reads along. The words are low in the view of the player, always at the same place
/// and always with the same looks, whoever talks. Above them is the name of who that is, and an arrow shows where they are
/// when the player doesn't see them.
/// </summary>
[RequireComponent(typeof(WorldPanel))]
public class SpokenWordsView : MonoBehaviour
{
    // In metres. When something is in the way the words come closer, and get smaller, so they always look as large
    private const float Distance = .95f;
    private const float ShortestDistance = .5f;
    private const float ApproachSpeed = 1.2f;
    // From the middle of who talks to the words in front of them
    private const float InFrontOfSpeaker = .13f;
    private const float FreeRadius = .08f;

    /// <summary>
    /// Half of the longest words, to the side and up, for every metre that they are away. When what the player holds up comes
    /// in here, it would be in front of the letters.
    /// </summary>
    private static readonly Vector2 HeldReach = new(.29f, .1f);
    private const float InFrontOfHeld = .05f;
    /// <summary>It looks at so many places along what the player holds up.</summary>
    private const int HeldSteps = 16;

    // All angles are in degrees, and go down
    private const float BelowGaze = 16.5f;
    private const float Highest = -50;
    private const float Lowest = 60;
    // Above what the player uses or looks at: the guide on the counter, the pages of the passport and the poster of a planet
    private const float LowestAtKiosk = -3;
    private const float LowestAboveMenu = 1.5f;
    private const float LowestAbovePoster = -16.5f;

    // The words stay where they are until the player clearly looks somewhere else. Then they come along
    private static readonly Vector2 Calm = new(9, 6);
    private const float FollowTime = .32f;
    private const float ArrivedAngle = .6f;
    /// <summary>Further to the side the player doesn't see who talks.</summary>
    private const float SeenAngle = 34;
    // From the middle of the words to the mouth of who talks: closer than this they would be in front of their face
    private const float BesideFace = 13;
    private const float BelowFace = 7.5f;
    /// <summary>From the middle of the longest words to what the player uses: beside it, and below it.</summary>
    private static readonly Vector2 ClearOfEdge = new(17, 6.5f);
    /// <summary>They are on its right side, until the player looks this far past its middle on the left.</summary>
    private const float LooksLeft = 8;

    // In characters
    private const int LongestSingleLine = 33;
    /// <summary>A break after a comma or a full stop may be this much further from the middle, as a part of the whole.</summary>
    private const float BreakAfterPause = .16f;
    private const string Pauses = ".,!?:";
    private const string ShownArrowClass = "words__arrow--shown";

    [SerializeField, Tooltip("Of the robot that flies along")]
    private Mouth _robot;

    private WorldPanel _panel;
    private Label _name;
    private Label _text;
    private VisualElement _leftArrow;
    private VisualElement _rightArrow;
    private BotModel _botModel;
    private DialogModel _dialogModel;
    private FaderModel _faderModel;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private MinigameModel _minigameModel;
    private PassportModel _passportModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;

    private Mouth _speaker;
    /// <summary>The last one who talked and is not the robot: in a game the player is with them. Null until then.</summary>
    private Mouth _guest;
    private float _until;
    /// <summary>Where the player was when somebody said this. As soon as they are somewhere else it doesn't matter any more.</summary>
    private (PlayerState, MenuScreen, PlanetView) _situation;
    /// <summary>Where the words are, seen by the player: to the right and down.</summary>
    private Vector2 _angles;
    private Vector2 _speed;
    private float _distance;
    private bool _isFollowing;

    private void Awake()
    {
        _panel = GetComponent<WorldPanel>();
        _name = _panel.Find<Label>("name");
        _text = _panel.Find<Label>("text");
        _leftArrow = _panel.Find<VisualElement>("left");
        _rightArrow = _panel.Find<VisualElement>("right");
        _botModel = App.Get<BotModel>();
        _dialogModel = App.Get<DialogModel>();
        _faderModel = App.Get<FaderModel>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _minigameModel = App.Get<MinigameModel>();
        _passportModel = App.Get<PassportModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _dialogModel.OnTalk += Show;
        _dialogModel.OnFellSilent += Hide;
    }

    private void OnDestroy()
    {
        _dialogModel.OnTalk -= Show;
        _dialogModel.OnFellSilent -= Hide;
    }

    /// <summary>How far the player has to turn to see who talks, in degrees. Below 0 is to the left.</summary>
    private float SideOfSpeaker =>
        Vector3.SignedAngle(_playerRig.FlatForward, _playerRig.FlatDirectionTo(_speaker.transform.position), Vector3.up);

    private (PlayerState, MenuScreen, PlanetView) Situation =>
        (_playerStateModel.CurrentPlayerState, _menuModel.CurrentScreen, _planetModel.Visited);

    private void Show(DialogItem dialog)
    {
        if (dialog.Text.Length == 0)
        {
            Hide();
            return;
        }

        _speaker = _dialogModel.Speaker != null ? _dialogModel.Speaker : _robot;
        if (_speaker != _robot)
            _guest = _speaker;
        _name.text = Translation.Of(_speaker.Name);
        _name.style.color = _speaker.Ink;
        _leftArrow.style.unityBackgroundImageTintColor = _speaker.Ink;
        _rightArrow.style.unityBackgroundImageTintColor = _speaker.Ink;
        _text.text = InTwoLines(dialog.Words);
        _situation = Situation;
        _until = Time.time + dialog.ShowDuration;
    }

    private void Hide() => _until = 0;

    /// <summary>
    /// Two lines that are about as long, and rather a break where the speaker breathes too. Breaks in the text itself don't
    /// count. A line that is too wide would get another break by itself, often with one word alone on the third line.
    /// </summary>
    private string InTwoLines(string text)
    {
        text = text.Replace('\n', ' ');
        if (text.Length <= LongestSingleLine)
            return text;

        var best = 0;
        var smallestCost = float.MaxValue;
        for (var i = text.IndexOf(' '); i > 0; i = text.IndexOf(' ', i + 1))
        {
            var cost = Mathf.Abs(i - text.Length / 2f);
            if (Pauses.Contains(text[i - 1]))
                cost -= text.Length * BreakAfterPause;
            // More than any other break costs, so only when nothing fits
            if (cost < smallestCost && !(Fits(text[..i]) && Fits(text[(i + 1)..])))
                cost += text.Length;
            if (cost >= smallestCost)
                continue;

            smallestCost = cost;
            best = i;
        }

        return best == 0 ? text : $"{text[..best]}\n{text[(best + 1)..]}";
    }

    private bool Fits(string line)
    {
        var width = _text.MeasureTextSize(line, 0, VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined).x;
        return width <= _text.parent.resolvedStyle.maxWidth.value;
    }

    /// <summary>After the player and the robot have moved.</summary>
    private void LateUpdate()
    {
        // Who talks can also leave with the place where they are
        var isVisible = Time.time < _until && _speaker != null && Situation == _situation && !_faderModel.IsFading;
        if (isVisible)
        {
            Follow(!_panel.IsVisible);
            PointAtSpeaker();
        }

        _panel.SetVisible(isVisible);
    }

    private void Follow(bool isNew)
    {
        var eyes = _playerRig.Camera.transform;
        var gaze = eyes.eulerAngles;
        var goal = new Vector2(gaze.y, Mathf.Clamp(Mathf.DeltaAngle(0, gaze.x) + BelowGaze, Highest, LowestHere()));
        goal = ClearOfUsed(goal, eyes.position);
        if (_minigameModel.Current != null)
        {
            goal.y = ClearOfFace(_robot, goal, eyes.position);
            goal.y = ClearOfFace(_guest, goal, eyes.position);
        }

        var offset = Between(_angles, goal);
        var isInTheWay = Between(_angles, ClearOfUsed(_angles, eyes.position)).magnitude > ArrivedAngle;
        if (isNew)
        {
            _angles = goal;
            _speed = Vector2.zero;
            _isFollowing = false;
        }
        else if (isInTheWay || Mathf.Abs(offset.x) > Calm.x || Mathf.Abs(offset.y) > Calm.y)
            _isFollowing = true;

        if (_isFollowing)
        {
            _angles.x = Mathf.SmoothDampAngle(_angles.x, goal.x, ref _speed.x, FollowTime);
            _angles.y = Mathf.SmoothDamp(_angles.y, goal.y, ref _speed.y, FollowTime);
            _isFollowing = offset.magnitude > ArrivedAngle;
        }

        var direction = Quaternion.Euler(_angles.y, _angles.x, 0) * Vector3.forward;
        var free = FreeDistance(direction);
        _distance = isNew ? free : Mathf.MoveTowards(_distance, free, ApproachSpeed * Time.deltaTime);
        transform.SetPositionAndRotation(eyes.position + direction * _distance, Quaternion.LookRotation(direction));
        transform.localScale = Vector3.one * (_distance / Distance);
    }

    /// <summary>What the player uses right now can be low in their view too. Then the words stay above it.</summary>
    private float LowestHere()
    {
        // Beside the kiosk there is nobody to hang in front of, and what they talk about can be low
        if (_playerStateModel.CurrentPlayerState == PlayerState.Intro)
            return Mathf.Abs(SideOfSpeaker) < SeenAngle ? LowestAtKiosk : Lowest;
        if (_planetModel.Visited != null)
            return LowestAbovePoster;
        if (_menuModel.IsOpen || _passportModel.IsWriting)
            return LowestAboveMenu;
        // The player looks at the hand that the robot holds out, and not at what is in front of them
        if (_minigameModel.Current == null || _landmarkModel.Invited != null || _botModel.IsFlightOffered
            || _botModel.IsHandAsked && !_botModel.IsHoldingHands || _botModel.Thing != null)
            return Lowest;

        return _minigameModel.Current.LowestWords;
    }

    private static Vector2 Between(Vector2 from, Vector2 to) => new(Mathf.DeltaAngle(from.x, to.x), to.y - from.y);

    /// <summary>
    /// The player has to see what they use, so the words hang beside something tall, and below everything else. At the kiosk they
    /// hang above it.
    /// </summary>
    private Vector2 ClearOfUsed(Vector2 angles, Vector3 eyes)
    {
        if (_playerRig.InUse is not { } used)
            return angles;

        var toUsed = used.Middle - eyes;
        var turn = Quaternion.LookRotation(toUsed).eulerAngles;
        var middle = new Vector2(turn.y, Mathf.DeltaAngle(0, turn.x));
        var half = new Vector2(Mathf.Atan2(used.Size.x / 2, toUsed.magnitude), Mathf.Atan2(used.Size.y / 2, toUsed.magnitude));
        var free = half * Mathf.Rad2Deg + ClearOfEdge;
        var side = Between(middle, angles);
        if (Mathf.Abs(side.x) > free.x)
            return angles;

        if (used.Size.y <= used.Size.x)
        {
            // Below the keys of the question at the kiosk is the guide, so there the question is above its answers
            var isAbove = _playerStateModel.CurrentPlayerState == PlayerState.Intro;
            return Mathf.Abs(side.y) > free.y ? angles : new Vector2(angles.x, middle.y + (isAbove ? -free.y : free.y));
        }

        // Once they are on the left, they stay there until the player looks at the other half
        var isOnLeft = Between(middle, _angles).x < 0;
        return new Vector2(middle.x + (side.x < (isOnLeft ? 0 : -LooksLeft) ? -free.x : free.x), angles.y);
    }

    /// <summary>
    /// In a game the words can end up on somebody who sits behind what the player uses. Rather a bit lower than on their face.
    /// </summary>
    private static float ClearOfFace(Mouth somebody, Vector2 angles, Vector3 eyes)
    {
        // Nobody else talked yet, or they left
        if (somebody == null || !somebody.isActiveAndEnabled)
            return angles.y;

        var face = Quaternion.LookRotation(somebody.transform.position - eyes).eulerAngles;
        var height = Mathf.DeltaAngle(0, face.x);
        var isOnFace = Mathf.Abs(Mathf.DeltaAngle(angles.x, face.y)) < BesideFace && Mathf.Abs(angles.y - height) < BelowFace;
        return isOnFace ? height + BelowFace : angles.y;
    }

    /// <summary>In front of who talks, of the robot, and of everything else that is there.</summary>
    private float FreeDistance(Vector3 direction)
    {
        var eyes = _playerRig.Camera.transform.position;
        var free = _playerRig.FreeDistance(direction, Distance, FreeRadius, _playerRig.transform);
        free = Mathf.Min(free, DistanceToHeld(eyes, direction) - InFrontOfHeld);
        free = Mathf.Min(free, Vector3.Distance(eyes, _speaker.transform.position) - InFrontOfSpeaker);
        // At the kiosk there is another one, and this one is not there
        if (_playerStateModel.CurrentPlayerState != PlayerState.Intro)
            free = Mathf.Min(free, Vector3.Distance(eyes, _robot.transform.position) - InFrontOfSpeaker);
        return Mathf.Max(ShortestDistance, free);
    }

    /// <summary>To the nearest place where what the player holds up goes through the words.</summary>
    private float DistanceToHeld(Vector3 eyes, Vector3 direction)
    {
        var nearest = float.MaxValue;
        if (_playerRig.HeldUp is not { } held)
            return nearest;

        var toWords = Quaternion.Inverse(Quaternion.LookRotation(direction));
        for (var i = 0; i <= HeldSteps; i++)
        {
            var place = toWords * (Vector3.Lerp(held.From, held.To, (float)i / HeldSteps) - eyes);
            if (place.z > 0 && Mathf.Abs(place.x) < place.z * HeldReach.x && Mathf.Abs(place.y) < place.z * HeldReach.y)
                nearest = Mathf.Min(nearest, place.z);
        }

        return nearest;
    }

    private void PointAtSpeaker()
    {
        var side = SideOfSpeaker;
        _leftArrow.EnableInClassList(ShownArrowClass, side < -SeenAngle);
        _rightArrow.EnableInClassList(ShownArrowClass, side > SeenAngle);
    }
}
