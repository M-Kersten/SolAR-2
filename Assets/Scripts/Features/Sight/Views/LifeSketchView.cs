using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>
/// The dark sea below the ice of Europa. Nobody knows whether something lives there, so the player makes it up: they point at the
/// snow in the water, draw an animal with one line of light, and it swims away.
/// </summary>
public class LifeSketchView : SightView
{
    private const int MostAnimals = 6;

    // In metres
    private const float Closest = .018f;
    private const float ShortestLine = 1.2f;
    private const float LongestLine = 13;
    /// <summary>Back at the start of the line it is done.</summary>
    private const float RoundReach = .11f;

    // In seconds
    private const float LongestDrawing = 22;
    private const float LongestPause = 1.3f;
    /// <summary>Out of the water, with a line that is too short for an animal. Then the hand just went down.</summary>
    private const float LongestAway = .7f;
    /// <summary>Who doesn't draw gets an example.</summary>
    private const float ExampleAfter = 9;
    private const float ExampleDuration = 5;
    private const float TrembleTime = .7f;
    private const float WatchTime = 3.2f;

    /// <summary>In degrees from the middle of the water, for the beam of a hand that is far too low or too high.</summary>
    private const float Reach = 40;
    /// <summary>A finger is never quite still, so the line follows it slowly.</summary>
    private const float Steadiness = 13;
    private const float DrawingBuzz = .10f;
    private const float WakingBuzz = .5f;
    private const float FastDrawing = 1.6f;

    private static readonly int Pen = Shader.PropertyToID("_Pen");

    /// <summary>The water that the player can draw in: above the rail of the deck.</summary>
    private static readonly Rect Water = new(-1.25f, -.68f, 2.5f, 1.6f);

    /// <summary>A fish in one line: from its nose over its back to its tail, and along its belly back to its nose.</summary>
    private static readonly Vector2[] Example =
    {
        new(-.62f, 0), new(-.50f, .15f), new(-.30f, .25f), new(-.05f, .27f), new(.10f, .42f), new(.17f, .24f), new(.36f, .12f), new(.50f, .04f), new(.76f, .26f),
        new(.70f, .0f), new(.77f, -.25f), new(.50f, -.05f), new(.34f, -.14f), new(.12f, -.24f), new(-.10f, -.27f), new(-.35f, -.22f), new(-.52f, -.12f), new(-.62f, 0)
    };

    [SerializeField, Tooltip("The player draws in this plane: its Z is away from them")]
    private Transform _plane;

    [SerializeField, Tooltip("The middle of the deck, as high as the eyes")]
    private Transform _around;

    [SerializeField, Tooltip("Copied for every animal. It is off")]
    private WaterAnimalView _animal;

    [SerializeField, Tooltip("One after the other")]
    private Color[] _colors;

    [SerializeField, Tooltip("While the player draws. It gets louder when they are faster")]
    private AudioSource _drawSound;

    [SerializeField, Tooltip("When it opens its eyes")]
    private AudioSource _wakeSound;

    [SerializeField]
    private AudioSource _swimSound;

    private readonly Queue<WaterAnimalView> _animals = new();
    private readonly List<Vector2> _line = new();
    private GuideController _guideController;
    private SkyPointer _pointer;
    private WaterAnimalView _new;
    /// <summary>The end of the line. Null when the player does not point at the water.</summary>
    private Vector2? _pen;
    private float _loudest;
    private float _length;
    private float _fast;
    private int _count;

    /// <summary>How many the player has drawn already.</summary>
    public int Count => _count;
    protected override bool KeepsHandsBusy => true;
    /// <summary>They draw with it.</summary>
    protected override bool NeedsBeams => true;

    protected override void Awake()
    {
        base.Awake();
        _guideController = App.Get<GuideController>();
        _pointer = new SkyPointer();
        _loudest = _drawSound.volume;
        _drawSound.volume = 0;
    }

    public override IEnumerator Show()
    {
        if (_count == 0)
            yield return ExplainDrawing();

        yield return Draw();
        yield return new WaitForSeconds(TrembleTime);

        _new.Wake(_line, _around);
        _animals.Enqueue(_new);
        _new = null;
        _count++;
        _wakeSound.Play();
        PlayerRig.Vibrate(WakingBuzz, .12f);
        if (_animals.Count > MostAnimals)
            _animals.Dequeue().Leave();

        yield return new WaitForSeconds(WatchTime / 2);
        _swimSound.Play();
        yield return new WaitForSeconds(WatchTime / 2);
    }

    public override void Restore()
    {
        base.Restore();
        foreach (var animal in _animals.Append(_new).Where(animal => animal != null))
            Destroy(animal.gameObject);

        _animals.Clear();
        _new = null;
        Forget();
        Silence();
        MovePen(null);
    }

    /// <summary>First the player hears what to do. The light follows their hand already, but it doesn't leave a line.</summary>
    private IEnumerator ExplainDrawing()
    {
        yield return new WaitUntil(() => CanTalk);
        Remark("Draw");
        while (DialogController.IsTalking)
        {
            MovePen(PointedAt());
            yield return null;
        }
    }

    private IEnumerator Draw()
    {
        var color = _colors[_count % _colors.Length];
        _new = Instantiate(_animal, _plane.position, _plane.rotation, transform);
        _new.gameObject.SetActive(true);
        _drawSound.Play();

        yield return FollowHand(color);
        if (_length < ShortestLine)
            yield return DrawExample(color);

        // A line that is nearly round closes itself
        if (IsRound(RoundReach * 3))
            _line.Add(_line[0]);
        _new.Draw(_line, color, _count);
        MovePen(null);
        Silence();
    }

    /// <summary>Until the line is round, or the player holds still at the end of it.</summary>
    private IEnumerator FollowHand(Color color)
    {
        Forget();
        var still = 0f;
        for (var time = 0f; time < LongestDrawing && _length < LongestLine && still < ExampleAfter; time += Time.deltaTime)
        {
            // Somebody who draws is not waiting for the robot
            _guideController.GiveTime();
            yield return null;
            still += Time.deltaTime;
            MovePen(PointedAt());
            if (_pen.HasValue && Continue(_pen.Value, color))
                still = 0;

            Hum();
            if (_length >= ShortestLine && (IsRound(RoundReach) || still > LongestPause))
                yield break;

            if (!_pen.HasValue && still > LongestAway && _line.Count > 0)
            {
                Forget();
                _new.Draw(_line, color, _count);
            }
        }
    }

    private void Forget()
    {
        _line.Clear();
        (_length, _fast) = (0, 0);
    }

    private bool IsRound(float reach) => _line.Count > 2 && Vector2.Distance(_line[0], _line[^1]) < reach;

    private IEnumerator DrawExample(Color color)
    {
        Forget();
        for (var time = 0f; time < ExampleDuration; time += Time.deltaTime)
        {
            var place = time / ExampleDuration * (Example.Length - 1);
            var i = Mathf.Min((int)place, Example.Length - 2);
            // Along a smooth curve through the points
            var (a, b, c, d) = (Example[Mathf.Max(i - 1, 0)], Example[i], Example[i + 1], Example[Mathf.Min(i + 2, Example.Length - 1)]);
            var t = place - i;
            var pen = .5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * (t * t) + (3 * b - 3 * c + d - a) * (t * t * t));
            Continue(pen, color);
            _pen = null;
            MovePen(pen);
            Hum();
            yield return null;
        }
    }

    /// <summary>Where the beam of the player meets the plane. Null when that is not in the water.</summary>
    private Vector2? PointedAt()
    {
        _pointer.AimAt(_plane.position, Reach);
        if (!_pointer.Direction.HasValue)
            return null;

        var from = _plane.InverseTransformPoint(_pointer.Origin);
        var way = _plane.InverseTransformDirection(_pointer.Direction.Value);
        if (way.z < .1f)
            return null;

        Vector2 spot = from - way * (from.z / way.z);
        return Water.Contains(spot) ? spot : null;
    }

    /// <returns>Whether the line got longer</returns>
    private bool Continue(Vector2 pen, Color color)
    {
        var step = _line.Count > 0 ? Vector2.Distance(_line[^1], pen) : 0;
        _fast = Mathf.Lerp(_fast, step / Mathf.Max(Time.deltaTime, .001f), Smoothing.Step(6));
        if (_line.Count > 0 && step < Closest)
            return false;

        _line.Add(pen);
        _length += step;
        _new.Draw(_line, color, _count);
        if (_pointer.Hand != null)
            _pointer.Hand.Vibrate(DrawingBuzz, .03f);
        return true;
    }

    private void Hum()
    {
        var strength = Mathf.Clamp01(_fast / FastDrawing);
        _drawSound.volume = Mathf.Lerp(_drawSound.volume, _loudest * strength, Smoothing.Step(8));
        _drawSound.pitch = 1 + .25f * strength;
    }

    private void Silence()
    {
        _drawSound.volume = 0;
        _drawSound.Stop();
    }

    /// <summary>The snow in the water comes to the light. Null puts it out.</summary>
    private void MovePen(Vector2? spot)
    {
        _pen = spot.HasValue && _pen.HasValue ? Vector2.Lerp(_pen.Value, spot.Value, Smoothing.Step(Steadiness)) : spot;
        var place = _pen.HasValue ? _plane.TransformPoint(_pen.Value) : Vector3.zero;
        SkinOf(0).SetVector(Pen, new Vector4(place.x, place.y, place.z, _pen.HasValue ? 1 : 0));
    }
}
