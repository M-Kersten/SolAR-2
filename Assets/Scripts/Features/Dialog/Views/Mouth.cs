using UnityEngine;

/// <summary>Somebody who can say something. It is on their mouth, because that is where their voice comes from.</summary>
public class Mouth : MonoBehaviour
{
    [SerializeField, Tooltip("Above their words")]
    private string _name;

    [SerializeField, Tooltip("The colour of that name. A light one, because anything can be behind it")]
    private Color _ink = Color.white;

    [SerializeField, Tooltip("This is the loudspeaker of a radio, so their voice sounds thin")]
    private bool _isRadio;

    public string Name => _name;
    public Color Ink => _ink;
    public bool IsRadio => _isRadio;
}
