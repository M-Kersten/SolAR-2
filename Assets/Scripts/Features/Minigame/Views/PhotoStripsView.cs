using System.Linq;
using UnityEngine;

/// <summary>
/// A photo that comes strip by strip. All of them fly from the camera to their own place on the card, and the one that was
/// taken first comes first. So the player sees how the photo is put together.
/// </summary>
[DefaultExecutionOrder(10)]
public class PhotoStripsView : MonoBehaviour
{
    private const float FirstDelay = .55f;
    private const float Interval = .13f;
    private const float FlightDuration = .5f;
    // They fly in a curve, so they don't go through each other. In metres
    private const float Height = .16f;
    private const float SizeInCamera = .15f;
    // Each strip sounds a bit higher than the one before it
    private const float LowestPitch = .9f;
    private const float HighestPitch = 1.35f;

    private static readonly int BaseMap = Shader.PropertyToID("_BaseMap");

    [SerializeField, Tooltip("From left to right. Each has its own part of the photo")]
    private Renderer[] _strips;

    [SerializeField, Tooltip("All strips in one, for when they are there")]
    private Renderer _whole;

    [SerializeField, Tooltip("When a strip gets to its place")]
    private AudioSource _stickSound;

    private Vector3[] _homes;
    private Material _material;
    private Transform _camera;
    /// <summary>In seconds, since the card came.</summary>
    private float _time;
    private int _stuck;

    /// <summary>All strips are there.</summary>
    public bool IsComplete => _stuck == _strips.Length;

    private void Awake()
    {
        _homes = _strips.Select(strip => strip.transform.localPosition).ToArray();
        _material = new Material(_whole.sharedMaterial);
        foreach (var strip in _strips.Append(_whole))
        {
            strip.sharedMaterial = _material;
            strip.gameObject.SetActive(false);
        }

        _stuck = _strips.Length;
    }

    private void OnDestroy() => Destroy(_material);

    /// <param name="photo">Stays on the card until it gets another one</param>
    /// <param name="camera">Where the strips come from</param>
    public void Assemble(Texture photo, Transform camera)
    {
        _material.SetTexture(BaseMap, photo);
        _camera = camera;
        _time = -FirstDelay;
        _stuck = 0;
        _whole.gameObject.SetActive(false);
        foreach (var strip in _strips)
            strip.gameObject.SetActive(false);
    }

    /// <summary>After the card itself has moved.</summary>
    private void LateUpdate()
    {
        if (IsComplete)
            return;

        _time += Time.deltaTime;
        for (var i = _stuck; i < _strips.Length; i++)
        {
            var passed = (_time - i * Interval) / FlightDuration;
            if (passed <= 0)
                break;

            Fly(i, Mathf.Min(1, passed));
            if (passed >= 1)
                Stick(i);
        }

        if (!IsComplete)
            return;

        _whole.gameObject.SetActive(true);
        foreach (var strip in _strips)
            strip.gameObject.SetActive(false);
    }

    private void Fly(int number, float passed)
    {
        var part = Mathf.SmoothStep(0, 1, passed);
        var strip = _strips[number].transform;
        strip.gameObject.SetActive(true);
        var place = Vector3.Lerp(_camera.position, transform.TransformPoint(_homes[number]), part);
        // First on its edge, and flat when it gets there
        var turn = transform.rotation * Quaternion.Euler(0, 80 * (1 - part), 0);
        strip.SetPositionAndRotation(place + Vector3.up * (Height * Mathf.Sin(passed * Mathf.PI)), turn);
        strip.localScale = Vector3.one * Mathf.Lerp(SizeInCamera, 1, part);
    }

    private void Stick(int number)
    {
        _stuck = number + 1;
        _stickSound.pitch = Mathf.Lerp(LowestPitch, HighestPitch, number / (_strips.Length - 1f));
        _stickSound.PlayOneShot(_stickSound.clip);
    }
}
