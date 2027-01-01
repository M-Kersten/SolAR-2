using System;
using UnityEngine;

public class MenuModel : MonoBehaviour
{
    public event Action<MenuScreen> OnScreenChanged;

    public MenuScreen CurrentScreen { get; private set; }
    public bool IsOpen => CurrentScreen != MenuScreen.None;
    /// <summary>What the guide shows on its screen, or showed there last.</summary>
    public LessonInfo Lesson { get; private set; }

    internal void Open(MenuScreen screen)
    {
        if (screen == CurrentScreen)
            return;

        CurrentScreen = screen;
        OnScreenChanged?.Invoke(screen);
    }

    internal void Open(LessonInfo lesson)
    {
        Lesson = lesson;
        Open(MenuScreen.Lesson);
    }
}
