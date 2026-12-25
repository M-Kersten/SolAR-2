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

    [SerializeField, Tooltip("Who it is, switched off. Every visit gets a new copy, because its story has to start again")]
    private GameObject _visitor;

    [SerializeField]
    private AudioSource _flightSound;

    /// <summary>To let it say something.</summary>
    public AudioSource Voice => _flightSound;
    /// <summary>Only while it is here.</summary>
    public SpacecraftView Guest => _guest.GetComponentInChildren<SpacecraftView>();

    private PlayerRig _playerRig;
    private Vector3 _place;
    private Vector3 _from;
    private GameObject _guest;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _place = transform.localPosition;
    }

    /// <param name="direction">Where the player sees it now, in the sky</param>
    /// <param name="onLeftSky">The dot in the sky can go: from now on this is it</param>
    public Coroutine Arrive(Vector3 direction, Action onLeftSky)
    {
        SendHome();
        _from = transform.parent.InverseTransformPoint(_playerRig.Camera.transform.position + direction * FarAway);
        Show(1);
        _guest = Instantiate(_visitor, transform, false);
        _guest.SetActive(true);
        _flightSound.Play();
        onLeftSky();
        return StartCoroutine(Fly(1, 0, ArrivalDuration));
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
        if (_guest != null)
            Destroy(_guest);
    }

    private IEnumerator FlyOff()
    {
        _flightSound.Play();
        yield return Fly(0, 1, DepartureDuration);
        Destroy(_guest);
    }

    private IEnumerator Fly(float from, float to, float duration)
    {
        for (var time = 0f; time < duration; time += Time.deltaTime)
        {
            Show(Mathf.Lerp(from, to, Mathf.SmoothStep(0, 1, time / duration)));
            yield return null;
        }

        Show(to);
    }

    /// <param name="away">1 is in the sky, 0 is next to the player</param>
    private void Show(float away)
    {
        // Slower when it is close, like somebody who lands carefully
        transform.localPosition = Vector3.Lerp(_place, _from, away * away);
        transform.localScale = Vector3.one * Mathf.Lerp(1, SmallestScale, away);
    }
}
