using System.Collections;
using Unity.XR.CoreUtils;
using UnityEngine;

/// <summary>
/// The hammer and the feather that an astronaut dropped on the Moon. When the player points at them they go up side by side,
/// and then they fall. Without air, the feather is as fast as the hammer. Nobody hears them land, for the same reason.
/// </summary>
public class HammerFeatherView : SightView
{
    /// <summary>In metres per second, every second. On Earth it is six times as much.</summary>
    private const float MoonGravity = 1.62f;
    // As high as the hands of the astronaut
    private const float DropHeight = 1.6f;
    private const float LiftDuration = 2.4f;
    private const float HangDuration = 1.1f;
    private const float RestDuration = .8f;
    private const int DustCount = 14;
    private const float BuzzStrength = .35f;

    [SerializeField, Tooltip("How they lie on the ground")]
    private Transform _hammer;

    [SerializeField]
    private Transform _feather;

    [SerializeField, Tooltip("Where they hang before they fall, at the height of the ground")]
    private Transform _hammerDrop;

    [SerializeField]
    private Transform _featherDrop;

    [SerializeField, Tooltip("Dust that flies up and falls down again. There is no air to keep it up")]
    private ParticleSystem _dust;

    private Pose _hammerRest;
    private Pose _featherRest;

    protected override void Awake()
    {
        base.Awake();
        _hammerRest = _hammer.GetLocalPose();
        _featherRest = _feather.GetLocalPose();
    }

    public override IEnumerator Show()
    {
        for (var time = 0f; time < LiftDuration; time += Time.deltaTime)
        {
            var passed = Mathf.SmoothStep(0, 1, time / LiftDuration);
            Place(_hammer, _hammerRest, _hammerDrop, DropHeight * passed, passed);
            Place(_feather, _featherRest, _featherDrop, DropHeight * passed, passed);
            yield return null;
        }

        yield return Hang(DropHeight, HangDuration);
        var fallDuration = Mathf.Sqrt(2 * DropHeight / MoonGravity);
        for (var time = 0f; time < fallDuration; time += Time.deltaTime)
        {
            var height = DropHeight - MoonGravity * time * time / 2;
            Place(_hammer, _hammerRest, _hammerDrop, height, 1);
            Place(_feather, _featherRest, _featherDrop, height, 1);
            yield return null;
        }

        Land(_hammerDrop);
        Land(_featherDrop);
        PlayerRig.Vibrate(BuzzStrength, .08f);
        // They tip over, and lie as they lay before
        for (var time = 0f; time < RestDuration; time += Time.deltaTime)
        {
            var left = 1 - Mathf.SmoothStep(0, 1, time / RestDuration);
            Place(_hammer, _hammerRest, _hammerDrop, 0, left);
            Place(_feather, _featherRest, _featherDrop, 0, left);
            yield return null;
        }

        LieDown();
    }

    public override void Restore()
    {
        base.Restore();
        _dust.Clear();
        LieDown();
    }

    private IEnumerator Hang(float height, float duration)
    {
        Place(_hammer, _hammerRest, _hammerDrop, height, 1);
        Place(_feather, _featherRest, _featherDrop, height, 1);
        yield return new WaitForSeconds(duration);
    }

    /// <param name="height">Above the ground, in metres</param>
    /// <param name="ready">From 0 = as it lies on the ground, to 1 = as somebody would hold it</param>
    private static void Place(Transform thing, Pose rest, Transform drop, float height, float ready)
    {
        var held = drop.GetLocalPose();
        thing.localPosition = Vector3.Lerp(rest.position, held.position, ready) + Vector3.up * height;
        thing.localRotation = Quaternion.Slerp(rest.rotation, held.rotation, ready);
    }

    private void Land(Transform drop)
    {
        _dust.transform.position = drop.position;
        _dust.Emit(DustCount);
    }

    private void LieDown()
    {
        _hammer.SetLocalPose(_hammerRest);
        _feather.SetLocalPose(_featherRest);
    }
}
