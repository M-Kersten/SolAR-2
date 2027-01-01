using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Now and then a shooting star, high in the sky. And a whole shower of them when the player waves at everybody. Slow and soft enough to
/// follow with your eyes.
/// </summary>
[DefaultExecutionOrder(190)]
public class ShootingStarView : MonoBehaviour
{
    private const float Distance = 45;
    /// <summary>In degrees.</summary>
    private const float Length = 24;
    private const float Duration = 1.5f;
    private const float Light = .8f;

    // The trail behind it, as a part of the whole way. The width and the size are in degrees
    private const float TrailLength = .4f;
    private const int TrailParts = 10;
    private const float Width = .32f;
    private const float Size = 1;
    /// <summary>Lower than this a star is burnt out, or it would fall in front of the mountains. 1 is straight above the player.</summary>
    private static readonly Vector2 BurntOut = new(.19f, .36f);

    private static readonly Vector2 Pause = new(5, 10);
    // Where it starts, in degrees to the right and up: above everybody in the sky
    private static readonly Vector2 Aside = new(-65, 65);
    private static readonly Vector2 High = new(52, 68);

    // The shower
    private const int ShowerStars = 95;
    private const float ShowerDuration = 9;
    /// <summary>The wave of the player gets an answer at once, so the first few don't wait.</summary>
    private const int FirstStars = 7;
    private const float BetweenFirstStars = .18f;
    /// <summary>All of them come from one point, as in a real shower. That is right above the player in the sky, this high.</summary>
    private const float Radiant = 62;
    /// <summary>To the left and to the right. Behind the player they would see nothing of it.</summary>
    private const float Around = 140;
    /// <summary>Close to that point a star comes straight at you, so it looks short.</summary>
    private const float ShortestLength = 13;
    private const float Growth = .75f;
    private const float ShowerTrail = .6f;
    private static readonly Vector2 FromRadiant = new(3, 36);
    /// <summary>Most of them are faint and thin, and a few are very bright.</summary>
    private static readonly Vector2 ShowerLight = new(.55f, 2.1f);
    private static readonly Vector2 ShowerSize = new(.8f, 1.7f);
    private static readonly Vector2 ShowerPace = new(1.2f, 2.1f);

    [SerializeField]
    private StarPenView _pen;

    private readonly List<FallingStar> _stars = new();
    private PlayerRig _playerRig;

    private void Awake() => _playerRig = App.Get<PlayerRig>();

    private void OnEnable() => AddOne();

    private void AddOne()
    {
        var aside = Random.Range(Aside.x, Aside.y);
        var high = Random.Range(High.x, High.y);
        // Away from the middle, and down
        var turn = Length * (aside > 0 ? 1 : -1);
        _stars.Add(new FallingStar
        {
            Start = Time.time + Random.Range(Pause.x, Pause.y),
            Duration = Duration,
            Light = Light,
            Size = 1,
            Trail = TrailLength,
            From = Quaternion.Euler(-high, aside, 0),
            To = Quaternion.Euler(-high + Length * .4f, aside + turn, 0),
            IsAlone = true
        });
    }

    /// <summary>Stars fall everywhere, for a few seconds.</summary>
    public void Shower()
    {
        for (var i = 0; i < ShowerStars; i++)
        {
            // Most of them halfway
            var start = i < FirstStars ? i * BetweenFirstStars : (Random.value + Random.value) / 2 * ShowerDuration;
            var way = Quaternion.Euler(-Radiant, 0, 0) * Quaternion.AngleAxis(Random.Range(-Around, Around), Vector3.forward);
            var from = Random.Range(FromRadiant.x, FromRadiant.y);
            var strength = Mathf.Pow(Random.value, 3);
            _stars.Add(new FallingStar
            {
                Start = Time.time + start,
                Duration = Random.Range(ShowerPace.x, ShowerPace.y),
                Light = Mathf.Lerp(ShowerLight.x, ShowerLight.y, strength),
                Size = Mathf.Lerp(ShowerSize.x, ShowerSize.y, strength),
                Trail = ShowerTrail,
                From = way * Quaternion.Euler(from, 0, 0),
                To = way * Quaternion.Euler(from + ShortestLength + from * Growth, 0, 0)
            });
        }
    }

    private void LateUpdate()
    {
        for (var i = _stars.Count - 1; i >= 0; i--)
        {
            var star = _stars[i];
            var part = (Time.time - star.Start) / star.Duration;
            if (part < 0)
                continue;

            if (part < 1)
            {
                Draw(star, part);
                continue;
            }

            _stars.RemoveAt(i);
            if (star.IsAlone)
                AddOne();
        }
    }

    private void Draw(FallingStar star, float part)
    {
        var light = star.Light * Mathf.Sin(part * Mathf.PI);
        for (var i = 0; i < TrailParts; i++)
        {
            var fade = 1 - (i + 1f) / (TrailParts + 1);
            var (from, to) = (WayTo(star, part - star.Trail * (i + 1) / TrailParts), WayTo(star, part - star.Trail * i / TrailParts));
            _pen.Line(PlaceAt(from), PlaceAt(to), Width * star.Size * fade, Color.white * (light * fade * fade * Glow(from)));
        }

        var head = WayTo(star, part);
        _pen.Dot(PlaceAt(head), Size * star.Size, Color.white * (light * Glow(head)));
    }

    private static Vector3 WayTo(FallingStar star, float part) =>
        Quaternion.SlerpUnclamped(star.From, star.To, Mathf.Max(part, 0)) * Vector3.forward;

    private static float Glow(Vector3 way) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(BurntOut.x, BurntOut.y, way.y));

    private Vector3 PlaceAt(Vector3 way) => _playerRig.Camera.transform.position + transform.rotation * way * Distance;

    private struct FallingStar
    {
        public float Start;
        public float Duration;
        public float Light;
        public float Size;
        public float Trail;
        public Quaternion From;
        public Quaternion To;
        /// <summary>Not part of a shower, so there is always a next one.</summary>
        public bool IsAlone;
    }
}
