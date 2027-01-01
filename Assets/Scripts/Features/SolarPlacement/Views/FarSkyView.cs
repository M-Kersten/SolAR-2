using DG.Tweening;
using UnityEngine;

/// <summary>
/// The stars and the gas far behind the solar system in the room. They come out when the planets are in their place, the brightest
/// first. The stars are this mesh, and the gas is a part of the skybox: see RoomLight.shader.
/// </summary>
[RequireComponent(typeof(MeshRenderer))]
public class FarSkyView : MonoBehaviour
{
    private const float ComeOutDuration = 5;

    private static readonly int FarSky = Shader.PropertyToID("_FarSky");

    private PlayerRig _playerRig;
    private PlayerStateModel _playerStateModel;
    private MeshRenderer _stars;
    private bool _wasOnPlanet;
    /// <summary>In radians. The same side of the sky is always behind the sun when the player starts.</summary>
    private float _turn;
    private Tween _comingOut;

    private void Awake()
    {
        _playerRig = App.Get<PlayerRig>();
        _playerStateModel = App.Get<PlayerStateModel>();
        _stars = GetComponent<MeshRenderer>();
        _playerStateModel.OnStateChanged += Follow;
        Show(0);
    }

    private void OnDestroy()
    {
        _playerStateModel.OnStateChanged -= Follow;
        Show(0);
    }

    private void Follow(PlayerState state)
    {
        _comingOut.Kill();
        if (state != PlayerState.Space)
            Show(0);
        else if (_wasOnPlanet)
            // It is where it was, like the planets. The room is still dark then, so there are a lot of stars
            Show(1);
        else
            ComeOut();

        _wasOnPlanet = state == PlayerState.Surface;
    }

    private void ComeOut()
    {
        var toSun = transform.position - _playerRig.Camera.transform.position;
        _turn = Mathf.Atan2(toSun.x, toSun.z);
        _comingOut = DOVirtual.Float(0, 1, ComeOutDuration, Show).SetEase(Ease.InOutSine).SetLink(gameObject);
    }

    /// <param name="amount">How much of it there is, from 0 to 1</param>
    private void Show(float amount)
    {
        _stars.enabled = amount > 0;
        Shader.SetGlobalVector(FarSky, new Vector4(amount, Mathf.Sin(_turn), Mathf.Cos(_turn)));
    }
}
