# Languages

The game speaks Dutch and English. Dutch comes first: a new player starts in it. The player chooses with the two small keys
under the keys of the kiosk, "Nederlands" and "English". The key of the chosen language stays down and glows. The choice is kept
for the next time.

## How it works

The game is written in English. A line of English is also the key to the same line in another language, so a dialog, a planet or a
screen needs nothing extra.

| What | Where |
| --- | --- |
| All words in Dutch | `Assets/Settings/Languages/Dutch.txt` |
| The words, voices and pictures of Dutch together | `Assets/Resources/Languages/Dutch.asset` |
| Code | `Assets/Scripts/Features/Language` |
| Who remembers the choice | `SettingsModel.Language`, with the event `OnLanguageChanged` |

In the code, `Translation.Of(...)` gives a text, a voice or a picture in the language of the player:

```csharp
label.text = Translation.Of("Look around!");
label.text = Translation.Of("{0} of {1}", number, count);
```

A layout is translated in one go, right after it is made and before anything else is written on it: `page.Translate()`. Words on
one line that are too wide get smaller letters with `sheet.ShrinkToFit()`.

What is not translated:

- A line that is missing in the file stays English. The Unity editor says so in the console: "Not translated yet: ...".
- A line without a recording is silent. It does not use the English voice, because that would not fit the words.
- Names of spacecraft, and the stamps in the passport. Sputnik is the exception: in Dutch it is Spoetnik.

## The file with words

```
Next stop: Mars! Can you find it?
> Volgende halte: Mars! Kun jij hem vinden?
```

- A line of English, and under it the same after `> `.
- `\n` starts a new line. In the English it makes no difference where a line breaks.
- `{0}` is something that the game fills in. Keep it.
- A line with `#` is only for us.

Change the English in the game, and you have to change it here too.

## Rules for the Dutch

- For somebody of twelve: short sentences, "je" and never "u", no difficult words without a reason.
- What a robot says is at most about 70 characters, and stands in two lines.
- When a line names a key, it uses the words of that key: "Naar de ruimte".
- Everybody keeps their own hello: Privet, Ciao, Howdy, G'day.
- Titles in the passport and on posters are one word. On a poster, "van thuis" is "of Earth".

## Voices

`Docs/Characters/Voices` makes them, with ElevenLabs. Dutch has its own list in `nl/lines.json`.

```
python3 build_voices.py nl speak       records what is not there yet, and costs credits
python3 build_voices.py nl effects     makes them sound like robots
python3 build_voices.py nl check       finds flat voices
python3 build_voices.py nl words       listens if they say what is written
python3 retake.py nl                   records flat ones again and keeps the best, costs credits
python3 language_to_unity.py nl do     puts them in Assets/Art/VoicesDutch
python3 bake_loudness.py Dutch         so eyes and mouths move with the voice
```

A Dutch recording has the same file name as the English one. That is how the game finds it.

## Pictures with words

`Assets/Art/Lessons/Source~/build_earth.py nl` (and `build_mars.py nl`, `build_venus.py nl`, `build_mercury.py nl`, `build_jupiter.py nl`, `build_saturn.py nl`, `build_uranus.py nl`, `build_neptune.py nl`) paints the pictures of the lesson with Dutch words. They have the same names as the
English ones, and are listed in `Dutch.asset`.

`Assets/Art/Props/Source~/build_kiosk_prints.py dutch` does the same for the posters, books, magazines and map around the kiosk. They are
together on one picture, and `TranslatedPrintsView` shows the right one.

`Assets/Art/Lessons/Source~/build_sure.py` paints the last slide of every lesson, "How sure are we?", in both languages at once. The
drawings in the air of an [explanation](../Levels/explanations.md) have no words, only numbers.

## Another language

1. Add it to `Language.cs`, with a new number.
2. Make `Assets/Settings/Languages/<Name>.txt`: copy the Dutch one and change every line with `> `.
3. Make `Assets/Resources/Languages/<Name>.asset` (Create > Language) and give it that file.
4. Add a key to `Kiosk/Visuals/LanguageKeys` in `TripProps.prefab`, and its word to `PrintedWords.uxml`.
5. Check if the fonts have all its letters: Poppins and Righteous.
