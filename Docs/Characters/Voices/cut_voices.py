"""Cuts sentences out of recordings that have more than one, so nobody has to record them again. Free, needs numpy. Run it after
to_unity.py when one of the recordings has changed: python3 cut_voices.py"""
import os
import re
import uuid
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.environ.get("VOICES") or os.path.join(HERE, "..", "..", "..", "Assets", "Art", "Voices", "Wubbo")
EXAMPLE = "Wubbo_Kiosk_Hello.wav.meta"  # Every voice gets the same import settings
FADE = .012  # Seconds, or it would click

POINT_AT_IT = ("Wubbo_Tour_Earth", 3.22, None)  # Well done! Our first stop is Earth. | Point at it!
# The name of the new one, and its parts: a recording, and from and until which second
CUTS = {
    "Wubbo_Guide_FlyOn": [("Wubbo_Guide_Leave", 1.36, None)],  # We saw everything here! | Shall we fly on?
    "Wubbo_Tour_GoHome": [("Wubbo_Tour_Home", 1.30, None)],  # Two stamps! | Time to fly home.
    "Wubbo_Venus_WhyAsk": [("Wubbo_Venus_Why", 0, 3.18)],  # Why? Let's ask Venera 13. | Point at it!
    "Wubbo_Help_PlaceAsk": [("Wubbo_Help_Place", 0, 1.72)],  # Is that a good place? | Then press "Place it here"!
    "Wubbo_Listen_TakeIt": [("Wubbo_Listen_Take", 0, 1.32), POINT_AT_IT],  # Take the antenna. | Point at it and press!
    "Wubbo_Tour_Earth_FindIt": [("Wubbo_Tour_Earth_Find", 0, 1.86), POINT_AT_IT],  # Follow my arrow to Earth. | Point at it and press!
    "Wubbo_Tour_Mars_FindIt": [("Wubbo_Tour_Mars_Find", 0, 1.81), POINT_AT_IT],  # Follow my arrow to Mars. | Point at it and press!
}


def cut(source, start, end):
    with wave.open(os.path.join(VOICES, source + ".wav")) as file:
        parameters, rate = file.getparams(), file.getframerate()
        sound = np.frombuffer(file.readframes(file.getnframes()), np.int16).astype(float)
    part = sound[round(start * rate):round(end * rate) if end else None]
    ramp = np.linspace(0, 1, round(FADE * rate))
    part[:len(ramp)] *= ramp
    part[-len(ramp):] *= ramp[::-1]
    return part, parameters


for name, parts in CUTS.items():
    pieces = [cut(*part) for part in parts]
    sound, path = np.concatenate([piece for piece, _ in pieces]), os.path.join(VOICES, name + ".wav")
    with wave.open(path, "wb") as file:
        file.setparams(pieces[0][1])
        file.writeframes(np.round(sound).astype(np.int16).tobytes())
    if not os.path.exists(path + ".meta"):
        with open(os.path.join(VOICES, EXAMPLE)) as example, open(path + ".meta", "w") as meta:
            meta.write(re.sub(r"^guid: \w+", "guid: " + uuid.uuid4().hex, example.read(), flags=re.M))
    print(name, round(len(sound) / pieces[0][1].framerate, 2), "s")
