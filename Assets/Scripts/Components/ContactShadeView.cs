using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Makes the painted ground darker under something that stands on it. Without that dark spot a thing seems to float.
/// The ground thinks that the thing is a ball (ContactShade.hlsl), so something long needs one for each end.
/// </summary>
public class ContactShadeView : MonoBehaviour
{
    // As many as the ground looks at. When there are more, the ones closest to the player count
    private const int Most = 6;
    // In radiuses. Further away than this a ball takes less than half a percent of the light
    private const float Reach = 12;

    private static readonly int Contacts = Shader.PropertyToID("_Contacts");
    private static readonly int ContactCount = Shader.PropertyToID("_ContactCount");
    private static readonly int ContactReach = Shader.PropertyToID("_ContactReach");
    private static readonly List<ContactShadeView> Everything = new();
    private static readonly Vector4[] Balls = new Vector4[Most];
    private static readonly float[] Distances = new float[Most];

    [SerializeField, Tooltip("The middle of the ball, seen from this object (metres)")]
    private Vector3 _middle = new(0, .1f, 0);
    [SerializeField, Tooltip("Metres. It grows and shrinks with the object")]
    private float _radius = .15f;

    private Transform _eyes;

    private void OnEnable() => Everything.Add(this);

    private void OnDisable()
    {
        Everything.Remove(this);
        if (Everything.Count == 0)
            Shader.SetGlobalFloat(ContactCount, 0);
    }

    // After everything has moved. One of them does the work for all
    private void LateUpdate()
    {
        if (Everything[0] != this)
            return;

        if (_eyes == null)
        {
            if (Camera.main == null)
                return;
            _eyes = Camera.main.transform;
        }

        var count = 0;
        foreach (var contact in Everything)
            count = Insert(contact, _eyes.position, count);

        Shader.SetGlobalVectorArray(Contacts, Balls);
        Shader.SetGlobalFloat(ContactCount, count);
        Shader.SetGlobalVector(ContactReach, AroundAll(count));
    }

    // One ball around everything that gets darker, so the ground outside it has nothing to work out. Its radius is squared
    private static Vector4 AroundAll(int count)
    {
        if (count == 0)
            return Vector4.zero;

        var middle = Vector3.zero;
        for (var i = 0; i < count; i++)
            middle += (Vector3)Balls[i] / count;

        var radius = 0f;
        for (var i = 0; i < count; i++)
            radius = Mathf.Max(radius, Vector3.Distance(middle, Balls[i]) + Reach * Balls[i].w);

        return new Vector4(middle.x, middle.y, middle.z, radius * radius);
    }

    // Puts it in its place in the list, that goes from near to far. Returns how many the list has now
    private static int Insert(ContactShadeView contact, Vector3 eyes, int count)
    {
        var size = Mathf.Abs(contact.transform.lossyScale.y);
        if (size < 1e-3f)
            return count;

        Vector4 ball = contact.transform.TransformPoint(contact._middle);
        var distance = ((Vector3)ball - eyes).sqrMagnitude;
        ball.w = contact._radius * size;

        var place = count;
        while (place > 0 && Distances[place - 1] > distance)
            place--;
        if (place == Most)
            return count;

        for (var i = Mathf.Min(count, Most - 1); i > place; i--)
        {
            Balls[i] = Balls[i - 1];
            Distances[i] = Distances[i - 1];
        }

        Balls[place] = ball;
        Distances[place] = distance;
        return Mathf.Min(count + 1, Most);
    }
}
