using System.Collections;
using System.Linq;
using UnityEngine;

/// <summary>The robot among the stars, next to the player. It does what the real one does, and it always looks at the player.</summary>
[DefaultExecutionOrder(160)]
public class RobotFigureView : MonoBehaviour
{
    private const float UnfoldDuration = 2.6f;

    // The eyes on its screen, which its face moves
    private static readonly int[] Eyes =
    {
        Shader.PropertyToID("_LeftEye"), Shader.PropertyToID("_LeftLids"), Shader.PropertyToID("_RightEye"), Shader.PropertyToID("_RightLids")
    };

    [SerializeField, Tooltip("The origin of the robot")]
    private Transform _place;

    [SerializeField, Tooltip("First the depth, then the light")]
    private Material[] _starlight;

    [SerializeField, Tooltip("The robot with fewer triangles, because up there it is small")]
    private Mesh _shape;

    [SerializeField]
    private StarFigureView _figure;

    private MascotFaceView _face;
    private SkinTwin _twin;

    private void Awake()
    {
        _face = App.Get<BotModel>().Backpack.GetComponentInParent<MascotFaceView>();
        _twin = new SkinTwin(_face.Skin, _place, _starlight, _shape);
        _figure.Draw(_twin.Bones, new Renderer[] { _twin.Skin });
        _figure.OnDraw += CopyEyes;
    }

    private void CopyEyes(MaterialPropertyBlock look)
    {
        foreach (var part in Eyes)
            look.SetVector(part, _face.Skin.sharedMaterial.GetVector(part));
    }

    /// <param name="delay">In seconds. The player comes first</param>
    public IEnumerator Unfold(float delay)
    {
        yield return new WaitForSeconds(delay);
        for (var time = 0f; time < UnfoldDuration; time += Time.deltaTime)
        {
            _figure.Shown = Mathf.SmoothStep(0, 1, time / UnfoldDuration);
            yield return null;
        }

        _figure.Shown = 1;
    }

    private void LateUpdate()
    {
        if (_figure.Shown > 0)
            _twin.Follow(_face.transform.worldToLocalMatrix);
    }
}
