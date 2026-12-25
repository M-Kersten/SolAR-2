using DG.Tweening;
using UnityEngine;

/// <summary>
/// A loose sheet on the two rings of the passport. It lies on the pad, goes over the top when the player turns it, and then
/// hangs behind the case. A lower corner can curl up. What is printed on it comes from PassportPrints or MapPrints.
/// </summary>
[RequireComponent(typeof(MeshFilter), typeof(MeshRenderer))]
public class PaperSheet : MonoBehaviour
{
    private const int Columns = 8;
    private const int Rows = 44;
    private const float Width = .116f;
    private const float Height = .154f;

    // Along Z, away from the player
    private const float DepthOnPad = .0052f;
    private const float DepthOverRings = -.0026f;

    // How the sheet moves while it turns from 0 to 1
    private const float AroundRingsUntil = .62f;
    private const float OverEdgeFrom = .42f;
    private const float Lag = 1.15f;
    private const float LagUntil = .75f;
    // It hangs over the edge of the case: how far from the rings the bend starts, and how long the bend is
    private const float StraightPart = .0195f;
    private const float BentPart = .0085f * Mathf.PI;

    // The corner that curls up
    private const float CurlFrom = .55f;
    private static readonly Vector2 CurlReach = new(.012f, .021f);

    private static readonly int Pages = Shader.PropertyToID("_Pages");
    private static readonly int Page = Shader.PropertyToID("_PageOnSheet");
    private static readonly int NextPage = Shader.PropertyToID("_NextPageOnSheet");
    private static readonly int Change = Shader.PropertyToID("_Change");
    private static readonly int StampPicture = Shader.PropertyToID("_Stamp");
    private static readonly int StampAngle = Shader.PropertyToID("_StampAngle");
    private static readonly int StampInk = Shader.PropertyToID("_StampInk");
    private static readonly int Wet = Shader.PropertyToID("_Wet");

    private readonly Vector3[] _points = new Vector3[(Rows + 1) * (Columns + 1)];
    private Material _material;
    private Mesh _mesh;
    private Tween _drying;

    private void Awake()
    {
        _material = GetComponent<MeshRenderer>().material;
        _mesh = MakeMesh();
        GetComponent<MeshFilter>().sharedMesh = _mesh;
        Bend(0);
    }

    private void OnDestroy()
    {
        Destroy(_material);
        Destroy(_mesh);
    }

    /// <summary>Shows a page. The place is where it is on the sheet with all pages.</summary>
    public void Show(Texture pages, Vector4 page)
    {
        _drying.Kill();
        _material.SetTexture(Pages, pages);
        _material.SetVector(Page, page);
        _material.SetFloat(Change, 0);
        _material.SetFloat(StampInk, 0);
    }

    /// <summary>Puts ink on the page.</summary>
    public void Stamp(Texture2D picture, float angle, bool isWet)
    {
        _material.SetTexture(StampPicture, picture);
        _material.SetFloat(StampAngle, angle);
        _material.SetFloat(StampInk, 1);
        _material.SetFloat(Wet, isWet ? 1 : 0);
    }

    /// <summary>The ink dries, and meanwhile the page changes into another one.</summary>
    public Tween Dry(Vector4 nextPage, float duration)
    {
        _drying.Kill();
        _material.SetVector(NextPage, nextPage);
        _drying = DOVirtual.Float(0, 1, duration, time =>
        {
            _material.SetFloat(Change, time);
            _material.SetFloat(Wet, 1 - time);
        }).SetEase(Ease.Linear).SetLink(gameObject);
        return _drying;
    }

    /// <summary>
    /// Gives the sheet its shape. It goes down from the rings in small steps, and every step has its own angle.
    /// </summary>
    /// <param name="turn">0 on the pad, 1 behind the case</param>
    /// <param name="curl">How far a corner is up, from 0 to 1</param>
    /// <param name="side">-1 for the left corner, 1 for the right one</param>
    public void Bend(float turn, float curl = 0, int side = 1)
    {
        var up = Smooth(turn / AroundRingsUntil);
        var over = Smooth((turn - OverEdgeFrom) / (1 - OverEdgeFrom));
        var lag = Lag * Mathf.Sin(Mathf.PI * Mathf.Min(1, turn / LagUntil));
        const float step = Height / Rows;

        var y = 0f;
        var z = Mathf.Lerp(DepthOnPad, DepthOverRings, up * 1.6f);
        for (var row = 0; row <= Rows; row++)
        {
            var along = (float)row / Rows;
            for (var column = 0; column <= Columns; column++)
            {
                var across = 2f * column / Columns - 1;
                var lift = curl * Mathf.Pow(Mathf.Max(0, across * side + .15f), 1.6f)
                    * Mathf.Pow(Mathf.Max(0, (along - CurlFrom) / (1 - CurlFrom)), 2);
                _points[row * (Columns + 1) + column] =
                    new Vector3(across * Width / 2, y + lift * CurlReach.x, z - lift * CurlReach.y);
            }

            var bend = Mathf.Clamp01((row * step - StraightPart) / BentPart);
            var angle = Mathf.PI * up - lag * along + Mathf.PI * over * bend;
            y -= Mathf.Cos(angle) * step;
            z -= Mathf.Sin(angle) * step;
        }

        _mesh.SetVertices(_points);
        _mesh.RecalculateNormals();
        _mesh.RecalculateBounds();
    }

    private static float Smooth(float time) => DOVirtual.EasedValue(0, 1, Mathf.Clamp01(time), Ease.InOutCubic);

    private static Mesh MakeMesh()
    {
        const int across = Columns + 1;
        var places = new Vector2[(Rows + 1) * across];
        for (var i = 0; i < places.Length; i++)
            places[i] = new Vector2((float)(i % across) / Columns, 1 - (float)(i / across) / Rows);

        var triangles = new int[Rows * Columns * 6];
        var corner = 0;
        for (var row = 0; row < Rows; row++)
        {
            for (var column = 0; column < Columns; column++)
            {
                var topLeft = row * across + column;
                var bottomLeft = topLeft + across;
                triangles[corner++] = topLeft;
                triangles[corner++] = topLeft + 1;
                triangles[corner++] = bottomLeft;
                triangles[corner++] = bottomLeft;
                triangles[corner++] = topLeft + 1;
                triangles[corner++] = bottomLeft + 1;
            }
        }

        var mesh = new Mesh { name = "PaperSheet", vertices = new Vector3[places.Length], uv = places, triangles = triangles };
        mesh.MarkDynamic();
        return mesh;
    }
}
