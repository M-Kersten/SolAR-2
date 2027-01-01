using UnityEngine;

/// <summary>
/// The side of the passport with the paper. It is two halves wide, and folds in the middle like the board of a board game: first
/// the outer half on the inner one, and then both of them around the hinge at the right.
/// </summary>
public class JournalView : MonoBehaviour
{
    /// <summary>One half, in metres. The hinge is at 0.</summary>
    public const float HalfWidth = .138f;
    /// <summary>In degrees, for the fold and for the hinge.</summary>
    public const float Closed = -180;
    /// <summary>Of one half, in metres.</summary>
    private const float Thickness = .013f;

    [SerializeField, Tooltip("The half that is furthest from the hinge")]
    private Transform _outer;

    [SerializeField]
    private PaperSheet[] _sheets;

    /// <summary>Of the outer half. 0 is open.</summary>
    public float FoldAngle { get; private set; }
    /// <summary>Around the hinge. 0 is open.</summary>
    public float Angle { get; private set; }

    /// <summary>It turns towards the player.</summary>
    public void Turn(float angle)
    {
        Angle = angle;
        // Closed there are two halves on top of the keys, so it moves up to make room for the outer one
        transform.localPosition = new Vector3(transform.localPosition.x, 0, -Thickness * angle / Closed);
        transform.localRotation = Quaternion.Euler(0, angle, 0);
    }

    public void Fold(float angle)
    {
        FoldAngle = angle;
        _outer.localRotation = Quaternion.Euler(0, angle, 0);
        foreach (var sheet in _sheets)
            sheet.Fold(angle);
    }
}
