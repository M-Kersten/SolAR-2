"""Puts the voices in the game: every line in Assets/Settings/Dialogs gets the recording with the same words. Free.

    python3 to_unity.py          only tells what would change
    python3 to_unity.py do       copies the voices to Assets/Art/Voices and links them

A new line: write it in lines.json too, then run "build_voices.py speak", "build_voices.py effects" and this. When the robot says
something else than what is written, like "seventy" for 70, put both under "written" in lines.json. A voice that is linked already
is only replaced when its recording has changed, and keeps its name, so all links stay. What two robots say at the same time,
"Both" in lines.json, becomes one sound."""
import io
import json
import os
import re
import sys
import uuid
import wave

import numpy as np

from build_voices import HERE, INFO, RATE, all_lines, at_once, slug

ASSETS = os.path.join(HERE, "..", "..", "..", "Assets")
DIALOGS, VOICES = os.path.join(ASSETS, "Settings", "Dialogs"), os.path.join(ASSETS, "Art", "Voices")
EXAMPLE = os.path.join(VOICES, "Wubbo", "Wubbo_Kiosk_Hello.wav.meta")  # Every voice gets the same import settings
PLANETS = ["Sun", "Mercury", "Mars", "Earth", "Moon", "Venus", "Jupiter", "Saturn", "Neptune", "Uranus"]  # PlanetName.cs
SILENT = "  Sound: {fileID: 0}\n"
REALLY = sys.argv[1:] == ["do"]


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


def write(path, content, mode="w"):
    if REALLY:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as file:
            file.write(content)


def text_of(asset):
    """The words of a line, without the ways in which Unity can write them down."""
    text = re.sub(r"\n\s+", " ", re.search(r"^  Text: (.*?)\n  Animation", asset, re.S | re.M)[1].strip())
    if text.startswith("'"):
        text = text[1:-1].replace("''", "'")
    elif text.startswith('"'):
        text = json.loads(re.sub(r"\\x(..)", r"\\u00\1", text.replace("\\_", "\\xA0")))
    return text.replace("\xa0", " ")


def guid_of(meta):
    return re.search(r"^guid: (\w+)", read(meta), re.M)[1]


def sound_of(recording):
    with open(os.path.join(HERE, "robot", recording + ".wav"), "rb") as file:
        return file.read()


def together(recordings):
    """Two robots who say the same words at the same time, as one sound."""
    voices = [np.frombuffer(sound_of(recording)[44:], "<i2") / 32767 for recording in recordings]
    result = io.BytesIO()
    with wave.open(result, "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((np.clip(at_once(*voices), -1, 1) * 32767).astype("<i2").tobytes())
    return result.getvalue()


def put(recording, clip):
    """Copies a recording over a clip when it is new or has changed. Gives its GUID."""
    sound = together(recording) if isinstance(recording, list) else sound_of(recording)
    if not os.path.exists(clip) or open(clip, "rb").read() != sound:
        print("REPLACED" if os.path.exists(clip) else "NEW", os.path.basename(clip))
        write(clip, sound, "wb")
    if os.path.exists(clip + ".meta"):
        return guid_of(clip + ".meta")
    guid = uuid.uuid4().hex
    write(clip + ".meta", re.sub(r"^guid: \w+", "guid: " + guid, read(EXAMPLE), flags=re.M))
    return guid


def link(guid):
    return f"{{fileID: 8300000, guid: {guid}, type: 3}}"


recordings = {}
for name, (who, spoken, *_) in all_lines().items():
    recordings.setdefault(INFO.get("written", {}).get(spoken, spoken), {}).setdefault(who, name)
for scene in INFO["scenes"].values():
    for both in (line[1:] for line in scene if line[0] == "Both"):
        # Under the name of the first one
        recordings[both[0][1]] = {both[0][0]: [slug(*line) for line in both]}
clips = {guid_of(os.path.join(folder, file)): os.path.join(folder, file)[:-5]
         for folder, _, files in os.walk(os.path.join(ASSETS, "Art")) for file in files if file.endswith(".wav.meta")}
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

print(f"{len(dialogs)} lines, {len(new)} new voices" + ("" if REALLY else ". Nothing is changed yet: run it again with \"do\""))
print("WITHOUT A VOICE:", *(silent or ["none"]), sep="\n   ")
