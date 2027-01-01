using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.XR.Interaction.Toolkit.Interactors;

/// <summary>
/// The player among the stars: an astronaut in the travel suit, as large as all the others. It does everything that the player
/// does, like a mirror, so when they wave it waves too.
/// </summary>
[DefaultExecutionOrder(160)]
public class PlayerFigureView : MonoBehaviour
{
    private const float UnfoldDuration = 3.6f;
    /// <summary>In metres. A hand above this counts as waving, seen from the eyes.</summary>
    private const float WavingHeight = 0;
    // The figure goes back to its place in the sky when the player walks away from where they were
    private const float ReturnSpeed = .5f;
    /// <summary>From the eyes to the top of the helmet, in metres.</summary>
    private const float AboveEyes = .16f;

    private static readonly InteractorHandedness[] Hands = { InteractorHandedness.Left, InteractorHandedness.Right };

    [SerializeField, Tooltip("What the player wears. They can't see it themselves")]
    private TravelSuitView _suit;

    [SerializeField, Tooltip("Everything in here is mirrored. Its origin is under the feet of the astronaut")]
    private Transform _mirror;

    [SerializeField, Tooltip("How tall the astronaut is up there, in metres")]
    private float _height = 12.5f;

    [SerializeField, Tooltip("First the depth, then the light. Both sides, because a mirror turns a model inside out")]
    private Material[] _starlight;

    [SerializeField, Tooltip("The same, for the hands that the headset sees. Those have no skin that fits the suit")]
    private Material[] _gloves;

    [SerializeField, Tooltip("Parts of the suit with fewer triangles, because up there they are small. They have the names of the real ones")]
    private Mesh[] _shapes = { };

    [SerializeField]
    private StarFigureView _figure;

    private readonly List<(Transform Source, Transform Twin)> _parts = new();
    private SkinTwin[] _hands;
    private PlayerRig _playerRig;
    private Vector3 _ground;

    public Vector3 FirstStar => _figure.FirstStar;
    public bool IsThere { get; private set; }

    /// <summary>The player has a hand up in the air.</summary>
    public bool IsWaving
    {
        get
        {
            foreach (var hand in Hands)
            {
                var pointer = _playerRig.PointerOf(hand);
                if (pointer != null && pointer.HandOrigin().position.y > _playerRig.Camera.transform.position.y + WavingHeight)
                    return true;
            }

            return false;
        }
    }

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        foreach (var source in _suit.GetComponentsInChildren<MeshRenderer>(true))
            _parts.Add((source.transform, CopyOf(source)));
        _hands = _suit.Hands.Where(hand => hand.sharedMesh != null).Select(hand => new SkinTwin(hand, _mirror, _gloves)).ToArray();
        _figure.Draw(_parts.Select(part => part.Twin), _mirror.GetComponentsInChildren<Renderer>(true));
    }

    private Transform CopyOf(MeshRenderer source)
    {
        var copy = new GameObject(source.name).transform;
        copy.SetParent(_mirror, false);
        var shape = source.GetComponent<MeshFilter>().sharedMesh;
        var lighter = _shapes.FirstOrDefault(other => other.name == shape.name);
        copy.gameObject.AddComponent<MeshFilter>().sharedMesh = lighter != null ? lighter : shape;
        var skin = copy.gameObject.AddComponent<MeshRenderer>();
        skin.sharedMaterials = _starlight;
        skin.shadowCastingMode = ShadowCastingMode.Off;
        return copy;
    }

    /// <summary>The spark needs to know where it goes before the astronaut is there.</summary>
    public void PutOnSuit()
    {
        _ground = Ground;
        _suit.PutOn();
        enabled = true;
    }

    public IEnumerator Unfold()
    {
        IsThere = true;
        for (var time = 0f; time < UnfoldDuration; time += Time.deltaTime)
        {
            _figure.Shown = Mathf.SmoothStep(0, 1, time / UnfoldDuration);
            yield return null;
        }

        _figure.Shown = 1;
    }

    public void Brighten(float brightness) => _figure.Brightness = brightness;

    private Vector3 Ground
    {
        get
        {
            var eyes = _playerRig.Camera.transform.position;
            return new Vector3(eyes.x, _playerRig.FloorHeight, eyes.z);
        }
    }

    /// <summary>Before the suit goes to the player, because its parts are seen from here.</summary>
    private void Update()
    {
        if (!_suit.isActiveAndEnabled)
            return;

        _ground = Vector3.Lerp(_ground, Ground, Smoothing.Step(ReturnSpeed));
        _suit.transform.SetPositionAndRotation(_ground, Quaternion.LookRotation(Vector3.ProjectOnPlane(transform.forward, Vector3.up)));
    }

    /// <summary>After the suit.</summary>
    private void LateUpdate()
    {
        if (!_suit.isActiveAndEnabled)
            return;

        // Everybody is as tall up there. Its middle is where the others have theirs
        var tall = Mathf.Max(.8f, _playerRig.Camera.transform.position.y - _playerRig.FloorHeight + AboveEyes);
        var size = _height / tall;
        _mirror.localScale = new Vector3(size, size, -size);
        _mirror.localPosition = Vector3.down * (_height / 2);

        foreach (var (source, twin) in _parts)
        {
            twin.SetLocalPositionAndRotation(source.localPosition, source.localRotation);
            twin.localScale = source.localScale;
            twin.gameObject.SetActive(source.gameObject.activeSelf);
        }

        foreach (var hand in _hands)
        {
            hand.Skin.gameObject.SetActive(hand.IsSourceSeen);
            if (hand.IsSourceSeen)
                hand.Follow(_suit.transform.worldToLocalMatrix);
        }
    }
}
