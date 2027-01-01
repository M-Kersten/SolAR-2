using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// Tells a story line by line: who the player meets says most of it, and the robot joins in. It waits while the player has the
/// menu open, and when somebody answers the question of the journey, the player sees that in their passport.
/// </summary>
public class StoryReader
{
    private readonly ExplanationController _explanationController = App.Get<ExplanationController>();
    private readonly MenuModel _menuModel = App.Get<MenuModel>();
    private readonly MinigameController _minigameController = App.Get<MinigameController>();
    private readonly MinigameInfo _game;
    private readonly AudioSource _farSound;

    /// <param name="game">Has all lines</param>
    /// <param name="farSound">For the sound of somebody who is not here, like Sputnik</param>
    public StoryReader(MinigameInfo game, AudioSource farSound)
    {
        _game = game;
        _farSound = farSound;
    }

    /// <param name="guest">Who the player meets. It listens too when somebody else says something</param>
    public IEnumerator Tell(SpacecraftView guest, IEnumerable<StoryLine> lines)
    {
        foreach (var line in lines)
        {
            yield return new WaitWhile(() => _menuModel.IsOpen);
            guest.Feel(line.Mood);
            if (line.SoundBefore != null)
            {
                _farSound.PlayOneShot(line.SoundBefore);
                yield return new WaitForSeconds(line.SoundBefore.length + DialogItem.Silence);
            }

            yield return new WaitForSeconds(line.IsFromRobot ? RobotSays(line.Line) : GuestSays(guest, line));
            yield return _explanationController.TellMore(_game.DialogOf(line.Line), guest.Mouth);
            if (line.IsAnswer)
                yield return _minigameController.WriteAnswer();
        }
    }

    private float RobotSays(string line)
    {
        _minigameController.Tell(_game, line);
        return _game.DialogOf(line).Duration;
    }

    private float GuestSays(SpacecraftView guest, StoryLine line)
    {
        return _minigameController.Say(_game, line.Line, line.Speaker != null ? line.Speaker : guest.Mouth);
    }
}
