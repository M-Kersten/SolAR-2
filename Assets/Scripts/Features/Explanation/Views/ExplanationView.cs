using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>
/// Hangs a drawing in the air while somebody explains how something works, and with every line it draws the next step. It is where the
/// player looks, or between there and the robot when he explains it. But never in front of him or of who the player is with, and it
/// stays there until the explanation is over.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class ExplanationView : MonoBehaviour
{
    // In metres. When something is in the way, it comes closer and gets smaller, so it always looks as large
    private const float Distance = 1.75f;
    private const float ShortestDistance = .8f;
    private const float FreeRadius = .3f;

    // In degrees, seen by the player
    private const float AboveEyes = 6;
    private const int TurnStep = 5;
    private const int FurthestTurn = 120;
    /// <summary>A player who sits would rather not turn around. So much counts every degree from where their chair points.</summary>
    private const float FromChair = .3f;
    /// <summary>From the edge of the drawing to the middle of the robot, and of who the player is with.</summary>
    private const float BesideRobot = 9;
    private const float BesideGuest = 15;
    /// <summary>The player would rather see a place where they can go than a drawing in front of it. So many degrees it may be further.</summary>
    private const float InFrontOfPlace = 20;
    private static readonly float HalfWidth = Mathf.Atan2(SketchView.Size.x / 2, Distance) * Mathf.Rad2Deg;

    /// <summary>Somebody further away can be behind the drawing, in metres.</summary>
    private const float NearbyGuest = 6;

    /// <summary>The robot shows where it is. In seconds.</summary>
    private const float PointingDuration = 3;
    // The sound of the pen
    private const float PenVolume = .3f;
    private const float PenFade = .12f;

    [SerializeField, Tooltip("Of the robot that flies along")]
    private Mouth _robot;

    [SerializeField, Tooltip("Of the drawings, to get ready for them")]
    private Material _lineMaterial;

    [SerializeField, Tooltip("The same, for their soft shapes")]
    private Material _washMaterial;

    private AudioSource _pen;
    private BotController _botController;
    private ExplanationModel _explanationModel;
    private PlayerRig _playerRig;
    private SketchView _sketch;
    private (Vector3, Vector2)? _used;

    private void Awake()
    {
        _pen = GetComponent<AudioSource>();
        _botController = App.Get<BotController>();
        _explanationModel = App.Get<ExplanationModel>();
        _playerRig = App.Get<PlayerRig>();
        _explanationModel.OnStarted += Begin;
        _explanationModel.OnNextLine += GoOn;
        _explanationModel.OnEnded += End;
        _playerRig.OnRecentered += Hang;
        StartCoroutine(MakeExample());
    }

    private void OnDestroy()
    {
        _explanationModel.OnStarted -= Begin;
        _explanationModel.OnNextLine -= GoOn;
        _explanationModel.OnEnded -= End;
        _playerRig.OnRecentered -= Hang;
    }

    private void Update()
    {
        var isDrawing = _sketch != null && _sketch.IsDrawing;
        _pen.volume = Mathf.MoveTowards(_pen.volume, isDrawing ? PenVolume : 0, PenVolume * Time.deltaTime / PenFade);
        if (isDrawing && !_pen.isPlaying)
            _pen.Play();
        else if (!isDrawing && _pen.volume <= 0)
            _pen.Stop();
    }

    private void Begin()
    {
        if (_explanationModel.Current.Sketch == null)
            return;

        _sketch = Instantiate(_explanationModel.Current.Sketch, transform);
        Hang();
        _botController.PointAt(_sketch.transform, PointingDuration);
    }

    private void GoOn()
    {
        if (_sketch != null)
            _sketch.GoTo(_explanationModel.Line);
    }

    private void End()
    {
        if (_sketch == null)
            return;

        // This goes to the next place, and it stays where it is until it has faded
        _sketch.transform.SetParent(transform.parent, true);
        _sketch.Leave();
        _sketch = null;
        // Somebody else can have taken that place in the meantime
        if (_playerRig.InUse == _used)
            _playerRig.InUse = null;
    }

    private void Hang()
    {
        if (_sketch == null)
            return;

        var eyes = _playerRig.Camera.transform.position;
        var (direction, distance) = FindPlace();
        var size = distance / Distance;
        transform.SetPositionAndRotation(eyes + direction * distance, Quaternion.LookRotation(direction));
        transform.localScale = Vector3.one * size;

        // What they say hangs below it
        if (_playerRig.InUse != null && _playerRig.InUse != _used)
            return;

        _used = (transform.position, (Vector2)SketchView.Size * size);
        _playerRig.InUse = _used;
    }

    /// <summary>As close as possible to what the player looks at, and rather where nothing is in the way.</summary>
    private (Vector3 Direction, float Distance) FindPlace()
    {
        var gaze = _playerRig.FlatForward;
        // He points at it, so the player looks at him first
        if (_explanationModel.Teller == null)
            gaze = Vector3.Slerp(gaze, _playerRig.FlatDirectionTo(_robot.transform.position), .5f);

        var chair = Vector3.ProjectOnPlane(_playerRig.transform.forward, Vector3.up);
        var directions = Enumerable.Range(-FurthestTurn / TurnStep, 2 * FurthestTurn / TurnStep + 1)
            .Select(step => Quaternion.AngleAxis(step * TurnStep, Vector3.up) * gaze)
            .Where(flat => IsBeside(flat, _robot, BesideRobot) && IsBeside(flat, _explanationModel.Guest, BesideGuest))
            .OrderBy(flat => Vector3.Angle(flat, gaze) + Vector3.Angle(flat, chair) * FromChair
                + (_playerRig.RoomAround(flat) < HalfWidth ? InFrontOfPlace : 0));

        (Vector3, float)? narrow = null;
        foreach (var flat in directions)
        {
            var direction = Quaternion.AngleAxis(-AboveEyes, Vector3.Cross(Vector3.up, flat)) * flat;
            var free = _playerRig.FreeDistance(direction, Distance, FreeRadius);
            if (free >= Distance)
                return (direction, Distance);

            narrow ??= (direction, Mathf.Max(free, ShortestDistance));
        }

        return narrow ?? (gaze, Distance);
    }

    private bool IsBeside(Vector3 direction, Mouth somebody, float room)
    {
        if (somebody == null || !somebody.isActiveAndEnabled)
            return true;

        var place = somebody.transform.position;
        if (Vector3.Distance(place, _playerRig.Camera.transform.position) > NearbyGuest)
            return true;

        return Vector3.Angle(direction, _playerRig.FlatDirectionTo(place)) > HalfWidth + room;
    }

    /// <summary>
    /// The graphics chip gets ready for everything in the scene while the player sees nothing. The drawings are not there yet, so
    /// this one is, and nobody ever sees it.
    /// </summary>
    private IEnumerator MakeExample()
    {
        var example = new GameObject("Example");
        example.SetActive(false);
        example.transform.SetParent(transform, false);
        var pen = new SketchPen(example.transform, _lineMaterial, _washMaterial);
        pen.On(0);
        pen.Ball(Vector3.zero, .1f, SketchPen.Shade);
        pen.Line(Vector3.zero, Vector3.up);
        yield return pen.Finish();
    }
}
