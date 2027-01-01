using System.Collections;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The top of a high rock, from where the player sees the whole crater. A few loose stones lie there. When they point at one,
/// it flies down in a long, slow curve, because Mars pulls less than Earth.
/// </summary>
public class LookoutView : SightView
{
    /// <summary>In metres per second, for every second.</summary>
    private const float Gravity = 3.71f;
    // The edge of the rock hides everything that is closer than 50 metres, so a stone has to go further
    private const float SpeedAhead = 11;
    private const float SpeedUp = 7;
    // They all come down in the river, a bit to the left. Every stone goes in its own direction
    private const float AngleToRiver = -4.5f;
    private const float AngleBetween = 2.2f;
    private const float LongestFlight = 14;
    private const float TurnsPerSecond = .7f;
    private const float LookAfterwards = 1.6f;
    private const float ReturnDuration = .4f;
    private const int PuffCount = 26;
    private const int DropCount = 30;

    [SerializeField, Tooltip("From left to right")]
    private Transform[] _stones;

    [SerializeField, Tooltip("When the river is dry")]
    private ParticleSystem _dust;

    [SerializeField, Tooltip("When there is water in it")]
    private ParticleSystem _splash;

    [SerializeField, Tooltip("Drops, when there is water in it")]
    private ParticleSystem _drops;

    [SerializeField]
    private AudioSource _throwSound;

    [SerializeField]
    private AudioSource _landSound;

    private BotModel _botModel;
    private CraterView _crater;
    private Pose[] _places;
    private bool[] _isThrown;

    protected override void Awake()
    {
        base.Awake();
        _botModel = App.Get<BotModel>();
        _crater = GetComponentInParent<CraterView>();
        _places = _stones.Select(stone => new Pose(stone.position, stone.rotation)).ToArray();
        _isThrown = new bool[_stones.Length];
    }

    /// <summary>In the evening the river and the lake are full, so then there is something else to tell.</summary>
    public override string SecondMoment => _crater.IsEvening ? "Evening" : base.SecondMoment;

    protected override bool CanChoose(int choice) => !_isThrown[choice];

    public override IEnumerator Show()
    {
        var chosen = Chosen;
        var stone = _stones[chosen];
        _isThrown[chosen] = true;
        // It can still be on its way back to its place
        stone.DOKill();
        stone.SetPositionAndRotation(_places[chosen].position, _places[chosen].rotation);
        stone.localScale = Vector3.one;
        _throwSound.transform.position = stone.position;
        _throwSound.Play();
        yield return Fly(stone, AngleToRiver + (chosen - (_stones.Length - 1) / 2f) * AngleBetween);

        var puff = _crater.IsEvening ? _splash : _dust;
        puff.transform.position = stone.position;
        puff.Emit(PuffCount);
        if (_crater.IsEvening)
        {
            // A column of water that comes down again
            _drops.transform.position = stone.position;
            _drops.Emit(DropCount);
        }

        _landSound.transform.position = stone.position;
        _landSound.Play();
        stone.gameObject.SetActive(false);
        yield return new WaitForSeconds(LookAfterwards);

        if (_isThrown.All(isThrown => isThrown))
            PutBack(ReturnDuration);
    }

    public override void Restore()
    {
        base.Restore();
        PutBack(0);
    }

    private IEnumerator Fly(Transform stone, float angle)
    {
        var start = stone.position;
        var turn = stone.rotation;
        var ahead = Quaternion.AngleAxis(angle, Vector3.up) * Stop.transform.forward;
        var side = Vector3.Cross(Vector3.up, ahead);
        for (var time = 0f; time < LongestFlight; time += Time.deltaTime)
        {
            var place = start + ahead * (SpeedAhead * time) + Vector3.up * (SpeedUp * time - Gravity / 2 * time * time);
            var ground = Surface.GroundAt(place);
            // The rock where it lay is ground too
            var isDown = place.y <= ground && place.y < start.y - 1;
            if (isDown)
                place.y = ground;

            stone.SetPositionAndRotation(place, Quaternion.AngleAxis(360 * TurnsPerSecond * time, side) * turn);
            if (isDown)
                yield break;

            yield return null;
        }
    }

    private void PutBack(float duration)
    {
        for (var i = 0; i < _stones.Length; i++)
        {
            _isThrown[i] = false;
            _stones[i].DOKill();
            _stones[i].gameObject.SetActive(true);
            _stones[i].SetPositionAndRotation(_places[i].position, _places[i].rotation);
            _stones[i].localScale = Vector3.one;
            if (duration <= 0)
                continue;

            _stones[i].localScale = Vector3.zero;
            _stones[i].DOBring(_stones[i].localPosition, _botModel).SetDelay(i * duration / 2);
        }
    }
}
