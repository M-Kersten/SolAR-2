using UnityEngine;

/// <summary>
/// The photos that somebody takes in a game. A new one first hangs in front of the player. After that it goes to a cord, for
/// example between the wings of who took it. The empty pegs on that show how many there are still to come.
/// </summary>
public class PhotoLineView : MonoBehaviour
{
    private const float CordDuration = .9f;
    private const float FlightDuration = .8f;

    private const float SizeInCamera = .08f;

    /// <summary>In degrees per second, when a photo comes to its peg: its bottom goes on, away from the player, and a bit aside.</summary>
    private static readonly Vector3 HangKnock = new(-110, 0, 35);
    /// <summary>A peg grows while the cord goes past it. As a part of the cord</summary>
    private const float PegPart = .08f;
    private const float BreezeSpeed = 1.3f;

    [SerializeField]
    private LineRenderer _cord;

    [SerializeField, Tooltip("On the tip of a wing, or on something else that can hold a cord")]
    private Transform _start;

    [SerializeField, Tooltip("At the other side")]
    private Transform _end;

    [SerializeField, Tooltip("The middle of the cord hangs here, whatever the wings do, so no photo is in front of a face")]
    private Transform _middle;

    [SerializeField]
    private Transform[] _pegs;

    [SerializeField, Tooltip("In the order of the pegs. They hang from the middle of their upper edge")]
    private Transform[] _photos;

    [SerializeField, Tooltip("Where a photo comes out")]
    private Transform _camera;

    [SerializeField, Tooltip("Where the player looks at a new photo: how far away, how far above their eyes (both in metres), and how many degrees to the right of what is on it")]
    private Vector3 _look = new(.9f, .11f, 5);

    [SerializeField, Tooltip("How large it is there. On the cord it is 1")]
    private float _sizeInFront = .8f;

    [SerializeField, Tooltip("How fast a photo swings on the cord, and how soon that is over. Where there is no air it goes on for longer")]
    private Vector2 _swing = new(8.5f, .26f);

    [SerializeField, Tooltip("In degrees, for a place with wind")]
    private float _breeze;

    [SerializeField]
    private AudioSource _clickSound;

    [SerializeField]
    private AudioSource _paperSound;

    private PlayerRig _playerRig;
    private Flight[] _flights;
    private bool[] _isOnCord;
    private bool[] _hangs;
    private Spring[] _swings;
    private Vector3 _placeInFront;
    private bool _isUsed;
    /// <summary>From 0 to 1: how much of the cord is there.</summary>
    private float _drawn;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _flights = new Flight[_photos.Length];
        _isOnCord = new bool[_photos.Length];
        _hangs = new bool[_photos.Length];
        _swings = new Spring[_photos.Length];
        for (var i = 0; i < _photos.Length; i++)
        {
            _flights[i] = new Flight(_photos[i], FlightDuration);
            _swings[i] = new Spring(_swing.x, _swing.y);
            _photos[i].gameObject.SetActive(false);
        }

        HangCord();
    }

    /// <summary>Shows the cord with its empty pegs, or takes it away.</summary>
    public void Use(bool isUsed) => _isUsed = isUsed;

    /// <summary>Takes a photo, and shows it to the player above the place that is on it.</summary>
    public void Take(int photo, Vector3 place)
    {
        _placeInFront = _playerRig.Toward(place, _look.x, -_look.y, _look.z).position;
        _isOnCord[photo] = _hangs[photo] = false;
        _photos[photo].gameObject.SetActive(true);
        _photos[photo].position = _camera.position;
        _photos[photo].localScale = Vector3.one * SizeInCamera;
        _flights[photo].Begin();
        _clickSound.Play();
        _paperSound.PlayDelayed(_clickSound.clip.length);
    }

    public void HangUp(int photo)
    {
        _isOnCord[photo] = true;
        _flights[photo].Begin();
        _paperSound.Play();
    }

    /// <summary>After the wings have moved.</summary>
    private void LateUpdate()
    {
        _drawn = Mathf.MoveTowards(_drawn, _isUsed ? 1 : 0, Time.deltaTime / CordDuration);
        HangCord();
        for (var i = 0; i < _photos.Length; i++)
        {
            if (!_photos[i].gameObject.activeSelf)
                continue;

            var place = _isOnCord[i] ? _pegs[i].position : _placeInFront;
            _flights[i].Move(place, FacingPlayer(place) * SwingOf(i), _isOnCord[i] ? 1 : _sizeInFront);
        }
    }

    /// <summary>Around its peg.</summary>
    private Quaternion SwingOf(int photo)
    {
        if (_isOnCord[photo] && _flights[photo].IsOver && !_hangs[photo])
        {
            _hangs[photo] = true;
            _swings[photo].Push(HangKnock);
        }

        var breeze = _hangs[photo] ? _breeze * Mathf.Sin(Time.time * BreezeSpeed + photo * 2) : 0;
        return Quaternion.Euler(_swings[photo].Move(Vector3.right * breeze, Time.deltaTime));
    }

    private void HangCord()
    {
        _cord.enabled = _drawn > 0;
        var drawn = Mathf.SmoothStep(0, 1, _drawn);
        var last = _cord.positionCount - 1;
        for (var i = 0; i <= last; i++)
            _cord.SetPosition(i, OnCord(drawn * i / last));

        for (var i = 0; i < _pegs.Length; i++)
        {
            var part = (i + 1f) / (_pegs.Length + 1);
            var place = OnCord(part);
            _pegs[i].gameObject.SetActive(drawn > part);
            _pegs[i].localScale = Vector3.one * Mathf.Clamp01((drawn - part) / PegPart);
            _pegs[i].SetPositionAndRotation(place, FacingPlayer(place));
        }
    }

    /// <param name="part">From 0 to 1, from one wing to the other</param>
    private Vector3 OnCord(float part)
    {
        var start = _start.position;
        var end = _end.position;
        var curve = 4 * part * (1 - part);
        return Vector3.Lerp(start, end, part) + curve * (_middle.position - (start + end) / 2);
    }

    /// <summary>The picture is on the side of Z.</summary>
    private Quaternion FacingPlayer(Vector3 place) => Quaternion.LookRotation(-_playerRig.FlatDirectionTo(place));
}
