using System;
using UnityEngine;

public class MenuModel : MonoBehaviour
{
    public event Action<MenuScreen> OnScreenChanged;

    public MenuScreen CurrentScreen { get; private set; }
    public bool IsOpen => CurrentScreen != MenuScreen.None;

    internal void Open(MenuScreen screen)
    {
        if (screen == CurrentScreen)
            return;

        CurrentScreen = screen;
        OnScreenChanged?.Invoke(screen);
    }
}
