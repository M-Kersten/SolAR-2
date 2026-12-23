using System;
using UnityEngine;

/// <summary>The travel kiosk in the player's room: whether the guide is there, and whether the player is leaving.</summary>
public class KioskModel : MonoBehaviour
{
    /// <summary>The player rang the bell for the first time.</summary>
    public event Action OnGuideCalled;
    /// <summary>The player chose to explore. From here on the keys don't work.</summary>
    public event Action OnDeparting;
    public event Action OnTicketPrinted;

    /// <summary>On the first visit nobody is there until the player rings the bell.</summary>
    public bool IsGuideThere { get; private set; }
    public bool IsDeparting { get; private set; }

    internal void Prepare(bool isGuideThere)
    {
        IsGuideThere = isGuideThere;
        IsDeparting = false;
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
}
