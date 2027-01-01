using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

/// <summary>Everything that is said and written in a game on a planet, or in the story of somebody without a game.</summary>
[CreateAssetMenu(fileName = "Minigame", menuName = "Minigame", order = 0)]
public class MinigameInfo : ScriptableObject
{
    [Tooltip("What the robot can say. The game picks a line by its name")]
    public MinigameLine[] Lines = { };

    [Tooltip("What the robot tells after the game, from the first line to the last. These need their own names too")]
    public MinigameLine[] Story = { };

    [Tooltip("What is written on things in the game, like a tag. Nobody says these")]
    public string[] Labels = { };

    [Tooltip("The same, for narrow strips of paper with one line")]
    public string[] Strips = { };

    [Tooltip("The player can't point at landmarks while they play, because they point at something else")]
    public bool HidesLandmarks;

    [Range(0, 60), Tooltip("How low the words may be, in degrees. Less than 60 when the player uses something right in front of them: then the words stay above it")]
    public float LowestWords = 60;

    [Range(-60, 60), Tooltip("Where the robot stays during the game, in degrees to the right of the place itself. 0 when it can stay where it is")]
    public float RobotAngle;

    [Range(0, 1), Tooltip("What is left of the music during the game. 0 when the player has to listen to something")]
    public float MusicVolume = 1;

    public IEnumerable<MinigameLine> AllLines => Lines.Concat(Story);

    public DialogItem DialogOf(string line) => AllLines.Single(candidate => candidate.Name == line).Dialog;
}

[Serializable]
public class MinigameLine
{
    public string Name;
    [Tooltip("At most twelve words, or it takes too long to read")]
    public DialogItem Dialog;
    [Tooltip("Only in a story: the robot shows its own passport, and goes on when there is a stamp in it")]
    public bool AsksForStamp;
    [Tooltip("Only in a story: this belongs to the question of the whole journey, so after it the first page of the passport changes")]
    public bool IsAnswer;
}
