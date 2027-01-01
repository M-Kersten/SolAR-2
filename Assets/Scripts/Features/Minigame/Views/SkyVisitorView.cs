using System;
using System.Collections;
using UnityEngine;

/// <summary>Somebody who comes down from the sky, stays with the player for a while, and flies off again.</summary>
public class SkyVisitorView : MonoBehaviour
{
    private const float FarAway = 45;
    private const float ArrivalDuration = 3.4f;
    private const float DepartureDuration = 1.6f;
    // From far away it is a dot already, so it can start there without a jump
    private const float SmallestScale = .15f;
    /// <summary>It gets larger evenly. With a plain square it would shoot past in the last second.</summary>
    private const float Evenness = 2.9f;
    /// <summary>It comes in a curve, from the side where its place is. In metres</summary>
    private const float Curve = 1.8f;
    /// <summary>In that curve it leans over, in degrees.</summary>
    private const float Bank = 12;
    /// <summary>In metres per second, when it stops. It goes 4 centimetres too low and comes back.</summary>
    private const float LandingSpeed = .42f;
    // The clip gets loud after 1.5 seconds. It is loudest when it comes past, or when it leaves
    private const float ArrivalSoundDelay = .55f;
    private const float DepartureSoundStart = .95f;

    [SerializeField, Tooltip("Who it is, switched off. Every visit gets a new copy, because its story has to start again")]
    private GameObject _visitor;

    [SerializeField]
    private AudioSource _flightSound;

    /// <summary>To let it say something.</summary>
    public AudioSource Voice => _flightSound;
    /// <summary>Only while it is here.</summary>
    public SpacecraftView Guest { get; private set; }

    private PlayerRig _playerRig;
    private Vector3 _place;
    private Quaternion _turn;
    private Vector3 _from;
    private Vector3 _way;
    private Vector3 _side;
    private float _bank;
    private GameObject _guest;
    private readonly Spring _landing = new(6, .45f);
    private bool _isHere;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _place = transform.localPosition;
        _turn = transform.localRotation;
    }

    /// <summary>It comes to rest, while it already tells something.</summary>
    private void Update()
    {
        if (_isHere)
            transform.localPosition = _place + _landing.Move(Vector3.zero, Time.deltaTime);
    }

    /// <param name="direction">Where the player sees it now, in the sky</param>
    /// <param name="onLeftSky">The dot in the sky can go: from now on this is it</param>
    public Coroutine Arrive(Vector3 direction, Action onLeftSky)
    {
        SendHome();
        var eyes = transform.parent.InverseTransformPoint(_playerRig.Camera.transform.position);
        _from = eyes + transform.parent.InverseTransformDirection(direction) * FarAway;
        _way = (_place - _from).normalized;
        _side = Vector3.Cross(Vector3.up, _way).normalized;
        // Never through the face of the player
        var goesRight = Vector3.Dot(_side, _place - eyes) >= 0;
        _side = goesRight ? _side : -_side;
        _bank = goesRight ? Bank : -Bank;
        Show(1);
        _guest = Instantiate(_visitor, transform, false);
        _guest.SetActive(true);
        Guest = _guest.GetComponentInChildren<SpacecraftView>();
        _flightSound.PlayDelayed(ArrivalSoundDelay);
        onLeftSky();
        return StartCoroutine(FlyIn());
    }

    public void Leave()
    {
        if (_guest == null)
            return;

        StopAllCoroutines();
        StartCoroutine(FlyOff());
    }

    private void SendHome()
    {
        StopAllCoroutines();
        _isHere = false;
        if (_guest != null)
            Destroy(_guest);
    }

    private IEnumerator FlyIn()
    {
        for (var time = 0f; time < ArrivalDuration; time += Time.deltaTime)
        {
            Show(1 - Mathf.SmoothStep(0, 1, time / ArrivalDuration));
            yield return null;
        }

        Show(0);
        _landing.Jump(Vector3.zero);
        _landing.Push(Vector3.down * LandingSpeed);
        _isHere = true;
    }

    /// <summary>It goes faster and faster, and never brakes.</summary>
    private IEnumerator FlyOff()
    {
        _isHere = false;
        _flightSound.PlayFrom(DepartureSoundStart);
        for (var time = 0f; time < DepartureDuration; time += Time.deltaTime)
        {
            Show(Mathf.Pow(time / DepartureDuration, 1.6f));
            yield return null;
        }

        Destroy(_guest);
    }

    /// <param name="away">1 is in the sky, 0 is next to the player</param>
    private void Show(float away)
    {
        // Slower when it is close, like somebody who lands carefully
        var far = (Mathf.Exp(Evenness * away) - 1) / (Mathf.Exp(Evenness) - 1);
        // Largest at two thirds of the way. There that is 7 degrees aside
        var aside = Curve * 6.75f * away * away * (1 - away);
        transform.localPosition = Vector3.Lerp(_place, _from, far) + _side * aside;
        transform.localRotation = Quaternion.AngleAxis(_bank * Mathf.Sin(away * Mathf.PI), _way) * _turn;
        transform.localScale = Vector3.one * Mathf.Lerp(1, SmallestScale, away);
    }
}
