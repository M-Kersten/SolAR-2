"""Puts the voices in the game: every line in Assets/Settings/Dialogs gets the recording with the same words. Free.

    python3 to_unity.py          only tells what would change
    python3 to_unity.py do       copies the voices to Assets/Art/Voices and links them

A new line: write it in lines.json too, then run "build_voices.py speak", "build_voices.py effects" and this. When the robot says
something else than what is written, like "seventy" for 70, put both under "written" in lines.json. A voice that is linked already
is only replaced when its recording has changed, and keeps its name, so all links stay. What two robots say at the same time,
"Both" in lines.json, becomes one sound. A line that is not recorded yet is skipped, and listed at the end."""
import os
import re
import sys

REALLY = sys.argv[1:] == ["do"]
sys.argv = sys.argv[:1]  # build_voices reads a language from it, and this is about English
from build_voices import DATA, INFO, all_lines, slug, together  # noqa: E402
from unity_files import ASSETS, DIALOGS, EXAMPLE, PLANETS, guid_of, lesson_lines, new_meta, read, text_of

VOICES = os.path.join(ASSETS, "Art", "Voices")
SILENT = "  Sound: {fileID: 0}\n"


def is_recorded(name):
    return os.path.exists(os.path.join(DATA, "robot", name + ".wav"))


def write(path, content, mode="w"):
    if REALLY:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as file:
            file.write(content)


def put(recording, clip):
    """Copies a recording over a clip when it is new or has changed. Gives its GUID."""
    sound = together(recording if isinstance(recording, list) else [recording])
    if not os.path.exists(clip) or open(clip, "rb").read() != sound:
        print("REPLACED" if os.path.exists(clip) else "NEW", os.path.basename(clip))
        write(clip, sound, "wb")
    if os.path.exists(clip + ".meta"):
        return guid_of(clip + ".meta")
    meta = new_meta(EXAMPLE)
    write(clip + ".meta", meta)
    return re.search(r"^guid: (\w+)", meta, re.M)[1]


def link(guid):
    return f"{{fileID: 8300000, guid: {guid}, type: 3}}"


recordings = {}
for name, (who, spoken, *_) in all_lines().items():
    if is_recorded(name):
        recordings.setdefault(INFO.get("written", {}).get(spoken, spoken), {}).setdefault(who, name)
for scene in INFO["scenes"].values():
    for both in (line[1:] for line in scene if line[0] == "Both"):
        # Under the name of the first one
        recordings[both[0][1]] = {both[0][0]: [slug(*line) for line in both]}
clips = {guid_of(os.path.join(folder, file)): os.path.join(folder, file)[:-5]
         for folder, _, files in os.walk(os.path.join(ASSETS, "Art")) for file in files
         if file.endswith(".wav.meta") and not re.search(r"Voices\w", folder)}  # Not those of other languages
dialogs = {file[len("Dialog_"):-len(".asset")]: os.path.join(folder, file)
           for folder, _, files in os.walk(DIALOGS) for file in files if file.startswith("Dialog_") and file.endswith(".asset")}

silent, new = [], {}
# The longest name first: Earth_Orbit_Welcome says more than Earth, for a voice that two lines share
for name, path in sorted(dialogs.items(), key=lambda item: (-len(item[0]), item[0])):
    asset = read(path)
    text = text_of(asset)
    if "[Planet]" in text:
        voices = []
        for planet in PLANETS:
            for after in PLANETS if "[Next]" in text else [planet]:
                spoken = recordings.get(text.replace("[Planet]", planet).replace("[Next]", after))
                if spoken:
                    (who, recording), = spoken.items()
                    clip = "_".join(dict.fromkeys((who, name, planet, after)))
                    guid = put(recording, os.path.join(VOICES, who, clip + ".wav"))
                    voices.append(f"  - Planet: {PLANETS.index(planet)}\n    Next: {PLANETS.index(after)}\n    Sound: {link(guid)}\n")
        print(name, len(voices), "voices")
        asset = re.sub(r"  PlanetVoices:.*?(?=^  \w|\Z)", "", asset, flags=re.S | re.M).rstrip("\n") + "\n"
        write(path, asset + "  PlanetVoices:\n" + "".join(voices))
        continue

    linked = re.search(r"^  Sound: \{fileID: 8300000, guid: (\w+)", asset, re.M)
    if text not in recordings:
        if not linked:
            silent.append(f"{name}: {text}")
        continue

    (who, recording), = recordings[text].items()  # Stops when two robots say the same words: then link it by hand
    if linked:
        put(recording, clips[linked[1]])
        continue
    if text not in new:
        new[text] = put(recording, os.path.join(VOICES, who, f"{who}_{name}.wav"))
    assert SILENT in asset, path
    write(path, asset.replace(SILENT, f"  Sound: {link(new[text])}\n"))

lessons = list(lesson_lines(INFO["scenes"]))
# A lesson only gets its voices when all of its slides are recorded
silent_lessons = {path for path, _, _, row in lessons if not is_recorded(slug(*row))}
silent += [os.path.basename(path)[:-len(".asset")] for path in sorted(silent_lessons)]
for path, number, clip, row in lessons:
    if path in silent_lessons:
        continue
    guid = put(slug(*row), os.path.join(VOICES, row[0], clip + ".wav"))
    slides = re.sub(r"^    Voice: .*\n", "", read(path), flags=re.M).split("  - Title:") if number == 0 else slides
    slides[number + 1] = slides[number + 1].replace("\n    Picture:", f"\n    Voice: {link(guid)}\n    Picture:", 1)
    if number == len(slides) - 2:
        write(path, "  - Title:".join(slides))

print(f"{len(dialogs)} lines, {len(new)} new voices" + ("" if REALLY else ". Nothing is changed yet: run it again with \"do\""))
print("WITHOUT A VOICE:", *(silent or ["none"]), sep="\n   ")
