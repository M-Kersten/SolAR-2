using UnityEngine;

/// <summary>
/// Everything of one language, next to English. English itself has none: its words are in the dialogs, the passport and the
/// screens. The name of the asset is the name in <see cref="Language"/>, and it lies in Resources/Languages, so only the
/// language that is chosen is in the memory.
/// </summary>
[CreateAssetMenu(fileName = "Language", menuName = "Language", order = 0)]
public class LanguageInfo : ScriptableObject
{
    [Tooltip("A line of English, and under it, after \"> \", the same in this language. See Docs/Languages/README.md")]
    public TextAsset Words;

    [Tooltip("They have the same names as the English ones. Filled by Docs/Characters/Voices/language_to_unity.py")]
    public AudioClip[] Voices = { };

    [Tooltip("Pictures with words in them. They have the same names as the English ones")]
    public Texture2D[] Pictures = { };

    [Tooltip("How loud those voices are, from bake_loudness.py")]
    public TextAsset Loudness;
}
