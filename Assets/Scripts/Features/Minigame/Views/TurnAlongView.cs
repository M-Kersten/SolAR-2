using System;
using System.Collections;
using System.Linq;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The game "Turn along", in the middle of what Voyager 2 tells. At Uranus there is so little light that a photo takes a long
/// time, and meanwhile a moon goes past. So the real Voyager 2 turned along with what was on the photo. First it stands still
/// here, and the moon becomes a stripe. Then the player points at the moon and follows it, and Voyager turns along with them.
/// The photos are real: they are made of the light that came through the frame of the player. Who doesn't point can look at
/// the moon, and when nobody does, Voyager follows it on its own.
/// </summary>
public class TurnAlongView : StoryGameView
{
    // Names of the lines in the settings of the game
    private const string PointLine = "Point";
    private const string BreathLine = "Breath";
    private const string SmearLine = "Smear";

    // Moods of Voyager
    private const string InPhoto = "Photo";
    private const string Proud = "Happy";

    // Numbers of the photos on the cord
    private const int StillPhoto = 0;
    private const int FollowedPhoto = 1;

    // In seconds
    private const float BeforeMoon = 1.5f;
    private const float LightNeeded = 6.5f;
    private const float LongestWait = 5.5f;
    private const float SpeedUpDuration = 1.4f;
    private const float AfterPhoto = 2.6f;
    private const float DevelopDuration = 2.2f;
    /// <summary>The shutter opens when the moon has been still in the frame for this long.</summary>
    private const float SteadyDuration = .35f;
    /// <summary>And not later than this, or who can't hold still would never get a photo.</summary>
    private const float MostPatience = 2;
    /// <summary>The moon comes out of the dark, and goes back into it.</summary>
    private const float FadeDuration = .8f;

    // In degrees
    private const float HandReach = 35;
    /// <summary>The frame goes to the moon by itself when the player points this close to it.</summary>
    private const float PullsWithin = 10;
    /// <summary>The moon has to be this close to the middle of the frame.</summary>
    private const float SeenWithin = 5.5f;
    /// <summary>With more than this the photo is blurred.</summary>
    private const float MostBlur = .8f;
    private const float RingAroundMoon = 2.4f;
    /// <summary>In a second. Slower than this, the moon is still in the frame.</summary>
    private const float SteadySpeed = 3;

    // From 0 to 1
    private const float FirstPull = .82f;
    private const float FullPull = 1;
    /// <summary>With less light than this, there is hardly anything on the photo.</summary>
    private const float LeastLight = .55f;
    private const float BreathAfter = .3f;
    /// <summary>When the moon is this far, it goes back into the dark.</summary>
    private const float LeavesAfter = .92f;

    /// <summary>How fast the frame goes to where the player points.</summary>
    private const float FrameSpeed = 4.5f;
    private const float RingSpeed = 3;
    private const int MostTries = 2;
    /// <summary>In metres. Far enough for the eye of Voyager to look the same way as that of the player.</summary>
    private const float SkyDistance = 40;

    // How much light falls on the film in a second. What moves is everywhere for a moment only, so it needs more
    private const float StillLight = .6f;
    private const float StillStars = .3f;
    private const float FollowedStars = 8;

    // Of the sound while the shutter is open. It gets higher when there is more light on the film
    private const float LowestPitch = .8f;
    private const float HighestPitch = 1.25f;
    private const float HumSpeed = 3;
    private const float HumVolume = .4f;

    private static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
    private static readonly int BaseMap = Shader.PropertyToID("_BaseMap");

    [SerializeField]
    private MinigameInfo _game;

    [SerializeField, Tooltip("What they say about the first photo, before Voyager asks to point at the moon")]
    private StoryLine[] _afterStripe;

    [SerializeField, Tooltip("What they say about the good photo")]
    private StoryLine[] _afterPhoto;

    [SerializeField, Tooltip("While the camera stands still")]
    private Passage _still;

    [SerializeField, Tooltip("While the player follows it")]
    private Passage _along;

    [SerializeField]
    private ViewfinderView _viewfinder;

    [SerializeField]
    private SkyMoonView _moon;

    [SerializeField]
    private DrawnRingView _ring;

    [SerializeField]
    private WholeBodyView _body;

    [SerializeField]
    private PhotoLineView _photos;

    [SerializeField, Tooltip("In the order of the photos on the line")]
    private Renderer[] _prints;

    [SerializeField, Tooltip("On the head of Voyager")]
    private Transform _eye;

    [SerializeField]
    private Material _filmMaterial;

    [SerializeField, Tooltip("The stars in the painting, for on the photo")]
    private Mesh _stars;

    [SerializeField]
    private AudioSource _shutterSound;

    [SerializeField, Tooltip("A loop, while the shutter is open")]
    private AudioSource _hum;

    private MenuModel _menuModel;
    private MinigameController _minigameController;
    private PlayerRig _playerRig;
    private SkyPointer _pointer;
    private SpacecraftView _guest;
    private StoryReader _story;
    private LongExposure _film;
    private RenderTexture[] _pictures;
    private Material[] _printSkins;
    private bool _isPlaying;

    // Directions in the painted place, so nothing goes wrong when that turns
    private Vector3 _aim;
    private Vector3 _moonNow;
    private (Quaternion Camera, Vector3 Moon) _last;
    // From 0 to 1: how well the player sees the moon, and where to point
    private float _moonStrength;
    private float _ringStrength;
    /// <summary>1 is enough for a good photo.</summary>
    private float _light;
    private bool _isOpen;
    // For how long the moon has been in the frame, and how long of that it was still
    private float _seen;
    private float _steady;
    private Vector2 _placeBefore;
    private bool _hasSaidBreath;
    // Where the moon was on the film, in degrees: the middle of all places, and how far it was from there
    private Vector2 _middle;
    private float _spread;
    private float _exposed;

    private void Awake()
    {
        _menuModel = App.Get<MenuModel>();
        _minigameController = App.Get<MinigameController>();
        _playerRig = App.Get<PlayerRig>();
        _pointer = new SkyPointer();
        _story = new StoryReader(_game, null);
        _pictures = new RenderTexture[_prints.Length];
        _printSkins = _prints.Select(print => print.material).ToArray();
    }

    /// <summary>For a player who leaves in the middle of a photo.</summary>
    private void OnDisable() => Stop();

    private void OnDestroy()
    {
        _film?.Release();
        foreach (var picture in _pictures.Where(picture => picture != null))
            picture.Release();
        foreach (var skin in _printSkins)
            Destroy(skin);
    }

    public override IEnumerator Play(SpacecraftView guest)
    {
        Begin(guest);
        yield return StandStill();
        yield return _story.Tell(guest, _afterStripe);
        _photos.HangUp(StillPhoto);
        // The moon is already there when Voyager talks about it
        _minigameController.Say(_game, PointLine, guest.Mouth);
        yield return TurnAlong();
        yield return _story.Tell(guest, _afterPhoto);
        _photos.HangUp(FollowedPhoto);
        Stop();
    }

    /// <summary>Another photo of the moon, for who points at Voyager later.</summary>
    public override IEnumerator PlayAgain(SpacecraftView guest)
    {
        // Who follows the moon points at a lot of other things, and none of those may ask for attention
        _minigameController.Begin(_game);
        Begin(guest);
        _hasSaidBreath = true;
        yield return TurnAlong();
        yield return new WaitForSeconds(AfterPhoto);
        _photos.HangUp(FollowedPhoto);
        Stop();
        _minigameController.End();
    }

    private void Begin(SpacecraftView guest)
    {
        _guest = guest;
        _isPlaying = true;
        _photos.Use(true);
        _film ??= new LongExposure(_filmMaterial, _stars, ViewfinderView.Field);
        _viewfinder.Film = _film.Film;
    }

    private void Stop()
    {
        _isPlaying = false;
        _isOpen = false;
        _viewfinder.IsShown = false;
        _moon.Hide();
        _ring.Hide();
        _hum.Stop();
        if (_guest != null)
            _guest.LookAt(null);
        if (!_playerRig.HasBeams)
            _playerRig.ShowBeams(true);
    }

    // --- The first photo ---

    /// <summary>The camera doesn't move, so the moon goes through the photo from one side to the other.</summary>
    private IEnumerator StandStill()
    {
        _aim = DirectionAt(_still.At(.5f));
        StartLooking();
        yield return new WaitForSeconds(BeforeMoon);
        _moonNow = DirectionAt(_still.At(0));
        OpenShutter();
        for (var part = 0f; part < 1;)
        {
            yield return null;
            if (_menuModel.IsOpen)
                continue;

            part += Time.deltaTime / _still.Duration;
            ShowMoon(_still, part);
            Expose(_still.Size, StillLight, StillStars);
            _hum.pitch = Mathf.Lerp(LowestPitch, HighestPitch, part);
        }

        yield return Show(StillPhoto);
    }

    // --- The second photo ---

    private IEnumerator TurnAlong()
    {
        for (var tries = 1; ; tries++)
        {
            yield return Follow(tries == 1 ? FirstPull : FullPull);
            yield return Show(FollowedPhoto);
            yield return _minigameController.WaitForLine();
            if (_light >= LeastLight && Mathf.Sqrt(_spread) < MostBlur || tries == MostTries)
                yield break;

            _minigameController.Say(_game, SmearLine, _guest.Mouth);
        }
    }

    /// <summary>The moon goes past, and the frame goes along with the player until there is enough light on the film.</summary>
    /// <param name="pull">From 0 to 1: how much of the way to the moon the frame goes by itself</param>
    private IEnumerator Follow(float pull)
    {
        var (part, quiet, speed, wasAlone) = (0f, 0f, 0f, false);
        NearFarInteractor handBefore = null;
        _aim = _moonNow = DirectionAt(_along.At(0));
        TakeNewFilm();
        StartLooking();
        while (part < 1 && _light < 1)
        {
            yield return null;
            ShowBeams();
            if (_menuModel.IsOpen)
                continue;

            _pointer.Aim(ToWorld(_moonNow), HandReach);
            quiet = IsOnMoon ? 0 : quiet + (_minigameController.IsTalking ? 0 : Time.deltaTime);
            var isAlone = quiet > LongestWait;
            // Voyager takes over, or somebody who only looked at first now points with their hand. The frame jumps a bit then
            var hasTime = (1 - part) * _along.Duration > LightNeeded + MostPatience;
            if (isAlone && !wasAlone || _pointer.Hand != handBefore && hasTime)
                TakeNewFilm();
            (wasAlone, handBefore) = (isAlone, _pointer.Hand);

            // It waits until somebody follows it. As soon as the shutter is open, it goes on at its own speed
            var isMoving = _isOpen || isAlone || IsOnMoon;
            speed = Mathf.MoveTowards(speed, isMoving ? 1 : 0, Time.deltaTime / SpeedUpDuration);
            part += speed * Time.deltaTime / _along.Duration;
            ShowMoon(_along, part);
            MoveFrame(isAlone ? 1 : pull, isAlone);
            Gather(isMoving && Vector3.Angle(_aim, _moonNow) < SeenWithin);
        }
    }

    /// <summary>The player points at the moon, or almost.</summary>
    private bool IsOnMoon => _pointer.Direction is { } direction && Vector3.Angle(direction, ToWorld(_moonNow)) < PullsWithin;

    private void TakeNewFilm()
    {
        _isOpen = false;
        _light = _seen = _steady = 0;
        _hum.Stop();
        _film.Clear();
    }

    /// <summary>The shutter opens as soon as the moon is still in the frame, and then it stays open.</summary>
    private void Gather(bool isSeen)
    {
        if (!_isOpen && IsReady(isSeen))
            OpenShutter();
        if (_isOpen)
            Expose(_along.Size, 1 / LightNeeded, FollowedStars);
        if (_isOpen && isSeen)
            _light += Time.deltaTime / LightNeeded;

        _viewfinder.IsOnTarget = isSeen;
        _hum.pitch = Mathf.Lerp(LowestPitch, HighestPitch, _light);
        _ringStrength = Mathf.Lerp(_ringStrength, isSeen ? .55f : 1, Smoothing.Step(RingSpeed));
        _ring.Show(_moon.Place, _along.Size / 2 + RingAroundMoon, _ringStrength * _moonStrength, 1, _light);
        if (_light < BreathAfter || _hasSaidBreath || _minigameController.IsTalking)
            return;

        _hasSaidBreath = true;
        _minigameController.Tell(_game, BreathLine);
    }

    private bool IsReady(bool isSeen)
    {
        var place = PlaceInFrame;
        var isStill = Vector2.Distance(place, _placeBefore) < SteadySpeed * Time.deltaTime;
        _placeBefore = place;
        _seen = isSeen ? _seen + Time.deltaTime : 0;
        _steady = isSeen && isStill ? _steady + Time.deltaTime : 0;
        return _steady > SteadyDuration || _seen > MostPatience;
    }

    /// <summary>From the middle of the frame to the moon, in degrees.</summary>
    private Vector2 PlaceInFrame => Vector2.Scale(_film.PlaceOf(_moonNow, CameraTurn), ViewfinderView.Field / 2);

    /// <param name="isAlone">Nobody has pointed at the moon for a while, so Voyager goes along with it on its own</param>
    private void MoveFrame(float pull, bool isAlone)
    {
        var goal = isAlone ? _moonNow : _aim;
        if (!isAlone && _pointer.Direction is { } direction)
        {
            var pointed = ToPlace(direction);
            var near = 1 - Mathf.SmoothStep(0, 1, Mathf.InverseLerp(PullsWithin / 2, PullsWithin, Vector3.Angle(pointed, _moonNow)));
            goal = Vector3.Slerp(pointed, _moonNow, pull * near);
        }

        _aim = Vector3.Slerp(_aim, goal, Smoothing.Step(FrameSpeed));
        Look();
    }

    private void ShowMoon(Passage way, float part)
    {
        _moonNow = DirectionAt(way.At(part));
        _moonStrength = Mathf.MoveTowards(_moonStrength, part < LeavesAfter ? 1 : 0, Time.deltaTime / FadeDuration);
        _moon.Show(ToWorld(_moonNow), way.Size, Mathf.SmoothStep(0, 1, _moonStrength));
    }

    // --- Taking a photo ---

    private void StartLooking()
    {
        _moonStrength = _ringStrength = 0;
        _viewfinder.IsShown = true;
        _guest.Feel(InPhoto);
        Look();
    }

    /// <summary>Voyager looks at the same thing as the player.</summary>
    private void Look()
    {
        var direction = ToWorld(_aim);
        _viewfinder.Turn = Quaternion.LookRotation(direction);
        _body.Face(direction);
        _guest.LookAt(_eye.position + direction * SkyDistance);
    }

    private void OpenShutter()
    {
        _isOpen = true;
        _film.Clear();
        _last = (CameraTurn, _moonNow);
        _middle = Vector2.zero;
        _spread = _exposed = 0;
        _shutterSound.Play();
        _viewfinder.Click();
        _hum.volume = 0;
        _hum.pitch = LowestPitch;
        _hum.Play();
    }

    private Quaternion CameraTurn => Quaternion.LookRotation(_aim);

    /// <summary>For every frame: the light that comes in now.</summary>
    /// <param name="size">Of the moon, in degrees</param>
    /// <param name="moonLight">In a second, and so is the light of the stars</param>
    private void Expose(float size, float moonLight, float starLight)
    {
        var now = (CameraTurn, _moonNow);
        _film.Expose(_last, now, size, moonLight * Time.deltaTime, starLight * Time.deltaTime);
        _last = now;
        _hum.volume = Mathf.Lerp(_hum.volume, HumVolume, Smoothing.Step(HumSpeed));

        var place = PlaceInFrame;
        _exposed += Time.deltaTime;
        var before = place - _middle;
        _middle += before * (Time.deltaTime / _exposed);
        _spread = Mathf.Lerp(_spread, Vector2.Dot(before, place - _middle), Time.deltaTime / _exposed);
    }

    /// <summary>The shutter closes, and the photo comes out. It is dark at first, and then the picture comes.</summary>
    private IEnumerator Show(int photo)
    {
        _isOpen = false;
        _hum.Stop();
        _viewfinder.Click();
        _viewfinder.IsShown = false;
        _viewfinder.IsOnTarget = false;
        _ring.Hide();
        _moon.Hide();
        _pictures[photo] = _pictures[photo] != null ? _pictures[photo] : SlitCameraView.MakePhoto();
        _film.Develop(_pictures[photo]);
        _printSkins[photo].SetTexture(BaseMap, _pictures[photo]);
        Darken(photo, 0);
        _photos.Take(photo, _eye.position);
        ShowBeams();
        _body.FacePlayer();
        _guest.LookAt(null);
        _guest.Feel(Proud);
        for (var time = 0f; time < DevelopDuration; time += Time.deltaTime)
        {
            Darken(photo, Mathf.Pow(time / DevelopDuration, 2));
            yield return null;
        }

        Darken(photo, 1);
    }

    /// <param name="light">From 0 to 1: how much of the picture there is</param>
    private void Darken(int photo, float light) => _printSkins[photo].SetColor(BaseColor, new Color(light, light, light));

    /// <summary>Whoever follows the moon sees where they point: that is where the frame is. In the menu they need their beams.</summary>
    private void ShowBeams()
    {
        var isNeeded = !_isPlaying || !_viewfinder.IsShown || _menuModel.IsOpen;
        if (_playerRig.HasBeams != isNeeded)
            _playerRig.ShowBeams(isNeeded);
    }

    private Vector3 ToWorld(Vector3 direction) => transform.rotation * direction;

    private Vector3 ToPlace(Vector3 direction) => Quaternion.Inverse(transform.rotation) * direction;

    /// <param name="angles">To the right and up, in degrees</param>
    private static Vector3 DirectionAt(Vector2 angles) => Quaternion.Euler(-angles.y, angles.x, 0) * Vector3.forward;

    /// <summary>How the moon goes past. All places are in degrees to the right and up, for a player who looks ahead.</summary>
    [Serializable]
    private class Passage
    {
        public Vector2 From;
        [Tooltip("Halfway it is here")]
        public Vector2 Over;
        public Vector2 To;
        [Tooltip("How large the moon looks, in degrees")]
        public float Size;
        [Tooltip("In seconds")]
        public float Duration;

        /// <param name="part">From 0 to 1</param>
        public Vector2 At(float part)
        {
            var bend = 2 * Over - (From + To) / 2;
            return Vector2.Lerp(Vector2.Lerp(From, bend, part), Vector2.Lerp(bend, To, part), part);
        }
    }
}
