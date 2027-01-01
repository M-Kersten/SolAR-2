using System.Collections;
using UnityEngine;

/// <summary>
/// The mirrors on the Moon that send light back to where it came from. Every pulse of the laser takes as long as in real life:
/// 1.28 seconds from the Earth to here, and the same back. In empty space nobody would see it pass by.
/// </summary>
public class LaserMirrorsView : MonoBehaviour
{
    /// <summary>In seconds, over 384,400 kilometres.</summary>
    private const float Journey = 1.28f;
    private const float PauseDuration = .9f;
    private const float ShineDuration = .9f;
    private const float PulseLength = 7;
    /// <summary>For every metre away, so that it looks equally wide everywhere.</summary>
    private const float PulseWidth = .006f;
    private const float StarSize = .05f;
    private const float StarDuration = .5f;

    private static readonly int Laser = Shader.PropertyToID("_Laser");

    [SerializeField, Tooltip("Light in the glass, over the painted mirrors")]
    private Renderer _glass;

    [SerializeField, Tooltip("The middle of the glass")]
    private Transform _middle;

    [SerializeField]
    private Transform _earth;

    [SerializeField]
    private LineRenderer _pulse;

    [SerializeField, Tooltip("A round light, one metre wide")]
    private Transform _star;

    private PlayerRig _playerRig;
    private MaterialPropertyBlock _light;
    private Coroutine _shining;
    private bool _isFinishing;
    private float _laser;

    /// <summary>The first pulse is on Earth again.</summary>
    public bool IsLightBack { get; private set; }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _light = new MaterialPropertyBlock();
        Restore();
    }

    /// <summary>One pulse after the other, until it has to finish.</summary>
    public void Shine()
    {
        Restore();
        _shining = StartCoroutine(SendPulses());
    }

    /// <summary>After the pulse that is on its way.</summary>
    public void Finish() => _isFinishing = true;

    public void Restore()
    {
        if (_shining != null)
            StopCoroutine(_shining);

        _shining = null;
        _isFinishing = false;
        IsLightBack = false;
        _pulse.enabled = false;
        _star.gameObject.SetActive(false);
        SetLaser(0);
    }

    private IEnumerator SendPulses()
    {
        while (!_isFinishing)
        {
            yield return Travel(_earth.position, _middle.position);
            SetLaser(1);
            yield return Travel(_middle.position, _earth.position);
            IsLightBack = true;
            yield return ShowStar();
            yield return new WaitForSeconds(PauseDuration);
        }

        Restore();
    }

    private IEnumerator Travel(Vector3 from, Vector3 to)
    {
        var length = PulseLength / Vector3.Distance(from, to);
        _pulse.enabled = true;
        for (var time = 0f; time < Journey; time += Time.deltaTime)
        {
            var passed = time / Journey;
            var head = Vector3.Lerp(from, to, passed);
            var tail = Vector3.Lerp(from, to, passed - length);
            _pulse.SetPosition(0, tail);
            _pulse.SetPosition(1, head);
            var eyes = _playerRig.Camera.transform.position;
            _pulse.startWidth = PulseWidth * Vector3.Distance(eyes, tail);
            _pulse.endWidth = PulseWidth * Vector3.Distance(eyes, head);
            yield return null;
        }

        _pulse.enabled = false;
    }

    /// <summary>On Earth somebody catches it.</summary>
    private IEnumerator ShowStar()
    {
        _star.gameObject.SetActive(true);
        for (var time = 0f; time < StarDuration; time += Time.deltaTime)
        {
            var eyes = _playerRig.Camera.transform;
            var left = Mathf.Sin(time / StarDuration * Mathf.PI);
            // In front of the Earth, or half of the light is inside
            var place = Vector3.MoveTowards(_earth.position, eyes.position, _earth.lossyScale.x);
            _star.SetPositionAndRotation(place, eyes.rotation);
            _star.localScale = Vector3.one * (StarSize * left * Vector3.Distance(eyes.position, place));
            yield return null;
        }

        _star.gameObject.SetActive(false);
    }

    private void Update()
    {
        if (_laser > 0)
            SetLaser(Mathf.Max(0, _laser - Time.deltaTime / ShineDuration));
    }

    /// <summary>Not on the material: that belongs to who lets the player point at the mirrors.</summary>
    private void SetLaser(float laser)
    {
        _laser = laser;
        _light.SetFloat(Laser, laser * laser);
        _glass.SetPropertyBlock(_light);
    }
}
