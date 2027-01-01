using System.Collections;
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// A pale stone to draw on, with a piece of black rock. That is full of graphite, just like a pencil. The player draws by touching the stone, or by
/// pointing at it: then the black rock goes there. There is no wind or rain that wipes it out, so the drawing is still there on the next visit.
/// </summary>
public class SlabDrawingView : SightView
{
    // What the player can point at
    private const int TheStone = 0;
    private const int TheCloth = 1;

    // The last parts of the names of the lines, in the settings of the game
    private const string DrawMoment = "Draw";
    private const string ArtistMoment = "Artist";
    private const string WipeMoment = "Wipe";

    // In seconds
    private const float TakeTime = .6f;
    /// <summary>After the last line, before the robot says something about it.</summary>
    private const float RestTime = 2.4f;
    /// <summary>
    /// The same for a player who doesn't know what to draw, or who draws something small. Shorter than the robot waits before he
    /// asks to go on, because he first tells what this rock is.
    /// </summary>
    private const float LongestWait = 11;
    /// <summary>A player who points at the stone and doesn't press doesn't know that yet. Then it draws without that.</summary>
    private const float LongestHover = 2.2f;
    private const float WipeDuration = 2;

    // In metres
    /// <summary>When the hand is so close to the stone, it touches that.</summary>
    private const float TouchDistance = .055f;
    private const float HoverHeight = .035f;
    private const float FurthestFromSlab = 3;
    /// <summary>So much makes a drawing.</summary>
    private const float EnoughLine = .8f;
    /// <summary>The black rock follows the hand with a delay. It only draws where it is, and when it is that close to the stone.</summary>
    private const float Touching = .009f;
    private static readonly Vector3 PlaceInHand = new(0, -.005f, .05f);
    private const float ClothRadius = .13f;
    private const int WipeRows = 4;

    /// <summary>How the rock is held: leaning over, like a pencil in a right hand. In degrees: up, and to the left.</summary>
    private static readonly Vector2 Lean = new(34, 24);
    /// <summary>The cloth lies on its underside, and that has to be against the stone.</summary>
    private static readonly Quaternion FlatOnSlab = Quaternion.Euler(-90, 0, 0);
    private const float ClothHeight = .004f;
    private const float ScratchBuzz = .16f;
    /// <summary>In metres per second, for the strongest buzz.</summary>
    private const float FastLine = .5f;
    private const int PictureWidth = 640;

    private static readonly int Drawing = Shader.PropertyToID("_Drawing");

    [SerializeField, Tooltip("The front of the pale stone. X goes to the right, Y up along the stone, and the player is on the side of -Z")]
    private Transform _slab;

    [SerializeField, Tooltip("Between its edges, in metres. The middle is its origin")]
    private Vector2 _size = new(.90f, .84f);

    [SerializeField, Tooltip("Lies just in front of it")]
    private Renderer _lines;

    [SerializeField, Tooltip("What the player draws with. Its tip is its origin, and that points to +Z")]
    private Transform _rock;

    [SerializeField]
    private Transform _cloth;

    [SerializeField, Tooltip("A press on the pale stone. Holding still is not enough, because the player points at it all the time")]
    private PropButton _press;

    [SerializeField, TextArea, Tooltip("What the robot has drawn already, as StoneDrawing writes it")]
    private string _doodle;

    private MenuModel _menuModel;
    private GuideController _guideController;
    private PassportController _passportController;
    private StoneDrawing _drawing;
    private HandyThing _rockThing;
    private HandyThing _clothThing;
    private Material _skin;
    private InteractorHandedness _hand;
    private bool _isTaken;
    private bool _isInHand;
    private bool _isWiping;
    private bool _drawsByItself;
    private bool _isDrawing;
    private bool _isKept = true;
    private float _hovered;
    private float _rested;
    private int _drawings;
    private Vector3 _lastTip;

    protected override void Awake()
    {
        base.Awake();
        _menuModel = App.Get<MenuModel>();
        _guideController = App.Get<GuideController>();
        _passportController = App.Get<PassportController>();
        _drawing = new StoneDrawing(_size, PictureWidth);
        _skin = _lines.material;
        _skin.SetTexture(Drawing, _drawing.Picture);
        _rockThing = new HandyThing(_rock);
        _clothThing = new HandyThing(_cloth);
        var kept = App.Get<PassportModel>().Drawing;
        _drawing.Read(string.IsNullOrEmpty(kept) ? _doodle : kept);
        _drawing.Print();
        _press.SetEnabled(false);
    }

    protected override void OnDestroy()
    {
        base.OnDestroy();
        _drawing.Dispose();
        Destroy(_skin);
    }

    private void OnDisable() => Keep();

    private void OnApplicationPause(bool isPaused)
    {
        if (isPaused)
            Keep();
    }

    /// <summary>Taking the black rock when it is already in the hand means putting it back.</summary>
    protected override bool CanChoose(int choice) => choice == TheStone || !_drawing.IsEmpty;

    public override IEnumerator Show()
    {
        if (Chosen == TheCloth)
            yield return Wipe();
        else if (_isTaken)
            PutBack();
        else
            yield return TakeAndDraw();
    }

    /// <summary>The player leaves. The rock stays here, and so does the drawing.</summary>
    public override void Restore()
    {
        base.Restore();
        // Who leaves while the cloth is busy did ask for a clean stone
        if (_isWiping)
            WipeOut();
        Keep();
        LetGo();
        UpdateHand();
        _rockThing.Rest();
        _clothThing.Rest();
    }

    private IEnumerator TakeAndDraw()
    {
        _hand = ButtonOf(TheStone).UsedBy;
        _isTaken = true;
        // The words hang below it, so the player sees what they draw
        PlayerRig.InUse = (_slab.position, _size * _slab.lossyScale.x);
        yield return new WaitForSeconds(TakeTime);
        // The player can draw already, also when the robot is still telling something
        var before = _drawing.Length;
        yield return new WaitUntil(() => CanTalk);
        Remark(DrawMoment);
        _rested = 0;
        while (_rested < (_drawing.Length - before > EnoughLine ? RestTime : LongestWait))
        {
            _rested += Time.deltaTime;
            yield return null;
        }

        // The first time there is enough to tell about the rock
        if (_drawings++ != 1)
            yield break;

        yield return new WaitUntil(() => CanTalk);
        Remark(ArtistMoment);
    }

    private void PutBack()
    {
        LetGo();
        UpdateHand();
        Keep();
    }

    private void LetGo()
    {
        // Somewhere else the player can be using something too
        if (_isTaken)
            PlayerRig.InUse = null;
        _isTaken = false;
    }

    /// <summary>
    /// The player points at the pages of the passport with the same hand, and the pale stone is behind them. So the rock goes
    /// back until it is closed.
    /// </summary>
    private void UpdateHand()
    {
        var isInHand = _isTaken && !_menuModel.IsOpen;
        if (isInHand == _isInHand)
            return;

        _isInHand = isInHand;
        StopDrawing();
        _press.SetEnabled(isInHand);
        _rockThing.Leave();
    }

    private void Keep()
    {
        if (_isKept)
            return;

        _isKept = true;
        _passportController.KeepDrawing(_drawing.Write());
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        UpdateHand();
        if (_isInHand)
            Hold();
        else if (!_rockThing.IsThere)
            _rockThing.GoHome();
        if (!_isWiping && !_clothThing.IsThere)
            _clothThing.GoHome();
        _drawing.Print();
    }

    private void Hold()
    {
        var pointer = PlayerRig.PointerOf(_hand);
        var inHand = _rockThing.InHand(pointer, PlaceInHand);
        if (pointer == null || !_rockThing.IsThere)
        {
            StopDrawing();
            _rockThing.Follow(inHand);
            return;
        }

        var tip = _slab.InverseTransformPoint(inHand.position);
        var wantsToDraw = Mathf.Abs(tip.z) < TouchDistance && IsOnSlab(tip);
        if (!wantsToDraw && FindBeam(pointer, out tip))
        {
            _hovered += Time.deltaTime;
            _drawsByItself |= !pointer.hasSelection && _hovered > LongestHover;
            wantsToDraw = pointer.hasSelection || _drawsByItself;
            // Who presses knows how it works
            if (pointer.hasSelection)
                (_hovered, _drawsByItself) = (float.NegativeInfinity, false);
        }
        else if (!wantsToDraw)
        {
            _hovered = Mathf.Min(_hovered, 0);
            StopDrawing();
            _rockThing.Follow(inHand);
            return;
        }

        var goal = _slab.TransformPoint(new Vector3(tip.x, tip.y, wantsToDraw ? 0 : -HoverHeight));
        var aside = _hand == InteractorHandedness.Left ? Lean.y : -Lean.y;
        _rockThing.Follow(new Pose(goal, _slab.rotation * Quaternion.Euler(-Lean.x, aside, 0)));
        // It is the rock that draws, and that is always a bit behind the hand
        var place = _slab.InverseTransformPoint(_rock.position);
        if (wantsToDraw && Mathf.Abs(place.z) < Touching && IsOnSlab(place))
            Draw(place, pointer);
        else
            StopDrawing();
    }

    /// <summary>Where the beam comes to the pale stone.</summary>
    private bool FindBeam(NearFarInteractor pointer, out Vector3 place)
    {
        var origin = pointer.BeamOrigin();
        var from = _slab.InverseTransformPoint(origin.position);
        var way = _slab.InverseTransformDirection(origin.forward);
        var distance = way.z > .05f ? -from.z / way.z : -1;
        place = from + way * distance;
        return distance is > 0 and < FurthestFromSlab && IsOnSlab(place);
    }

    /// <summary>Its corners are broken off, so it is not a real rectangle.</summary>
    private bool IsOnSlab(Vector3 place)
    {
        var (x, y) = (Mathf.Abs(place.x) / _size.x * 2, Mathf.Abs(place.y) / _size.y * 2);
        return x < .90f && y < .90f && x + y < 1.52f;
    }

    private void Draw(Vector3 place, IXRInteractor pointer)
    {
        if (_isDrawing)
        {
            var speed = Vector3.Distance(place, _lastTip) / Mathf.Max(Time.deltaTime, .001f);
            pointer.Vibrate(ScratchBuzz * Mathf.Clamp01(speed / FastLine), Time.deltaTime);
        }

        _isDrawing = true;
        _isKept = false;
        _lastTip = place;
        _rested = 0;
        _drawing.Draw(new Vector2(place.x / _size.x + .5f, place.y / _size.y + .5f));
        // Somebody who draws is not waiting for the robot
        _guideController.GiveTime();
    }

    private void StopDrawing()
    {
        if (!_isDrawing)
            return;

        _isDrawing = false;
        _drawing.Lift();
    }

    /// <summary>The cloth goes over all of it, from the top to the bottom.</summary>
    private IEnumerator Wipe()
    {
        StopDrawing();
        _isWiping = true;
        _clothThing.Leave();
        while (!_clothThing.IsThere)
        {
            _clothThing.Follow(OnSlab(WipePlace(0)));
            yield return null;
        }

        for (var time = 0f; time < WipeDuration; time += Time.deltaTime)
        {
            var place = WipePlace(time / WipeDuration);
            _clothThing.Follow(OnSlab(place));
            var wiped = _slab.InverseTransformPoint(_cloth.position);
            _drawing.Wipe(new Vector2(wiped.x / _size.x + .5f, wiped.y / _size.y + .5f), ClothRadius);
            yield return null;
        }

        WipeOut();
        _clothThing.Leave();
        yield return new WaitUntil(() => CanTalk);
        Remark(WipeMoment);
    }

    private void WipeOut()
    {
        _drawing.Clear();
        _isKept = false;
        _isWiping = false;
    }

    private Pose OnSlab(Vector2 place) => new(_slab.TransformPoint(new Vector3(place.x, place.y, -ClothHeight)), _slab.rotation * FlatOnSlab);

    private Vector2 WipePlace(float passed)
    {
        var aside = Mathf.PingPong(passed * WipeRows, 1);
        return new Vector2(Mathf.Lerp(-.42f, .42f, Mathf.SmoothStep(0, 1, aside)) * _size.x, Mathf.Lerp(.36f, -.38f, passed) * _size.y);
    }
}
