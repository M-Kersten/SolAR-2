"""Cuts one sentence out of a recording that has two, so nobody has to record it again. Free, needs numpy. Run it after to_unity.py
when one of the recordings has changed: python3 cut_voices.py"""
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = os.environ.get("VOICES") or os.path.join(HERE, "..", "..", "..", "Assets", "Art", "Voices", "Wubbo")
FADE = .012  # Seconds, or it would click

# The recording, from and until which second, and the name of the new one
CUTS = [
    ("Wubbo_Guide_Leave", 1.36, None, "Wubbo_Guide_FlyOn"),  # We saw everything here! | Shall we fly on?
    ("Wubbo_Tour_Home", 1.30, None, "Wubbo_Tour_GoHome"),  # Two stamps! | Time to fly home.
    ("Wubbo_Venus_Why", 0, 3.18, "Wubbo_Venus_WhyAsk"),  # Why? Let's ask Venera 13. | Point at it!
]

for source, start, end, name in CUTS:
    with wave.open(os.path.join(VOICES, source + ".wav")) as file:
        parameters, rate = file.getparams(), file.getframerate()
        sound = np.frombuffer(file.readframes(file.getnframes()), np.int16).astype(float)
    part = sound[round(start * rate):round(end * rate) if end else None]
    ramp = np.linspace(0, 1, round(FADE * rate))
    part[:len(ramp)] *= ramp
    part[-len(ramp):] *= ramp[::-1]
    with wave.open(os.path.join(VOICES, name + ".wav"), "wb") as file:
        file.setparams(parameters)
        file.writeframes(np.round(part).astype(np.int16).tobytes())
    print(name, round(len(part) / rate, 2), "s")
