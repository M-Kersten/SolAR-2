using UnityEngine;

/// <summary>
/// A wooden surfboard. It floats beside the deck until somebody wants it. Then it slides under their feet, and tilts with the wave.
/// </summary>
public class SurfboardView : MonoBehaviour
{
    // In degrees
    /// <summary>The floor under the player stays flat, so the board can't go all the way along with the wave.</summary>
    private const float MostRoll = 14;
    private const float MostPitch = 8;
    private const float MostTurn = 16;

    // While it waits: in metres and radians per second
    private const float FloatHeight = .03f;
    private const float FloatSpeed = 1.1f;
    /// <summary>On its way it goes over the edge of the deck.</summary>
    private const float ArcHeight = .16f;

    // On the ice it never lies perfectly still. In degrees and per second
    private const float Tremble = .5f;
    private const float TrembleSpeed = 17;

    private const float TiltSpeed = 7;

    [SerializeField, Tooltip("Where it floats beside the deck")]
    private Transform _beside;

    private Vector3 _tilt;

    /// <summary>For every frame. The nose of the board points along X, the way the ring goes.</summary>
    /// <param name="feet">Where the player stands</param>
    /// <param name="ring">With the axes of the ring</param>
    /// <param name="under">From 0 to 1: how far it is on its way from the deck to the feet</param>
    /// <param name="slope">How steep the ice is: along the ring (X) and to the planet (Y)</param>
    /// <param name="turn">How fast it goes to the planet, as a part of how fast it goes ahead</param>
    public void Move(Vector3 feet, Transform ring, float under, Vector2 slope, float turn, float speed)
    {
        var goal = new Vector3(Limit(-slope.y, MostRoll), Limit(-turn, MostTurn), Limit(slope.x, MostPitch));
        _tilt = Vector3.Lerp(_tilt, goal * under, Smoothing.Step(TiltSpeed));
        var shaking = Tremble * under * speed / 6 * new Vector3(
            Mathf.PerlinNoise1D(Time.time * TrembleSpeed) - .5f, 0, Mathf.PerlinNoise1D(Time.time * TrembleSpeed + 40) - .5f);
        var floating = Vector3.up * (FloatHeight * Mathf.Sin(Time.time * FloatSpeed));
        var arc = Vector3.up * (ArcHeight * Mathf.Sin(under * Mathf.PI));
        transform.SetPositionAndRotation(
            Vector3.Lerp(_beside.position + floating, feet, under) + arc,
            Quaternion.Slerp(_beside.rotation, ring.rotation * Quaternion.Euler(_tilt + shaking), under));
    }

    private static float Limit(float slope, float most) => Mathf.Clamp(Mathf.Atan(slope) * Mathf.Rad2Deg, -most, most);
}
