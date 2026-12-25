"""Puts the recorded sentences of Curiosity in the page, as MP3: python3 build_sounds.py WEB. Needs ffmpeg. It records nothing new."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.path.join(HERE, "..", "..", "..", "Characters", "Voices")
sys.path.append(VOICES)
from build_voices import all_lines  # noqa: E402

SAYS = {"visitor": "Oh! A visitor!", "girl": "A girl from Kansas", "name": "Before I left", "birthday": "After one year", "thanks": "Nobody was here", "good": "It's a good name", "beeps": "Beeps? My wheels",
        "sputnik": "Tell Sputnik", "russian": "One of my tools", "venera": "Venera speaks Russian"}
out = os.path.join(sys.argv[1], "voices")
os.makedirs(out, exist_ok=True)
for name, start in SAYS.items():
    found = [file for file, (who, text, *_) in all_lines().items() if who == "Curiosity" and text.startswith(start)]
    assert len(found) == 1, (name, found)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(VOICES, "robot", found[0] + ".wav"), "-ac", "1", "-b:a", "80k", f"{out}/{name}.mp3"], check=True)
