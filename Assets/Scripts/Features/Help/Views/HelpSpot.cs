using UnityEngine;

/// <summary>Something that the player needs for one step of the trip. The guide can point at it as long as it can be used.</summary>
public class HelpSpot : MonoBehaviour
{
    [SerializeField]
    private HelpStep _step;

    [SerializeField, Tooltip("What the player points at")]
    private Collider _target;

    [SerializeField, Tooltip("Where the arrow is, as the player sees it: X to the right and Y up, and 1 is the edge. Where it covers nothing")]
    private Vector2 _side = Vector2.up;

    private HelpModel _helpModel;

    public HelpStep Step
    {
        get => _step;
        set => _step = value;
    }

    public HelpTarget Target => new(_target, _side);

    private void Awake()
    {
        _helpModel = App.Get<HelpModel>();
        _helpModel.Add(this);
    }

    private void OnDestroy() => _helpModel.Remove(this);
}
