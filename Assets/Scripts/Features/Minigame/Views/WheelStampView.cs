using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A page of the passport, and a wheel of Curiosity as its stamp. The real wheels leave dots and stripes in the sand. That is
/// Morse code for JPL, where the rover was built.
/// </summary>
public class WheelStampView : MonoBehaviour
{
    // Seen by the player: to the right, away and below their eyes
    private const float Angle = 15.5f;
    private const float Distance = .56f;
    private const float BelowEyes = .10f;
    private const float LeansBack = 10;
    private const float ComesFromBelow = .85f;
    private const float PageDuration = .62f;
    // At the end it makes room for Curiosity, and next to it comes the passport of the robot
    private const float AwayAngle = 23;
    private const float AwayBelowEyes = .38f;
    private const float AwayDistance = .64f;
    private const float AwayLeansBack = 44;
    private const float AwayDuration = .7f;

    private const float WheelRadius = .0385f;
    private const float HalfTrack = .13f;
    private const float FlyInDuration = .56f;
    private const float FlyInFrom = -.42f;
    private const float FlyInHeight = .16f;
    private const float RollDuration = 1.5f;
    private const float FlyOutDuration = .42f;
    private const float FlyOutTo = .45f;
    private const float FlyOutHeight = .14f;

    private static readonly int Rolled = Shader.PropertyToID("_Rolled");

    [SerializeField, Tooltip("On the page")]
    private PropWords _title;

    [SerializeField]
    private PropWords _learned;

    [SerializeField, Tooltip("What the player learned here. One of the labels in the settings of the game")]
    private string _learnedLabel;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField]
    private Renderer _track;

    [SerializeField, Tooltip("The wheel with its grip, at the middle of the track")]
    private Transform _stamp;

    [SerializeField, Tooltip("The part that turns")]
    private Transform _wheel;

    [SerializeField]
    private AudioSource _pageSound;

    [SerializeField]
    private AudioSource _rollSound;

    private MaterialPropertyBlock _properties;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private Vector3 _middleOfTrack;
    private Quaternion _wheelTurn;

    private void Awake()
    {
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _properties = new MaterialPropertyBlock();
        _middleOfTrack = _stamp.localPosition;
        _wheelTurn = _wheel.localRotation;
        gameObject.SetActive(false);
    }

    public IEnumerator ShowPage(Vector3 ahead)
    {
        gameObject.SetActive(true);
        _stamp.gameObject.SetActive(false);
        _title.Show(_planetModel.CurrentPlanetInfo);
        _learned.Show(_learnedLabel, _game);
        ShowTrack(0);

        var end = PoseOf(ahead, Distance, BelowEyes, Angle, LeansBack);
        transform.SetPositionAndRotation(end.position + Vector3.down * ComesFromBelow, end.rotation);
        _pageSound.Play();
        yield return transform.DOMove(end.position, PageDuration).SetEase(Ease.OutCubic).SetLink(gameObject).WaitForCompletion();
    }

    public IEnumerator Roll()
    {
        _stamp.gameObject.SetActive(true);
        yield return Move(FlyInDuration, time => Place(Mathf.Lerp(FlyInFrom, -HalfTrack, time), FlyInHeight * (1 - time)));
        _rollSound.Play();
        yield return Move(RollDuration, time =>
        {
            Place(Mathf.Lerp(-HalfTrack, HalfTrack, time), 0);
            ShowTrack(time);
        }, Ease.Linear);
        yield return Move(FlyOutDuration, time => Place(Mathf.Lerp(HalfTrack, FlyOutTo, time), FlyOutHeight * time));
        _stamp.gameObject.SetActive(false);
    }

    /// <summary>The page goes down a bit. It stays in sight, because the player did it.</summary>
    public void PutAside(Vector3 ahead)
    {
        var end = PoseOf(ahead, AwayDistance, AwayBelowEyes, AwayAngle, AwayLeansBack);
        transform.DOMove(end.position, AwayDuration).SetEase(Ease.InOutQuad).SetLink(gameObject);
        transform.DORotateQuaternion(end.rotation, AwayDuration).SetEase(Ease.InOutQuad).SetLink(gameObject);
    }

    public void Hide()
    {
        transform.DOKill();
        gameObject.SetActive(false);
    }

    private Pose PoseOf(Vector3 ahead, float distance, float drop, float angle, float leansBack)
    {
        var direction = Quaternion.AngleAxis(angle, Vector3.up) * ahead;
        return new Pose(_playerRig.Camera.transform.position + direction * distance + Vector3.down * drop,
            Quaternion.LookRotation(direction) * Quaternion.Euler(leansBack, 0, 0));
    }

    private YieldInstruction Move(float duration, TweenCallback<float> show, Ease ease = Ease.InOutQuad)
    {
        return DOVirtual.Float(0, 1, duration, show).SetEase(ease).SetLink(gameObject).WaitForCompletion();
    }

    /// <summary>Not slipping: it turns exactly as far as it goes.</summary>
    private void Place(float alongTrack, float abovePaper)
    {
        _stamp.localPosition = _middleOfTrack + new Vector3(alongTrack, 0, -abovePaper);
        _wheel.localRotation = Quaternion.AngleAxis(-alongTrack / WheelRadius * Mathf.Rad2Deg, Vector3.up) * _wheelTurn;
    }

    private void ShowTrack(float rolled)
    {
        _properties.SetFloat(Rolled, rolled);
        _track.SetPropertyBlock(_properties);
    }
}
