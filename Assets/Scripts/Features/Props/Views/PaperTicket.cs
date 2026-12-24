using DG.Tweening;
using UnityEngine;

/// <summary>A paper ticket that waits in a box with keys, and comes out of the slot below it in a few pulls.</summary>
public class PaperTicket : MonoBehaviour
{
    private const float InBox = .058f;
    private const float Out = -.045f;
    private const int Pulls = 4;
    private const float PullDuration = .105f;

    [SerializeField, Tooltip("On the box, because the ticket itself is off until it is printed")]
    private AudioSource _audioSource;

    [SerializeField]
    private AudioClip _sound;

    [SerializeField]
    private PropWords _words;

    private Sequence _pulls;

    /// <summary>Prints where the ticket goes: a planet, or space when there is none.</summary>
    public void Print(PlanetInfo planet = null)
    {
        gameObject.SetActive(true);
        _words.Show(planet);
        _audioSource.PlayOneShot(_sound);

        _pulls.Kill();
        transform.localPosition = Height(InBox);
        _pulls = DOTween.Sequence().SetLink(gameObject);
        for (var pull = 1; pull <= Pulls; pull++)
            _pulls.Append(transform.DOLocalMoveY(Mathf.Lerp(InBox, Out, (float)pull / Pulls), PullDuration).SetEase(Ease.OutCubic));
    }

    public void PutBack()
    {
        _pulls.Kill();
        gameObject.SetActive(false);
    }

    private Vector3 Height(float height) => new(transform.localPosition.x, height, transform.localPosition.z);
}
