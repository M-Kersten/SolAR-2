using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// Something that the robot has in its backpack for the player. The robot holds it out, and when the player takes it, it flies
/// to that hand. There it stays until the game puts it away. While the player has the menu open it gets out of the way.
/// </summary>
public abstract class BackpackThingView : MonoBehaviour
{
    private const float FlightDuration = .55f;
    private const float HideDuration = .2f;

    [SerializeField]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _takeSound;

    private BotController _botController;
    private BotModel _botModel;
    private MenuModel _menuModel;
    private Flight _flight;
    private Holder _holder;
    private InteractorHandedness _hand;
    /// <summary>From 0 to 1.</summary>
    private float _shown = 1;

    public bool IsTaken => _holder == Holder.Player;

    /// <summary>The player has it in their hand and can use it.</summary>
    protected bool IsInUse => IsTaken && _flight.IsOver && !_menuModel.IsOpen;
    /// <summary>What the player points at to take it. The drawn circle comes around this.</summary>
    protected abstract Transform OfferedPart { get; }
    /// <summary>The hand that has it. Null when the headset doesn't see that hand, and when nobody has taken it.</summary>
    protected NearFarInteractor Pointer => IsTaken ? PlayerRig.PointerOf(_hand) : null;
    protected PlayerRig PlayerRig { get; private set; }
    protected AudioSource AudioSource => _audioSource;

    protected virtual void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _menuModel = App.Get<MenuModel>();
        PlayerRig = App.Get<PlayerRig>();
        _flight = new Flight(transform, FlightDuration);
        transform.localScale = Vector3.zero;

        _botModel.OnBotStateChanged += FollowRobot;
        _botModel.OnHeardYes += GoToPlayer;
    }

    protected virtual void OnDestroy()
    {
        _botModel.OnBotStateChanged -= FollowRobot;
        _botModel.OnHeardYes -= GoToPlayer;
    }

    /// <summary>The robot comes closer with it, and waits until the player takes it.</summary>
    public void Offer() => _botController.OfferThing(OfferedPart);

    /// <summary>Back into the backpack of the robot, from the hand of the player or that of the robot.</summary>
    public void PutAway()
    {
        _botController.WithdrawThing();
        GoTo(Holder.Backpack);
    }

    /// <summary>The player feels that something happens to it.</summary>
    protected void Vibrate(float strength, float duration)
    {
        var pointer = Pointer;
        if (pointer != null)
            pointer.Vibrate(strength, duration);
    }

    /// <summary>It is on its way to the player, from here.</summary>
    protected virtual void Leave(Vector3 place, Quaternion turn) { }

    /// <summary>For every frame, before it moves.</summary>
    protected virtual void Aim() { }

    /// <summary>For every frame, when it has moved.</summary>
    protected virtual void Use() { }

    protected abstract (Vector3 Place, Quaternion Turn) PoseWithRobot(Vector3 robotHand);
    protected abstract (Vector3 Place, Quaternion Turn) PoseWithPlayer();

    /// <summary>The robot takes it out as soon as it holds out its hand, and puts it away when it needs that hand.</summary>
    private void FollowRobot()
    {
        if (!IsTaken)
            GoTo(_botModel.CurrentBotState == BotState.OfferThing && _botModel.Thing == OfferedPart ? Holder.Robot : Holder.Backpack);
    }

    private void GoToPlayer(Transform playerHand)
    {
        if (_holder != Holder.Robot)
            return;

        _hand = _botModel.AnsweringHand;
        Leave(transform.position, transform.rotation);
        GoTo(Holder.Player);
    }

    private void GoTo(Holder holder)
    {
        if (_holder == holder)
            return;

        _holder = holder;
        _flight.Begin();
        _audioSource.PlayOneShot(_takeSound);
    }

    /// <summary>After the hands have moved.</summary>
    private void LateUpdate()
    {
        Aim();
        _shown = Mathf.MoveTowards(_shown, _menuModel.IsOpen ? 0 : 1, Time.deltaTime / HideDuration);
        var (place, turn) = _holder switch
        {
            Holder.Player => PoseWithPlayer(),
            Holder.Robot => PoseWithRobot(_botModel.OfferedHand.position),
            _ => (_botModel.Backpack.position, _botModel.Backpack.rotation)
        };
        _flight.Move(place, turn, _holder == Holder.Backpack ? 0 : _shown);
        Use();
    }

    private enum Holder
    {
        Backpack,
        Robot,
        Player
    }
}
