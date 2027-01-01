using UnityEngine;

/// <summary>
/// What the robot does with its body while it talks. More than half of all lines ask for the same two clips, so those take turns with others
/// that also fit. A clip is often over long before the line is, and then it goes on with its head and its hands.
/// </summary>
public class RobotGestures
{
    /// <summary>For less than this it doesn't start something new. In seconds</summary>
    private const float ShortestTalk = .9f;
    /// <summary>The clips go over into each other, so for a moment after one starts the robot still seems to do nothing.</summary>
    private const float TimeToStart = .4f;

    private static readonly BotAnimation[] Showing =
    {
        BotAnimation.Do_Present_Left, BotAnimation.Do_Talking_Head_Hands_Body, BotAnimation.Do_Present_Right, BotAnimation.Do_Talking_Head_Hands
    };
    private static readonly BotAnimation[] Calling =
    {
        BotAnimation.Do_Get_Attention, BotAnimation.Do_Talking_Head_Hands_Body, BotAnimation.Do_Huh, BotAnimation.Do_Talking_Head_Hands
    };
    /// <summary>While the player reaches for its hand, that can't go anywhere. So only the head moves.</summary>
    private static readonly BotAnimation[] Calm = { BotAnimation.Do_Talking_Head, BotAnimation.Do_Nod_Yes };
    private static readonly BotAnimation[] GoingOn =
    {
        BotAnimation.Do_Talking_Head_Hands_Body, BotAnimation.Do_Talking_Head, BotAnimation.Do_Talking_Head_Hands
    };

    private int _shown;
    private int _called;
    private int _calm;
    private int _wentOn;
    private float _lastStart = -1;

    /// <param name="asked">The clip that belongs to the line</param>
    /// <param name="isCalm">Its hands are busy: it points at something, or holds one out to the player</param>
    public BotAnimation Begin(BotAnimation asked, bool isCalm)
    {
        _lastStart = Time.time;
        var isLarge = asked is BotAnimation.Do_Present_Left or BotAnimation.Do_Present_Right or BotAnimation.Do_Get_Attention
            or BotAnimation.Do_Talking_Head_Hands_Body;
        if (isCalm && isLarge)
            return Calm[_calm++ % Calm.Length];

        return asked switch
        {
            BotAnimation.Do_Present_Left => Showing[_shown++ % Showing.Length],
            BotAnimation.Do_Get_Attention => Calling[_called++ % Calling.Length],
            _ => asked
        };
    }

    /// <summary>Null when it has said enough.</summary>
    /// <param name="voiceLeft">In seconds</param>
    public BotAnimation? GoOn(float voiceLeft, bool isCalm)
    {
        if (voiceLeft < ShortestTalk || Time.time < _lastStart + TimeToStart)
            return null;

        _lastStart = Time.time;
        return isCalm ? Calm[_calm++ % Calm.Length] : GoingOn[_wentOn++ % GoingOn.Length];
    }
}
