using UnityEngine;

/// <summary>
/// The groove that a surfboard leaves in a ring of Saturn, and the line of a hand in the ice. They are in the ice, so they stream away behind the player. There
/// is room for more than one ride: only somebody who goes again meets their own track.
/// </summary>
public class RingTrack
{
    /// <summary>The same as in RingWaves.hlsl: the ice after this many metres is the same ice again.</summary>
    private const float Length = 600;
    private const int Count = 1024;
    /// <summary>Numbers for every piece of ice: two of the board, and two of the hand.</summary>
    private const int Channels = 4;
    private const int Board = 0;
    private const int Hand = 2;

    // A track of long ago: two slow waves that fit in the length, in metres
    private const float OldDepth = 3.9f;
    private const float WideCurve = 1.25f;
    private const int WideCurves = 12;
    private const float SmallCurve = .5f;
    private const int SmallCurves = 27;
    private const float OldStrength = .95f;

    private static readonly int Track = Shader.PropertyToID("_Track");

    /// <summary>For every piece of ice: how far into the ring the board was, and how fresh its track is. And the same for the hand.</summary>
    private readonly ushort[] _places = new ushort[Channels * Count];
    private readonly Texture2D _picture = new(Count, 1, TextureFormat.RGBAHalf, false, true)
    {
        name = "RingTrack", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Bilinear
    };
    private int _last = -1;
    private int _lastOfHand = -1;

    public RingTrack() => Clear();

    /// <summary>Nobody has surfed here.</summary>
    public void Clear()
    {
        for (var i = 0; i < Count; i++)
        {
            Set(i, Board, OldDepth, 0);
            Set(i, Hand, OldDepth, 0);
        }

        Show();
    }

    /// <summary>The player has surfed here before.</summary>
    public void Remember()
    {
        for (var i = 0; i < Count; i++)
        {
            var turn = 2 * Mathf.PI * i / Count;
            Set(i, Board, OldDepth + WideCurve * Mathf.Sin(turn * WideCurves) + SmallCurve * Mathf.Sin(turn * SmallCurves + 1), OldStrength);
        }

        Show();
    }

    /// <summary>For every frame that the board is on the ice.</summary>
    /// <param name="stream">How far the ice has streamed by, in metres</param>
    /// <param name="depth">How far into the ring the board is, in metres</param>
    public void Draw(float stream, float depth)
    {
        if (!Fill(ref _last, stream, Board, depth, 1))
            return;

        // The nose of the board pushes an older track away. Or this one would bend off to it, just ahead of the player
        var next = (_last + 1) % Count;
        var afterNext = (_last + 2) % Count;
        Set(next, Board, depth, 0);
        Set(afterNext, Board, Mathf.HalfToFloat(_places[Channels * afterNext + Board]), 0);
        Show();
    }

    /// <summary>For every frame that the board is on the ice, also when no hand is in it: then there is no line.</summary>
    /// <param name="place">Where the hand is along the ice, in metres</param>
    /// <param name="depth">How far into the ring it is, in metres</param>
    /// <param name="strength">From 0 to 1: how far it is in the ice</param>
    public void DrawHand(float place, float depth, float strength)
    {
        if (!Fill(ref _lastOfHand, place, Hand, depth, strength))
            return;

        Set((_lastOfHand + 1) % Count, Hand, depth, 0);
        Show();
    }

    /// <summary>The board comes off the ice, so the next track doesn't start at the end of this one.</summary>
    public void Lift() => _last = _lastOfHand = -1;

    public void Destroy() => Object.Destroy(_picture);

    /// <summary>From the last place to this one.</summary>
    /// <returns>False when it is still the same place</returns>
    private bool Fill(ref int last, float place, int channel, float depth, float strength)
    {
        var here = Mathf.FloorToInt(Mathf.Repeat(place, Length) / Length * Count) % Count;
        if (here == last)
            return false;

        // In a slow frame it is more than one place further. And a hand can go back a bit too: then only this place changes
        var steps = last < 0 ? 1 : (here - last + Count) % Count;
        for (var back = steps < Count / 2 ? steps - 1 : 0; back >= 0; back--)
            Set((here - back + Count) % Count, channel, depth, strength);
        last = here;
        return true;
    }

    private void Set(int place, int channel, float depth, float strength)
    {
        _places[Channels * place + channel] = Mathf.FloatToHalf(depth);
        _places[Channels * place + channel + 1] = Mathf.FloatToHalf(strength);
    }

    private void Show()
    {
        _picture.SetPixelData(_places, 0);
        _picture.Apply(false);
        Shader.SetGlobalTexture(Track, _picture);
    }
}
