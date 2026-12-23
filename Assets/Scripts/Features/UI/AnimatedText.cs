using DG.Tweening;
using TMPro;
using UnityEngine;

/// <summary>Types its text out one character at a time.</summary>
[RequireComponent(typeof(TextMeshProUGUI))]
public class AnimatedText : MonoBehaviour
{
    [Tooltip("Characters per second")]
    public float AnimateSpeed;

    private TextMeshProUGUI _label;
    private Tween _typing;

    public void SetText(string newText)
    {
        if (_label == null)
            _label = GetComponent<TextMeshProUGUI>();

        // Without this, the previous text's animation keeps changing how much of the new text is visible.
        _typing.Kill();
        _label.maxVisibleCharacters = 0;
        _label.text = newText;
        _typing = DOVirtual.Int(0, newText.Length, newText.Length / AnimateSpeed, value => _label.maxVisibleCharacters = value)
            .SetLink(gameObject);
    }
}
