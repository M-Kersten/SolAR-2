using System;
using UnityEngine;

/// <summary>
/// A lookout deck that lets the player go for a while. Its rail with the lanterns sinks into the floor, and then the whole deck stays behind. The player
/// stands still, so it is the deck that slides away.
/// </summary>
public class SlidingDeckView : MonoBehaviour
{
    /// <summary>In metres. Then nothing of the rail sticks out of the floor any more.</summary>
    private const float RailDepth = 1.02f;

    [SerializeField, Tooltip("What sinks into the floor")]
    private Transform[] _rail;

    [SerializeField, Tooltip("Everything of the deck that the player sees")]
    private Renderer[] _parts;

    private Vector3 _home;
    private Vector3[] _places;
    private LandmarkController _landmarkController;

    private void Awake()
    {
        _landmarkController = App.Get<LandmarkController>();
        _home = transform.localPosition;
        _places = Array.ConvertAll(_rail, part => part.localPosition);
    }

    /// <param name="amount">From 0 to 1: how far the rail is in the floor</param>
    public void Open(float amount)
    {
        for (var i = 0; i < _rail.Length; i++)
        {
            _rail[i].localPosition = _places[i] + Vector3.down * (RailDepth * amount);
            // Below the floor it would stick out under the deck
            _rail[i].gameObject.SetActive(amount < 1);
        }

        _landmarkController.OpenDeck(amount);
    }

    /// <summary>To this far from its place, in the world. In metres.</summary>
    public void Slide(Vector3 offset, bool isInSight = true)
    {
        transform.position = transform.parent.TransformPoint(_home) + offset;
        foreach (var part in _parts)
            part.forceRenderingOff = !isInSight;
    }

    /// <summary>The player stands on it again, with the rail around them.</summary>
    public void Close()
    {
        Open(0);
        Slide(Vector3.zero);
    }
}
