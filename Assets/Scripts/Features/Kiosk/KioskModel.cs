using System;
using UnityEngine;

/// <summary>The travel kiosk in the player's room: whether the guide is there, and whether the player is leaving.</summary>
public class KioskModel : MonoBehaviour
{
    /// <summary>Time for the lamp to get brighter, before its light flies away.</summary>
    public const float LampDuration = .6f;

    /// <summary>The player rang the bell for the first time.</summary>
    public event Action OnGuideCalled;
    /// <summary>The player chose to explore. From here on the keys don't work.</summary>
    public event Action OnDeparting;
    public event Action OnTicketPrinted;
    /// <summary>The kiosk leaves the room, and the light of its lamp becomes the sun.</summary>
    public event Action OnSunrise;
    /// <summary>The guide says goodbye and leaves, and then the kiosk waits for somebody new.</summary>
    public event Action OnFarewell;

    /// <summary>On the first visit nobody is there until the player rings the bell.</summary>
    public bool IsGuideThere { get; private set; }
    public bool IsDeparting { get; private set; }
    public bool IsClosing { get; private set; }
    /// <summary>The guide says it. Behind the counter as long as nobody rang the bell.</summary>
    public Mouth Guide { get; internal set; }

    /// <summary>The lamp that hangs in the kiosk.</summary>
    public Transform Lamp { get; internal set; }

    internal void Prepare(bool isGuideThere)
    {
        IsGuideThere = isGuideThere;
        IsDeparting = false;
        IsClosing = false;
    }

    internal void CallGuide()
    {
        IsGuideThere = true;
        OnGuideCalled?.Invoke();
    }

    internal void Depart()
    {
        IsDeparting = true;
        OnDeparting?.Invoke();
    }

    internal void PrintTicket() => OnTicketPrinted?.Invoke();

    internal void StartSunrise() => OnSunrise?.Invoke();

    internal void SayFarewell()
    {
        IsClosing = true;
        OnFarewell?.Invoke();
    }
}
