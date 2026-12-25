using UnityEngine;

/// <summary>
/// A light on something far away that comes and goes, so the player wants to know what it is: the sun on a silver mountain,
/// or the glow of a volcano.
/// </summary>
public class GlintView : MonoBehaviour
{
    [SerializeField, Tooltip("A round light, one metre wide")]
    private Transform _light;

    [SerializeField, Tooltip("From the start of one to the start of the next, in seconds")]
    private float _interval = 4.2f;

    [SerializeField, Tooltip("How long it is there, in seconds")]
    private float _duration = .8f;

    [SerializeField, Tooltip("Its width, for every metre that it is away")]
    private float _size = .05f;

    [SerializeField, Range(0, 1), Tooltip("What is left of it in between")]
    private float _least;

    private Transform _head;

    private void Awake() => _head = App.Get<PlayerRig>().Camera.transform;

    private void LateUpdate()
    {
        var time = Time.time % _interval / _duration;
        var strength = time < 1 ? Mathf.Pow(Mathf.Sin(time * Mathf.PI), 2) : 0;
        var distance = Vector3.Distance(_head.position, transform.position);
        _light.rotation = _head.rotation;
        _light.localScale = Vector3.one * (_size * distance * Mathf.Lerp(_least, 1, strength));
    }
}
