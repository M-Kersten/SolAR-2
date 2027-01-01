using System;
using UnityEngine;

/// <summary>
/// One of the passports on the counter: one journey that is saved. A tag says how far it is. The player takes it by pressing the
/// whole passport, and then it stands higher than the others.
/// </summary>
[RequireComponent(typeof(PropButton), typeof(AudioSource))]
public class CounterPassportView : MonoBehaviour
{
    // In metres, along the board that it leans on, and to the player
    private const float ChosenLift = .024f;
    private const float ChosenForward = .01f;
    private const float PointedAtLift = .006f;
    private const float Speed = 13;

    [SerializeField, Tooltip("With the tag. This moves, the target doesn't")]
    private Transform _book;

    [SerializeField]
    private PropWords _tag;

    [SerializeField]
    private PropGlow _glow;

    [SerializeField]
    private AudioClip _takeSound;

    private AudioSource _audioSource;
    private PropButton _button;
    private Vector3 _place;
    private bool _isChosen;
    private bool _isPointedAt;

    public event Action OnPressed;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _button = GetComponent<PropButton>();
        _place = _book.localPosition;
        _button.OnPointedAtChanged += PointAt;
        _button.OnPressed += Press;
    }

    private Vector3 Goal
    {
        get
        {
            var lift = (_isChosen ? ChosenLift : 0) + (_isPointedAt ? PointedAtLift : 0);
            return _place + new Vector3(0, lift, _isChosen ? -ChosenForward : 0);
        }
    }

    private void Update() => _book.localPosition = Vector3.Lerp(_book.localPosition, Goal, Smoothing.Step(Speed));

    public void SetEnabled(bool isEnabled) => _button.SetEnabled(isEnabled);

    /// <param name="answers">How many have answered the question of the story. 0 is a new passport</param>
    public void Show(bool isChosen, int answers)
    {
        _isChosen = isChosen;
        _tag.Show($"answers-{answers}");
    }

    /// <summary>The player comes to the kiosk, and nothing moves yet.</summary>
    public void Rest()
    {
        _isPointedAt = _glow.IsPointedAt = false;
        _book.localPosition = Goal;
    }

    private void PointAt(bool isPointedAt) => _isPointedAt = _glow.IsPointedAt = isPointedAt;

    private void Press()
    {
        _audioSource.PlayOneShot(_takeSound);
        OnPressed?.Invoke();
    }
}
