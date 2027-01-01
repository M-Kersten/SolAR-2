using DG.Tweening;
using UnityEngine;

/// <summary>
/// The passport of the player, for the moment that somebody answered the question of the story. It comes out of their pocket and
/// unfolds, the player sees how the answer is written on the first page, and then it goes back. They don't have to do anything.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class AnswerPageView : MonoBehaviour
{
    private const float FlightDuration = .8f;
    private const float BackDuration = .6f;
    /// <summary>It unfolds when it is almost there.</summary>
    private const float UnfoldDelay = .5f;
    private const float UnfoldDuration = .42f;
    private const float FoldDuration = .26f;
    /// <summary>To see the page as it was, and who is next on it.</summary>
    private const float LookDuration = .7f;
    /// <summary>What was at this stop goes away, and then there is an empty place for the answer.</summary>
    private const float RoomDuration = .4f;
    private const float WriteDuration = 1.5f;
    private const float ReadDuration = 3.6f;

    [SerializeField]
    private StoryPrints _prints;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField]
    private JournalView _journal;

    [SerializeField]
    private PaperSheet _page;

    [SerializeField]
    private AudioClip _openSound;

    [SerializeField]
    private AudioClip _writeSound;

    [SerializeField]
    private AudioClip _closeSound;

    private AudioSource _audioSource;
    private LandmarkModel _landmarkModel;
    private MenuModel _menuModel;
    private PassportController _passportController;
    private PassportModel _passportModel;
    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private Sequence _movement;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _landmarkModel = App.Get<LandmarkModel>();
        _menuModel = App.Get<MenuModel>();
        _passportController = App.Get<PassportController>();
        _passportModel = App.Get<PassportModel>();
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();

        _prints.OnPrinted += Bring;
        _landmarkModel.OnTravelled += StayBehind;
        _landmarkModel.OnSetSail += StayBehind;
        _playerStateModel.OnStateChanged += StayBehind;
        _menuModel.OnScreenChanged += MakeRoom;
    }

    private void Start() => _visuals.SetActive(false);

    private void OnDestroy()
    {
        _prints.OnPrinted -= Bring;
        _landmarkModel.OnTravelled -= StayBehind;
        _landmarkModel.OnSetSail -= StayBehind;
        _playerStateModel.OnStateChanged -= StayBehind;
        _menuModel.OnScreenChanged -= MakeRoom;
    }

    /// <summary>There is a new page after every trip too, but then nobody has written anything.</summary>
    private void Bring()
    {
        if (!_passportModel.IsWriting)
            return;

        if (_menuModel.IsOpen)
        {
            PutAway();
            return;
        }

        var (place, size) = PassportPlace.InFrontOf(_playerRig);
        _movement.Kill();
        _visuals.SetActive(true);
        _page.Show(_prints.Sheet, _prints.PlaceBefore);
        Unfold(0);
        transform.SetPositionAndRotation(PassportPlace.PocketOf(_playerRig), place.rotation);
        transform.localScale = Vector3.zero;
        _audioSource.PlayOneShot(_openSound);
        _movement = DOTween.Sequence()
            .Append(transform.DOFly(place, _playerRig.Camera.transform.position, FlightDuration))
            .Join(transform.DOScale(size, FlightDuration * .6f).SetEase(Ease.OutQuad))
            .Insert(UnfoldDelay, DOVirtual.Float(0, 1, UnfoldDuration, Unfold).SetEase(Ease.InOutSine))
            .AppendInterval(LookDuration)
            .AppendCallback(() => _page.Write(_prints.Place, _prints.NewStop, RoomDuration, WriteDuration))
            .AppendInterval(RoomDuration)
            .AppendCallback(() => _audioSource.PlayOneShot(_writeSound))
            .AppendInterval(WriteDuration + ReadDuration)
            .AppendCallback(() => _audioSource.PlayOneShot(_closeSound))
            .Append(DOVirtual.Float(1, 0, FoldDuration, Unfold).SetEase(Ease.InOutSine))
            .Append(transform.DOMove(PassportPlace.PocketOf(_playerRig), BackDuration).SetEaseCarry())
            .Join(transform.DOScale(0, BackDuration).SetEase(Ease.InCubic))
            .OnComplete(PutAway)
            .SetLink(gameObject);
    }

    /// <summary>Its middle stays where it is.</summary>
    /// <param name="open">From 0 to 1</param>
    private void Unfold(float open)
    {
        _journal.Fold(JournalView.Closed * (1 - open));
        _journal.transform.localPosition = Vector3.right * (JournalView.HalfWidth * Mathf.Lerp(.5f, 1, open));
    }

    private void StayBehind(Vector3 ground) => PutAway();

    private void StayBehind(LandmarkView destination) => PutAway();

    private void StayBehind(PlayerState state) => PutAway();

    /// <summary>The player opens the passport themselves, and there the page is new already.</summary>
    private void MakeRoom(MenuScreen screen)
    {
        if (screen != MenuScreen.None)
            PutAway();
    }

    private void PutAway()
    {
        _movement.Kill();
        _visuals.SetActive(false);
        if (_passportModel.IsWriting)
            _passportController.FinishWriting();
    }
}
