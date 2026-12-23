using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.XR.OpenXR.Features.Meta;

/// <summary>
/// Settings the headset only accepts while the app runs: how much less detail it renders at the edges of the lenses,
/// and how many frames per second it shows.
/// </summary>
public class HeadsetDisplayView : MonoBehaviour
{
    private const float RequestTimeout = 5;

    [SerializeField, Range(0, 1), Tooltip("0 is off, 1 is the strongest")]
    private float _foveation = .67f;

    [SerializeField, Tooltip("Quest 3 supports 72, 80, 90 and 120")]
    private float _refreshRate = 72;

    private IEnumerator Start()
    {
        var displays = new List<XRDisplaySubsystem>();
        SubsystemManager.GetSubsystems(displays);
        if (displays.Count == 0)
            yield break;

        var display = displays[0];
        display.foveatedRenderingLevel = _foveation;

        // The headset refuses this until its session runs.
        var timeout = Time.realtimeSinceStartup + RequestTimeout;
        while (!display.TryRequestDisplayRefreshRate(_refreshRate))
        {
            if (Time.realtimeSinceStartup > timeout)
            {
                Debug.LogWarning($"The headset does not accept {_refreshRate} Hz");
                yield break;
            }

            yield return null;
        }
    }
}
