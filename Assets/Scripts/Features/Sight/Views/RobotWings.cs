using UnityEngine;

/// <summary>
/// Two wings of wood and cloth on the back of the robot, like the ones that Leonardo da Vinci drew. The part at the body goes along with an arm, and the rest
/// follows a moment later, because it bends.
/// </summary>
public class RobotWings : MonoBehaviour
{
    // In degrees
    private const float Highest = 48;
    private const float Lowest = 40;
    private const float RestsLow = 24;
    /// <summary>At rest they point backwards, and every next part a bit more, like the feathers of a bird.</summary>
    private const float FoldsBack = 40;
    private const float FoldsBackMore = 24;
    /// <summary>The front goes first on the way down. For every degree per second.</summary>
    private const float Twist = .055f;
    private const float MostTwist = 18;
    private const float Bend = 1.15f;

    // Per second
    private const float FollowSpeed = 24;
    private const float BendSpeed = 9;
    private const float SpreadSpeed = 5;

    private const float WearSpeed = 9;
    private const float WearDamping = .55f;
    /// <summary>Smaller than this is as good as gone.</summary>
    private const float Gone = .02f;

    [SerializeField, Tooltip("From the body to the tip. They look along Z, and the wing goes to the left of that")]
    private Transform[] _left;

    [SerializeField, Tooltip("The same, to the right")]
    private Transform[] _right;

    private readonly Spring _size = new(WearSpeed, WearDamping);
    private readonly float[] _leftAngles = new float[3];
    private readonly float[] _rightAngles = new float[3];
    private float _leftGoal;
    private float _rightGoal;
    private float _spread;

    /// <summary>On the back of the robot. Without that they are folded up in its backpack.</summary>
    public bool IsWorn { get; private set; }
    /// <summary>Open to fly, or folded back to rest.</summary>
    public bool IsSpread { get; set; }

    public void PutOn(Transform back)
    {
        transform.SetParent(back, false);
        transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
        IsWorn = true;
        gameObject.SetActive(true);
        LateUpdate();
    }

    public void TakeOff() => IsWorn = false;

    /// <summary>How high each wing is, from -1 to 1. As seen from the robot.</summary>
    public void Beat(float left, float right) => (_leftGoal, _rightGoal) = (left, right);

    /// <summary>After everything that moves the arms.</summary>
    private void LateUpdate()
    {
        var size = _size.Move(IsWorn ? Vector3.one : Vector3.zero, Time.deltaTime).x;
        if (!IsWorn && size < Gone)
            gameObject.SetActive(false);
        transform.localScale = Vector3.one * Mathf.Max(size, Gone);
        _spread = Mathf.Lerp(_spread, IsSpread ? 1 : 0, Smoothing.Step(SpreadSpeed));
        Move(_left, _leftAngles, _leftGoal, -1);
        Move(_right, _rightAngles, _rightGoal, 1);
    }

    /// <param name="side">1 for the one to the right</param>
    private void Move(Transform[] parts, float[] angles, float height, float side)
    {
        var goal = Mathf.Lerp(-RestsLow, height * (height > 0 ? Highest : Lowest), _spread);
        var before = angles[0];
        angles[0] = Mathf.Lerp(angles[0], goal, Smoothing.Step(FollowSpeed));
        var speed = Time.deltaTime > 0 ? (angles[0] - before) / Time.deltaTime : 0;
        var twist = Mathf.Clamp(-speed * Twist, -MostTwist, MostTwist);
        var fold = 1 - _spread;
        parts[0].localRotation = Quaternion.AngleAxis(side * FoldsBack * fold, Vector3.up)
            * Quaternion.AngleAxis(side * angles[0], Vector3.forward) * Quaternion.AngleAxis(twist, Vector3.right);
        for (var i = 1; i < parts.Length; i++)
        {
            angles[i] = Mathf.Lerp(angles[i], angles[i - 1], Smoothing.Step(BendSpeed));
            parts[i].localRotation = Quaternion.AngleAxis(side * FoldsBackMore * fold, Vector3.up)
                * Quaternion.AngleAxis(side * (angles[i] - angles[i - 1]) * Bend, Vector3.forward);
        }
    }
}
