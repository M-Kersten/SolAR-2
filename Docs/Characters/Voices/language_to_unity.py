"""Puts the voices of another language than English in the game. Free. First run "build_voices.py nl speak" and "... effects".

    python3 language_to_unity.py nl          only tells what would change
    python3 language_to_unity.py nl do       copies the voices to Assets/Art/Voices<Language> and lists them in the language

English decides which lines there are: every line in Assets/Settings/Dialogs with an English voice gets the recording of the same
words in the other language, from Assets/Settings/Languages/<Language>.txt. That recording gets the same name as the English one,
because the game finds it by that name. Words that are the same in both languages, such as "Privet!", keep the English recording.
When a robot says something else than what is written, put both under "written" in <code>/lines.json."""
import os
import re
import sys

LANGUAGES = {"nl": "Dutch"}
CODE = sys.argv[1]
LANGUAGE = LANGUAGES[CODE]
REALLY = sys.argv[2:] == ["do"]
os.environ["VOICE_LANGUAGE"] = CODE

from build_voices import DATA, INFO, all_lines, slug, together  # noqa: E402  It has to know the language first
from unity_files import ASSETS, DIALOGS, EXAMPLE, PLANETS, guid_of, lesson_lines, new_meta, read, text_of  # noqa: E402

VOICES = os.path.join(ASSETS, "Art", "Voices" + LANGUAGE)
WORDS = os.path.join(ASSETS, "Settings", "Languages", LANGUAGE + ".txt")
INFO_ASSET = os.path.join(ASSETS, "Resources", "Languages", LANGUAGE + ".asset")


def plain(text):
    return " ".join(text.replace("\\n", " ").split())


def translations():
    result, english = {}, ""
    for line in read(WORDS).splitlines():
        if line.startswith("> "):
            result[english] = plain(line[2:])
        elif line and not line.startswith("#"):
            english = plain(line)
    return result


def spoken_lines():
    """Every line with an English voice: the name of the clip, its GUID, and the English words."""
    clips = {guid_of(os.path.join(folder, file)): file[:-len(".wav.meta")]
             for folder, _, files in os.walk(os.path.join(ASSETS, "Art")) for file in files
             if file.endswith(".wav.meta") and "Voices" + LANGUAGE not in folder}
    for folder, _, files in os.walk(DIALOGS):
        for file in sorted(files):
            if not (file.startswith("Dialog_") and file.endswith(".asset")):
                continue
            asset = read(os.path.join(folder, file))
            text = text_of(asset)
            linked = re.search(r"^  Sound: \{fileID: 8300000, guid: (\w+)", asset, re.M)
            if linked:
                yield clips[linked[1]], linked[1], text
            for planet, after, guid in re.findall(r"- Planet: (\d+)\n    Next: (\d+)\n    Sound: \{fileID: 8300000, guid: (\w+)", asset):
                yield clips[guid], guid, text.replace("[Planet]", PLANETS[int(planet)]).replace("[Next]", PLANETS[int(after)])


def main():
    words, recordings = translations(), {}
    for name, (who, spoken, *_) in all_lines().items():
        recordings.setdefault(plain(INFO.get("written", {}).get(spoken, spoken)), {}).setdefault(who, [name])
    for both in (row[1:] for scene in INFO["scenes"].values() for row in scene if row[0] == "Both"):
        # Under the name of the first one, like the English one
        (who, spoken), names = both[0][:2], [slug(*line) for line in both]
        recordings[plain(INFO.get("written", {}).get(spoken, spoken))] = {who: names}
    lines = list(spoken_lines())
    # The English lesson has the same number of slides, and its sounds have the same names
    for _, _, clip, row in lesson_lines(INFO["scenes"]):
        english = f"LESSON {clip}"
        words[english] = english + " "
        recordings[english + " "] = {row[0]: [slug(*row)]}
        lines.append((clip, "", english))

    voices, missing, changed = {}, [], 0
    for clip, guid, english in lines:
        text = words.get(plain(english))
        who = clip.split("_")[0]
        if text == plain(english):
            voices[clip] = guid
            continue
        recording = recordings.get(text, {}).get(who, [])
        if not recording or not all(os.path.exists(os.path.join(DATA, "robot", name + ".wav")) for name in recording):
            missing.append(f"{clip}: {text or 'NOT TRANSLATED: ' + english}")
            continue

        path = os.path.join(VOICES, who, clip + ".wav")
        sound = together(recording)
        if not os.path.exists(path) or open(path, "rb").read() != sound:
            changed += clip not in voices
            if REALLY:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as file:
                    file.write(sound)
        if REALLY and not os.path.exists(path + ".meta"):
            with open(path + ".meta", "w", encoding="utf-8") as file:
                file.write(new_meta(EXAMPLE))
        voices[clip] = guid_of(path + ".meta") if os.path.exists(path + ".meta") else ""

    if REALLY:
        listed = "".join(f"  - {{fileID: 8300000, guid: {voices[clip]}, type: 3}}\n" for clip in sorted(voices))
        asset = re.sub(r"  Voices:.*?(?=^  \w|\Z)", lambda _: "  Voices:\n" + listed if listed else "  Voices: []\n",
                       read(INFO_ASSET), flags=re.S | re.M)
        with open(INFO_ASSET, "w", encoding="utf-8") as file:
            file.write(asset)
    print(f"{LANGUAGE}: {len(voices)} voices, {changed} new or changed" + ("" if REALLY else ". Nothing is changed yet: add \"do\""))
    print(f"WITHOUT A VOICE: {len(missing)}", *(missing or ["none"]), sep="\n   ")


main()
