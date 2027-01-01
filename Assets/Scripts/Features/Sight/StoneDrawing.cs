using System;
using System.Collections.Generic;
using UnityEngine;
using Object = UnityEngine.Object;

/// <summary>
/// Lines on a stone, drawn with another stone. They are a picture for the shader, and also a list of places, because that is much smaller to keep in
/// the passport. Places go from 0 to 1, from the lower left corner.
/// </summary>
public class StoneDrawing : IDisposable
{
    /// <summary>A number of 12 bits for each side, so a place fits in three bytes.</summary>
    private const int Steps = 4095;
    private const int BytesPerPlace = 3;
    /// <summary>What is kept. When there is more, the oldest lines are only kept until the player leaves.</summary>
    private const int MostPlaces = 4000;
    /// <summary>A step that is not possible for a place, because those stay within the edges. Between two lines.</summary>
    private const int Pause = Steps;
    /// <summary>One pause and nothing else, in letters. So a clean stone is not the same as a stone where the player has never been.</summary>
    private const string Clean = "////";

    // How the stone touches, in metres
    private const float LineWidth = .0085f;
    private const float SoftEdge = .0035f;
    private const float StampStep = .0016f;
    /// <summary>One stroke is not black at once. Going over it again makes it darker.</summary>
    private const float Darkness = .2f;

    private readonly List<Vector2Int> _places = new();
    private readonly Vector2 _size;
    private readonly byte[] _pixels;
    private bool _isChanged;
    private bool _isDrawing;
    private Vector2 _last;

    /// <param name="size">Of the stone, in metres</param>
    /// <param name="width">Of the picture, in pixels</param>
    public StoneDrawing(Vector2 size, int width)
    {
        _size = size;
        Picture = new Texture2D(width, Mathf.RoundToInt(width * size.y / size.x), TextureFormat.R8, false, true) { wrapMode = TextureWrapMode.Clamp };
        _pixels = new byte[Picture.width * Picture.height];
        _isChanged = true;
        Print();
    }

    /// <summary>How dark each place is.</summary>
    public Texture2D Picture { get; }

    /// <summary>There is nothing on it.</summary>
    public bool IsEmpty => _places.Count == 0;

    /// <summary>Of all lines that were drawn since the last visit, in metres.</summary>
    public float Length { get; private set; }

    public void Dispose() => Object.Destroy(Picture);

    /// <summary>The stone is here. When it was already on the drawing, there is a line now.</summary>
    /// <param name="strength">How hard it presses, from 0 to 1</param>
    public void Draw(Vector2 place, float strength = 1)
    {
        place = new Vector2(Mathf.Clamp01(place.x), Mathf.Clamp01(place.y));
        if (!_isDrawing)
        {
            _isDrawing = true;
            _last = place;
            Remember(place);
            Stamp(place, strength);
            return;
        }

        var way = Vector2.Scale(place - _last, _size).magnitude;
        if (way < StampStep)
            return;

        Length += way;
        for (var passed = StampStep; passed < way; passed += StampStep)
            Stamp(Vector2.Lerp(_last, place, passed / way), strength);
        _last = place;
        Remember(place);
    }

    /// <summary>The stone goes up.</summary>
    public void Lift()
    {
        if (!_isDrawing)
            return;

        _isDrawing = false;
        _places.Add(new Vector2Int(Pause, Pause));
    }

    /// <summary>A cloth goes over it.</summary>
    /// <param name="radius">In metres</param>
    public void Wipe(Vector2 place, float radius) => Touch(place, radius * .7f, radius, -1);

    /// <summary>Everything is gone.</summary>
    public void Clear()
    {
        _isDrawing = false;
        _places.Clear();
        Array.Clear(_pixels, 0, _pixels.Length);
        _isChanged = true;
    }

    /// <summary>Shows what has changed.</summary>
    public void Print()
    {
        if (!_isChanged)
            return;

        _isChanged = false;
        Picture.SetPixelData(_pixels, 0);
        Picture.Apply(false);
    }

    /// <summary>In letters, for a file.</summary>
    public string Write()
    {
        Lift();
        if (IsEmpty)
            return Clean;

        var first = Mathf.Max(0, _places.Count - MostPlaces);
        var bytes = new byte[(_places.Count - first) * BytesPerPlace];
        for (var i = first; i < _places.Count; i++)
        {
            var packed = _places[i].x | _places[i].y << 12;
            var at = (i - first) * BytesPerPlace;
            for (var part = 0; part < BytesPerPlace; part++)
                bytes[at + part] = (byte)(packed >> 8 * part);
        }

        return Convert.ToBase64String(bytes);
    }

    /// <summary>What <see cref="Write"/> made. Somebody can have changed the file, so what makes no sense is left out.</summary>
    public void Read(string written)
    {
        Clear();
        var bytes = new byte[(written.Length / 4 + 1) * BytesPerPlace];
        if (!Convert.TryFromBase64String(written, bytes, out var count))
            return;

        for (var i = 0; i + BytesPerPlace <= count; i += BytesPerPlace)
        {
            var packed = bytes[i] | bytes[i + 1] << 8 | bytes[i + 2] << 16;
            var place = new Vector2Int(packed & Steps, packed >> 12);
            if (place.x == Pause)
                Lift();
            else
                Draw((Vector2)place / Steps);
        }

        Lift();
        Length = 0;
    }

    private void Remember(Vector2 place)
    {
        var step = Vector2Int.RoundToInt(place * Steps);
        _places.Add(Vector2Int.Min(step, Vector2Int.one * (Pause - 1)));
    }

    private void Stamp(Vector2 place, float strength) => Touch(place, LineWidth / 2, LineWidth / 2 + SoftEdge, strength);

    /// <summary>Everything around a place gets darker, or clean.</summary>
    /// <param name="inside">As far from the middle it works completely, in metres</param>
    /// <param name="outside">As far from the middle it doesn't work any more, in metres</param>
    /// <param name="strength">From 0 to 1 for a line, and -1 for a cloth</param>
    private void Touch(Vector2 place, float inside, float outside, float strength)
    {
        var perPixel = new Vector2(_size.x / Picture.width, _size.y / Picture.height);
        var middle = Vector2.Scale(place, _size);
        var left = Mathf.Max(0, Mathf.FloorToInt((middle.x - outside) / perPixel.x));
        var right = Mathf.Min(Picture.width - 1, Mathf.CeilToInt((middle.x + outside) / perPixel.x));
        var bottom = Mathf.Max(0, Mathf.FloorToInt((middle.y - outside) / perPixel.y));
        var top = Mathf.Min(Picture.height - 1, Mathf.CeilToInt((middle.y + outside) / perPixel.y));
        for (var y = bottom; y <= top; y++)
        {
            for (var x = left; x <= right; x++)
            {
                var away = Vector2.Distance(new Vector2((x + .5f) * perPixel.x, (y + .5f) * perPixel.y), middle);
                var touch = Mathf.Clamp01((outside - away) / (outside - inside));
                ref var pixel = ref _pixels[y * Picture.width + x];
                // A line gets closer to black, and is never quite there
                pixel = strength < 0
                    ? (byte)(pixel * (1 - touch))
                    : (byte)Mathf.Min(255, pixel + Mathf.CeilToInt((255 - pixel) * touch * strength * Darkness));
            }
        }

        _isChanged = true;
    }
}
