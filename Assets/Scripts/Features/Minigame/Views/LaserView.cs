using System.Collections;
using UnityEngine;

/// <summary>
/// The laser of Curiosity, that blows the dust from a stone. Nobody can see the beam of the real one. Here the player can, so
/// they see who does it. It also drills.
/// </summary>
public class LaserView : MonoBehaviour
{
    private const float ShotDuration = 1.25f;
    private const float BeamWidth = .016f;
    private const float SparkSize = .13f;
    // The dust starts to fly after a moment
    private const float PuffMoment = .2f;
    private const int PuffCount = 18;
    // In front of the stone, or half of the spark is inside
    private const float SparkInFront = .05f;

    private const float DrillDuration = 1.6f;
    private const float HoleRadius = .085f;
    private const float PowderPerSecond = 14;

    [SerializeField]
    private LineRenderer _beam;

    [SerializeField]
    private Transform _spark;

    [SerializeField]
    private ParticleSystem _dust;

    [SerializeField, Tooltip("Grey, from inside the stone")]
    private ParticleSystem _powder;

    [SerializeField]
    private AudioSource _laserSound;

    [SerializeField]
    private AudioSource _puffSound;

    [SerializeField]
    private AudioSource _drillSound;

    private PlayerRig _playerRig;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        Stop();
    }

    /// <summary>Off, also in the middle of a shot.</summary>
    public void Stop()
    {
        _beam.enabled = false;
        _spark.gameObject.SetActive(false);
        _laserSound.Stop();
        _drillSound.Stop();
    }

    public IEnumerator Shoot(CuriosityView rover, DustyStoneView stone)
    {
        var hit = stone.HitPlace;
        _beam.enabled = true;
        _spark.gameObject.SetActive(true);
        _laserSound.transform.position = rover.Eye;
        _laserSound.Play();
        var isBlown = false;
        for (var time = 0f; time < ShotDuration; time += Time.deltaTime)
        {
            var passed = time / ShotDuration;
            var strength = Mathf.Min(1, passed * 9, (1 - passed) * 7);
            _beam.SetPosition(0, rover.Eye);
            _beam.SetPosition(1, hit);
            _beam.widthMultiplier = BeamWidth * strength;
            _spark.position = Vector3.MoveTowards(hit, _playerRig.Camera.transform.position, SparkInFront);
            _spark.rotation = _playerRig.Camera.transform.rotation;
            _spark.localScale = Vector3.one * (SparkSize * (1 + 1.6f * Mathf.Min(1, passed * 3)) * strength);
            stone.BlowAway(Mathf.Pow(Mathf.Clamp01((passed - .18f) / .82f), 1.5f));
            if (!isBlown && passed > PuffMoment)
            {
                isBlown = true;
                Emit(_dust, _puffSound, hit, PuffCount);
            }

            yield return null;
        }

        Stop();
    }

    public IEnumerator Drill(DustyStoneView stone)
    {
        _drillSound.transform.position = stone.HolePlace;
        _drillSound.Play();
        var powder = 0f;
        for (var time = 0f; time < DrillDuration; time += Time.deltaTime)
        {
            stone.Drill(HoleRadius * time / DrillDuration);
            powder += PowderPerSecond * Time.deltaTime;
            if (powder >= 1)
            {
                powder--;
                Emit(_powder, null, stone.HolePlace, 1);
            }

            yield return null;
        }

        stone.Drill(HoleRadius);
    }

    private static void Emit(ParticleSystem dust, AudioSource sound, Vector3 place, int count)
    {
        dust.transform.position = place;
        dust.Emit(count);
        if (sound == null)
            return;

        sound.transform.position = place;
        sound.Play();
    }
}
