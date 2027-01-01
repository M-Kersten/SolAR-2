using System.Collections;
using DG.Tweening;
using UnityEngine;

/// <summary>
/// The travel poster of the planet where the player is, with the picture that they just made there. The robot takes it out of
/// its backpack and holds it, and it rolls down from its rod like the ones in space.
/// </summary>
[RequireComponent(typeof(AudioSource))]
public class SouvenirPosterView : MonoBehaviour
{
    // In metres
    private const float Distance = 1.35f;
    private const float RodAboveEyes = .31f;

    // In seconds
    private const float FlightDuration = 1.1f;
    private const float UnrollDuration = .9f;
    private const float RollUpDuration = .4f;
    private const float StowDuration = .5f;

    [SerializeField, Tooltip("Everything that the player sees")]
    private GameObject _visuals;

    [SerializeField, Tooltip("The end of the rod on the player's left. The robot holds it with its left hand")]
    private Transform _handle;

    [SerializeField]
    private Renderer _paper;

    [SerializeField]
    private Transform _roll;

    [SerializeField]
    private Transform _bar;

    [SerializeField]
    private PropWords _words;

    [SerializeField]
    private AudioClip _unrollSound;

    [SerializeField]
    private AudioClip _rollUpSound;

    private AudioSource _audioSource;
    private BotController _botController;
    private BotModel _botModel;
    private PlanetModel _planetModel;
    private PlayerRig _playerRig;
    private PosterPaper _sheet;

    private void Awake()
    {
        _audioSource = GetComponent<AudioSource>();
        _botController = App.Get<BotController>();
        _botModel = App.Get<BotModel>();
        _planetModel = App.Get<PlanetModel>();
        _playerRig = App.Get<PlayerRig>();
        _sheet = new PosterPaper(_paper, _roll, _bar);
        _visuals.SetActive(false);
    }

    /// <summary>For a player who leaves while the robot shows it.</summary>
    private void OnDisable() => _botController.PutAway(_handle);

    private void OnDestroy() => _sheet.Release();

    /// <param name="direction">From the player to the middle of the poster</param>
    public IEnumerator Unroll(Vector3 direction)
    {
        var planet = _planetModel.CurrentPlanetInfo;
        _sheet.Print(planet, planet.Poster);
        _sheet.SetOpen(0);
        _words.Show(planet);

        var eyes = _playerRig.Camera.transform.position;
        var place = new Pose(eyes + direction * Distance + Vector3.up * RodAboveEyes, Quaternion.LookRotation(direction));
        transform.SetPositionAndRotation(_botModel.Backpack.position, place.rotation);
        transform.localScale = Vector3.zero;
        _visuals.SetActive(true);
        _botController.Bring(_handle, BotHand.Left);
        yield return DOTween.Sequence().SetLink(gameObject)
            .Append(transform.DOFly(place, _playerRig.Camera.transform.position, FlightDuration))
            .Join(transform.DOScale(1, FlightDuration * .6f).SetEase(Ease.OutQuad))
            .WaitForCompletion();

        _audioSource.PlayOneShot(_unrollSound);
        yield return _sheet.Unroll(1, UnrollDuration).SetEase(Ease.OutCubic).SetLink(gameObject).WaitForCompletion();
    }

    public IEnumerator RollUp()
    {
        _audioSource.PlayOneShot(_rollUpSound);
        yield return _sheet.Unroll(0, RollUpDuration).SetEase(Ease.InOutQuad).SetLink(gameObject).WaitForCompletion();

        _botController.PutAway(_handle);
        var start = transform.position;
        for (var time = 0f; time < StowDuration; time += Time.deltaTime)
        {
            // The robot flies away with it
            transform.position = Vector3.Lerp(start, _botModel.Backpack.position, Mathf.SmoothStep(0, 1, time / StowDuration));
            transform.localScale = Vector3.one * (1 - time / StowDuration);
            yield return null;
        }

        _visuals.SetActive(false);
    }
}
