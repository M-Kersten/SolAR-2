/// <summary>What the map tells the player to do now: a few words, and a sentence in two parts, beside a dial.</summary>
public class MapAdvice
{
    public string Title;
    public string FirstLine;
    public string SecondLine;
    public MapSymbol Symbol;
    /// <summary>For the arrow, in degrees to the right. 0 is straight ahead.</summary>
    public float Direction;
}
