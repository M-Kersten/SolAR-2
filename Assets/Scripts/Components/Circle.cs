using UnityEngine;

/// <summary>Editor tool: lays the points of a LineRenderer out in a flat circle, used for the orbits.</summary>
[RequireComponent(typeof(LineRenderer))]
public class Circle : MonoBehaviour
{
    public int segments;
    public float radius;

    [ContextMenu("CreateCircle")]
    private void CreatePoints()
    {
        var line = GetComponent<LineRenderer>();
        line.useWorldSpace = false;
        line.loop = true;
        line.positionCount = segments;

        for (var i = 0; i < segments; i++)
        {
            var angle = 2 * Mathf.PI * i / segments;
            line.SetPosition(i, new Vector3(Mathf.Sin(angle), 0, Mathf.Cos(angle)) * radius);
        }
    }
}
