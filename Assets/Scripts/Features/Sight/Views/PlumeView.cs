using UnityEngine;

/// <summary>
/// The cloud of a volcano on a moon without air: grains that go up and come down again like a ball that somebody throws. The shader
/// works out where they are, so this only has to say how long ago it started and stopped.
/// </summary>
[RequireComponent(typeof(Renderer))]
public class PlumeView : MonoBehaviour
{
    private const float GrowDuration = 2.5f;
    /// <summary>Long ago, so everything is on its way already.</summary>
    private const float LongAgo = 600;

    private static readonly int Age = Shader.PropertyToID("_Age");
    private static readonly int Left = Shader.PropertyToID("_Left");
    private static readonly int Power = Shader.PropertyToID("_Power");

    [SerializeField, Tooltip("It never stops")]
    private bool _isAlways;

    [SerializeField, Tooltip("The same as in the material: seconds until a grain is at the top")]
    private float _topTime = 7;

    private Renderer _cloud;
    private MaterialPropertyBlock _look;
    private float _age;
    private float _left;
    private bool _isStopping;

    public bool IsErupting { get; private set; }
    /// <summary>In seconds since it started.</summary>
    public float Lasted => IsErupting ? _age : 0;

    /// <summary>The time that a grain needs to go up and come down.</summary>
    private float FlightTime => _topTime * 2.4f;

    private void Awake()
    {
        _cloud = GetComponent<Renderer>();
        _look = new MaterialPropertyBlock();
        Restore();
    }

    public void Erupt()
    {
        // It goes on for as long as somebody asks for it
        if (IsErupting && !_isStopping)
            return;

        (IsErupting, _isStopping) = (true, false);
        (_age, _left) = (0, 0);
    }

    /// <summary>Nothing comes out any more, but what is on its way still has to come down.</summary>
    public void Stop() => _isStopping = IsErupting;

    /// <summary>At once, for when nobody sees it.</summary>
    public void Restore()
    {
        (IsErupting, _isStopping) = (_isAlways, false);
        (_age, _left) = (_isAlways ? LongAgo : 0, 0);
        Show();
    }

    private void Update()
    {
        if (!IsErupting)
            return;

        _age += Time.deltaTime;
        if (_isStopping)
            _left += Time.deltaTime;
        if (_left > FlightTime)
            IsErupting = false;
        Show();
    }

    private void Show()
    {
        _cloud.enabled = IsErupting;
        _look.SetFloat(Age, _age);
        _look.SetFloat(Left, _left);
        _look.SetFloat(Power, Mathf.SmoothStep(0, 1, _age / GrowDuration));
        _cloud.SetPropertyBlock(_look);
    }
}
