using System.Collections;
using UnityEngine;

/// <summary>A game in the middle of what somebody tells. When it is over, they go on with their story.</summary>
public abstract class StoryGameView : MonoBehaviour
{
    /// <param name="guest">Who the player meets here</param>
    public abstract IEnumerator Play(SpacecraftView guest);

    /// <summary>A short version, when the player points at them again after the story. Most games don't have that.</summary>
    /// <param name="guest">Who the player meets here</param>
    public virtual IEnumerator PlayAgain(SpacecraftView guest)
    {
        yield break;
    }
}
