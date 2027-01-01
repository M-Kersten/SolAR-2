using System;
using UnityEngine;

/// <summary>
/// What happens at which second of the ride through the ring of Saturn. It goes with the music, so the bends of these lines are on its beats. The first and the
/// last value are for when nobody surfs.
/// </summary>
[Serializable]
public class SurfRide
{
    [Header("The ring, in metres and from 0 to 1")]
    [Tooltip("How far the moon is ahead of the player. The tunnel is from 40 to 21 metres behind it")]
    public AnimationCurve MoonAhead;
    [Tooltip("How strong its waves are")]
    public AnimationCurve Strength;
    [Tooltip("How far the wave curls over into a tunnel")]
    public AnimationCurve Curl;
    [Tooltip("How fast the ice streams by, in metres per second")]
    public AnimationCurve Speed;

    [Header("The board")]
    [Tooltip("How far into the ring it goes when nobody steers, in metres. The top of the wave is at about 1.5")]
    public AnimationCurve Depth;
    [Tooltip("How much of the steering the player does, from 0 to 1")]
    public AnimationCurve Freedom;
    [Tooltip("From the height of the deck (0) to the ice (1)")]
    public AnimationCurve OnIce;
    [Tooltip("How high it flies above that, in metres")]
    public AnimationCurve Jump;

    [Header("The deck")]
    [Tooltip("How far it is ahead of the player, in metres. Below 0 it is behind them")]
    public AnimationCurve DeckAhead;
}
