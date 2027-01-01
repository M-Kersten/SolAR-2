using DG.Tweening;
using UnityEngine;

/// <summary>
/// The photo on the page of a trip, on a paper clip. When there is a lesson about the trip, a sign hangs below it: "Learn more".
/// It belongs to one sheet of paper, and goes along when that sheet bends or turns.
/// </summary>
public class PassportPhoto : MonoBehaviour
{
    // On the page, from its upper left corner in millimetres
    private static readonly Vector2 CardPlace = new(193, 58);
    private static readonly Vector2 SignPlace = new(193, 116.3f);
    /// <summary>Where the guide draws a circle around the sign: its middle, and how far that is to the side and up.</summary>
    public static readonly (Vector2 Middle, Vector2 Radius) Ring = (new Vector2(193, 116), new Vector2(49, 18));

    // Above the paper, in metres
    private const float CardHeight = .0007f;
    /// <summary>It is a board of 3 millimetres.</summary>
    private const float SignHeight = .0033f;

    // In degrees and metres. It hangs a bit crooked, and comes up straight when the player points at it
    private const float CardAngle = -2;
    private const float PointedAtRise = .001f;
    private const float SignReach = .002f;
    private const float PointSpeed = 14;
    // As long as the guide asks for it, the sign moves to where it points, and rests
    private const float AskReach = .0034f;
    private const float AskPeriod = 1.3f;
    private const float AskPart = .6f;

    private const float FlightDuration = 1.1f;
    private const float AppearDuration = .32f;
    private const float SignDelay = .12f;
    /// <summary>The highest point of its flight, from its place on the page: above the case and a bit behind it.</summary>
    private static readonly Vector3 OverTheTop = new(0, .30f, .09f);

    private static readonly int Pages = Shader.PropertyToID("_Pages");
    private static readonly int Page = Shader.PropertyToID("_PageOnSheet");

    [SerializeField]
    private PaperSheet _sheet;

    [SerializeField, Tooltip("With the clip and the flag")]
    private Transform _card;

    [SerializeField, Tooltip("The edge of the card. The robot holds it with its left hand")]
    private Transform _handle;

    [SerializeField]
    private MeshRenderer _picture;

    [SerializeField]
    private Transform _sign;

    [SerializeField, Tooltip("New")]
    private GameObject _flag;

    private Tween _movement;
    private Vector3 _start;
    /// <summary>From 0 in the backpack of the guide to 1 on the page.</summary>
    private float _way = 1;
    private float _signSize = 1;
    private float _pointed;

    public Transform Card => _card;
    public Transform Handle => _handle;
    public Transform Sign => _sign;
    public bool IsPointedAt { get; set; }
    /// <summary>The guide wants the player to press it.</summary>
    public bool IsAsking { get; set; }

    /// <param name="isNew">The player has not opened the lesson yet</param>
    public void Show(Texture prints, Vector4 place, bool hasLesson, bool isNew)
    {
        gameObject.SetActive(true);
        _picture.material.SetTexture(Pages, prints);
        _picture.material.SetVector(Page, place);
        _sign.gameObject.SetActive(hasLesson);
        _flag.SetActive(isNew);
        Hang();
    }

    public void Hide()
    {
        _movement.Kill(true);
        gameObject.SetActive(false);
    }

    /// <summary>It is there from one moment to the next, just after the stamp.</summary>
    public Tween Appear()
    {
        _movement.Kill();
        _signSize = 0;
        _movement = DOTween.Sequence()
            .Append(_card.DOScale(1, AppearDuration).From(0).SetEase(Ease.OutBack))
            .Insert(SignDelay, DOVirtual.Float(0, 1, AppearDuration, size => _signSize = size).SetEase(Ease.OutBack))
            .SetLink(gameObject);
        return _movement;
    }

    /// <summary>The guide brings it.</summary>
    public Tween BringFrom(Vector3 backpack)
    {
        _movement.Kill();
        _start = backpack;
        _way = 0;
        _signSize = 0;
        Hang();
        _movement = DOTween.Sequence()
            .Append(DOVirtual.Float(0, 1, FlightDuration, way => _way = way).SetEase(Ease.InOutSine))
            .Join(_card.DOScale(1, FlightDuration * .5f).From(0).SetEase(Ease.OutQuad))
            .Append(DOVirtual.Float(0, 1, AppearDuration, size => _signSize = size).SetEase(Ease.OutBack))
            .SetLink(gameObject);
        return _movement;
    }

    /// <summary>After the page has moved, and the case.</summary>
    private void LateUpdate()
    {
        _pointed = Mathf.Lerp(_pointed, IsPointedAt ? 1 : 0, Smoothing.Step(PointSpeed));
        Hang();
    }

    private void Hang()
    {
        var card = _sheet.PoseAt(CardPlace);
        var turned = card.rotation * Quaternion.Euler(0, 0, CardAngle * (1 - _pointed));
        var place = card.position + card.rotation * new Vector3(0, PointedAtRise * _pointed, -CardHeight);
        if (_way < 1)
        {
            // In the space of the sheet too, or it would lag behind a case that still swings
            var start = _sheet.transform.InverseTransformPoint(_start);
            var over = place + OverTheTop;
            place = Vector3.Lerp(Vector3.Lerp(start, over, _way), Vector3.Lerp(over, place, _way), _way);
        }

        _card.SetLocalPositionAndRotation(place, turned);

        var sign = _sheet.PoseAt(SignPlace);
        var asked = Mathf.Repeat(Time.time / AskPeriod, 1) / AskPart;
        var nod = IsAsking && asked < 1 ? AskReach * Mathf.Sin(asked * Mathf.PI) : 0;
        _sign.SetLocalPositionAndRotation(
            sign.position + sign.rotation * new Vector3(Mathf.Max(nod, SignReach * _pointed), 0, -SignHeight), sign.rotation);
        _sign.localScale = Vector3.one * _signSize;
    }
}
