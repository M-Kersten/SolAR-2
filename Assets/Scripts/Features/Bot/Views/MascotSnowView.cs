using UnityEngine;

/// <summary>
/// Snow on the robot: first a white layer on everything that is turned up, and with a lot of it also a heap on its head.
/// </summary>
public class MascotSnowView : MonoBehaviour
{
    private const float Speed = 7;
    /// <summary>Of the snow. With less there is no heap yet.</summary>
    private const float FirstHeap = .3f;
    private const float LeastHeap = .35f;

    private static readonly int Snow = Shader.PropertyToID("_Snow");
    private static readonly int IsBlack = Shader.PropertyToID("_SnowIsBlack");

    [SerializeField]
    private SkinnedMeshRenderer _body;

    [SerializeField, Tooltip("On the head, as large as with the most snow")]
    private Renderer _heap;

    private BotModel _botModel;
    private Material _skin;
    private Vector3 _heapSize;
    private float _shown;

    private void Awake()
    {
        _botModel = App.Get<BotModel>();
        // The same copy as the one MascotFaceView has the eyes on
        _skin = _body.material;
        _heapSize = _heap.transform.localScale;
        Show();
    }

    private void Start() => App.Get<BotController>().ShowHead(_heap.transform);

    private void Update()
    {
        if (Mathf.Approximately(_shown, _botModel.Snow))
            return;

        _shown = Mathf.Lerp(_shown, _botModel.Snow, Smoothing.Step(Speed));
        if (Mathf.Abs(_shown - _botModel.Snow) < .004f)
            _shown = _botModel.Snow;
        Show();
    }

    private void Show()
    {
        _skin.SetFloat(Snow, _shown);
        _skin.SetFloat(IsBlack, _botModel.IsSnowBlack ? 1 : 0);
        // Dust doesn't make a heap
        var heap = _botModel.IsSnowBlack ? 0 : Mathf.InverseLerp(FirstHeap, 1, _shown);
        _heap.enabled = heap > 0;
        _heap.transform.localScale = _heapSize * Mathf.Lerp(LeastHeap, 1, heap);
    }
}
