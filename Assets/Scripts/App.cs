using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The one place to look up models, controllers and the player rig. Wakes up before every other script in the scene,
/// so <see cref="Get{T}"/> works from any Awake.
/// </summary>
[DefaultExecutionOrder(-1000)]
public class App : MonoBehaviour
{
    [SerializeField, Tooltip("Objects whose scripts can be looked up: Models, Controllers and the XR rig")]
    private GameObject[] _sources;

    private static readonly Dictionary<Type, MonoBehaviour> Parts = new();

    private void Awake()
    {
        Parts.Clear();
        foreach (var source in _sources)
            foreach (var part in source.GetComponents<MonoBehaviour>())
                Parts[part.GetType()] = part;
    }

    public static T Get<T>() where T : MonoBehaviour
    {
        if (Parts.TryGetValue(typeof(T), out var part))
            return (T)part;

        throw new InvalidOperationException($"{typeof(T).Name} is not on any object in App's sources");
    }
}
