using System;
using System.Collections;
using System.Linq;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The game "Light in the dark", in the middle of what Mariner 10 tells. It flew past Mercury three times, but the same side
/// was always lit, so it never saw what lies in the dark part of this crater. The player gets the mirror of the robot, throws
/// sunlight in there, and Mariner 10 takes a photo of everything they find. Nothing can go wrong: what they don't find keeps
/// twinkling, and the ice freezes again.
/// </summary>
public class DarkCraterView : StoryGameView
{
    // Names of the lines in the settings of the game
    private const string HelpLine = "Help";
    private const string MirrorLine = "Mirror";
    private const string ShineLine = "Shine";
    private const string TwinkleLine = "Twinkle";
    private const string BrightLine = "Bright";
    private const string HotLine = "Hot";
    private const string SteamLine = "Steam";
    private const string FrozenLine = "Frozen";

    // Moods of Mariner 10
    private const string Curious = "Curious";
    private const string Surprised = "Surprised";
    private const string Hot = "Hot";

    // In seconds in which nobody says anything
    private const float AskAgainDelay = 12;
    /// <summary>After this the player clearly doesn't want the mirror, and Mariner 10 goes on with its story.</summary>
    private const float AskDuration = 30;
    private const float FirstHintDelay = 9;
    private const float NextHintDelay = 20;
    // How long the light is somewhere before somebody says something about that
    private const float BrightDelay = 4;
    private const float HotDelay = .7f;
    private const float SteamDelay = .8f;

    private const float AimDuration = .45f;
    private const float PhotoDuration = 1.3f;
    private const float LongestSteam = 8;
    private const float PutAwayDuration = .8f;
    private const float TurnDuration = 1.4f;
    /// <summary>In degrees. Its neck does the rest, and the player still sees its face.</summary>
    private const float FurthestTurn = 48;

    /// <summary>With every hint the light goes there a bit more by itself. From this many on it doesn't get easier.</summary>
    private const float HintsForMostHelp = 3;
    /// <summary>From the middle of the light to the face of Mariner 10, in degrees.</summary>
    private const float OnGuestAngle = 8;

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("What they say before the robot takes out its mirror")]
    private StoryLine[] _beginning;

    [SerializeField, Tooltip("What they say when all photos hang on the cord. After it the robot gets its mirror back")]
    private StoryLine[] _end;

    [SerializeField]
    private SunMirrorView _mirror;

    [SerializeField, Tooltip("In the order in which they twinkle. The player can find them in any order")]
    private DarkThingView[] _things;

    [SerializeField, Tooltip("One of the things")]
    private IceSteamView _ice;

    [SerializeField]
    private PhotoLineView _photos;

    [SerializeField]
    private AudioSource _foundSound;

    [SerializeField, Tooltip("The eyes of the player, looking at the middle of the crater")]
    private Transform _painting;

    [SerializeField, Tooltip("The dark part of the crater, in degrees from there: to the right, and up")]
    private Rect _dark = new(-50, -29, 72, 24);

    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private SpacecraftView _guest;
    private StoryReader _story;
    private bool _isSearching;
    /// <summary>Everybody looks at a photo now.</summary>
    private bool _isShowing;
    private int _hints;
    // How long the light is there already
    private float _onBright;
    private float _onGuest;
    private float _onIce;
    // Everybody says these only once
    private bool _saidBright;
    private bool _saidHot;
    private bool _saidSteam;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _story = new StoryReader(_game, null);
    }

    public override IEnumerator Play(SpacecraftView guest)
    {
        _guest = guest;
        var ahead = guest.transform.localRotation;
        TurnGuest(ahead * Quaternion.Euler(0, TurnToCrater(), 0));
        guest.LookAt(_things[0].Place);
        _photos.Use(true);
        yield return _story.Tell(guest, _beginning);
        yield return GiveMirror();
        if (_mirror.IsTaken)
        {
            yield return Search();
            guest.LookAt(null);
            yield return _story.Tell(guest, _end);
            _mirror.PutAway();
            yield return new WaitForSeconds(PutAwayDuration);
        }
        else
        {
            _mirror.PutAway();
            _photos.Use(false);
        }

        guest.LookAt(null);
        TurnGuest(ahead);
    }

    private float TurnToCrater()
    {
        var toCrater = _things[0].Place - _guest.transform.position;
        var angle = Vector3.SignedAngle(_guest.transform.forward, Vector3.ProjectOnPlane(toCrater, Vector3.up), Vector3.up);
        return Mathf.Clamp(angle, -FurthestTurn, FurthestTurn);
    }

    private void TurnGuest(Quaternion turn)
    {
        _guest.transform.DOLocalRotateQuaternion(turn, TurnDuration).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    // --- The mirror ---

    /// <summary>
    /// The robot takes it out while it still talks, for a player who can't wait. It asks a few times. When the player doesn't
    /// take the mirror, that is fine too.
    /// </summary>
    private IEnumerator GiveMirror()
    {
        _mirror.Offer();
        Tell(HelpLine);
        var askAt = 0f;
        for (var quiet = 0f; !_mirror.IsTaken && quiet < AskDuration;)
        {
            yield return null;
            if (!IsQuiet || _mirror.IsTaken)
                continue;

            if (quiet >= askAt)
            {
                askAt += AskAgainDelay;
                Tell(MirrorLine);
            }

            quiet += Time.deltaTime;
        }
    }

    // --- Looking for things ---

    private IEnumerator Search()
    {
        _guest.Feel(Curious);
        _isSearching = true;
        Tell(ShineLine);
        while (Array.Exists(_things, IsWaiting))
        {
            Array.Find(_things, IsWaiting).Twinkle(true);
            _mirror.DrawTo(_things.Where(thing => !thing.IsDone).SelectMany(thing => thing.Spots).ToArray());
            _minigameController.Remember(TwinkleLine);
            yield return WaitForFind();
            _isShowing = true;
            yield return Show(Array.Find(_things, IsFresh));
            _isShowing = false;
        }

        _isSearching = false;
        _mirror.DrawTo(Array.Empty<Transform>());
    }

    /// <summary>Meanwhile they say something about where else the light goes, and help when it takes long.</summary>
    private IEnumerator WaitForFind()
    {
        var quiet = 0f;
        while (_menuModel.IsOpen || !Array.Exists(_things, IsFresh))
        {
            yield return null;
            if (!IsQuiet)
                continue;

            quiet += Time.deltaTime;
            if (!_saidHot && _onGuest > HotDelay)
            {
                _saidHot = true;
                yield return SayHot();
            }
            else if (!_saidSteam && _onIce > SteamDelay)
                yield return Boil();
            else if (!_saidBright && _onBright > BrightDelay)
            {
                _saidBright = true;
                Remark(BrightLine);
            }
            else if (quiet > (_hints == 0 ? FirstHintDelay : NextHintDelay))
            {
                quiet = 0;
                _hints++;
                Tell(TwinkleLine);
            }
        }
    }

    /// <summary>Everything waits while somebody talks, or while the player has the menu open.</summary>
    private bool IsQuiet => !_minigameController.IsTalking && !_menuModel.IsOpen;

    private void Update()
    {
        if (_guest == null)
            return;

        _ice.Heat(_mirror);
        if (!_isSearching)
            return;

        // While they talk about a photo, the player can already find the next thing. But then the light doesn't go by itself
        _mirror.Help = _isShowing ? 0 : Mathf.Min(1, _hints / HintsForMostHelp);
        var closest = ClosestToLight();
        foreach (var thing in _things)
        {
            if (!thing.Search(_mirror, thing == closest))
                continue;

            _mirror.Vibrate();
            _foundSound.Play();
        }

        _onGuest = Count(_onGuest, IsOnGuest);
        _onIce = Count(_onIce, _ice.IsBoiling && _ice.IsDone);
        _onBright = Count(_onBright, _mirror.IsShining && !IsOnGuest && IsOnBrightGround());
        _guest.LookAt(_mirror.IsShining && !IsOnGuest ? _mirror.LightPlace : null);

        static float Count(float time, bool isThere) => isThere ? time + Time.deltaTime : 0;
    }

    // These are asked in every frame, so they make nothing that has to be cleaned up later
    private static readonly Predicate<DarkThingView> IsWaiting = thing => !thing.IsDone;
    private static readonly Predicate<DarkThingView> IsFresh = thing => thing.IsFound && !thing.IsDone;

    /// <summary>Of what the player still has to find. Null when they have found everything.</summary>
    private DarkThingView ClosestToLight()
    {
        DarkThingView closest = null;
        var smallest = float.PositiveInfinity;
        foreach (var thing in _things)
        {
            var angle = thing.IsFound ? float.PositiveInfinity : thing.AngleTo(_mirror);
            if (angle >= smallest)
                continue;

            (closest, smallest) = (thing, angle);
        }

        return closest;
    }

    private bool IsOnGuest => _mirror.IsShining && _mirror.AngleTo(_guest.Mouth.transform.position) < OnGuestAngle;

    /// <summary>And not in the sky, because nothing shines there.</summary>
    private bool IsOnBrightGround()
    {
        var direction = _painting.InverseTransformPoint(_mirror.LightPlace);
        var place = new Vector2(Mathf.Atan2(direction.x, direction.z),
            Mathf.Atan2(direction.y, new Vector2(direction.x, direction.z).magnitude)) * Mathf.Rad2Deg;
        return place.y < _dark.yMax && !_dark.Contains(place);
    }

    // --- What they found ---

    /// <summary>The photo comes right away, also when the robot is still talking.</summary>
    private IEnumerator Show(DarkThingView thing)
    {
        var photo = Array.IndexOf(_things, thing);
        _guest.Feel(Surprised);
        yield return new WaitForSeconds(AimDuration);
        thing.Finish();
        _photos.Take(photo, thing.Place);
        yield return _minigameController.WaitForLine(PhotoDuration);
        yield return _story.Tell(_guest, thing.Lines);
        if (thing.gameObject == _ice.gameObject)
        {
            if (_ice.IsBoiling)
                yield return Boil();
            yield return _story.Tell(_guest, _ice.Lines);
        }

        _photos.HangUp(photo);
        _guest.Feel(Curious);
    }

    private IEnumerator Boil()
    {
        _saidSteam = true;
        _guest.Feel(Surprised);
        Remark(SteamLine);
        yield return _ice.WaitUntilCold(LongestSteam);
        yield return _minigameController.WaitForLine();
        // The player can also just go on
        if (!_ice.IsBoiling)
        {
            Remark(FrozenLine);
            yield return _minigameController.WaitForLine();
        }

        _guest.Feel(Curious);
    }

    private IEnumerator SayHot()
    {
        _guest.Feel(Hot);
        yield return new WaitForSeconds(_minigameController.Say(_game, HotLine, _guest.Mouth));
        _guest.Feel(Curious);
    }

    private void Tell(string line) => _minigameController.Tell(_game, line);

    /// <summary>The robot says it only once. When the player asks what to do, they still hear where to look.</summary>
    private void Remark(string line)
    {
        Tell(line);
        _minigameController.Remember(TwinkleLine);
    }
}
