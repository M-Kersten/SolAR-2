using DG.Tweening;
using UnityEngine;
using UnityEngine.UIElements;

/// <summary>Types text into a label one character at a time.</summary>
public class TypedText
{
    private const float CharactersPerSecond = 35;
    // The rest of the text is there but invisible, so the label has its final size and lines don't jump.
    private const string InvisibleFromHere = "<alpha=#00>";

    private readonly Label _label;
    private readonly GameObject _owner;
    private Tween _typing;

    public TypedText(Label label, GameObject owner)
    {
        _label = label;
        _owner = owner;
    }

    public void Type(string text)
    {
        _typing.Kill();
        Show(text, 0);
        _typing = DOVirtual.Int(0, text.Length, text.Length / CharactersPerSecond, count => Show(text, count))
            .SetEase(Ease.Linear)
            .SetLink(_owner);
    }

    private void Show(string text, int count)
    {
        _label.text = count < text.Length ? text.Insert(count, InvisibleFromHere) : text;
    }
}
