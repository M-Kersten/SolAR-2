using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The old ship's horn of the robot. It has three pipes, and needs no breath: the wind of the planet blows it. The robot gets
/// it out of its backpack and screws it on the rail of the deck. After the game it goes back.
/// </summary>
public class HornView : MonoBehaviour
{
    private const float FlightDuration = 1.15f;
    /// <summary>The thud is .45 seconds into its clip, and it has to come when the horn is on the rail.</summary>
    private const float ThudInClip = .45f;
    /// <summary>In degrees per second. That is a shake of 3 degrees, and the robot feels it too.</summary>
    private const float ClampKnock = 120;
    /// <summary>The robot keeps its hand on it for a moment, to see if it stays there.</summary>
    private const float ClampDuration = .55f;

    private const float LidAngle = 78;
    private const float LidSpeed = 13;
    /// <summary>The wind has to get in first, and then there is sound.</summary>
    private const float WindDuration = .28f;
    private const float LidOpenDuration = 1.9f;
    /// <summary>Between the rings of two pipes, in seconds.</summary>
    private const float BetweenRings = .13f;

    /// <summary>With the scoop, in metres.</summary>
    private static readonly Vector2 Size = new(.4f, .9f);

    [SerializeField, Tooltip("From low to high")]
    private HornPipeView[] _pipes;

    [SerializeField, Tooltip("Where the robot holds it")]
    private Transform _grip;

    [SerializeField, Tooltip("On the scoop for the wind. Zero is its hinge")]
    private Transform _lid;

    [SerializeField]
    private CloudRingView _rings;

    [SerializeField]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _takeSound;

    [SerializeField]
    private AudioClip _clampSound;

    [SerializeField]
    private AudioClip _windSound;

    private BotController _botController;
    private BotModel _botModel;
    private PlayerRig _playerRig;
    private Flight _flight;
    private readonly Spring _shake = new(28, .25f);
    /// <summary>On the rail.</summary>
    private Vector3 _place;
    private Quaternion _turn;
    private Quaternion _lidTurn;
    private bool _isOnRail;
    private float _lidOpenUntil;
    /// <summary>From 0 to 1.</summary>
    private float _lidOpen;

    public IReadOnlyList<HornPipeView> Pipes => _pipes;

    private void Awake()
    {
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _playerRig = App.Get<PlayerRig>();
        _flight = new Flight(transform, FlightDuration);
        _place = transform.localPosition;
        _turn = transform.localRotation;
        _lidTurn = _lid.localRotation;
        transform.localScale = Vector3.zero;
    }

    /// <summary>The player left in the middle of the game.</summary>
    public void Hide()
    {
        _botController.PutAway(_grip);
        _isOnRail = false;
        _playerRig.InUse = null;
        transform.localScale = Vector3.zero;
        foreach (var pipe in _pipes)
            pipe.Rest();
    }

    /// <summary>It flies out of the backpack, and the robot flies along with it to the rail.</summary>
    public IEnumerator Bring()
    {
        foreach (var pipe in _pipes)
            pipe.Rest();
        _isOnRail = true;
        _flight.Begin();
        _audioSource.PlayOneShot(_takeSound);
        _botController.Bring(_grip, BotHand.Left);
        yield return new WaitForSeconds(FlightDuration - ThudInClip);
        _audioSource.PlayOneShot(_clampSound);
        yield return new WaitUntil(() => _flight.IsOver);
        _shake.Push(Vector3.right * ClampKnock);
        _playerRig.Vibrate(.3f, .05f);
        _playerRig.InUse = (transform.position + Vector3.up * (Size.y / 2), Size);
        yield return new WaitForSeconds(ClampDuration);
        _botController.PutAway(_grip);
    }

    public void PutAway()
    {
        _isOnRail = false;
        _playerRig.InUse = null;
        _flight.Begin();
        _audioSource.PlayOneShot(_takeSound);
    }

    /// <summary>The lid on the scoop opens. It goes on when there is enough wind to call.</summary>
    public IEnumerator LetWindIn()
    {
        _lidOpenUntil = Time.time + WindDuration + LidOpenDuration;
        _audioSource.PlayOneShot(_windSound);
        yield return new WaitForSeconds(WindDuration);
    }

    /// <summary>
    /// The wind blows these pipes, and a ring of cloud flies off from each of them. It goes on when the first one is there.
    /// </summary>
    /// <param name="target">In the world</param>
    /// <param name="volume">From 0 to 1</param>
    public IEnumerator Call(Vector3 target, float volume, params HornPipeView[] pipes)
    {
        foreach (var pipe in pipes)
            pipe.Call(volume);

        var arrival = 0f;
        foreach (var pipe in pipes)
        {
            var duration = _rings.Blow(pipe.Opening, target);
            arrival = arrival == 0 ? Time.time + duration : arrival;
            yield return new WaitForSeconds(BetweenRings);
        }

        yield return new WaitUntil(() => Time.time >= arrival);
    }

    /// <summary>Before the robot, that follows it.</summary>
    private void Update()
    {
        if (_isOnRail)
        {
            var shake = Quaternion.Euler(_shake.Move(Vector3.zero, Time.deltaTime));
            _flight.Move(transform.parent.TransformPoint(_place), transform.parent.rotation * _turn * shake, 1);
        }
        else if (_botModel.Backpack != null)
            _flight.Move(_botModel.Backpack.position, _botModel.Backpack.rotation, 0);

        _lidOpen = Mathf.Lerp(_lidOpen, Time.time < _lidOpenUntil ? 1 : 0, Smoothing.Step(LidSpeed));
        _lid.localRotation = _lidTurn * Quaternion.Euler(LidAngle * _lidOpen, 0, 0);
    }
}
