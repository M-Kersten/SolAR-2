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

        // Until the headset shows frames it ignores the foveation level, although reading it back looks right.
        // That can take long: the app may start before the player puts the headset on.
        var display = displays[0];
        while (!display.TryGetDisplayRefreshRate(out var currentRate) || currentRate <= 0 || XRSettings.eyeTextureWidth == 0)
            yield return null;

        display.foveatedRenderingLevel = _foveation;
        if (!display.TryRequestDisplayRefreshRate(_refreshRate))
            Debug.LogWarning($"The headset does not accept {_refreshRate} Hz");
    }
}
