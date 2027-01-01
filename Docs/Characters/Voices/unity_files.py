"""What the two scripts that put voices in the game both need to know about the files of Unity."""
import json
import os
import re
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
# Another place when you try something out in a copy of the project
ASSETS = os.environ.get("SOLAR_ASSETS", os.path.join(HERE, "..", "..", "..", "Assets"))
DIALOGS = os.path.join(ASSETS, "Settings", "Dialogs")
LESSONS = os.path.join(ASSETS, "Settings", "Lessons")
EXAMPLE = os.path.join(ASSETS, "Art", "Voices", "Wubbo", "Wubbo_Kiosk_Hello.wav.meta")  # Every voice gets the same import settings
PLANETS = ["Sun", "Mercury", "Mars", "Earth", "Moon", "Venus", "Jupiter", "Saturn", "Neptune", "Uranus"]  # PlanetName.cs


def read(path):
    with open(path, encoding="utf-8") as file:
        return file.read()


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


def new_meta(example):
    """The import settings of another sound, for a new one."""
    return re.sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, read(example), flags=re.M)


def lesson_lines(scenes):
    """What the guide tells about every slide: the asset of the lesson, the number of the slide, the name of the sound and the
    row in lines.json. Lesson_Mars.asset belongs to the scene "lesson-mars", with a row for every slide."""
    for file in sorted(os.listdir(LESSONS)):
        lesson = re.fullmatch(r"Lesson_(\w+)\.asset", file)
        for number, row in enumerate(scenes.get("lesson-" + lesson[1].lower(), []) if lesson else []):
            yield os.path.join(LESSONS, file), number, f"{row[0]}_Lesson_{lesson[1]}_{number + 1}", row
