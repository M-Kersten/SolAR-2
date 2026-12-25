using System.Collections;
using UnityEngine;

/// <summary>
/// A bottle with ordinary air from Earth, and a toy balloon on its tap. When the player points at it, the balloon fills up,
/// lets go, and floats away. At home it would fall down, but the air of Venus is much heavier than ours.
/// </summary>
public class ToyBalloonView : SightView
{
    private const float FillDuration = 2.3f;
    private const float WobbleSpeed = 34;
    private const float Wobble = .05f;
    private const float LookTime = .45f;
    private const float NextAfter = 1.3f;

    // The flight, in seconds, in metres and in metres per second. The big balloon hangs above, so it goes aside first
    private const float FlightDuration = 22;
    private const float StartDuration = 1.6f;
    private const float ShrinkDuration = 3;
    private const float SpeedUp = .62f;
    private const float SpeedAhead = .78f;
    private const float AngleBetween = 17;
    private const float SwayWidth = .16f;
    private const float SwaySpeed = 1.3f;
    private const float SwayTurn = 9;
    /// <summary>What is on the bottle. It is printed with the words of the game.</summary>
    private const string Label = "Air from home";
    /// <summary>The rubber without air. Straight from this shape to a full balloon it would look like a cup.</summary>
    private const string LimpShape = "Limp";
    /// <summary>A small balloon, after the first breath of air.</summary>
    private const string SmallShape = "Small";
    private const float FirstBreath = .24f;
    // Of a blend shape in Unity
    private const float FullWeight = 100;

    [SerializeField, Tooltip("Each in its own colour. Their origin is the ring that sits on the tap")]
    private SkinnedMeshRenderer[] _balloons;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField]
    private PropWords _label;

    [SerializeField]
    private AudioSource _airSound;

    [SerializeField]
    private AudioSource _releaseSound;

    private Vector3 _tap;
    private int _limpShape;
    private int _smallShape;
    private Coroutine[] _flights;
    private int _next;

    protected override void Awake()
    {
        base.Awake();
        _tap = _balloons[0].transform.localPosition;
        var shapes = _balloons[0].sharedMesh;
        _limpShape = shapes.GetBlendShapeIndex(LimpShape);
        _smallShape = shapes.GetBlendShapeIndex(SmallShape);
        _flights = new Coroutine[_balloons.Length];
        ShowNext();
    }

    private void Start() => _label.Show(Label, _game);

    public override IEnumerator Show()
    {
        var balloon = _balloons[_next];
        _airSound.Play();
        for (var time = 0f; time < FillDuration; time += Time.deltaTime)
        {
            var filled = Mathf.SmoothStep(0, 1, time / FillDuration);
            Fill(balloon, filled);
            // The rubber shakes while the air rushes in
            var shake = Wobble * Mathf.Sin(time * WobbleSpeed) * (1 - filled) * filled;
            balloon.transform.localScale = new Vector3(1 + shake, 1 - shake, 1 + shake);
            yield return null;
        }

        Fill(balloon, 1);
        balloon.transform.localScale = Vector3.one;
        yield return new WaitForSeconds(LookTime);

        _releaseSound.Play();
        _flights[_next] = StartCoroutine(Fly(balloon.transform, (_next % 3 - 1) * AngleBetween));
        yield return new WaitForSeconds(NextAfter);
        _next = (_next + 1) % _balloons.Length;
        ShowNext();
    }

    /// <summary>The ones in the air are gone when the player comes back.</summary>
    public override void Restore()
    {
        base.Restore();
        StopAllCoroutines();
        System.Array.Clear(_flights, 0, _flights.Length);
        _airSound.Stop();
        ShowNext(true);
    }

    /// <summary>The next one hangs over the tap, without air.</summary>
    private void ShowNext(bool hidesOthers = false)
    {
        for (var i = 0; i < _balloons.Length; i++)
        {
            if (i == _next)
            {
                if (_flights[i] != null)
                    StopCoroutine(_flights[i]);
                _flights[i] = null;
                Fill(_balloons[i], 0);
                _balloons[i].transform.SetLocalPositionAndRotation(_tap, Quaternion.identity);
                _balloons[i].transform.localScale = Vector3.one;
                _balloons[i].gameObject.SetActive(true);
            }
            else if (hidesOthers || _flights[i] == null)
                _balloons[i].gameObject.SetActive(false);
        }
    }

    private void Fill(SkinnedMeshRenderer balloon, float filled)
    {
        balloon.SetBlendShapeWeight(_limpShape, FullWeight * (1 - Mathf.Clamp01(filled / FirstBreath)));
        balloon.SetBlendShapeWeight(_smallShape, FullWeight * Mathf.Min(filled / FirstBreath, (1 - filled) / (1 - FirstBreath)));
    }

    private IEnumerator Fly(Transform balloon, float angle)
    {
        var ahead = Quaternion.AngleAxis(angle, Vector3.up) * Vector3.forward;
        var aside = Vector3.Cross(Vector3.up, ahead);
        var place = _tap;
        for (var time = 0f; time < FlightDuration; time += Time.deltaTime)
        {
            // It starts slowly
            var speed = Mathf.SmoothStep(.15f, 1, time / StartDuration);
            place += (Vector3.up * SpeedUp + ahead * SpeedAhead) * (speed * Time.deltaTime);
            var sway = Mathf.Sin(time * SwaySpeed) * Mathf.Clamp01(time / StartDuration);
            balloon.localPosition = place + aside * (SwayWidth * sway);
            balloon.localRotation = Quaternion.AngleAxis(-SwayTurn * sway, ahead);
            balloon.localScale = Vector3.one * Mathf.Clamp01((FlightDuration - time) / ShrinkDuration);
            yield return null;
        }

        balloon.gameObject.SetActive(false);
    }
}
