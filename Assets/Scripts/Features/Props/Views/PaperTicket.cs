using System;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// A paper ticket that waits in a box with keys, and comes out of the slot below it in a few pulls. The machine doesn't pull
/// evenly, and what hangs out of it nods.
/// </summary>
public class PaperTicket : MonoBehaviour
{
    private const float InBox = .058f;
    private const float Out = -.045f;
    /// <summary>Of the slot, in the box. The ticket turns around that.</summary>
    private const float Slot = -.048f;

    // In seconds. Together with the steps back they are as long as the sound
    private static readonly float[] Pulls = { .09f, .12f, .08f, .13f };
    private const float SlipDuration = .02f;
    /// <summary>In metres. The roller lets go for a moment.</summary>
    private const float Slip = .0015f;

    // How it hangs out: a little to the player, and it nods after every pull. In degrees
    private const float HangingAngle = 6;
    private const float Nod = 60;
    private const float Weight = .034f;
    private const float Damping = 8;

    [SerializeField, Tooltip("On the box, because the ticket itself is off until it is printed")]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _sound;

    [SerializeField]
    private PropWords _words;

    private readonly Swing _swing = new(Weight, Damping);
    private Sequence _pulls;
    private Vector3 _slot;
    private float _height;

    /// <summary>The machine pulls, so the box that hangs around it moves a bit too.</summary>
    public event Action OnPulled;

    private void Awake() => _slot = new Vector3(transform.localPosition.x, Slot, transform.localPosition.z);

    /// <summary>Prints where the ticket goes: a planet, or space when there is none.</summary>
    public void Print(PlanetInfo planet = null)
    {
        gameObject.SetActive(true);
        _words.Show(planet);
        _audioSource.PlayOneShot(_sound);

        _pulls.Kill();
        _swing.Rest();
        _height = InBox;
        Hang(0);
        _pulls = DOTween.Sequence().SetLink(gameObject);
        for (var pull = 1; pull <= Pulls.Length; pull++)
        {
            var isLast = pull == Pulls.Length;
            var height = Mathf.Lerp(InBox, Out, (float)pull / Pulls.Length);
            _pulls.AppendCallback(Pull);
            _pulls.Append(Slide(height, Pulls[pull - 1]).SetEase(Ease.OutCubic));
            if (!isLast)
                _pulls.Append(Slide(height + Slip, SlipDuration).SetEase(Ease.InQuad));
        }
    }

    public void PutBack()
    {
        _pulls.Kill();
        gameObject.SetActive(false);
    }

    private void Pull()
    {
        _swing.Push(Nod);
        OnPulled?.Invoke();
    }

    private Tween Slide(float height, float duration) => DOTween.To(() => _height, value => _height = value, height, duration);

    private void LateUpdate() => Hang(Time.deltaTime);

    /// <summary>The part that is out of the slot can move, and the slot holds the rest.</summary>
    private void Hang(float time)
    {
        var parent = transform.parent;
        var swing = _swing.Move(parent.position, parent.rotation, time);
        var isOut = Mathf.InverseLerp(InBox, Out, _height);
        var turn = Quaternion.Slerp(Quaternion.identity, Quaternion.AngleAxis(HangingAngle, Vector3.right) * swing, isOut);
        transform.SetLocalPositionAndRotation(_slot + turn * (Vector3.up * (_height - Slot)), turn);
    }
}
