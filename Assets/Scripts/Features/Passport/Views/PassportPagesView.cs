using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The pad of paper in the passport: first the story, on a planet the map of that planet, and then the trips. The player turns
/// a page by pressing a lower corner. There are three sheets: the page on the pad, the page that turns, and the page that hangs behind
/// the case.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class PassportPagesView : MonoBehaviour
{
    private const float CurlDuration = .14f;
    private const float TurnDuration = .52f;
    private const float WetDuration = .59f;
    private const float DryDuration = .7f;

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

    [SerializeField]
    private AudioClip _cornerSound;

    [SerializeField]
    private AudioClip _pageSound;

    private AudioSource _audioSource;
    private PassportModel _passportModel;
    private Tween _curling;
    private Tween _turn;
    private Tween _drying;
    private int _page;
    private float _curl;
    /// <summary>The corner that is up, -1 for the left and 1 for the right one.</summary>
    private int _curledSide = 1;
    private bool _isEnabled;
    private bool _isCoverOpen;

    private int FirstTrip => _map.IsPrinted ? 2 : 1;
    private int LastPage => FirstTrip + _passportModel.Trips.Length - 1;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _passportModel = App.Get<PassportModel>();
        _story.OnPrinted += Refresh;
        _map.OnPrinted += Refresh;
        _prints.OnPrinted += Refresh;
        _backCorner.OnPointedAtChanged += isPointedAt => PointAt(-1, isPointedAt);
        _nextCorner.OnPointedAtChanged += isPointedAt => PointAt(1, isPointedAt);
        _backCorner.OnPressed += () => TurnTo(_page - 1);
        _nextCorner.OnPressed += () => TurnTo(_page + 1);
    }

    private void Start()
    {
        _hanging.Bend(1);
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
        Refresh();
    }

    /// <summary>What still moves is at its end at once.</summary>
    public void Settle()
    {
        _turn.Kill(true);
        _drying.Kill(true);
        _curling.Kill();
        Curl(0);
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
    }

    private void Refresh()
    {
        Print(_lying, _page);
        if (_page > 0)
            Print(_hanging, _page - 1);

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

        var trip = _passportModel.Trips[page - FirstTrip];
        var isWaiting = trip == _passportModel.Waiting;
        sheet.Show(_prints.Sheet, isWaiting ? _prints.PlaceWithoutStamp() : _prints.PlaceOf(trip));
        if (!isWaiting && _passportModel.HasMade(trip))
            sheet.Stamp(trip.Stamp, trip.StampAngle, false);
    }

    private void UpdateHanging() => _hanging.gameObject.SetActive(_isCoverOpen && _page > 0 && !IsTurning);

    private void UpdateCorners()
    {
        var canTurn = _isEnabled && !IsTurning && !_drying.IsActive();
        _backCorner.SetEnabled(canTurn && _page > 0);
        _nextCorner.SetEnabled(canTurn && _page < LastPage);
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

    private void Curl(float curl)
    {
        _curl = curl;
        _lying.Bend(0, curl, _curledSide);
    }

    private void TurnTo(int page)
    {
        if (IsTurning)
            return;

        var isForward = page > _page;
        var turningPage = isForward ? _page : page;
        var hangingPage = turningPage - 1;
        _curling.Kill();
        Curl(0);
        _audioSource.PlayOneShot(_pageSound);

        _turning.gameObject.SetActive(true);
        _turning.Bend(isForward ? 0 : 1);
        Print(_turning, turningPage);
        if (isForward)
            Print(_lying, page);
        if (hangingPage >= 0)
            Print(_hanging, hangingPage);

        _turn = DOVirtual.Float(isForward ? 0 : 1, isForward ? 1 : 0, TurnDuration, turn => _turning.Bend(turn))
            .SetEase(Ease.Linear)
            .OnComplete(() => FinishTurn(page))
            .SetLink(gameObject);
        _hanging.gameObject.SetActive(hangingPage >= 0);
        UpdateCorners();
    }

    private void FinishTurn(int page)
    {
        _turn = null;
        _page = page;
        _turning.gameObject.SetActive(false);
        Refresh();
    }
}
