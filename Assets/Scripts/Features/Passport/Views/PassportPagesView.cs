using System;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The pad of paper in the passport: first the story, on a planet the map of that planet, and then the trips. The player turns
/// a page by pressing a lower corner, or goes from a stop in the story to the page of that trip. A photo on such a page opens
/// the lesson about it. There are three sheets: the page on the pad, the page that turns, and the page that hangs behind the case.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class PassportPagesView : MonoBehaviour
{
    private const float CurlDuration = .14f;
    private const float TurnDuration = .6f;
    /// <summary>A sheet hardly moves in the first part of its turn, and the player has to see at once that the press worked.</summary>
    private const float HeadStart = .1f;
    /// <summary>A hand lifts the page, and past the top it falls. How much of that.</summary>
    private const float TurnFalls = .45f;
    // A hand takes the page by its loose end, so that comes up first, and it lands last. In metres, and as parts of the turn
    private const float GrabHeight = .024f;
    private const float GrabbedAt = .22f;
    private const float LooseAt = .7f;
    // The page below a page that goes up comes along a little, and a page that falls on the pad blows up the one below.
    // In metres and seconds
    private const float Suction = .0045f;
    private const float SuctionDuration = .3f;
    /// <summary>The page that turns is well above it then.</summary>
    private const float SuctionDelay = .18f;
    private const float WindDuration = .26f;
    private const float Wind = .006f;
    /// <summary>Of the page that turns, above the pad.</summary>
    private const float PaperThickness = .0004f;
    private const float WetDuration = .59f;
    private const float DryDuration = .7f;
    private const float CircleDuration = .6f;
    private const float PointDuration = .16f;
    /// <summary>Around the portrait of a stop, in millimetres.</summary>
    private static readonly Vector2 StopCircle = new(12.4f, 12.4f);

    [SerializeField]
    private StoryPrints _story;

    [SerializeField]
    private MapPrints _map;

    [SerializeField]
    private PassportPrints _prints;

    [SerializeField]
    private PaperSheet _lying;

    [SerializeField]
    private PaperSheet _turning;

    [SerializeField]
    private PaperSheet _hanging;

    [SerializeField]
    private PropButton _backCorner;

    [SerializeField]
    private PropButton _nextCorner;

    [SerializeField, Tooltip("The stops in the story, from the first to the last one")]
    private PropButton[] _stops;

    [SerializeField, Tooltip("On the page on the pad")]
    private PassportPhoto _photo;

    [SerializeField]
    private PassportPhoto _turningPhoto;

    [SerializeField, Tooltip("On the photo. Only there when the guide can tell more about the trip")]
    private PropButton _photoTarget;

    [SerializeField]
    private AudioClip _cornerSound;

    [SerializeField]
    private AudioClip _pageSound;

    private AudioSource _audioSource;
    private MenuController _menuController;
    private PassportModel _passportModel;
    private Tween _curling;
    private Tween _turn;
    private Tween _drying;
    private Tween _circling;
    private Tween _fluttering;
    private int _page;
    private float _curl;
    private float _lift;
    private float _circle;
    /// <summary>The stop that the player points at, or -1.</summary>
    private int _stop = -1;
    /// <summary>The photo of the new trip still has to come.</summary>
    private bool _isPhotoDue;
    private bool _isAsking;
    /// <summary>The corner that is up, -1 for the left and 1 for the right one.</summary>
    private int _curledSide = 1;
    private bool _isEnabled;
    private bool _isCoverOpen;

    private int FirstTrip => _map.IsPrinted ? 2 : 1;
    /// <summary>The page of a trip hangs there with its new stamp.</summary>
    public event Action OnStampDry;

    /// <summary>On the page on the pad.</summary>
    public PassportPhoto Photo => _photo;

    private int LastPage => FirstTrip + _passportModel.Trips.Length - 1;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _menuController = App.Get<MenuController>();
        _passportModel = App.Get<PassportModel>();
        _story.OnPrinted += Refresh;
        _map.OnPrinted += Refresh;
        _prints.OnPrinted += Refresh;
        _backCorner.OnPointedAtChanged += isPointedAt => PointAt(-1, isPointedAt);
        _nextCorner.OnPointedAtChanged += isPointedAt => PointAt(1, isPointedAt);
        _backCorner.OnPressed += () => TurnTo(_page - 1);
        _nextCorner.OnPressed += () => TurnTo(_page + 1);
        _photoTarget.OnPointedAtChanged += PointAtPhoto;
        _photoTarget.OnPressed += OpenLesson;
        for (var i = 0; i < _stops.Length; i++)
        {
            var stop = i;
            _stops[i].OnPointedAtChanged += isPointedAt => PointAtStop(stop, isPointedAt);
            _stops[i].OnPressed += () => TurnTo(PageOf(stop));
        }
    }

    private void Start()
    {
        _hanging.Bend(1);
        _turning.Above = PaperThickness;
        _turning.gameObject.SetActive(false);
    }

    private void OnDestroy()
    {
        _story.OnPrinted -= Refresh;
        _map.OnPrinted -= Refresh;
        _prints.OnPrinted -= Refresh;
    }

    /// <summary>Whether the player can turn the pages.</summary>
    public void SetEnabled(bool isEnabled)
    {
        _isEnabled = isEnabled;
        UpdateCorners();
    }

    /// <summary>The page behind the case would hang over the emblem while the cover is closed.</summary>
    public void SetCoverOpen(bool isOpen)
    {
        _isCoverOpen = isOpen;
        UpdateHanging();
    }

    /// <param name="ahead">Where the top of the map points</param>
    public void OpenAtStory(Vector3 ahead)
    {
        _map.Print(ahead);
        _page = 0;
        Refresh();
    }

    public void OpenAt(PassportTrip trip)
    {
        _page = FirstTrip + Array.IndexOf(_passportModel.Trips, trip);
        _isPhotoDue = true;
        Refresh();
    }

    /// <summary>What still moves is at its end at once.</summary>
    public void Settle()
    {
        _turn.Kill(true);
        _drying.Kill(true);
        _circling.Kill(true);
        _curling.Kill();
        _fluttering.Kill();
        _lift = 0;
        Curl(0);
        _stop = -1;
        DrawCircle(0);
        _photo.IsPointedAt = false;
        _isAsking = false;
        if (!_isPhotoDue)
            return;

        _isPhotoDue = false;
        Refresh();
    }

    /// <summary>The guide's stamp hits the page. The ink dries, and what the player learned appears.</summary>
    public void Stamp(PassportTrip trip)
    {
        _lying.Stamp(trip.Stamp, trip.StampAngle, true);
        _drying = DOTween.Sequence()
            .AppendInterval(WetDuration)
            .Append(_lying.Dry(_prints.PlaceOf(trip), DryDuration))
            .OnComplete(FinishDrying)
            .SetLink(gameObject);
    }

    private void FinishDrying()
    {
        _drying = null;
        Refresh();
        OnStampDry?.Invoke();
    }

    /// <summary>The photo of the new trip is there at once.</summary>
    public void ShowPhoto()
    {
        PutPhoto();
        _photo.Appear();
    }

    /// <summary>The guide brings the photo of the new trip.</summary>
    public YieldInstruction HangPhoto(Vector3 backpack)
    {
        PutPhoto();
        return _photo.BringFrom(backpack).WaitForCompletion();
    }

    private void PutPhoto()
    {
        _isPhotoDue = false;
        _audioSource.PlayOneShot(_cornerSound);
        Refresh();
    }

    /// <summary>The guide draws a circle around the sign below the photo, and from now on the player can press it.</summary>
    public void AskForLesson()
    {
        _isAsking = true;
        UpdateCorners();
        UpdatePhoto();
        _lying.PutCircle(PassportPhoto.Ring.Middle, PassportPhoto.Ring.Radius);
        Circle(1, CircleDuration);
    }

    public void OpenLesson() => _menuController.OpenLesson(_passportModel.LessonOf(TripOn(_page)));

    private void Refresh()
    {
        Print(_lying, _page);
        PrintPhoto(_photo, _page);
        if (_page > 0)
            Print(_hanging, _page - 1);
        // A new print has no circle any more
        _lying.DrawCircle(_circle);

        UpdateHanging();
        UpdateCorners();
    }

    private void Print(PaperSheet sheet, int page)
    {
        if (page == 0)
        {
            sheet.Show(_story.Sheet, _story.Place);
            return;
        }

        if (page < FirstTrip)
        {
            sheet.Show(_map.Sheet, _map.Place);
            return;
        }

        var trip = TripOn(page);
        var isWaiting = trip == _passportModel.Waiting;
        sheet.Show(_prints.Sheet, isWaiting ? _prints.PlaceWithoutStamp() : _prints.PlaceOf(trip));
        if (!isWaiting && _passportModel.HasMade(trip))
            sheet.Stamp(trip.Stamp, trip.StampAngle, false);
    }

    /// <summary>After the page, because it lies on it.</summary>
    private void PrintPhoto(PassportPhoto photo, int page)
    {
        var trip = TripOn(page);
        var isDue = _isPhotoDue && page == _page;
        if (trip == null || isDue || trip == _passportModel.Waiting || !_passportModel.HasMade(trip))
        {
            photo.Hide();
            return;
        }

        var lesson = _passportModel.LessonOf(trip);
        // The first time the guide points it out himself
        var isNew = lesson != null && !_passportModel.HasOpened(lesson) && !_passportModel.IsFirstLesson;
        photo.Show(_prints.Sheet, _prints.PhotoOf(trip), lesson != null, isNew);
    }

    /// <summary>Null on the story and on the map.</summary>
    private PassportTrip TripOn(int page) => page < FirstTrip ? null : _passportModel.Trips[page - FirstTrip];

    /// <summary>The page of the trip to this stop in the story, or -1.</summary>
    private int PageOf(int stop)
    {
        var planet = _passportModel.Info.Friends[stop].Planet;
        var trip = Array.FindIndex(_passportModel.Trips, trip => trip.Planets.Contains(planet));
        return trip < 0 ? -1 : FirstTrip + trip;
    }

    /// <summary>Somebody at that stop has answered, so there is something to see on its page.</summary>
    private bool CanOpen(int stop) => _passportModel.HasAnswer(_passportModel.Info.Friends[stop].Planet.Name) && PageOf(stop) >= 0;

    private void UpdateHanging() => _hanging.gameObject.SetActive(_isCoverOpen && _page > 0 && !IsTurning);

    private void UpdateCorners()
    {
        var canTurn = _isEnabled && !IsTurning && !_drying.IsActive();
        _backCorner.SetEnabled(canTurn && _page > 0);
        _nextCorner.SetEnabled(canTurn && _page < LastPage);
        var canOpen = _isEnabled || _isAsking;
        var trip = TripOn(_page);
        _photoTarget.SetEnabled(canOpen && !IsTurning && !_isPhotoDue && trip != null && _passportModel.LessonOf(trip) != null);
        for (var i = 0; i < _stops.Length; i++)
            _stops[i].SetEnabled(canTurn && _page == 0 && CanOpen(i));
    }

    private bool IsTurning => _turn.IsActive();

    private void PointAt(int side, bool isPointedAt)
    {
        if (IsTurning)
            return;

        if (isPointedAt)
        {
            _audioSource.PlayOneShot(_cornerSound);
            _curledSide = side;
        }
        else if (side != _curledSide)
        {
            // The other corner is already up
            return;
        }

        _curling.Kill();
        _curling = DOVirtual.Float(_curl, isPointedAt ? 1 : 0, CurlDuration, Curl).SetEase(Ease.OutCubic).SetLink(gameObject);
    }

    private void PointAtPhoto(bool isPointedAt)
    {
        if (isPointedAt)
            _audioSource.PlayOneShot(_cornerSound);
        _photo.IsPointedAt = isPointedAt;
        UpdatePhoto();
    }

    /// <summary>The sign holds still under the finger.</summary>
    private void UpdatePhoto() => _photo.IsAsking = _isAsking && !_photo.IsPointedAt;

    private void PointAtStop(int stop, bool isPointedAt)
    {
        if (IsTurning)
            return;

        if (isPointedAt)
        {
            _audioSource.PlayOneShot(_cornerSound);
            _stop = stop;
            _lying.PutCircle(StoryPage.PlaceOf(stop), StopCircle);
            DrawCircle(0);
            Circle(1, PointDuration);
        }
        else if (stop == _stop)
        {
            // Otherwise the player already points at another one
            _stop = -1;
            Circle(0, PointDuration);
        }
    }

    private void Circle(float drawn, float duration)
    {
        _circling.Kill();
        _circling = DOVirtual.Float(_circle, drawn, duration, DrawCircle).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    private void DrawCircle(float drawn)
    {
        _circle = drawn;
        _lying.DrawCircle(drawn);
    }

    private void Curl(float curl)
    {
        _curl = curl;
        _lying.Bend(0, curl, _curledSide, _lift);
    }

    /// <summary>The wind of the cover, or of a page: the loose end of the page on the pad comes up and falls back.</summary>
    public void Flutter() => Flutter(Wind, WindDuration, 0, 0);

    /// <param name="top">When it is highest, from 0 at the start to 1 at the end</param>
    private void Flutter(float height, float duration, float top, float delay)
    {
        _fluttering.Kill();
        _fluttering = DOVirtual.Float(0, 1, duration, time =>
        {
            var up = time < top ? Mathf.SmoothStep(0, 1, time / top) : 1 - Mathf.Pow((time - top) / (1 - top), 2);
            _lift = height * up;
            Curl(_curl);
        }).SetEase(Ease.Linear).SetDelay(delay).SetLink(gameObject);
    }

    private void TurnTo(int page)
    {
        if (IsTurning || page < 0)
            return;

        var isForward = page > _page;
        var turningPage = isForward ? _page : page;
        var hangingPage = turningPage - 1;
        // The corner that the player points at is already up
        var curl = isForward ? _curl : 0;
        _curling.Kill();
        Curl(0);
        _circling.Kill();
        _stop = -1;
        DrawCircle(0);
        _audioSource.PlayOneShot(_pageSound);

        _turning.gameObject.SetActive(true);
        _turning.Bend(isForward ? 0 : 1, curl, _curledSide);
        Print(_turning, turningPage);
        PrintPhoto(_turningPhoto, turningPage);
        if (isForward)
        {
            Print(_lying, page);
            PrintPhoto(_photo, page);
        }
        if (hangingPage >= 0)
            Print(_hanging, hangingPage);

        if (isForward)
            Flutter(Suction, SuctionDuration, .4f, SuctionDelay);
        var start = isForward ? HeadStart : 1 - HeadStart;
        var end = isForward ? 1 : 0;
        _turn = DOVirtual.Float(0, 1, TurnDuration, time =>
        {
            var turn = Mathf.Lerp(start, end, Mathf.Lerp(time, Mathf.Pow(time, 1.6f), TurnFalls));
            var up = isForward ? time : 1 - time;
            var corner = curl * (1 - Mathf.Clamp01(up / GrabbedAt));
            _turning.Bend(turn, corner, _curledSide, GrabHeight * Grab(up));
        })
            .SetEase(Ease.Linear)
            .OnComplete(() => FinishTurn(page))
            .SetLink(gameObject);
        _hanging.gameObject.SetActive(hangingPage >= 0);
        UpdateCorners();
    }

    /// <summary>How far the hand holds up the loose end, from 0 to 1.</summary>
    /// <param name="time">0 on the pad, 1 behind the case</param>
    private static float Grab(float time)
    {
        return time < GrabbedAt
            ? Mathf.Sin(time / GrabbedAt * Mathf.PI / 2)
            : 1 - Mathf.SmoothStep(0, 1, (time - GrabbedAt) / (LooseAt - GrabbedAt));
    }

    private void FinishTurn(int page)
    {
        _turn = null;
        _page = page;
        _turning.gameObject.SetActive(false);
        Refresh();
    }
}
